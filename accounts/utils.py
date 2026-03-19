import random
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail
from django.utils import timezone

from .models import OTPVerification


def generate_otp():
	return f"{random.SystemRandom().randint(0, 999999):06d}"


def get_recent_request_count(user):
	window_start = timezone.now() - timedelta(minutes=settings.OTP_RATE_LIMIT_WINDOW_MINUTES)
	return OTPVerification.objects.filter(user=user, created_at__gte=window_start).count()


def get_resend_cooldown_seconds(user):
	latest = OTPVerification.objects.filter(user=user).first()
	if not latest:
		return 0

	delta = timezone.now() - latest.created_at
	remaining = settings.OTP_RESEND_COOLDOWN_SECONDS - int(delta.total_seconds())
	return max(remaining, 0)


def create_otp_for_user(user):
	otp = generate_otp()
	expires_at = timezone.now() + timedelta(minutes=settings.OTP_EXPIRY_MINUTES)
	OTPVerification.objects.create(
		user=user,
		otp_hash=make_password(otp),
		expires_at=expires_at,
	)
	return otp, expires_at


def send_otp_email(user, otp):
	subject = "Your Voting System OTP"
	message = (
		f"Hello {user.username},\\n\\n"
		f"Your OTP is: {otp}\\n"
		f"It expires in {settings.OTP_EXPIRY_MINUTES} minutes.\\n\\n"
		"If you did not request this, please ignore this email."
	)
	send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email], fail_silently=False)
