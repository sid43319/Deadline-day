"""Find, check and save player photos from Wikimedia Commons (freely licensed, with credits).

  python tools/photos.py jobs BATCH                    list the photos a batch needs
  python tools/photos.py queue                         make a sheet for every photo still needed (slow, resumable)
  python tools/photos.py find KEY ["search words"]     make a numbered contact sheet to look at
  python tools/photos.py cat KEY "Category name"       same, from a Commons category
  python tools/photos.py pick BATCH KEY N X Y ["with France, 2006"]   save candidate N; X Y = the face, in percent;
                                                       the last part only when the shirt is another team's
  python tools/photos.py none BATCH KEY "reason"       no usable photo
  python tools/photos.py merge                         write web/public/photos.json
"""
import html, io, json, re, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SHEETS, OUT, DATA = ROOT / "tools/sheets", ROOT / "web/public/players", ROOT / "data/photos"
UA = {"User-Agent": "DeadlineDayBuild/1.0 (+https://github.com/sid43319/Deadline-day)"}


def slug(s):
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).lower()
    for a, b in (("ø", "o"), ("ł", "l"), ("ı", "i"), ("ß", "ss"), ("đ", "d"), ("æ", "ae")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


PACE = 0.5  # seconds between API calls: Wikimedia allows clients with a contact link 200 a minute
last_call = 0.0


def get(url, tries=6):
    global last_call
    for i in range(tries):
        if "/w/api.php" in url:
            time.sleep(max(0, last_call + PACE - time.time())); last_call = time.time()
        wait = 5 * (i + 1)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                body = r.read()
            if b"too-busy" not in body[:300] and b"ratelimited" not in body[:300]:
                return body
            print('  retry:', body[:140], flush=True)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503):
                raise
            print("  retry:", e.code, e.headers.get("Retry-After"), url[8:40], flush=True)
            after = e.headers.get("Retry-After") or ""
            wait = max(wait, int(after) if after.isdigit() else 0)
        except (TimeoutError, urllib.error.URLError):
            pass
        time.sleep(wait)
    raise SystemExit("Commons is busy, wait a little and try again")


BIG_CLUBS = ["Real Madrid", "Barcelona", "Atlético Madrid", "Sevilla", "Valencia", "Man United", "Man City", "Liverpool", "Arsenal",
             "Chelsea", "Tottenham", "Newcastle", "Aston Villa", "Bayern Munich", "Dortmund", "Leverkusen", "RB Leipzig", "Juventus",
             "Inter", "AC Milan", "Roma", "Napoli", "PSG", "Marseille", "Lyon", "Monaco", "Ajax", "PSV", "Feyenoord", "Porto",
             "Benfica", "Sporting CP"]


