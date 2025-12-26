from rest_framework import serializers
from .models import User
from django.contrib.auth import authenticate
from random import randint
from django.conf import settings
from django.core.mail import send_mail

class UserLoginSerializer(serializers.ModelSerializer):
    email=serializers.EmailField()
    password=serializers.CharField(write_only=True ,style={'input_type':'password'})
    class Meta:
        model=User
        fields=['email','password']
    def validate(self, attrs):
        email=attrs.get('email')
        password=attrs.get('password')
        if email and password:
            user =authenticate(username=email, password=password)
            if not user:
                raise serializers.ValidationError('Invalid credentials')
            if not user.is_active:
                raise serializers.ValidationError('User is deactivated')
        else:
            raise serializers.ValidationError('Both email and password are required')
        attrs['user']=user
        return attrs
    
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model=User
        fields=['id','username','email','first_name','last_name','role','is_active']
        
class UserRegistrationSerializer(serializers.ModelSerializer):
    password=serializers.CharField(write_only=True ,style={'input_type':'password'})
    confirm_password=serializers.CharField(write_only=True ,style={'input_type':'password'})
    role =serializers.ChoiceField(choices=User.ROLE_CHOICES, default='user')
    
    class Meta:
        model=User
        fields=['username','email','first_name','last_name','role','password','confirm_password']
        
    def validate(self, attrs):
        if attrs.get('password') != attrs.get('confirm_password'):
            raise serializers.ValidationError("Passwords do not match")
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('confirm_password')
        role=validated_data.get('role')
        
        user=User.objects.create_user(
            **validated_data,
        )
        user.role=role
        
        user.is_active=False
        
        user.otp=str(randint(0000,9999))
        user.save()
        
        send_mail(
            subject='Verify your email',
            message=f'Your OTP is {user.otp} for email verification.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )

        
        
        return user 