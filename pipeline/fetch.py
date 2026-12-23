"""Download the raw data into data/raw (about 260 MB, not committed). Run: python pipeline/fetch.py"""
from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile

RAW = Path(__file__).resolve().parent.parent / "data/raw"
RAW.mkdir(parents=True, exist_ok=True)
for league in ("premier-league", "primera-division", "serie-a", "1-bundesliga",
               "ligue-1", "eredivisie", "liga-nos"):
    urlretrieve(f"https://raw.githubusercontent.com/ewenme/transfers/HEAD/data/{league}.csv",
                RAW / f"{league}.csv")
    print("saved", league)

print("downloading transfermarkt-datasets (241 MB)")
urlretrieve("https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data/transfermarkt-datasets.zip", RAW / "tm.zip")
with ZipFile(RAW / "tm.zip") as z:
    z.extractall(RAW / "tm")
