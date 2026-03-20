import json

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import check_password
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse

from voting.models import Candidate, Vote

from .forms import SignUpForm, UserLoginForm
from .models import OTPVerification, User
from .utils import (
	create_otp_for_user,
	get_recent_request_count,
	get_resend_cooldown_seconds,
	send_otp_email,
)


def home(request):
	return render(request, "home.html")


def signup_page(request):
	return render(request, "accounts/signup.html", {"form": SignUpForm()})


def signup_api(request):
	if request.method != "POST":
		return JsonResponse({"success": False, "message": "Invalid request method."}, status=405)

	try:
		payload = json.loads(request.body or "{}")
	except json.JSONDecodeError:
		return JsonResponse({"success": False, "message": "Invalid JSON payload."}, status=400)
	form = SignUpForm(payload)
	if not form.is_valid():
		first_error = next(iter(form.errors.values()))[0]
		return JsonResponse({"success": False, "message": first_error}, status=400)

	username = form.cleaned_data["username"]
	email = form.cleaned_data["email"]
	password = form.cleaned_data["password"]

	existing_by_username = User.objects.filter(username=username).first()
	existing_by_email = User.objects.filter(email=email).first()

	if existing_by_email and existing_by_email.is_verified:
		return JsonResponse({"success": False, "message": "Email is already verified. Please login."}, status=400)

	if existing_by_username and (not existing_by_email or existing_by_username.pk != existing_by_email.pk):
		return JsonResponse({"success": False, "message": "Username is already taken."}, status=400)

	user = existing_by_email
	if user is None:
		user = User.objects.create_user(username=username, email=email, password=password, is_verified=False)
	else:
		user.username = username
		user.set_password(password)
		user.save(update_fields=["username", "password"])

	if get_recent_request_count(user) >= settings.OTP_RATE_LIMIT_MAX_REQUESTS:
		return JsonResponse(
			{
				"success": False,
				"message": "OTP request limit reached for this email. Try again later.",
			},
			status=429,
		)

	otp, _ = create_otp_for_user(user)
	try:
		send_otp_email(user, otp)
	except Exception:
		return JsonResponse(
			{
				"success": False,
				"message": "Could not send OTP email. Check SMTP settings and try again.",
			},
			status=500,
		)

	verify_url = f"{reverse('accounts:verify_otp')}?email={email}"
	return JsonResponse({"success": True, "message": "OTP sent successfully.", "redirect_url": verify_url})


def verify_otp_page(request):
	email = request.GET.get("email", "")
	return render(
		request,
		"accounts/verify_otp.html",
		{
			"email": email,
			"resend_cooldown_seconds": settings.OTP_RESEND_COOLDOWN_SECONDS,
			"otp_expiry_minutes": settings.OTP_EXPIRY_MINUTES,
		},
	)


def verify_otp_api(request):
	if request.method != "POST":
		return JsonResponse({"success": False, "message": "Invalid request method."}, status=405)

	try:
		payload = json.loads(request.body or "{}")
	except json.JSONDecodeError:
		return JsonResponse({"success": False, "message": "Invalid JSON payload."}, status=400)
	email = (payload.get("email") or "").strip().lower()
	otp = (payload.get("otp") or "").strip()

	if not email or not otp:
		return JsonResponse({"success": False, "message": "Email and OTP are required."}, status=400)

	user = User.objects.filter(email=email).first()
	if not user:
		return JsonResponse({"success": False, "message": "No account found for this email."}, status=404)

	otp_record = OTPVerification.objects.filter(user=user, is_used=False).first()
	if not otp_record:
		return JsonResponse({"success": False, "message": "No active OTP found. Please resend OTP."}, status=400)

	if otp_record.is_expired():
		return JsonResponse({"success": False, "message": "OTP has expired. Please resend OTP."}, status=400)

	if not check_password(otp, otp_record.otp_hash):
		return JsonResponse({"success": False, "message": "Incorrect OTP. Please try again."}, status=400)

	with transaction.atomic():
		user.is_verified = True
		user.save(update_fields=["is_verified"])
		OTPVerification.objects.filter(user=user, is_used=False).update(is_used=True)

	return JsonResponse(
		{
			"success": True,
			"message": "Email verified successfully. You can now login.",
			"redirect_url": reverse("accounts:login"),
		}
	)


def resend_otp_api(request):
	if request.method != "POST":
		return JsonResponse({"success": False, "message": "Invalid request method."}, status=405)

	try:
		payload = json.loads(request.body or "{}")
	except json.JSONDecodeError:
		return JsonResponse({"success": False, "message": "Invalid JSON payload."}, status=400)
	email = (payload.get("email") or "").strip().lower()
	user = User.objects.filter(email=email).first()

	if not user:
		return JsonResponse({"success": False, "message": "No account found for this email."}, status=404)
	if user.is_verified:
		return JsonResponse({"success": False, "message": "Account is already verified. Please login."}, status=400)

	cooldown = get_resend_cooldown_seconds(user)
	if cooldown > 0:
		return JsonResponse(
			{
				"success": False,
				"message": f"Please wait {cooldown} seconds before requesting another OTP.",
			},
			status=429,
		)

	if get_recent_request_count(user) >= settings.OTP_RATE_LIMIT_MAX_REQUESTS:
		return JsonResponse(
			{
				"success": False,
				"message": "OTP request limit reached for this email. Try again later.",
			},
			status=429,
		)

	otp, _ = create_otp_for_user(user)
	try:
		send_otp_email(user, otp)
	except Exception:
		return JsonResponse(
			{
				"success": False,
				"message": "Could not resend OTP email. Check SMTP settings and try again.",
			},
			status=500,
		)

	return JsonResponse({"success": True, "message": "A new OTP has been sent to your email."})


def login_view(request):
	if request.user.is_authenticated:
		return redirect("accounts:dashboard")

	form = UserLoginForm(request=request, data=request.POST or None)
	if request.method == "POST" and form.is_valid():
		user = form.get_user()
		if not user.is_verified:
			form.add_error(None, "Verify your email with OTP before logging in.")
		else:
			login(request, user)
			return redirect("accounts:dashboard")

	return render(request, "accounts/login.html", {"form": form})


def logout_view(request):
	logout(request)
	return redirect("accounts:home")


@login_required
def dashboard(request):
	if not request.user.is_verified:
		messages.error(request, "Please verify your account before accessing the dashboard.")
		return redirect("accounts:verify_otp")

	candidates = Candidate.objects.all()
	user_vote = Vote.objects.filter(user=request.user).select_related("candidate").first()
	return render(
		request,
		"accounts/dashboard.html",
		{
			"candidates": candidates,
			"user_vote": user_vote,
		},
	)
