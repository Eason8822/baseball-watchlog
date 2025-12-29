from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Count, Q

from .models import League, Team, WatchLog
from .forms import WatchLogForm

from django.contrib.auth import login
from .forms import RegisterForm

def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("dashboard")
    else:
        form = RegisterForm()
    return render(request, "registration/register.html", {"form": form})



def _calc_standings_for_user(user, league: League):
    teams = Team.objects.filter(league=league).order_by("name")

    agg = (
        WatchLog.objects.filter(user=user, league=league)
        .values("team_id")
        .annotate(
            w=Count("id", filter=Q(result="W")),
            l=Count("id", filter=Q(result="L")),
            t=Count("id", filter=Q(result="T")),
            gp=Count("id"),
        )
    )
    by_team = {row["team_id"]: row for row in agg}

    rows = []
    for team in teams:
        r = by_team.get(team.id, {"w": 0, "l": 0, "t": 0, "gp": 0})
        w, l, t, gp = r["w"], r["l"], r["t"], r["gp"]
        win_pct = ((w + 0.5 * t) / gp) if gp else 0.0
        rows.append({"team": team, "w": w, "l": l, "t": t, "gp": gp, "win_pct": win_pct})

    rows.sort(key=lambda x: (x["gp"] > 0, x["win_pct"], x["w"], x["gp"]), reverse=True)

    return rows


@login_required
def dashboard(request):
    leagues = League.objects.all().order_by("slug")
    league_slug = request.GET.get("league", "cpbl")
    active = League.objects.filter(slug=league_slug).first() or leagues.first()

    return render(request, "matches/dashboard.html", {
        "leagues": leagues,
        "active_league": active,
    })


@login_required
def log_list(request):
    leagues = League.objects.all().order_by("slug")
    league_id = request.GET.get("league") or ""
    team_id = request.GET.get("team") or ""

    qs = WatchLog.objects.filter(user=request.user).select_related("league", "team")

    if league_id:
        qs = qs.filter(league_id=league_id)
    if team_id:
        qs = qs.filter(team_id=team_id)

    teams = Team.objects.none()
    if league_id:
        teams = Team.objects.filter(league_id=league_id).order_by("name")

    return render(request, "matches/log_list.html", {
        "logs": qs,
        "leagues": leagues,
        "teams": teams,
        "selected_league_id": league_id,
        "selected_team_id": team_id,
    })


@login_required
def log_create(request):
    if request.method == "POST":
        form = WatchLogForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.user = request.user
            obj.save()
            return redirect("log_list")
    else:
        form = WatchLogForm()

    return render(request, "matches/log_form.html", {"form": form})





from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from .models import League, Team, WatchLog


@login_required
def standings(request, league_slug):
    league = get_object_or_404(League, slug=league_slug)

    teams = list(Team.objects.filter(league=league).order_by("name"))
    stats = {t.id: {"team": t, "w": 0, "l": 0, "t": 0} for t in teams}

    logs = (
        WatchLog.objects
        .filter(user=request.user, league=league)
        .select_related("team", "opponent_team")
    )

    # 反向結果：以對手角度來看
    invert = {"W": "L", "L": "W", "T": "T"}

    for log in logs:
        # 先更新「你選的那支 team」
        if log.team_id in stats:
            if log.result == "W":
                stats[log.team_id]["w"] += 1
            elif log.result == "L":
                stats[log.team_id]["l"] += 1
            else:
                stats[log.team_id]["t"] += 1

        # 再更新「對手」
        if log.opponent_team_id and log.opponent_team_id in stats:
            opp_result = invert.get(log.result, "T")
            if opp_result == "W":
                stats[log.opponent_team_id]["w"] += 1
            elif opp_result == "L":
                stats[log.opponent_team_id]["l"] += 1
            else:
                stats[log.opponent_team_id]["t"] += 1

    rows = []
    for t in teams:
        s = stats[t.id]
        gp = s["w"] + s["l"] + s["t"]
        denom = s["w"] + s["l"]  # 勝率不含和局
        win_pct = (s["w"] / denom) if denom else 0

        rows.append({
            "team": t,
            "w": s["w"],
            "l": s["l"],
            "t": s["t"],
            "gp": gp,
            "win_pct": win_pct,
        })

    rows.sort(key=lambda r: (r["win_pct"], r["gp"]), reverse=True)

    return render(request, "matches/standings.html", {
        "league": league,
        "rows": rows,
    })





# -------------------
# APIs
# -------------------
@login_required
def api_teams(request):
    league_id = request.GET.get("league_id")
    if not league_id:
        return JsonResponse({"teams": []})
    teams = Team.objects.filter(league_id=league_id).order_by("name").values("id", "name")
    return JsonResponse({"teams": list(teams)})


@login_required
def api_watch_counts(request):
    league_slug = request.GET.get("league", "")
    qs = WatchLog.objects.filter(user=request.user).select_related("team", "league")
    if league_slug:
        qs = qs.filter(league__slug=league_slug)

    data = (
        qs.values("team__name")
        .annotate(cnt=Count("id"))
        .order_by("-cnt", "team__name")
    )
    labels = [row["team__name"] for row in data]
    counts = [row["cnt"] for row in data]
    return JsonResponse({"labels": labels, "counts": counts})


from django.contrib.auth.decorators import login_required
from .models import WatchLog

@login_required
def api_watch_counts(request):
    league_slug = request.GET.get("league", "")
    qs = WatchLog.objects.filter(user=request.user).select_related("team", "league")
    if league_slug:
        qs = qs.filter(league__slug=league_slug)

    data = (
        qs.values("team__name")
        .annotate(cnt=Count("id"))
        .order_by("-cnt", "team__name")
    )
    labels = [row["team__name"] for row in data]
    counts = [row["cnt"] for row in data]
    return JsonResponse({"labels": labels, "counts": counts})

from django.http import JsonResponse
from .models import Team

def api_teams(request):
    # 兼容多種參數名稱
    league_val = (
        request.GET.get("league")
        or request.GET.get("league_id")
        or request.GET.get("league_slug")
    )

    qs = Team.objects.none()

    if league_val:
        # league 是數字 -> 當作 league_id
        if str(league_val).isdigit():
            qs = Team.objects.filter(league_id=int(league_val)).order_by("name")
        else:
            # league 不是數字 -> 當作 slug
            qs = Team.objects.filter(league__slug=league_val).order_by("name")

    teams = [{"id": t.id, "name": t.name} for t in qs]
    return JsonResponse({"teams": teams})
