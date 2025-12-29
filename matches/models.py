from django.db import models
from django.contrib.auth.models import User


class League(models.Model):
    name = models.CharField(max_length=50)
    slug = models.SlugField(unique=True)  # cpbl / npb / mlb

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Team(models.Model):
    league = models.ForeignKey(League, on_delete=models.CASCADE, related_name="teams")
    name = models.CharField(max_length=100)
    slug = models.SlugField()

    class Meta:
        unique_together = [("league", "slug")]
        ordering = ["league__name", "name"]

    def __str__(self):
        return f"{self.league.slug.upper()} - {self.name}"


class WatchLog(models.Model):
    RESULT_CHOICES = [
        ("W", "勝"),
        ("L", "敗"),
        ("T", "和"),
    ]

    SIDE_CHOICES = [
        ("H", "主隊"),
        ("A", "客隊"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="watchlogs")

    # ✅ 用字串，避免 League/Team 未定義
    league = models.ForeignKey("League", on_delete=models.PROTECT, related_name="watchlogs")
    team = models.ForeignKey("Team", on_delete=models.PROTECT, related_name="watchlogs")
    opponent_team = models.ForeignKey("Team", on_delete=models.PROTECT, null=True, blank=True, related_name="opponent_watchlogs")
    game_date = models.DateField()

    team_side = models.CharField(max_length=1, choices=SIDE_CHOICES, default="H")
    home_score = models.PositiveSmallIntegerField(null=True, blank=True)
    away_score = models.PositiveSmallIntegerField(null=True, blank=True)

    # ✅ result 由 save() 自動計算
    result = models.CharField(max_length=1, choices=RESULT_CHOICES, default="T")

    stadium = models.CharField(max_length=100, blank=True)
    note = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-game_date", "-created_at"]

    def save(self, *args, **kwargs):
        if self.home_score is not None and self.away_score is not None:
            if self.home_score == self.away_score:
                self.result = "T"
            else:
                home_win = self.home_score > self.away_score
                if self.team_side == "H":
                    self.result = "W" if home_win else "L"
                else:
                    self.result = "L" if home_win else "W"
        super().save(*args, **kwargs)

    def __str__(self):
        score_str = ""
        if self.home_score is not None and self.away_score is not None:
            score_str = f" {self.home_score}-{self.away_score}"
        return f"{self.user.username} {self.game_date} {self.team.name} {self.result}{score_str}"
