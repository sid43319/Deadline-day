"""Reads the transfermarkt-datasets tables: newer deals, player ids, minutes, values and results."""
import csv, gzip
from bisect import bisect_right
from collections import defaultdict
from datetime import date
from pathlib import Path

DIR = Path(__file__).resolve().parent.parent / "data/raw/tm"
LEAGUES = {"GB1", "ES1", "IT1", "L1", "FR1", "NL1", "PO1"}
EUROPE = {"CL", "EL", "UCOL"}
CUPS = {"DFB", "CDR", "FAC", "CIT", "NLP", "POCP"}      # no French cup in the data
PAID, FREE = 0, 1


def read(name):
    with gzip.open(DIR / f"{name}.csv.gz", "rt", encoding="utf8") as f:
        yield from csv.DictReader(f)


def season_of(iso):
    return int(iso[:4]) - (iso[5:7] < "07")


def years_between(a, b):
    return (date.fromisoformat(b[:10]) - date.fromisoformat(a[:10])).days / 365.25


class Source:
    def __init__(self, resolve, plain, aliases):
        self.resolve, self.plain = resolve, plain
        self.players = {r["player_id"]: r for r in read("players")}
        self.moves = defaultdict(list)
        self.club = {}                      # their club id -> our club index (first teams only)
        for r in read("transfers"):
            self.moves[r["player_id"]].append(r)
            for side in ("from", "to"):
                i = aliases.get(plain(r[f"{side}_club_name"]))
                if i is not None:
                    self.club[r[f"{side}_club_id"]] = i
        for m in self.moves.values():
            m.sort(key=lambda r: r["transfer_date"])
        self.games = {}
        self.in_league = set()              # (club index, season)
        for g in read("games"):
            if g["competition_id"] in LEAGUES | EUROPE | CUPS:
                self.games[g["game_id"]] = g
                if g["competition_id"] in LEAGUES:
                    for side in ("home", "away"):
                        i = self.club.get(g[f"{side}_club_id"])
                        if i is None:       # fall back to the full club name
                            i = aliases.get(plain(g[f"{side}_club_name"] or ""))
                            if i is None:
                                continue
                            self.club[g[f"{side}_club_id"]] = i
                        self.in_league.add((i, int(g["season"])))
        self.values = defaultdict(list)
        for v in read("player_valuations"):
            if v["market_value_in_eur"]:
                self.values[v["player_id"]].append((v["date"], int(v["market_value_in_eur"]) / 1e6))
        for v in self.values.values():
            v.sort()

    def side(self, m, end):
        """Club at one end of a move. Ids first: the same club appears under several short names."""
        known = self.club.get(m[f"{end}_club_id"])
        return self.resolve(m[f"{end}_club_name"]) if known is None else known

    def value_at(self, pid, iso):
        v = self.values.get(pid)
        if not v:
            return None
        i = bisect_right(v, (iso, 1e9))
        return v[max(i - 1, 0)][1]

    def is_loan(self, pid, m):
        """A zero-fee move is a loan if the player goes back to the same club within three years."""
        return any(b["from_club_id"] == m["to_club_id"] and b["to_club_id"] == m["from_club_id"]
                   and m["transfer_date"] < b["transfer_date"]
                   and years_between(m["transfer_date"], b["transfer_date"]) < 3.1
                   and not float(b["transfer_fee"] or 0) for b in self.moves[pid])

    def was_loan_return(self, pid, m):
        return any(b["from_club_id"] == m["to_club_id"] and b["to_club_id"] == m["from_club_id"]
                   and b["transfer_date"] < m["transfer_date"]
                   and years_between(b["transfer_date"], m["transfer_date"]) < 3.1
                   and not float(b["transfer_fee"] or 0) for b in self.moves[pid])

    def kind(self, pid, m):
        if m["transfer_fee"] == "":
            return None
        if float(m["transfer_fee"]) > 0:
            return PAID
        return None if self.is_loan(pid, m) or self.was_loan_return(pid, m) else FREE

    def new_deals(self, first, last, have):
        out = []
        for pid, moves in self.moves.items():
            for m in moves:
                y = 2000 + int(m["transfer_season"][:2]) if m["transfer_season"][:2] < "90" else 0
                if not first <= y <= last:
                    continue
                kind = self.kind(pid, m)
                a, b = self.side(m, "from"), self.side(m, "to")
                if kind is None or a == b or not ((a, y) in self.in_league or (b, y) in self.in_league):
                    continue
                p = self.players.get(pid, {})
                born, when = p.get("date_of_birth", "")[:10], m["transfer_date"]
                winter = int("01" <= when[5:7] <= "04")
                key = (m["player_name"], y, winter, kind, a, b)
                if key in have:
                    continue
                have.add(key)
                out.append({"player": m["player_name"], "year": y, "winter": winter, "kind": kind,
                            "age": int(years_between(born, when)) if born else None,
                            "pos": p.get("sub_position", ""), "from": a, "to": b,
                            "fee": float(m["transfer_fee"]) / 1e6, "pid": pid, "date": when,
                            "other_name": m["from_club_name"] if a < 0 else m["to_club_name"] if b < 0 else ""})
        return out

    def identify(self, deals):
        """Give each deal a player id and an exact date."""
        by_name, by_player = defaultdict(list), defaultdict(list)
        for pid, moves in self.moves.items():
            for m in moves:
                by_name[self.plain(m["player_name"]), m["transfer_season"]].append((pid, m))
        for pid, p in self.players.items():
            by_player[self.plain(p["name"])].append(pid)
        for d in deals:
            if "pid" in d:
                continue
            d["pid"], y = None, d["year"]
            d["date"] = f"{y + 1}-01-15" if d["winter"] else f"{y}-07-15"
            name = self.plain(d["player"])
            for pid, m in by_name.get((name, f"{y % 100:02d}/{(y + 1) % 100:02d}"), []):
                if d["to"] >= 0 and self.side(m, "to") == d["to"] or \
                   d["to"] < 0 and self.side(m, "from") == d["from"]:
                    d["pid"], d["date"] = pid, m["transfer_date"]
                    break
            else:
                fits = [p for p in by_player.get(name, []) if d["age"] is None or
                        self.players[p]["date_of_birth"] and
                        abs(years_between(self.players[p]["date_of_birth"], d["date"]) - d["age"] - .5) < 1.6]
                if len(fits) == 1:
                    d["pid"] = fits[0]
