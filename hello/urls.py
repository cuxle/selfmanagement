from django.urls import path
from . import views

urlpatterns = [
    path('', views.hello_world, name='hello_world'),
    path('home/', views.home, name='home'),
    path('profile/', views.profile, name='profile'),
    path('signup/', views.signup, name='signup'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('save-virtue/', views.save_virtue_record, name='save_virtue'),
    path('save-summary/', views.save_daily_summary, name='save_summary'),
    path('history/', views.history, name='history'),
    path('human-nature-dashboard/', views.human_nature_dashboard, name='human_nature_dashboard'),
    path('save-human-nature/', views.save_human_nature_record, name='save_human_nature'),
    path('human-nature-history/', views.human_nature_history, name='human_nature_history'),
]