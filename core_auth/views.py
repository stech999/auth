# Create your views here.
# core_auth/views.py

from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.contrib.auth.decorators import login_required

from django.shortcuts import render, redirect
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework_simplejwt.tokens import RefreshToken 
from django.contrib.auth import logout as django_logout
from .serializers import (
    UserRegistrationSerializer,
    UserLoginSerializer,
    UserSerializer,
    UserProfileUpdateSerializer
)

from .models import User
from .permissions import HasPermission 

def get_user_permissions(user):
    roles = user.user_roles.all()
    permissions = set()
    for role_user_role in roles:
        for role_permission in role_user_role.role.role_permissions.all():
            permissions.add(role_permission.permission.name)
    return permissions

class UserRegistrationView(generics.CreateAPIView):
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        refresh = RefreshToken.for_user(user)
        access = str(refresh.access_token)

        return Response({
            "access_token": access,
            "refresh_token": str(refresh),
            "user": UserSerializer(user, context={'request': request}).data
        }, status=status.HTTP_201_CREATED)

class UserLoginView(generics.GenericAPIView):
    serializer_class = UserLoginSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']

        refresh = RefreshToken.for_user(user)
        access = str(refresh.access_token)

        if not user.is_active:
            return Response({"detail": "Your account is deactivated."}, status=status.HTTP_403_FORBIDDEN)

        return Response({
            "access_token": access,
            "refresh_token": str(refresh),
            "user": UserSerializer(user, context={'request': request}).data
        }, status=status.HTTP_200_OK)


class UserLogoutView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated,]
    def post(self, request, *args, **kwargs):
        django_logout(request)
        return Response({"detail": "Successfully logged out (session cleared)."}, status=status.HTTP_200_OK)


class UserProfileView(generics.RetrieveAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated,
                          HasPermission(permission_name='users.view_profile')] 

    def get_object(self):
        return self.request.user

class UserProfileUpdateView(generics.UpdateAPIView):
    serializer_class = UserProfileUpdateSerializer
    permission_classes = [permissions.IsAuthenticated,
                          HasPermission(permission_name='users.edit_profile')] 

    def get_object(self):
        return self.request.user

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        return Response(UserSerializer(instance, context={'request': request}).data)


class UserDeleteView(generics.DestroyAPIView):
    queryset = User.objects.all()
    permission_classes = [permissions.IsAuthenticated,
                          HasPermission(permission_name='users.delete_account')]

    def get_object(self):
        return self.request.user

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save()
        # Вылогинить пользователя после мягкого удаления
        django_logout(self.request)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def current_user(request):
    """Возвращает данные текущего залогиненного пользователя"""
    user = request.user
    return Response({
        'id': user.id,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'email': user.email,
        'is_active': user.is_active,
        'created_at': user.created_at,
    })
    
@login_required
def profile_page(request):
    return render(request, 'profile.html')