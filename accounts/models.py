from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
	email = models.EmailField(unique=True)
	is_verified = models.BooleanField(default=False)
	has_voted = models.BooleanField(default=False)

	def __str__(self):
		return self.username


class OTPVerification(models.Model):
	user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="otp_records")
	otp_hash = models.CharField(max_length=128)
	created_at = models.DateTimeField(auto_now_add=True)
	expires_at = models.DateTimeField()
	is_used = models.BooleanField(default=False)

	class Meta:
		ordering = ["-created_at"]

	def is_expired(self):
		return timezone.now() > self.expires_at
