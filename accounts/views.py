import os
from .otp import OTP
from django.db.models import Q
from rest_framework import status
from django.core.mail import send_mail
from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from rest_framework.authtoken.models import Token
from django.contrib.auth.hashers import make_password
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authentication import TokenAuthentication
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .serializers import (
    UserLoginSerializer,
    UserRegisterSerializer,
    UserVerifyPhoneSerializer,
    VerifyEmailConfirmSerializer,
    UserResetPasswordSerializer,
    UserResetPasswordDoneSerializer,
    UserResetPasswordConfirmSerializer,
    MyTokenObtainPairSerializer
)

User = get_user_model()


class UserLoginAPIView(APIView):
    permission_classes = [AllowAny]
    serializer_class = UserLoginSerializer

    def post(self, request):
        serializer_data = self.serializer_class(data = request.data)
        
        if serializer_data.is_valid():
            vd = serializer_data.validated_data
            user = get_object_or_404(User, Q(phone=vd["phone_or_username"]) | Q(username=vd["phone_or_username"]))
            token_serializer = MyTokenObtainPairSerializer()
            token = token_serializer.get_token(user)
            access_token = str(token.access_token)
            refresh_token = str(token)
            response = Response({
                "message":"Login successfuly",
                "user":{"access_token":access_token, "refresh_token":refresh_token}
            }, status=status.HTTP_200_OK)

            response.set_cookie(key="access_token", value=access_token,max_age=None, secure=False,httponly=True, samesite="Strict")
            response.set_cookie(key="refresh_token", value=refresh_token,max_age=None, secure=False,httponly=True, samesite="Strict")
            return response
        return Response(serializer_data.errors, status=status.HTTP_400_BAD_REQUEST)

class UserRegisterAPIView(APIView):
    serializer_class = UserRegisterSerializer

    def post(self, request):
        serializer_data = self.serializer_class(data=request.data)
        if serializer_data.is_valid():
            vd = serializer_data.validated_data
            request.session["user_register"] = {
                "phone":vd["phone"],
                "username":vd["username"],
                "email":vd.get("email",None),
                "password":make_password(vd["password"])
            }
            serializer_data.save()
            return Response({"message": f"The code was sent to {vd['phone']}"}, status=status.HTTP_200_OK)
        return Response(serializer_data.errors, status=status.HTTP_400_BAD_REQUEST)

class UserVerifyPhoneAPIView(APIView):
    serializer_class = UserVerifyPhoneSerializer

    def post(self, request):
        serializer_data = self.serializer_class(data=request.data)
        user_info = request.session.get("user_register")

        if not user_info:
            return Response({"message":"خطایی رخ داد لطفا مراحل را از اول شروع کنین"}, status=status.HTTP_400_BAD_REQUEST)

        if serializer_data.is_valid():
            code = serializer_data.validated_data["code"]
            verify = OTP.verify_otp(user_info["phone"], code)
            if verify:
                user = User.objects.create(
                    phone = user_info["phone"],
                    username = user_info["username"],
                    email = user_info.get("email",None),
                    password = user_info["password"],
                )
                token = RefreshToken.for_user(user)
                del request.session["user_register"]

                response = Response({
                    "message":"کاربر ساخته شد ",
                    "access_token":str(token.access_token), 
                    "refresh_token":str(token), 
                    "phone":user.phone, 
                    "username":user.username,
                    "email":user.email,
                    "is_active":user.is_active,
                    "is_staff":user.is_staff,
                    "is_superuser":user.is_superuser,
                }, status=status.HTTP_201_CREATED)

                # Set Cookies
                response.set_cookie(key="access_token", value=str(token.access_token),max_age=None, secure=False,samesite="Strict", httponly=True)
                response.set_cookie(key="refresh_token", value=str(token),max_age=None, secure=False,samesite="Strict", httponly=True)
                return response

            return Response({"message": f"کد نادرست است"}, status=status.HTTP_200_OK)
        return Response(serializer_data.errors, status=status.HTTP_400_BAD_REQUEST)

