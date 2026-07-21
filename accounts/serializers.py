import re
from .otp import OTP
from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

User = get_user_model()


class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        # Add custom claims
        token['username'] = user.username
        token['phone'] = user.phone
        token['email'] = user.email
        token['is_active'] = user.is_active
        token['is_staff'] = user.is_staff
        token['is_superuser'] = user.is_superuser
        return token

class UserLoginSerializer(serializers.Serializer):
    phone_or_username = serializers.CharField()
    password = serializers.CharField()

    def validate(self, attrs):
        pattern = r"^09[0-9]{9}$"
        if re.match(pattern,attrs["phone_or_username"]):
            user = authenticate(phone = attrs["phone_or_username"], password=attrs["password"])
            if not user:
                raise serializers.ValidationError("اطلاعات وارد شده اشتباه میباشد")
        else:
            user = authenticate(username = attrs["phone_or_username"], password=attrs["password"])
            if not user:
                raise serializers.ValidationError("اطلاعات وارد شده اشتباه میباشد")
        attrs["user"] = user
        return attrs
    
class UserRegisterSerializer(serializers.Serializer):
    phone = serializers.CharField()
    username = serializers.CharField()
    email = serializers.EmailField(required=False)
    password = serializers.CharField()
    confirm_password = serializers.CharField()

    def validate_phone(self, value):
        if User.objects.filter(phone=value).exists():
            raise serializers.ValidationError("این شماره از قبل وجود دارد")
        return value
    
    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("این کاربر از قبل وجود دارد")
        return value
    
    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("این ایمیل از قبل وجود دارد")
        return value

    def validate(self, attrs):
        if attrs["password"] and attrs["confirm_password"] and attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError("رمز های عبور مطابقت ندارد")
        return attrs
    
    def create(self, validated_data):
        phone = validated_data["phone"]
        username = validated_data["username"]
        password = validated_data["password"]
        email = validated_data.get("email")
        OTP.generate_otp(phone)
        return {"phone":phone, "username":username, "email":email, "password":password}

class UserVerifyPhoneSerializer(serializers.Serializer):
    code = serializers.CharField()

class VerifyEmailConfirmSerializer(serializers.Serializer):
    code = serializers.CharField()

class UserResetPasswordSerializer(serializers.Serializer):
    phone = serializers.CharField()

    def validate_phone(self, value):
        pattern = r"^09[0-9]{9}$"
        if not re.match(pattern, value):
            raise serializers.ValidationError("شماره تلفن نامعتبر است")      
        elif not User.objects.filter(phone = value).exists():
            raise serializers.ValidationError("کاربری یافت نشد")
        return value

class UserResetPasswordDoneSerializer(serializers.Serializer):
    code = serializers.CharField()

class UserResetPasswordConfirmSerializer(serializers.Serializer):
    new_password1 = serializers.CharField()
    new_password2 = serializers.CharField()

    def validate(self, attrs):
        if attrs["new_password1"] and attrs["new_password2"] and attrs["new_password1"] != attrs["new_password2"]:
            raise serializers.ValidationError("رمز های عبور مطابقت ندارد")
        return attrs

