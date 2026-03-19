from django.db import models

from django.conf import settings


class Candidate(models.Model):
	name = models.CharField(max_length=120, unique=True)
	description = models.TextField(blank=True)
	vote_count = models.PositiveIntegerField(default=0)

	class Meta:
		ordering = ["name"]

	def __str__(self):
		return self.name


class Vote(models.Model):
	user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="votes")
	candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name="votes")
	timestamp = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ["-timestamp"]
		constraints = [
			models.UniqueConstraint(fields=["user"], name="unique_vote_per_user"),
		]

	def __str__(self):
		return f"{self.user} -> {self.candidate}"
