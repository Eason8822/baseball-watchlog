from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("logs/", views.log_list, name="log_list"),
    path("logs/new/", views.log_create, name="log_create"),
    path("standings/<slug:league_slug>/", views.standings, name="standings"),

    # API
    path("api/teams/", views.api_teams, name="api_teams"),
    path("api/watch-counts/", views.api_watch_counts, name="api_watch_counts"),
    path("api/watch-counts/", views.api_watch_counts, name="api_watch_counts"),
    path("accounts/register/", views.register, name="register"),
    path("api/teams/", views.api_teams, name="api_teams"),

]



