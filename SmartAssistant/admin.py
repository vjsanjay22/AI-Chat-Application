from django.contrib import admin

from .models import ChatSession, ChatMessage, Profile, UserActionLog

admin.site.register(ChatSession)
admin.site.register(ChatMessage)

admin.site.register(Profile)
admin.site.register(UserActionLog)