def make_jobs():
    d = json.load(open(ROOT / "web/public/data.json", encoding="utf8"))
    name = lambda i, x: x[5] if i < 0 else d["clubs"][i]["name"]
    jobs = {}

    def need(x, side, why):
        club = name(x[3] if side == "from" else x[4], x)
        key = f"{slug(x[0])}--{slug(club)}"
        jobs.setdefault(key, {"player": x[0], "club": club, "moved": f'{name(x[3], x)} > {name(x[4], x)}',
                              "season": x[6], "kit": side, "why": why})
    deals = d["deals"]
    for y in range(d["first"], d["last"] + 1):
        for x in sorted((x for x in deals if x[6] == y and x[8] == 0), key=lambda x: -x[9])[:5]:
            need(x, "from", "season")
    graded = sorted((x for x in deals if x[12]), key=lambda x: -x[12][1])
    paid = [x for x in graded if x[8] == 0]
    for x in paid[:15] + [x for x in graded if x[8] == 1][:10] + [x for x in paid if x[10] >= 20][-10:]:
        need(x, "to", "all-time")
    resale = lambda x: (deals[x[11]][9] if x[11] >= 0 else 0) - x[9]
    for y in range(d["first"], d["last"] + 1):      # same order as the site's Free view
        for x in sorted((x for x in deals if x[6] == y and x[8] == 1), key=lambda x: (-x[13], -resale(x)))[:5]:
            need(x, "from", "free")
    fees = sorted((x for x in deals if x[8] == 0), key=lambda x: -x[9])[:13]
    flips = sorted((x for x in deals if x[4] >= 0 and x[11] >= 0 and x[8] < 2), key=lambda x: -resale(x))[:13]
    for x in fees: need(x, "from", "club")
    for x in flips: need(x, "to", "club")
    for c in BIG_CLUBS:                              # the five cards at the top of a club page
        for x in [x for x in graded if d["clubs"][x[4]]["name"] == c][:5]:
            need(x, "to", "club")
    season = [k for k, j in jobs.items() if j["why"] == "season"]
    n = -(-len(season) // 4)
    batches = {f"s{i + 1}": season[i * n:(i + 1) * n] for i in range(4)}
    batches["all"] = [k for k, j in jobs.items() if j["why"] == "all-time"]
    free = [k for k, j in jobs.items() if j["why"] == "free"]
    n = -(-len(free) // 3)
    batches |= {f"f{i + 1}": free[i * n:(i + 1) * n] for i in range(3)}
    club = [k for k, j in jobs.items() if j["why"] == "club"]
    n = -(-len(club) // 3)
    batches |= {f"c{i + 1}": club[i * n:(i + 1) * n] for i in range(3)}
    return jobs, batches


def query(**kw):
    p = dict(action="query", format="json", prop="imageinfo", iiprop="url|size|extmetadata|mime", iiurlwidth=330, iilimit=1,
             iiextmetadatafilter="LicenseShortName|LicenseUrl|Artist|DateTimeOriginal", **kw)
    r = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p)))
    pages = sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    return [p for p in pages if p.get("imageinfo") and p["imageinfo"][0]["mime"] in ("image/jpeg", "image/png")]


def api(site, **kw):
    return json.loads(get(f"https://{site}/w/api.php?" + urllib.parse.urlencode({"action": "query", "format": "json", **kw})))


CATS = SHEETS / "categories.json"


def categories(players):
    """Each player's own Commons category, found through Wikidata (never by image search)."""
    known = json.load(open(CATS, encoding="utf8")) if CATS.exists() else {}
    todo = [p for p in players if p not in known]
    items = {}
    for i in range(0, len(todo), 50):
        q = api("en.wikipedia.org", titles="|".join(todo[i:i + 50]), redirects=1, prop="pageprops", ppprop="wikibase_item|disambiguation")["query"]
        step = {x["from"]: x["to"] for k in ("normalized", "redirects") for x in q.get(k, [])}
        page = {p["title"]: p.get("pageprops", {}) for p in q["pages"].values()}
        for p in todo[i:i + 50]:
            t = p
            while t in step:
                t = step.pop(t) if step[t] == t else step[t]
            if "disambiguation" not in page.get(t, {}):
                items[p] = page.get(t, {}).get("wikibase_item")
    footballer = lambda e: any(c["mainsnak"].get("datavalue", {}).get("value", {}).get("id") == "Q937857" for c in e.get("claims", {}).get("P106", []))

    def look(ids):
        r = {}
        for i in range(0, len(ids), 50):
            r |= api("www.wikidata.org", action="wbgetentities", ids="|".join(ids[i:i + 50]), props="claims")["entities"]
        return {k: (e["claims"]["P373"][0]["mainsnak"]["datavalue"]["value"] if "P373" in e["claims"] else "") for k, e in r.items() if footballer(e)}
    good = look(sorted({v for v in items.values() if v}))
    for p in todo:
        if items.get(p) in good:
            known[p] = good[items[p]]; continue
        hits = [h["id"] for h in api("www.wikidata.org", action="wbsearchentities", search=p, language="en", limit=10)["search"]]
        found = look(hits) if hits else {}
        known[p] = next((found[h] for h in hits if h in found), "")
    json.dump(known, open(CATS, "w", encoding="utf8"), ensure_ascii=False)
    return known


