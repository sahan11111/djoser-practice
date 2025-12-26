from rest_framework import status, mixins, generics
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from djoser.views import UserViewSet as DjoserUserViewSet
from djoser.views import TokenCreateView, TokenDestroyView
from .serializer import UserSerializer ,UserRegistrationSerializer
from django.contrib.auth import get_user_model

User = get_user_model()

class CustomUserViewSet(DjoserUserViewSet):
    """
    Custom User ViewSet extending Djoser's UserViewSet
    Provides: list, retrieve, create, update, partial_update, destroy, me
    """
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer

    def get_queryset(self):
        user = self.request.user
        # Admin can see all users, regular users only themselves
        if user.is_authenticated and user.role == 'admin':
            return User.objects.all()
        return User.objects.filter(id=user.id)

    def get_permissions(self):
        if self.action == 'create':
            return [AllowAny()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        # Custom logic during user creation
        user = serializer.save()
        # Add any post-creation logic here
        return user

    def perform_update(self, serializer):
        # Custom logic during user update
        user = serializer.save()
        # Add any post-update logic here
        return user


class CustomTokenCreateView(TokenCreateView):
    """
    Custom login view extending Djoser's TokenCreateView
    POST /api/auth/token/login/
    """
    
    def _action(self, serializer):
        # Call parent method to create token
        response = super()._action(serializer)
        
        # Add custom response data
        user = serializer.user
        user_data = UserSerializer(user).data
        
        # Merge user data with token response
        response.data['user'] = user_data
        response.data['message'] = 'Login successful'
        
        return response


class CustomTokenDestroyView(TokenDestroyView):
    """
    Custom logout view extending Djoser's TokenDestroyView
    POST /api/auth/token/logout/
    """
    
    def post(self, request):
        response = super().post(request)
        response.data = {'message': 'Logout successful'}
        return response


class UserProfileView(mixins.RetrieveModelMixin,
                     mixins.UpdateModelMixin,
                     generics.GenericAPIView):
    """
    View for current user profile (alternative to djoser's /me endpoint)
    GET/PUT/PATCH /api/profile/
    """
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user
    
    def get(self, request, *args, **kwargs):
        return self.retrieve(request, *args, **kwargs)
    
    def put(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)
    
    def patch(self, request, *args, **kwargs):
        return self.partial_update(request, *args, **kwargs)


class UserListView(mixins.ListModelMixin,
                  generics.GenericAPIView):
    """
    View for listing users with role-based filtering
    GET /api/users/
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return User.objects.all()
        return User.objects.filter(id=user.id)
    
    def get(self, request, *args, **kwargs):
        return self.list(request, *args, **kwargs)


class UserDetailView(
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    generics.GenericAPIView
):
    """
    View for specific user operations
    GET / PUT / PATCH / DELETE  /api/users/<id>/
    """

    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # ✅ Required for drf-yasg (Swagger schema generation)
        if getattr(self, 'swagger_fake_view', False):
            return User.objects.none()

        user = self.request.user

        # ✅ Extra safety (should not happen due to IsAuthenticated)
        if not user.is_authenticated:
            return User.objects.none()

        # ✅ Admin can access all users
        if user.role == 'admin':
            return User.objects.all()

        # ✅ Normal users can access only themselves
        return User.objects.filter(id=user.id)

    def get(self, request, *args, **kwargs):
        return self.retrieve(request, *args, **kwargs)

    def put(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)

    def patch(self, request, *args, **kwargs):
        return self.partial_update(request, *args, **kwargs)

    def delete(self, request, *args, **kwargs):
        return self.destroy(request, *args, **kwargs)