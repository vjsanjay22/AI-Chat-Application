from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('chat/<int:session_id>/', views.chat_view, name='chat'),  
    path('new_chat/', views.new_chat, name='new_chat'),
    path('logout/', views.logout_view, name='logout'),
    
    # OTP Password Reset URLs
    path('forgot_password/', views.forgot_password_view, name='forgot_password'),
    # path('verify_otp/', views.verify_otp_view, name='verify_otp'), # Removed
    path('reset_password/', views.reset_password_view, name='reset_password'),
]