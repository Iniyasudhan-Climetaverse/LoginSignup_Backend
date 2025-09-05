from django.urls import path
from . import views
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path("user/", views.user_profile, name="user_profile"),
    path("protected/", views.protected_view, name="protected"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("signup/", views.signup, name="signup"),
    path("login/", views.login, name="login"),
]


    # path('users/', views.list_users, name='list_users'),
    # path('users/<int:pk>/', views.get_user, name='get_user'),
    # path('users/<int:pk>/update/', views.update_user, name='update_user'),
    # path('users/<int:pk>/patch/', views.patch_user, name='patch_user'),
    # path('users/<int:pk>/delete/', views.delete_user, name='delete_user'),