def from_category(j, category):
    """Files in the player's category, the ones most likely to show the right shirt first."""
    def members(c):
        return api("commons.wikimedia.org", list="categorymembers", cmtitle="Category:" + c, cmtype="file|subcat", cmlimit=500)["query"]["categorymembers"]
    words = [w for w in slug(j["club"]).split("-") if len(w) > 3] or [slug(j["club"])]
    words += {"man-united": ["manchester"], "man-city": ["manchester"], "psg": ["paris"], "inter": ["inter"], "bayern-munich": ["bayern"]}.get(slug(j["club"]), [])
    club = lambda t: any(w in slug(t) for w in words)
    lo, hi = (j["season"] - 4, j["season"]) if j["kit"] == "from" else (j["season"], j["season"] + 5)
    year = lambda t: any(str(y) in t for y in range(lo, hi + 1))
    files, subs, seen = {}, [(category, 0)], set()
    while subs and len(seen) < 8:
        c, bonus = subs.pop(0)
        if c in seen:
            continue
        seen.add(c); more = []
        for m in members(c):
            t = m["title"].split(":", 1)[1]
            if m["title"].startswith("Category:"):
                more.append((t, 3 * club(t) + 2 * year(t)))
            elif re.search(r"\.(jpe?g|png)$", t, re.I):
                files[m["title"]] = max(files.get(m["title"], 0), bonus + 3 * club(t) + 2 * year(t))
        subs = sorted(subs + more, key=lambda x: -x[1])
    names, pages = sorted(files, key=lambda t: -files[t])[:90], []
    for i in range(0, len(names), 15):     # long file names overflow the address otherwise
        pages += query(titles="|".join(names[i:i + 15]))

    def rank(p):
        i = p["imageinfo"][0]; when = i.get("extmetadata", {}).get("DateTimeOriginal", {}).get("value", "")
        taken = re.search(r"(19|20)\d\d", when)
        fit = 0 if not taken else 3 if lo <= int(taken[0]) <= hi else -4
        return -(files.get(p["title"], 0) + fit + (min(i["width"], i["height"]) >= 500))
    return sorted(pages, key=rank)


