from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CustomUserViewSet,
    CustomTokenCreateView,
    CustomTokenDestroyView,
    UserProfileView,
    UserListView,
    UserDetailView,
)

# Create router for ViewSet
router = DefaultRouter()
router.register('users', CustomUserViewSet, basename='user')

urlpatterns = [
    # Custom Authentication endpoints
    path('auth/login/', CustomTokenCreateView.as_view(), name='login'),
    path('auth/logout/', CustomTokenDestroyView.as_view(), name='logout'),
    
    # Include default Djoser JWT endpoints
    # path('auth/jwt/', include('djoser.urls.jwt')),  # jwt/create, jwt/refresh, jwt/verify
    
    # Include default Djoser user endpoints (password reset, etc.)
    # path('auth/', include('djoser.urls')),  # users/set_password, users/reset_password, etc.
    
    # Custom user profile endpoint
    path('profile/', UserProfileView.as_view(), name='user-profile'),
    
    # Custom user list and detail endpoints
    path('users-list/', UserListView.as_view(), name='users-list'),
    path('users-detail/<int:pk>/', UserDetailView.as_view(), name='users-detail'),
    
    # Include router URLs for CustomUserViewSet
    # This provides: /users/, /users/{id}/, /users/me/
    path('', include(router.urls)),
]