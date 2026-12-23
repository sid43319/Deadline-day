"""Grades signings. The rules are in GRADING.md; the numbers that encode them are the constants below."""
import math, statistics
from collections import defaultdict

import numpy as np

from tm import CUPS, EUROPE, LEAGUES, read, season_of, years_between

SEASONS = range(2012, 2026)                 # seasons with minutes and results
DATA_END = "2026-07-01"
WEIGHTS = {"football": 0.55, "winning": 0.20, "money": 0.25}
WAGE_SHARE = 0.35                           # stands in for wages and bonuses, which we don't have
MIN_SEEN = 0.5                              # grade only if we can see at least half of the stay
UNSEEN = 0.6                                # a season before 2012 counts as 60% of the ones we can see
MAX_AGE_FIX = 2.5
PEERS, PEER_WEIGHT = 300, 0.65              # how many similarly priced deals to compare with, and how much it counts
LOST_VALUE = 30                             # losing a player worth this much (EURm) for nothing caps the grade at A
TROPHY = {"league": 1.0, "CL": 1.3, "EL": 0.6, "UCOL": 0.35, "cup": 0.4}
# Trophies from the two seasons before the match data starts, for players still there in 2012.
EARLY = {("Man United", 2010): ["league"], ("Barcelona", 2010): ["league", "CL"], ("AC Milan", 2010): ["league"],
         ("Dortmund", 2010): ["league"], ("Lille", 2010): ["league"], ("Ajax", 2010): ["league"],
         ("Porto", 2010): ["league", "cup", "EL"], ("Man City", 2010): ["cup"], ("Real Madrid", 2010): ["cup"],
         ("Inter", 2010): ["cup"], ("Schalke", 2010): ["cup"], ("Twente", 2010): ["cup"],
         ("Man City", 2011): ["league"], ("Real Madrid", 2011): ["league"], ("Juventus", 2011): ["league"],
         ("Dortmund", 2011): ["league", "cup"], ("Montpellier", 2011): ["league"], ("Ajax", 2011): ["league"],
         ("Porto", 2011): ["league"], ("Chelsea", 2011): ["cup", "CL"], ("Barcelona", 2011): ["cup"],
         ("Napoli", 2011): ["cup"], ("PSV", 2011): ["cup"], ("Académica", 2011): ["cup"],
         ("Atlético Madrid", 2011): ["EL"]}
CURVE = [(1.5, "A+"), (6, "A"), (12, "A-"), (20, "B+"), (30, "B"), (41, "B-"), (52, "C+"),
         (63, "C"), (74, "C-"), (90, "D"), (100, "F")]


def group(pos):
    p = pos.lower()
    if "keeper" in p: return "G"
    if "back" in p or "defen" in p and "mid" not in p: return "D"
    if "midfield" in p: return "M"
    return "A"


def normal_scores(values):
    """Replace values by where they would sit on a bell curve, so a few freak results can't dominate."""
    n, bell = len(values), statistics.NormalDist()
    out = np.empty(n)
    out[np.argsort(values, kind="stable")] = [bell.inv_cdf((i + 0.5) / n) for i in range(n)]
    return out


