from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/<str:user_id>/', views.profile, name='profile_detail'),
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('notifications/', views.notifications, name='notifications'),
    path('notifications/<str:notification_id>/read/', views.mark_notification_as_read, name='mark_notification_read'),
    path('notifications/read-all/', views.mark_all_notifications_as_read, name='mark_all_notifications_read'),
]
