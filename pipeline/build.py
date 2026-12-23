"""Turn the raw league CSVs into web/public/data.json.

Run from the repo root:  python pipeline/build.py
Steps: read -> name clubs consistently -> merge both sides of each deal
       -> adjust fees for inflation -> link signings to how the player left.
"""
import csv, json, re, statistics, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import grade
import tm

ROOT = Path(__file__).resolve().parent.parent
FIRST, RAW_LAST, LAST = 2000, 2022, 2025   # the CSVs end in 2022/23; tm.py adds the rest
PAID, FREE, LOAN_FEE = 0, 1, 2
TOP_N = 100          # the index follows the average of each season's 100 biggest fees


def plain(s):
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).lower().strip()


def load_clubs():
    clubs, index, country = [], {}, None
    for line in (ROOT / "pipeline/clubs.txt").read_text(encoding="utf8").splitlines():
        if not line or line[0] == "#":
            continue
        if line[0] == "[":
            country = line[1:-1]
            continue
        names, short, lat, lon = line.split("|")
        for n in names.split("="):
            index[plain(n)] = len(clubs)
        clubs.append({"name": short, "country": country, "lat": float(lat), "lon": float(lon)})
    return clubs, index


def top_flight(clubs, index, source):
    """Every season each club spent in one of the seven leagues, so relegated clubs are kept."""
    seen = defaultdict(set)
    for path in (ROOT / "data/raw").glob("*.csv"):
        for r in csv.DictReader(path.open(encoding="utf8")):
            if FIRST <= int(r["year"]) <= RAW_LAST:
                seen[index[plain(r["club_name"])]].add(int(r["year"]))
    for club, year in source.in_league:
        if RAW_LAST < year <= LAST:
            seen[club].add(year)
    for i, c in enumerate(clubs):
        c["top"] = sorted(seen[i])


def load_rows(index):
    rows, seen = [], set()
    for path in sorted((ROOT / "data/raw").glob("*.csv")):
        for r in csv.DictReader(path.open(encoding="utf8")):
            year = int(r["year"])
            if not FIRST <= year <= RAW_LAST:
                continue
            raw = r["fee"].strip().lower()
            try:
                fee = float(r["fee_cleaned"])
            except ValueError:
                fee = 0.0
            if raw == "free transfer":
                kind, fee = FREE, 0.0
            elif fee > 0:
                kind = LOAN_FEE if "loan" in raw else PAID
            else:
                continue            # plain loans, loan returns and unknown fees
            club = index[plain(r["club_name"])]   # KeyError = add the club to clubs.txt
            age = int(r["age"]) if r["age"].isdigit() else None
            row = dict(club=club, other=r["club_involved_name"], player=r["player_name"], age=age,
                       pos=r["position"], year=year, winter=int(r["transfer_period"] == "Winter"),
                       kind=kind, fee=fee, incoming=r["transfer_movement"] == "in")
            key = tuple(row.values())
            if key not in seen:
                seen.add(key)
                rows.append(row)
    return rows


def deal_key(r):
    return r["player"], r["year"], r["winter"], r["kind"], r["fee"]


def learn_aliases(rows):
    """'Man Utd' -> Manchester United. The same deal is listed by buyer and seller,
    so each side's full name reveals what the other side's short name means."""
    outs = defaultdict(list)
    for r in rows:
        if not r["incoming"]:
            outs[deal_key(r)].append(r)
    votes = defaultdict(Counter)
    for r in rows:
        match = outs.get(deal_key(r), []) if r["incoming"] else []
        if len(match) == 1:
            votes[r["other"]][match[0]["club"]] += 1
            votes[match[0]["other"]][r["club"]] += 1
    aliases = {}
    for name, c in votes.items():
        club, n = c.most_common(1)[0]
        if n >= 2 and n / sum(c.values()) >= 0.8:
            aliases[plain(name)] = club
    return aliases


RESERVES = re.compile(r"( b| ii| u\d+| yth\.?| youth| res\.?| jgd\.?)$")


