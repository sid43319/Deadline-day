# Deadline Day

Grading 20+ years of soccer transfers, adjusted for inflation, to find out which clubs do the best business.

Covers the Premier League, La Liga, Serie A, Bundesliga, Ligue 1, Eredivisie and Liga Portugal,
from 2000/01 to 2025/26.

About 12,000 signings since 2010 have a grade. [How grading works](GRADING.md).

## Run it
```
pip install numpy
python pipeline/fetch.py     # download the raw data (only needed to rebuild)
python pipeline/build.py     # rebuild web/public/data.json
cd web
npm install
npm run dev
```

## How fees are adjusted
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
Map: Natural Earth.
