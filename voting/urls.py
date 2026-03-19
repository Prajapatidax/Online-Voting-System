from django.urls import path

from . import views

app_name = "voting"

urlpatterns = [
    path("vote/", views.vote_page, name="vote_page"),
    path("submit-vote/", views.submit_vote, name="submit_vote"),
    path("results/", views.results_page, name="results"),
]