def sheet(key, pages):
    text = lambda m, k: html.unescape(re.sub("<[^>]+>", "", m.get(k, {}).get("value", ""))).strip()
    SHEETS.mkdir(exist_ok=True)
    found, seen, tiles = [], set(), []
    for p in pages:
        if p["title"] in seen or len(found) >= 12:
            continue
        seen.add(p["title"])
        i = p["imageinfo"][0]; m = i.get("extmetadata", {})
        try:
            im = Image.open(io.BytesIO(get(i["thumburl"]))).convert("RGB")
        except Exception:
            continue
        found.append(dict(title=p["title"], url=i["url"], page=i["descriptionurl"], w=i["width"], h=i["height"],
                          author=text(m, "Artist")[:80], licence=text(m, "LicenseShortName"),
                          licence_url=text(m, "LicenseUrl"), date=text(m, "DateTimeOriginal")[:40]))
        t = ImageOps.pad(im, (300, 300), color="#222"); ImageDraw.Draw(t).rectangle((0, 0, 44, 30), fill="yellow")
        ImageDraw.Draw(t).text((6, 2), str(len(found)), fill="black", font_size=24); tiles.append(t)
        time.sleep(0.2)
    if not tiles:
        return print("no candidates")
    s = Image.new("RGB", (5 * 300, -(-len(tiles) // 5) * 300))
    for n, t in enumerate(tiles):
        s.paste(t, (n % 5 * 300, n // 5 * 300))
    s.save(SHEETS / f"{key}.jpg", quality=80)
    json.dump(found, open(SHEETS / f"{key}.json", "w", encoding="utf8"), ensure_ascii=False)
    print("LOOK AT:", SHEETS / f"{key}.jpg")
    for n, f in enumerate(found, 1):
        print(f'{n:2} {f["title"][5:80]} | {f["date"]} | {f["w"]}x{f["h"]} | {f["licence"]}')


def save(batch, key, value):
    DATA.mkdir(parents=True, exist_ok=True)
    f = DATA / f"{batch}.json"
    d = json.load(open(f, encoding="utf8")) if f.exists() else {}
    d[key] = value
    json.dump(d, open(f, "w", encoding="utf8"), ensure_ascii=False, indent=1)


def main(cmd, *a):
    if cmd == "merge":
        out, jobs = {}, make_jobs()[0]
        site = ROOT / "web/public/photos.json"
        before = json.load(open(site, encoding="utf8")) if site.exists() else {}

        def old(k, v):      # a coach or a teenager is worse than the club crest
            year = re.search(r"(19|20)\d\d", v.get("other", ""))
            return year and k in jobs and not v["other"].startswith("back at") and abs(int(year[0]) - jobs[k]["season"]) > 8
        for f in sorted(DATA.glob("*.json")):
            for k, v in json.load(open(f, encoding="utf8")).items():
                if "none" not in v and not old(k, v):
                    out[k] = v | ({"season": jobs[k]["season"]} if k in jobs else {"season": before[k]["season"]} if "season" in before.get(k, {}) else {})
        json.dump(out, open(ROOT / "web/public/photos.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
        return print(len(out), "photos")
    jobs, batches = make_jobs()
    if cmd == "jobs":
        f = DATA / f"{a[0]}.json"
        done = json.load(open(f, encoding="utf8")) if f.exists() else {}
        for k in batches[a[0]]:
            j = jobs[k]
            print(f'{"DONE" if k in done else "todo"} {k} | {j["player"]} in {j["club"]} kit | {j["moved"]}, {j["season"]}/{(j["season"] + 1) % 100:02d}')
    elif cmd == "queue":
        cats = categories(sorted({j["player"] for j in jobs.values()}))
        print(sum(map(bool, cats.values())), "of", len(cats), "players have a category", flush=True)
        for k in [k for b in batches.values() for k in b]:
            if (SHEETS / f"{k}.json").exists():
                continue
            j = jobs[k]; print("==", k, flush=True)
            c = cats[j["player"]]
            pages = from_category(j, c) if c else []
            sheet(k, pages)
    elif cmd == "find":
        j = jobs[a[0]]
        words = [a[1]] if len(a) > 1 else [f'"{j["player"]}" {j["club"]}', f'"{j["player"]}" {j["season"] - (j["kit"] == "from")}', j["player"]]
        pages = [p for w in words for p in query(generator="search", gsrnamespace=6, gsrlimit=15 if len(words) == 1 else 7, gsrsearch=w)]
        sheet(a[0], pages)
    elif cmd == "cat":
        sheet(a[0], query(generator="categorymembers", gcmtype="file", gcmlimit=15, gcmtitle="Category:" + a[1]))
    elif cmd == "pick":
        batch, key, n, x, y, *other = a
        c = json.load(open(SHEETS / f"{key}.json", encoding="utf8"))[int(n) - 1]
        im = ImageOps.exif_transpose(Image.open(io.BytesIO(get(c["url"])))).convert("RGB")
        im.thumbnail((900, 900))
        OUT.mkdir(parents=True, exist_ok=True)
        im.save(OUT / f"{key}.jpg", quality=80, optimize=True, progressive=True)
        save(batch, key, dict(x=float(x), y=float(y), w=im.width, h=im.height, author=c["author"] or "Unknown",
                              licence=c["licence"], page=c["page"],
                              **({"other": other[0]} if other else {})))
        print("saved", key, im.size)
    elif cmd == "none":
        save(a[0], a[1], {"none": a[2]})


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    main(*sys.argv[1:])