def main():
    clubs, index = load_clubs()
    rows = load_rows(index)
    aliases = {**learn_aliases(rows), **index, **{plain(c["name"]): i for i, c in enumerate(clubs)}}

    def resolve(name):
        n = plain(name)
        return aliases.get(n, aliases.get(RESERVES.sub("", n), -1))

    # One record per deal. Prefer the buyer's row; add the seller's row only if the buyer has none.
    deals, have = [], set()
    for r in sorted(rows, key=lambda r: not r["incoming"]):
        other = resolve(r["other"])
        a, b = (other, r["club"]) if r["incoming"] else (r["club"], other)
        if a == b:
            continue                # promotions from a club's own reserve side
        key = (r["player"], r["year"], r["winter"], r["kind"], a, b)
        if key in have:
            continue
        have.add(key)
        deals.append({**r, "from": a, "to": b,
                      "other_name": r["other"] if other < 0 else ""})

    source = tm.Source(resolve, plain, aliases)
    deals += source.new_deals(RAW_LAST + 1, LAST, have)
    source.identify(deals)

    top_flight(clubs, index, source)

    # Inflation: average of the season's biggest fees, smoothed over three seasons.
    fees = defaultdict(list)
    for d in deals:
        if d["kind"] == PAID and d["to"] >= 0:
            fees[d["year"]].append(d["fee"])
    peak = {y: statistics.mean(sorted(v)[-TOP_N:]) for y, v in fees.items()}
    level = {y: statistics.mean(peak[k] for k in (y - 1, y, y + 1) if k in peak) for y in peak}
    factor = {y: level[LAST] / level[y] for y in level}
    for d in deals:
        d["adj"] = d["fee"] * factor[d["year"]]

    # How did the player leave? The next permanent exit from the same club.
    exits = defaultdict(list)
    for i, d in enumerate(deals):
        if d["from"] >= 0 and d["kind"] != LOAN_FEE:
            exits[d["pid"] or d["player"], d["from"]].append(i)
            if d["pid"]:
                exits[d["player"], d["from"]].append(i)
    joins = defaultdict(list)
    for d in deals:
        if d["to"] >= 0 and d["kind"] != LOAN_FEE:
            joins[d["pid"] or d["player"], d["to"]].append(d)
    for d in deals:
        d["exit"], d["rejoined"] = -1, None
        if d["to"] < 0 or d["kind"] == LOAN_FEE:
            continue
        when = (d["year"], d["winter"])
        options = []
        for i in exits[d["pid"] or d["player"], d["to"]] or exits[d["player"], d["to"]]:
            e = deals[i]
            same_person = d["age"] is None or e["age"] is None or \
                abs((e["age"] - d["age"]) - (e["year"] - d["year"])) <= 1
            if (e["year"], e["winter"]) > when and same_person:
                options.append(((e["year"], e["winter"]), i))
        if options:
            left, i = min(options)
            # Signed again before that exit? Then it belongs to the later spell, and we never saw this one end.
            again = [e["date"] for e in joins[d["pid"] or d["player"], d["to"]] if when < (e["year"], e["winter"]) <= left]
            if again:
                d["rejoined"] = min(again)
            else:
                d["exit"] = i

    grades = grade.run(deals, clubs, source, factor)

    out = {
        "first": FIRST, "last": LAST, "clubs": clubs,
        "factor": {y: round(f, 3) for y, f in sorted(factor.items())},
        "deals": [[d["player"], d["age"], d["pos"], d["from"], d["to"], d["other_name"], d["year"],
                   d["winter"], d["kind"], round(d["fee"], 2), round(d["adj"], 1), d["exit"],
                   grades.get(i),
                   round(source.value_at(d["pid"], d["date"]) or 0, 1) if d["pid"] else 0] for i, d in enumerate(deals)],
    }
    target = ROOT / "web/public/data.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    draft = target.with_suffix(".tmp")
    draft.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf8")
    draft.replace(target)

    print(len(deals), "deals", Counter(d["kind"] for d in deals), f"{target.stat().st_size/1e6:.1f} MB")
    print("factor", out["factor"])
    name = lambda i, d: clubs[i]["name"] if i >= 0 else d["other_name"]
    show = lambda d: f'{d["player"]}: {name(d["from"], d)} > {name(d["to"], d)} {d["year"]} €{d["fee"]}m = €{d["adj"]:.0f}m'
    paid = [d for d in deals if d["kind"] == PAID]
    print("\nBIGGEST", *map(show, sorted(paid, key=lambda d: -d["adj"])[:8]), sep="\n")
    grade.report(deals, grades, show)


if __name__ == "__main__":
    main()
