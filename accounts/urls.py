from django.urls import path
from .import views
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path("login/",views.UserLoginAPIView.as_view()),
    path('refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    path("register/",views.UserRegisterAPIView.as_view()),
    path("register/verify/",views.UserVerifyPhoneAPIView.as_view()),
    path("register/resentcode/",views.ResentCodeAPIView.as_view()),
    path("logout/",views.UserLogoutAPIView.as_view()),
    path("verify/email/",views.VerifyEmailAPIView.as_view()),
    path("verify/email/confirm/",views.VerifyEmailConfirmAPIView.as_view()),
    path("resetpassword/", views.UserResetPasswordAPIView.as_view()),
    path("resetpassword/done/", views.UserResetPasswordDonAPIView.as_view()),
    path("resetpassword/confirm/", views.UserResetPasswordConfirmAPIView.as_view()),
]
