import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.db.models import F, Sum
from django.shortcuts import get_object_or_404, redirect, render

from .models import Candidate, Vote


@login_required
def vote_page(request):
	if not request.user.is_verified:
		messages.error(request, "Verify your account first.")
		return redirect("accounts:verify_otp")

	candidates = Candidate.objects.all()
	selected_vote = Vote.objects.filter(user=request.user).select_related("candidate").first()
	return render(
		request,
		"voting/vote.html",
		{
			"candidates": candidates,
			"selected_vote": selected_vote,
		},
	)


@login_required
def submit_vote(request):
	if request.method != "POST":
		return redirect("voting:vote_page")

	if not request.user.is_verified:
		messages.error(request, "Verify your account first.")
		return redirect("accounts:verify_otp")

	candidate_id = request.POST.get("candidate_id")
	candidate = get_object_or_404(Candidate, pk=candidate_id)

	try:
		with transaction.atomic():
			user = request.user.__class__.objects.select_for_update().get(pk=request.user.pk)
			if user.has_voted or Vote.objects.filter(user=user).exists():
				messages.error(request, "You have already voted.")
				return redirect("voting:vote_page")

			Vote.objects.create(user=user, candidate=candidate)
			Candidate.objects.filter(pk=candidate.pk).update(vote_count=F("vote_count") + 1)
			user.has_voted = True
			user.save(update_fields=["has_voted"])
	except IntegrityError:
		messages.error(request, "You have already voted.")
		return redirect("voting:vote_page")

	messages.success(request, "Your vote has been recorded successfully.")
	return redirect("accounts:dashboard")


@login_required
def results_page(request):
	candidates = list(Candidate.objects.all())
	total_votes = Candidate.objects.aggregate(total=Sum("vote_count"))["total"] or 0
	result_rows = []
	labels = []
	values = []

	for candidate in candidates:
		percentage = round((candidate.vote_count / total_votes) * 100, 2) if total_votes else 0
		result_rows.append({"candidate": candidate, "percentage": percentage})
		labels.append(candidate.name)
		values.append(candidate.vote_count)

	return render(
		request,
		"voting/results.html",
		{
			"result_rows": result_rows,
			"total_votes": total_votes,
			"chart_labels": json.dumps(labels),
			"chart_values": json.dumps(values),
		},
	)
