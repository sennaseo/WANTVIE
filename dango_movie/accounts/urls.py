from django.urls import path
from . import views

urlpatterns = [
    path("signup/", views.signup, name="signup"),
    path('user/', views.get_user_info, name='user_info'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
]
