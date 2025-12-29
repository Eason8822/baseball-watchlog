from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import WatchLog, Team, League


class RegisterForm(UserCreationForm):
    pass


class WatchLogForm(forms.ModelForm):
    class Meta:
        model = WatchLog
        fields = [
            "league",
            "team",
            "opponent_team",
            "team_side",
            "game_date",
            "home_score",
            "away_score",
            "stadium",
            "note",
        ]
        widgets = {
            "game_date": forms.DateInput(attrs={"type": "date"}),
            "home_score": forms.NumberInput(attrs={"min": 0, "placeholder": "主隊得分"}),
            "away_score": forms.NumberInput(attrs={"min": 0, "placeholder": "客隊得分"}),
            "stadium": forms.TextInput(attrs={"placeholder": "例如：台北大巨蛋"}),
            "note": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # 預設先不顯示球隊（等選聯盟再載入）
        self.fields["team"].queryset = Team.objects.none()
        self.fields["opponent_team"].queryset = Team.objects.none()

        league = None
        if self.data.get("league"):
            try:
                league = League.objects.get(id=self.data.get("league"))
            except League.DoesNotExist:
                league = None
        elif self.instance and self.instance.pk:
            league = self.instance.league

        if league:
            qs = Team.objects.filter(league=league).order_by("name")
            self.fields["team"].queryset = qs
            self.fields["opponent_team"].queryset = qs

    def clean(self):
        cleaned = super().clean()
        team = cleaned.get("team")
        opp = cleaned.get("opponent_team")

        if team and opp and team == opp:
            self.add_error("opponent_team", "對手球隊不能和球隊相同。")

        return cleaned

