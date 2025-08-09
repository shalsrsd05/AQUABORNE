from . import views
from django.urls import path

urlpatterns = [
    path('', views.welcome_view, name='index'),
    path('chatbot/', views.aquabot_view, name='aquabot'),
    path('aquabot/reply/', views.aquabot_reply, name='aquabot_reply'),
]
