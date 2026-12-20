import random
from datetime import date, datetime, timedelta

random.seed(42)

TEAMS = [
    ("Астана",   "Астана",      "Астана Арена",                  2009, "#00A3E0"),
    ("Кайрат",   "Алматы",      "Центральный стадион",           1954, "#FFD400"),
    ("Тобол",    "Костанай",    "Центральный стадион",           1967, "#1B4F9C"),
    ("Ордабасы", "Шымкент",     "Стадион имени К. Мунайтпасова", 1968, "#B3261E"),
    ("Актобе",   "Актобе",      "Центральный стадион",           1967, "#E0A100"),
    ("Шахтёр",   "Караганда",   "Стадион «Шахтёр»",              1958, "#00796B"),
    ("Жетысу",   "Талдыкорган", "Центральный стадион",           None, "#2E7D32"),
    ("Атырау",   "Атырау",      "Центральный стадион",           None, "#1565C0"),
    ("Кайсар",   "Кызылорда",   "Центральный стадион",           None, "#6A1B9A"),
    ("Елимай",   "Семей",       "Центральный стадион",           None, "#C62828"),
    ("Тараз",    "Тараз",       "Центральный стадион",           None, "#EF6C00"),
    ("Окжетпес", "Кокшетау",    "Центральный стадион",           None, "#455A64"),
]

FIRST_NAMES = ["Алихан", "Бауыржан", "Даулет", "Ерлан", "Жандос", "Арман",
               "Тимур", "Руслан", "Максим", "Игорь", "Сергей", "Андрей",
               "Айдос", "Мирас", "Расул", "Санжар", "Темирлан", "Олжас"]
LAST_NAMES = ["Ахметов", "Сериков", "Омаров", "Касымов", "Жумабаев",
              "Ибрагимов", "Петров", "Иванов", "Смирнов", "Кузнецов",
              "Нурланов", "Байжанов", "Мухамедов", "Дюсенов", "Тлеубаев",
              "Абдрахманов", "Сатыбалдиев", "Калиев", "Орлов", "Волков"]

POSITIONS = ["GK", "GK", "DF", "DF", "DF", "DF",
             "MF", "MF", "MF", "MF", "FW", "FW", "FW"]

GOAL_WEIGHT = {"GK": 0, "DF": 1, "MF": 3, "FW": 6}

SCORES = [0, 1, 2, 3, 4]
SCORE_WEIGHTS = [22, 34, 26, 12, 6]

_used_names = set()


def _unique_name():
    while True:
        name = f"{random.choice(LAST_NAMES)} {random.choice(FIRST_NAMES)}"
        if name not in _used_names:
            _used_names.add(name)
            return name


def generate_squad():
    squad = []
    for number, position in enumerate(POSITIONS, start=1):
        birth = date(1990, 1, 1) + timedelta(days=random.randint(0, 16 * 365))
        squad.append((_unique_name(), position, number, birth))
    return squad


def generate_schedule(team_ids, finished_tours=8):
    ids = list(team_ids)
    n = len(ids)

    first_leg = []
    for r in range(n - 1):
        pairs = []
        for i in range(n // 2):
            a, b = ids[i], ids[n - 1 - i]
            pairs.append((a, b) if r % 2 == 0 else (b, a))
        first_leg.append(pairs)
        ids = [ids[0], ids[-1]] + ids[1:-1]

    second_leg = [[(b, a) for a, b in pairs] for pairs in first_leg]
    rounds = first_leg + second_leg

    season_start = datetime(2026, 10, 10, 15, 0)
    matches = []
    for tour, pairs in enumerate(rounds, start=1):
        for k, (home, away) in enumerate(pairs):
            kickoff = season_start + timedelta(weeks=tour - 1, hours=2 * k)
            if tour <= finished_tours:
                home_score, away_score = random.choices(SCORES, weights=SCORE_WEIGHTS, k=2)
                status = "finished"
            else:
                home_score = away_score = None
                status = "scheduled"
            matches.append((tour, kickoff, home, away, home_score, away_score, status))
    return matches


def generate_events(match, players_by_team):
    _tour, _kickoff, home, away, home_score, away_score, _status = match
    goals, cards = [], []

    for team, opponent, score in ((home, away, home_score), (away, home, away_score)):
        for _ in range(score):
            own_goal = random.random() < 0.05
            if own_goal:
                scorer_id = random.choice(players_by_team[opponent])[0]
            else:
                pool = players_by_team[team]
                weights = [GOAL_WEIGHT[pos] for _pid, pos in pool]
                scorer_id = random.choices(pool, weights=weights)[0][0]
            is_penalty = (not own_goal) and random.random() < 0.12
            goals.append((scorer_id, team, random.randint(1, 90), is_penalty, own_goal))
    goals.sort(key=lambda g: g[2])

    for _ in range(random.randint(0, 4)):
        team = random.choice((home, away))
        player_id = random.choice(players_by_team[team])[0]
        card_type = "red" if random.random() < 0.08 else "yellow"
        cards.append((player_id, random.randint(1, 90), card_type))
    cards.sort(key=lambda c: c[1])

    return goals, cards

