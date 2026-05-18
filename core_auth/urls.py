# core_auth/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.UserRegistrationView.as_view(), name='register'),
    path('login/', views.UserLoginView.as_view(), name='login'),
    path('logout/', views.UserLogoutView.as_view(), name='logout'),
    path('profile/', views.UserProfileView.as_view(), name='profile'),
    path('profile/update/', views.UserProfileUpdateView.as_view(), name='profile_update'),
    path('profile/delete/', views.UserDeleteView.as_view(), name='profile_delete'),
    path('current-user/', views.current_user, name='current-user'),
    path('page/', views.profile_page, name='profile-page'),
]
