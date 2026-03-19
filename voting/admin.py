from django.contrib import admin

from .models import Candidate, Vote


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
	list_display = ("name", "vote_count")
	search_fields = ("name",)


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
	list_display = ("user", "candidate", "timestamp")
	search_fields = ("user__username", "candidate__name")