class ResentCodeAPIView(APIView):
    def get(self, request):
        user_info = request.session.get("user_register")
        if not user_info:
            return Response({"message":"خطایی رخ داد لطفا مراحل را از اول شروع کنین"}, status=status.HTTP_400_BAD_REQUEST)
        OTP.resent_otp(user_info["phone"])
        return Response({"message":"Code resend"})

class UserLogoutAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.COOKIES.get("refresh_token")
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            
            response = Response({"message":"کاربر از حساب خارج شد "}, status=status.HTTP_200_OK)
            response.delete_cookie("access_token")
            response.delete_cookie("refresh_token")
            return response
        except Exception as e:
            return Response({"message": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        
class VerifyEmailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        code = OTP.generate_otp(request.user)
        subject = f"Hi Code Verify : {code}"
        if request.user.email:
            send_mail(subject, subject,os.getenv("EMAIL_HOST_USER"), recipient_list=[request.user.email], fail_silently=False) 
            return Response({"message":f"کد به ایمیل ارسال شد"}, status=status.HTTP_200_OK)
        else:
            return Response({"message":"برای حساب کاربری شما ایمیلی ثبت نشده"}, status=status.HTTP_400_BAD_REQUEST)
        
class VerifyEmailConfirmAPIView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = VerifyEmailConfirmSerializer

    def post(self, request):
        serializer_data = self.serializer_class(data=request.data)
        if serializer_data.is_valid():
            code = serializer_data.validated_data["code"]
            verify = OTP.verify_otp(request.user, code)
            if verify:
                request.user.email_verify = True
                request.user.save()
                return Response({"message":"ایمیل شما تایید شد"}, status=status.HTTP_200_OK)
            return Response({"message":"کد نامعتیر است"}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer_data.errors, status=status.HTTP_400_BAD_REQUEST)

class UserResetPasswordAPIView(APIView):
    serializer_class = UserResetPasswordSerializer

    def post(self, request):
        serializer_data = self.serializer_class(data=request.data)
        if serializer_data.is_valid():
            phone = serializer_data.validated_data["phone"]
            user = get_object_or_404(User, phone = phone)
            if user:
                otp = OTP.generate_otp(phone)
                request.session["reset_password_session"] = {"phone":phone}
                return Response({"message":"کد به شماره داده شده ارسال شد"}, status=status.HTTP_200_OK)
            else:
                return Response({"message":"کاربری با این اطلاعات یافت نشد"}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer_data.errors, status=status.HTTP_400_BAD_REQUEST)

class UserResetPasswordDonAPIView(APIView):
    serializer_class = UserResetPasswordDoneSerializer

    def post(self, request):
        serializer_data = self.serializer_class(data = request.data)
        user_session = request.session.get("reset_password_session")

        if not user_session:
            return Response({"message":"خطایی رخ داد لطفا مراحل را از اول شروع کنین"}, status=status.HTTP_400_BAD_REQUEST)

        if serializer_data.is_valid():
            code = serializer_data.validated_data["code"]
            verify = OTP.verify_otp(user_session["phone"], code)
            if verify:
                request.session["reset_password_session"]["verified"] = True
                request.session.modified = True
                return Response({"message":"کد تایید شد . به صفحه بعدی ریدایرکت شود"}, status=status.HTTP_302_FOUND)
            return Response({"message":"کد نامعتبر است"}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer_data.errors, status=status.HTTP_400_BAD_REQUEST)
    
class UserResetPasswordConfirmAPIView(APIView):
    serializer_class = UserResetPasswordConfirmSerializer

    def post(self, request):
        serializer_data = self.serializer_class(data = request.data)
        user_session = request.session.get("reset_password_session")

        if not user_session:
            return Response({"message":"خطایی رخ داد لطفا مراحل را از اول شروع کنین"}, status=status.HTTP_400_BAD_REQUEST)

        if serializer_data.is_valid():
            new_password = serializer_data.validated_data["new_password1"]
            user = get_object_or_404(User, phone=user_session["phone"])
            user.set_password(new_password)
            user.save()
            del request.session["reset_password_session"]
            return Response({"message":"رمز شما با موفقیت ریست شد"}, status=status.HTTP_200_OK)
        return Response(serializer_data.errors, status=status.HTTP_400_BAD_REQUEST)