def run(deals, clubs, src, factor):
    # Minutes, goals and assists per player, club and season.
    play = defaultdict(list)
    for a in read("appearances"):
        g = src.games.get(a["game_id"])
        c = src.club.get(a["player_club_id"])
        if g and c is not None and g["competition_id"] in LEAGUES | EUROPE:
            play[a["player_id"], c].append((a["date"], int(a["minutes_played"] or 0),
                                            int(a["goals"]) + int(a["assists"]), int(g["season"])))

    # Results: matches played, finishing position and trophies per club and season.
    matches, table, finals = defaultdict(int), defaultdict(lambda: defaultdict(lambda: [0, 0, 0])), {}
    for g in src.games.values():
        comp, y = g["competition_id"], int(g["season"])
        h, a = src.club.get(g["home_club_id"], -1), src.club.get(g["away_club_id"], -1)
        if not g["home_club_goals"] or not g["away_club_goals"]:
            continue
        hg, ag = int(g["home_club_goals"]), int(g["away_club_goals"])
        if comp in LEAGUES | EUROPE:
            matches[h, y] += 1; matches[a, y] += 1
        if comp in LEAGUES:
            for c, f, s in ((h, hg, ag), (a, ag, hg)):
                t = table[comp, y][c]
                t[0] += 3 if f > s else f == s; t[1] += f - s; t[2] += f
        elif g["round"].lower() == "final" and hg != ag:
            finals[comp, y] = h if hg > ag else a
    finish, trophies, home = {}, defaultdict(list), {}
    for (comp, y), t in table.items():
        order = sorted(t, key=lambda c: t[c], reverse=True)
        for i, c in enumerate(order):
            finish[c, y] = (i + 1, len(order)); home[c, y] = comp
        if not (comp == "NL1" and y == 2019):       # abandoned, no champion
            trophies[order[0], y].append("league")
    for (comp, y), c in finals.items():
        trophies[c, y].append(comp if comp in EUROPE else "cup")

    # Per-season player lines, and squad value as the measure of club size.
    line, squad, rates = {}, defaultdict(float), defaultdict(list)
    for (pid, c), apps in play.items():
        per = defaultdict(lambda: [0, 0])
        for _, mins, ga, y in apps:
            s = per[y]; s[0] += mins; s[1] += ga
        pos = group(src.players.get(pid, {}).get("sub_position") or "")
        for y, (mins, ga) in per.items():
            v = (src.value_at(pid, f"{y + 1}-01-01") or 0) * factor[min(y, 2025)]
            line[pid, c, y] = (mins, ga, v, pos)
            if mins >= 300: squad[c, y] += v
            if mins >= 900: rates[pos].append(ga / mins)
    for r in rates.values(): r.sort()

    # Market value falls with age faster than ability does, so correct for it.
    by_age = defaultdict(list)
    for (pid, c, y), (mins, _, v, _) in line.items():
        born = src.players.get(pid, {}).get("date_of_birth")
        if born and mins > 1800 and v:
            by_age[int(years_between(born, f"{y + 1}-01-01"))].append(v)
    prime = statistics.median(by_age[25] + by_age[26] + by_age[27])
    age_fix = {a: min(max(prime / statistics.median(v), 1), MAX_AGE_FIX) for a, v in by_age.items() if a > 27 and len(v) > 30}
    size_rank = {}
    for (comp, y), t in table.items():
        for i, c in enumerate(sorted(t, key=lambda c: -squad[c, y])):
            size_rank[c, y] = i + 1

    rows = []
    for i, d in enumerate(deals):
        if not (d["to"] >= 0 and d["kind"] in (0, 1) and d["pid"] and 2010 <= d["year"] <= 2024):
            continue
        pid, c, start = d["pid"], d["to"], d["date"]
        out = deals[d["exit"]] if d["exit"] >= 0 else None
        end = out["date"] if out else d["rejoined"] or DATA_END
        first = season_of(start)
        seen = [y for y in SEASONS if first <= y <= season_of(end) and matches[c, y]]
        hidden = [y for y in range(first, 2012)]
        # A club can sign someone while in a lower division, so allow one season for promotion.
        base = next((y for y in (max(first, 2012), max(first, 2012) + 1) if (c, y) in src.in_league), None)
        if base is None or not seen or len(seen) < MIN_SEEN * (len(hidden) + len(seen)):
            continue
        p = src.players.get(pid, {})
        born, football, winning, mins_total, ga_total, won = p.get("date_of_birth"), 0, 0, 0, 0, []
        got = defaultdict(lambda: [0, 0])
        for when, mins, ga, y in play.get((pid, c), []):
            if start <= when <= end:
                s = got[y]; s[0] += mins; s[1] += ga
        for y, (mins, ga) in got.items():
            share = min(mins / (matches[c, y] * 90), 1)
            v, pos = line[pid, c, y][2:]
            if born:
                v *= age_fix.get(int(years_between(born, f"{y + 1}-01-01")), 1)
            output = 1.0
            if pos in "AM" and mins >= 450:
                output = 0.75 + 0.5 * np.searchsorted(rates[pos], ga / mins) / len(rates[pos])
            football += share * output * math.sqrt(v)
            # Winning counts more when a club beats what its squad value predicts.
            if (c, y) in finish:
                place, n = finish[c, y]; want = size_rank[c, y]
                lift = max(min((want - place) / n * 2, 1), -1) * 0.5
                rare = 0.6 if want == 1 else 0.8 if want == 2 else 1.0
                cups = sum(TROPHY.get(t, 0) for t in trophies[c, y])
                winning += share * (lift + rare * cups)
                if mins >= 450: won += [(t, y) for t in trophies[c, y]]
            mins_total += mins; ga_total += ga
        if not mins_total or hidden and mins_total < 900:
            continue                # never played, or missing from the source: we can't tell which
        if hidden and got:
            share = UNSEEN * sum(m[0] / (matches[c, y] * 90) for y, m in got.items()) / len(got)
            football += UNSEEN * football / len(got) * len(hidden)
            for y in hidden:
                t = EARLY.get((clubs[c]["name"], y), [])
                winning += share * sum(TROPHY[k] for k in t)
                won += [(k, y) for k in t]
            won.sort(key=lambda t: t[1])
        here = p.get("current_club_id") and src.club.get(p["current_club_id"]) == c and not out and not d["rejoined"] and \
            int(p["last_season"]) >= 2025
        back = out["adj"] if out else (src.value_at(pid, DATA_END) or 0) * 0.8 if here else 0
        value_then = (src.value_at(pid, start) or 0) * factor[d["year"]]
        cost = d["adj"] + WAGE_SHARE * value_then
        size = squad[c, base]
        stay = max(min(years_between(start, end), len(hidden) + len(got)), 1)
        time = min(max(years_between(start, DATA_END), 1), 5)
        rows.append(dict(i=i, football=math.log1p(football / stay ** 0.6), winning=winning / stay ** 0.5,
                         money=math.copysign(math.sqrt(abs(back - cost)), back - cost),
                         x=[math.log1p(cost), math.log1p(size), math.log(time), *(home[c, base] == l for l in sorted(LEAGUES))],
                         mins=mins_total, ga=ga_total, won=won, here=bool(here),
                         partial=first < 2012, cost=cost,
                         lost=bool(out and out["kind"] == 1 and (src.value_at(pid, end) or 0) * factor[min(out["year"], 2025)] >= LOST_VALUE), seasons=len([1 for m in got.values() if m[0] >= 450])))

    # Compare each signing with what clubs of that size, in that league, usually get for that price.
    X = np.array([r["x"] for r in rows], dtype=float)
    for k in WEIGHTS:
        Y = np.array([r[k] for r in rows])
        beta, *_ = np.linalg.lstsq(X, Y, rcond=None)
        rest = Y - X @ beta
        z = normal_scores(rest)
        # Value for the price matters most, but a great player still beats a solid cheap one.
        if k == "football": z = normal_scores(0.75 * z + 0.25 * normal_scores(Y))
        for r, v in zip(rows, z): r["z_" + k] = float(v)
    for r in rows:
        money = r["z_money"]
        if money < 0:               # losing money matters less the better the player did
            money *= min(max(1 - 0.6 * r["z_football"] - 0.2 * r["z_winning"], 0.15), 1)
        winning = r["z_winning"]
        if winning > 0:             # medals count only as far as the player earned them
            winning *= min(max(0.5 + 0.5 * r["z_football"], 0), 1)
        parts = {"football": r["z_football"], "winning": winning, "money": money}
        r["score"] = sum(w * parts[k] for k, w in WEIGHTS.items())
    overall = normal_scores([r["score"] for r in rows])
    for r, v in zip(rows, overall): r["score"] = float(v)
    rows.sort(key=lambda r: r["cost"])
    all_scores = np.array([r["score"] for r in rows])
    bell = statistics.NormalDist()
    for n, r in enumerate(rows):
        lo = max(0, min(n - PEERS // 2, len(rows) - PEERS))
        near = all_scores[lo:lo + PEERS]
        rank = (np.sum(near < r["score"]) + 0.5) / len(near)
        r["final"] = PEER_WEIGHT * bell.inv_cdf(min(rank, 1 - 0.5 / PEERS)) + (1 - PEER_WEIGHT) * r["score"]
    rows.sort(key=lambda r: -r["final"])
    result = {}
    for n, r in enumerate(rows):
        pct = 100 * (n + 1) / len(rows)
        letter = next(g for top, g in CURVE if pct <= top)
        if letter == "A+" and r["lost"]: letter = "A"
        result[r["i"]] = [letter, round(100 - pct, 1), *(round(r["z_" + k], 2) for k in WEIGHTS), r["mins"], r["ga"],
                          [[t, y] for t, y in r["won"]], int(r["here"]), int(r["partial"])]
    print(len(rows), "graded;", {a: round(f, 1) for a, f in sorted(age_fix.items())})
    return result


CASES = """Robert Lewandowski,2010|Andrea Pirlo,2011|Paul Pogba,2012|Paul Pogba,2022|Erling Haaland,2019|Philippe Coutinho,2017
Paul Pogba,2016|Erling Haaland,2022|Neymar,2017|Kylian Mbappé,2018|Virgil van Dijk,2017|Mohamed Salah,2017|Alisson,2018|Kevin De Bruyne,2015
N'Golo Kanté,2015|N'Golo Kanté,2016|James Rodríguez,2014|Luis Suárez,2014|Eden Hazard,2019|Eden Hazard,2012|Antoine Griezmann,2019|João Félix,2019
Ousmane Dembélé,2017|Romelu Lukaku,2021|Antony,2022|Lionel Messi,2021|Zlatan Ibrahimovic,2012|Gareth Bale,2013|Toni Kroos,2014|Robert Lewandowski,2014
Kepa Arrizabalaga,2018|Jadon Sancho,2017|Jadon Sancho,2021|Harry Maguire,2019|Jude Bellingham,2023|Jude Bellingham,2020|Luka Modric,2012|Declan Rice,2023
Moisés Caicedo,2023|Enzo Fernández,2022|Mykhaylo Mudryk,2022|Thibaut Courtois,2018|Victor Osimhen,2020|Khvicha Kvaratskhelia,2022|David Alaba,2021
Pierre-Emerick Aubameyang,2013|Mario Götze,2013|Danny Drinkwater,2017|Nicolas Pépé,2019|Bruno Fernandes,2019|Cole Palmer,2023"""


def report(deals, grades, show):
    want = {tuple(c.split(",")) for l in CASES.splitlines() for c in l.split("|")}
    found = {}
    for i, d in enumerate(deals):
        if (d["player"], str(d["year"])) in want and d["to"] >= 0 and d["kind"] < 2:
            found[d["player"], str(d["year"])] = f"{(grades.get(i) or ['--'])[0]:3} {show(d)}  {(grades.get(i) or [])[1:9]}"
    print("\nCASES", *(found.get(tuple(c.split(",")), f"??  {c}") for l in CASES.splitlines() for c in l.split("|")), sep="\n")
    order = sorted(grades, key=lambda i: -grades[i][1])
    big = [i for i in order if deals[i]["adj"] >= 40]
    for t, l in (("TOP", order[:15]), ("BIG WORST", big[-15:]), ("FREE TOP", [i for i in order if deals[i]["kind"] == 1][:12])):
        print("\n" + t, *(f"{grades[i][0]:3}{show(deals[i])} {grades[i][2:7]}" for i in l), sep="\n")
