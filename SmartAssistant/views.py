from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from openai import OpenAI
from datetime import timedelta
from django.utils import timezone
from SmartAssistant.models import ChatMessage, ChatSession, Profile, UserActionLog
from django.contrib import messages
from django.http import JsonResponse
from django.core.mail import send_mail
import os
import random
import string
from dotenv import load_dotenv


# Groq API configuration
client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

# ---------------- SIGNUP ---------------- #

def signup_view(request):
    error = ""

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        email = request.POST.get("email", "")

        email_parts = email.strip().split('@')

        if User.objects.filter(username=username).exists():
            error = "Username already exists"
            messages.error(request, error)
        elif email and User.objects.filter(email=email).exists():
            error = "Email already registered"
            messages.error(request, error)
        elif len(email_parts) != 2 or not email_parts[0] or email_parts[1].lower() != "gmail.com":
            error = "Enter valid email ID"
            messages.error(request, error)
        elif len(password) < 8:
            error = "Minimum 8 characters required"
            messages.error(request, error)
        else:
            user = User.objects.create_user(
                username=username,
                password=password,
                email=email
            )
            
            # ✅ Save Profile
            Profile.objects.create(user=user)
            
            # ✅ Log Signup
            UserActionLog.objects.create(user=user, action="Signup")

            # ✅ SUCCESS MESSAGE
            messages.success(request, "Signup successful! Please login.")

            print(f"DEBUG: Redirecting user {username} to login.")
            return redirect('login')

    return render(request, "signup.html", {"error": error})


# ---------------- LOGIN ---------------- #

def login_view(request):
    error = ""

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)

            # ✅ SUCCESS MESSAGE
            messages.success(request, f"Welcome {username}, login successful!")

            # ✅ Log Login
            UserActionLog.objects.create(user=user, action="Login")

            session = ChatSession.objects.create(user=user)
            return redirect('chat', session_id=session.id)

        else:
            error = "Invalid username or password"
            messages.error(request, error)

    return render(request, "login.html", {"error": error})


# ---------------- LOGOUT ---------------- #

def logout_view(request):
    logout(request)
    return redirect("login")


# ---------------- NEW CHAT ---------------- #

@login_required
def new_chat(request):
    session = ChatSession.objects.create(user=request.user)
    return redirect('chat', session_id=session.id)


# ---------------- CHAT ---------------- #

@login_required
def chat_view(request, session_id):
    session = ChatSession.objects.get(id=session_id, user=request.user)
    chat_messages = ChatMessage.objects.filter(session=session)   # ✅ FIXED

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "send_message":
            question = request.POST.get("question")
            uploaded_file = request.FILES.get("file") # ✅ GET FILE

            try:
                # Add context about the file to the prompt if needed
                prompt = question
                if uploaded_file:
                    prompt = f"[User uploaded a file: {uploaded_file.name}]\n\n{question}"

                response = client.chat.completions.create(
                    model="llama-3.1-8b-instant",
                    messages=[{"role": "user", "content": prompt}]
                )
                answer = response.choices[0].message.content

            except Exception as e:
                print(e)
                answer = "Error processing your request."

            # ✅ SAVE MESSAGE WITH FILE
            msg = ChatMessage.objects.create(
                session=session,
                question=question,
                answer=answer,
                file=uploaded_file
            )

            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({
                    'status': 'success',
                    'question': question,
                    'answer': answer,
                    'file_url': msg.file.url if msg.file else None,
                    'file_name': msg.file.name.split('/')[-1] if msg.file else None
                })

            return redirect('chat', session_id=session.id)

    return render(request, "chat.html", {
        "chat_history": chat_messages,   # ✅ FIXED
        "session": session
    })


# ---------------- FORGOT PASSWORD (OTP) ---------------- #

def forgot_password_view(request):
    if request.method == "POST":
        email = request.POST.get("email")
        
        # Search by email
        user = User.objects.filter(email=email).first()
                
        if user:
            # Skip OTP, set session and allow reset
            request.session['reset_email'] = user.email if user.email else f"user_{user.id}"
            request.session['reset_user_id'] = user.id
            request.session['otp_verified'] = True # Mock verified
            
            messages.success(request, f"User found. You can now change your password.")
            return redirect('reset_password')
        else:
            messages.error(request, "User not found.")
            
    return render(request, "forgot_password.html")





def reset_password_view(request):
    user_id = request.session.get('reset_user_id')
    
    if not user_id:
        return redirect('forgot_password')
        
    if request.method == "POST":
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        
        if password == confirm_password:
            user = User.objects.get(id=user_id)
            user.set_password(password)
            user.save()
            
            # Cleanup session
            if 'reset_email' in request.session: del request.session['reset_email']
            if 'reset_user_id' in request.session: del request.session['reset_user_id']
            if 'otp_verified' in request.session: del request.session['otp_verified']
            
            messages.success(request, "Password reset successful! Please login.")
            return redirect('login')
        else:
            messages.error(request, "Passwords do not match.")
            
    return render(request, "reset_password.html")