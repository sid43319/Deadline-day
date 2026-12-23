# Deadline Day

**Live site:** https://siddhant-deadline-day.vercel.app

Over 20 years of soccer transfers, season by season, with signings since 2010 graded to find out which clubs do the best business.

Covers the Premier League, La Liga, Serie A, Bundesliga, Ligue 1, Eredivisie and Liga Portugal,
from 2000/01 to 2025/26.

About 12,000 signings since 2010 have a grade. [How grading works](GRADING.md).

## What's on the site
- **Season:** the biggest signings of one season, with each player pictured at the club he left, and a map of the top moves.
- **All-time:** best value (by grade), biggest impact (football and trophies, ignoring the fee), best free transfers, worst
  signings, biggest profits and record fees.
- **Clubs:** clubs ranked overall and within their league, a page for each club, and a section per league listing every club
  that has played in it since 2000, relegated ones included.
- **Then and now:** what old fees would cost in today's market.

Fees are shown as paid, in euros, pounds or dollars. Each fee uses the average exchange rate of its own year.

## Run it
```
pip install numpy
python pipeline/fetch.py     # download the raw data (only needed to rebuild)
python pipeline/build.py     # rebuild web/public/data.json
cd web
npm install
npm run dev
```
The photo and crest tools (`tools/`) also need `pip install pillow`.

## How fees are adjusted
Adjusted fees are used in grading and on the Then and now page, nowhere else.
Each season's price level is the average of its 100 biggest fees, smoothed with the seasons either side.
A fee is scaled from its own season's level to 2025/26's. This tracks transfer prices, not general inflation.

## Known gaps
- Deals with an unknown fee are left out, which affects Portugal and the Netherlands most.
- Wages, signing bonuses and most add-ons are not included. Loan fees are in the data but not shown.
- A club's record is incomplete for years it spent outside these seven leagues.
- From 2023/24, deals come from a second source that covers slightly fewer clubs and players.
- That source doesn't label loans, so they are detected by the player returning. This matched known labels 98% of the time.

Data: [ewenme/transfers](https://github.com/ewenme/transfers) and
[transfermarkt-datasets](https://github.com/dcaribou/transfermarkt-datasets), both collected from Transfermarkt.
Exchange rates: European Central Bank. Map: Natural Earth.

Player photos come from Wikimedia Commons under free licences, with credits on the site's credits page. Where no free photo
exists in the right kit, the card says what is pictured or shows the crest. Club crests belong to their clubs and are used only to identify them.
