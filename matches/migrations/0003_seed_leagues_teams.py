from django.db import migrations

def seed(apps, schema_editor):
    League = apps.get_model("matches", "League")
    Team = apps.get_model("matches", "Team")

    leagues = [
        ("中華職棒 CPBL", "cpbl"),
        ("日本職棒 NPB", "npb"),
        ("美國職棒 MLB", "mlb"),
    ]

    league_objs = {}
    for name, slug in leagues:
        obj, _ = League.objects.get_or_create(slug=slug, defaults={"name": name})
        if obj.name != name:
            obj.name = name
            obj.save()
        league_objs[slug] = obj

    cpbl = [
        ("中信兄弟", "brothers"),
        ("樂天桃猿", "monkeys"),
        ("統一7-ELEVEn獅", "lions"),
        ("富邦悍將", "guardians"),
        ("味全龍", "dragons"),
        ("台鋼雄鷹", "hawks"),
    ]

    npb = [
        ("讀賣巨人", "giants"),
        ("阪神虎", "tigers"),
        ("中日龍", "dragons"),
        ("廣島東洋鯉魚", "carp"),
        ("橫濱DeNA灣星", "baystars"),
        ("東京養樂多燕子", "swallows"),
        ("福岡軟銀鷹", "hawks"),
        ("千葉羅德海洋", "marines"),
        ("北海道日本火腿鬥士", "fighters"),
        ("東北樂天金鷲", "eagles"),
        ("埼玉西武獅", "lions"),
        ("歐力士猛牛", "buffaloes"),
    ]

    mlb = [
        ("Baltimore Orioles", "orioles"),
        ("Boston Red Sox", "red-sox"),
        ("New York Yankees", "yankees"),
        ("Tampa Bay Rays", "rays"),
        ("Toronto Blue Jays", "blue-jays"),
        ("Chicago White Sox", "white-sox"),
        ("Cleveland Guardians", "guardians"),
        ("Detroit Tigers", "tigers"),
        ("Kansas City Royals", "royals"),
        ("Minnesota Twins", "twins"),
        ("Houston Astros", "astros"),
        ("Los Angeles Angels", "angels"),
        ("Oakland Athletics", "athletics"),
        ("Seattle Mariners", "mariners"),
        ("Texas Rangers", "rangers"),
        ("Atlanta Braves", "braves"),
        ("Miami Marlins", "marlins"),
        ("New York Mets", "mets"),
        ("Philadelphia Phillies", "phillies"),
        ("Washington Nationals", "nationals"),
        ("Chicago Cubs", "cubs"),
        ("Cincinnati Reds", "reds"),
        ("Milwaukee Brewers", "brewers"),
        ("Pittsburgh Pirates", "pirates"),
        ("St. Louis Cardinals", "cardinals"),
        ("Arizona Diamondbacks", "diamondbacks"),
        ("Colorado Rockies", "rockies"),
        ("Los Angeles Dodgers", "dodgers"),
        ("San Diego Padres", "padres"),
        ("San Francisco Giants", "giants"),
    ]

    def upsert_teams(league_slug, teams):
        league = league_objs[league_slug]
        for name, slug in teams:
            Team.objects.get_or_create(
                league=league,
                slug=slug,
                defaults={"name": name},
            )

    upsert_teams("cpbl", cpbl)
    upsert_teams("npb", npb)
    upsert_teams("mlb", mlb)

def unseed(apps, schema_editor):
    League = apps.get_model("matches", "League")
    Team = apps.get_model("matches", "Team")
    WatchLog = apps.get_model("matches", "WatchLog")

    # 避免誤刪使用者資料：有紀錄就不回滾
    if WatchLog.objects.exists():
        return

    Team.objects.all().delete()
    League.objects.all().delete()

class Migration(migrations.Migration):
    dependencies = [
        ("matches", "0002_initial"),
    ]

    operations = [
        migrations.RunPython(seed, unseed),
    ]
