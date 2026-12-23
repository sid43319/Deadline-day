# How a transfer gets graded

The question for every signing: **what did the club get, compared with what a club like that
could normally expect for the price?** These are the rules. `pipeline/grade.py` puts them into numbers.

1. **What the player did there comes first.** Minutes, role, goals and assists, and how many good seasons.
2. **Winning counts.** Trophies and finishing above the club's usual level lift the grade.
3. **Price is judged in adjusted money,** never the raw fee.
4. **Money back helps.** A sale at a profit lifts the grade, and lifts it more at a smaller club.
5. **Leaving for free costs a little.** It cannot turn great years into a bad signing.
6. **Club size sets the bar.** Smaller clubs, and clubs in leagues with less pull, struggle to keep stars.
   Dortmund losing a player to Bayern is not the same as Real Madrid losing one.
7. **Free is not automatically a steal.** A free signing who barely plays is neutral or slightly bad.
   Wages and signing bonuses are not in the data, and the site should say so.
8. **Loans are graded separately.**

## How the model does it
Each signing gets three scores, compared with what clubs of that squad value, in the same league, usually get for that price.

- **Football, 55%:** share of minutes played, weighted by the player's market value (corrected for age) and,
  for midfielders and attackers, goals and assists.
- **Money, 25%:** sale price minus cost, in adjusted money. Cost includes 35% of the player's market value as a
  stand-in for wages. Players still at the club count at 80% of current value. Losses matter less when the football was good.
- **Winning, 20%:** trophies, and finishing above what the squad's value predicts, weighted by minutes played.
  Medals count in full only when the player's own football was well above average.

The result is compared mostly (65%) with the 300 deals closest in price, then graded on a curve: the top 1.5% get A+.
Losing a player worth €30m or more for nothing caps the grade at A.

**Two all-time lists:** *Best value* sorts paid signings by grade. *Biggest impact* uses only the football and winning scores,
at the same weights, so the fee plays no part.

**What gets a grade:** signings from 2012/13 to 2024/25. Signings from 2010 and 2011 only count if we can see at
least half the stay and 900 minutes, with the early seasons estimated. Players with no recorded minutes are left
ungraded, because the source has gaps and we can't tell "never played" from "missing".

## Checked against reviews
We compared 80 random signings with published reviews ([details](research/grade-check.md)). The current model agrees on 65.
It is good at spotting successes (39 of 41) and weaker on flops (24 of 34), usually because the player kept playing or won
trophies. The report was written for the previous version of the model; `python tools/check_grades.py` compares the current one.

## Test cases
Any version of the model has to get these about right before we trust it on the rest.

| Signing | Target | Set by | Why | Model says |
|---|---|---|---|---|
| Lewandowski to Dortmund, 2010 | A or A- | Siddhant | Cheap, became a star, won trophies. Left free to a rival. | A |
| Pirlo to Juventus, 2011 (free) | A range | Suggested | Huge role in title wins for no fee | A+ |
| Pogba to Juventus, 2012 (free) | A range | Suggested | Starred, then sold for a record fee | A+ |
| Pogba to Juventus, 2022 (free) | D or F | Suggested | Barely played | F |
| Haaland to Dortmund, 2019/20 | A range | Suggested | Elite output and a profit, though sold below his real worth | A+ |
| Coutinho to Barcelona, 2017/18 | D or F | Suggested | Near-record fee, poor fit | C- (close) |
