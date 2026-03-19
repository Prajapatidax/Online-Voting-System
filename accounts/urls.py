from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("", views.home, name="home"),
    path("signup/", views.signup_page, name="signup"),
    path("api/signup/", views.signup_api, name="signup_api"),
    path("verify-otp/", views.verify_otp_page, name="verify_otp"),
    path("api/verify-otp/", views.verify_otp_api, name="verify_otp_api"),
    path("api/resend-otp/", views.resend_otp_api, name="resend_otp_api"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
]
