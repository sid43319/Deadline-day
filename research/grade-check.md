# Do the grades match what reviewers say?

Checked 23 December 2026 against the published `data.json`. Nothing in the model was changed.

## Summary

- **The grades agree with published verdicts on 64 of 80 signings (80%).** A wider list of 275 gives 79%.
- **Good signings are nearly always caught (40 of 41). Flops are not (22 of 34).** When the model is wrong, it is usually too kind.
- **The most common miss is an expensive player at a club that kept winning.** He played, collected medals and landed in the B or C range.
- **Dutch signings do score higher across the board, and English ones lower.** The gap comes from money and trophies, not football. The reviews support "Netherlands too kind" but only weakly support "England too harsh".
- **There is also a data problem.** Hundreds of sales are missing, and several clubs have almost no signings after 2022. Fix that first.

## How it was done

I collected 304 signings from published lists and wrote down each verdict before looking up any grade. Of those, 290 were found in the data and 275 had a grade. I drew 80 at random from the 275, with a set number per league. The six test cases in GRADING.md are left out because their grades were already visible to me.

A match means: good = A+ to B-, mixed = B- to C-, bad = C- to F. B- and C- each count for two verdicts, so the test is slightly generous.

Limits:

- "Best and worst" lists favour extremes. Only 5 of the 80 are mixed, so agreement on ordinary signings is mostly untested.
- Some verdicts were made within months of the move (marked *). In the wider list the model matches only 11 of 22 of these; it matches 205 of 253 of the rest (81%).
- Sources marked † were read only as a search summary, because the page was blocked or not opened.
- Most sources are media lists, not surveys of fans. The Athletic, BBC, Guardian and Marca are not represented.
- Turning an article's tone into good, mixed or bad took some judgement.

## Agreement

| Group | 80 cases | Wider 275 |
|---|---|---|
| All | 64/80 (80%) | 216/275 (79%) |
| Good | 40/41 | 116/123 |
| Mixed | 2/5 | 7/17 |
| Bad | 22/34 | 93/135 |
| England | 16/20 | 80/97 |
| Spain | 9/12 | 31/41 |
| Germany | 9/11 | 24/32 |
| Italy | 8/10 | 15/20 |
| France | 7/9 | 19/28 |
| Netherlands | 10/12 | 34/40 |
| Portugal | 5/6 | 13/17 |
| Free transfers | 6/7 | 21/26 |

Of the 80, the clearest disagreements are Higuaín to Juventus (bad, graded B+), Min-jae Kim to Bayern (bad, B), Mané to Bayern (bad, B-), Benedetto to Marseille (bad, B-), James to Real Madrid (bad, B-) and Lisandro Martínez to Man United (good, C-).

The reviewers are not always right. Kim's verdict came after one season. In the wider list, Douglas Costa (Bayern) and Emre Can (Juventus) are called flops, but both were sold for a clear profit, so high grades are defensible.

## The 80 cases

Year is the season the player joined. Fees are the raw figures in our data.

| Signing | League | Fee | Reviewers | Model | Match? | Source |
|---|---|---|---|---|---|---|
| Eden Hazard to Chelsea, 2012 | England | €35m | good | A+ | yes | [ESPN 2019](https://global.espn.com/football/story/_/id/37578484/premier-league-clubs-best-worst-transfers-2009) |
| Christian Eriksen to Tottenham, 2013 | England | €14.15m | good | A | yes | [ESPN 2019](https://global.espn.com/football/story/_/id/37578484/premier-league-clubs-best-worst-transfers-2009) |
| Cesc Fàbregas to Chelsea, 2014 | England | €33m | good | B+ | yes | [ESPN 2019](https://global.espn.com/football/story/_/id/37578484/premier-league-clubs-best-worst-transfers-2009) |
| Diego Costa to Chelsea, 2014 | England | €38m | good | A- | yes | [ESPN 2019](https://global.espn.com/football/story/_/id/37578484/premier-league-clubs-best-worst-transfers-2009) |
| Federico Fazio to Tottenham, 2014 | England | €10m | bad | C- | yes | [ESPN 2019](https://global.espn.com/football/story/_/id/37578484/premier-league-clubs-best-worst-transfers-2009) |
| Marc Albrighton to Leicester, 2014 | England | free | good | A | yes | [90min](https://www.90min.com/posts/greatest-free-transfers-all-time-ranked-ibrahimovic-pogba-pirlo) |
| Kevin De Bruyne to Man City, 2015 | England | €76m | good | A | yes | [ESPN 2019](https://global.espn.com/football/story/_/id/37578484/premier-league-clubs-best-worst-transfers-2009) |
| Toby Alderweireld to Tottenham, 2015 | England | €16m | good | B+ | yes | [ESPN 2019](https://global.espn.com/football/story/_/id/37578484/premier-league-clubs-best-worst-transfers-2009) |
| Memphis Depay to Man United, 2015 | England | €34m | bad | D | yes | [ESPN 2019](https://global.espn.com/football/story/_/id/37578484/premier-league-clubs-best-worst-transfers-2009) |
| Christian Fuchs to Leicester, 2015 | England | free | good | A- | yes | [90min](https://www.90min.com/posts/greatest-free-transfers-all-time-ranked-ibrahimovic-pogba-pirlo) |
| Sadio Mané to Liverpool, 2016 | England | €41.2m | good | A | yes | [ESPN 2019](https://global.espn.com/football/story/_/id/37578484/premier-league-clubs-best-worst-transfers-2009) |
| Shkodran Mustafi to Arsenal, 2016 | England | €41m | bad | C+ | **too kind** | [SI worst 50](https://www.si.com/soccer/worst-transfers-soccer-history-ranked) |
| Idrissa Gueye to Everton, 2016 | England | €8.5m | good | B+ | yes | [Football365](https://www.football365.com/news/every-premier-league-clubs-best-signing-of-the-decade) |
| Pierre-Emerick Aubameyang to Arsenal, 2017 | England | €63.75m | good | B | yes | [ESPN 2019](https://global.espn.com/football/story/_/id/37578484/premier-league-clubs-best-worst-transfers-2009) |
| Álvaro Morata to Chelsea, 2017 | England | €66m | bad | C | **too kind** | [ESPN 2019](https://global.espn.com/football/story/_/id/37578484/premier-league-clubs-best-worst-transfers-2009) |
| Antony to Man United, 2022 | England | €95m | bad | F | yes | [ESPN worst 50](https://africa.espn.com/football/story/_/id/47888808/premier-league-worst-transfers-all-bill-connelly) |
| Mykhaylo Mudryk to Chelsea, 2022 | England | €70m | bad | F | yes | [ESPN worst 50](https://africa.espn.com/football/story/_/id/47888808/premier-league-worst-transfers-all-bill-connelly) |
| Lisandro Martínez to Man United, 2022 | England | €57.37m | good | C- | **too harsh** | [VoetbalPrimeur](https://www.voetbalprimeur.nl/nieuws/1235666/top-tot-flop-ten-hag-aankopen-bij-united-gerangschikt.html) |
| Ian Maatsen to Aston Villa, 2024 | England | €44.5m | mixed | C- | yes | [ESPN](https://global.espn.com/football/story/_/id/46038762/best-worst-transfers-sancho-werner-ones-worked-out) |
| Joshua Zirkzee to Man United, 2024 | England | €42.5m | mixed * | D | **too harsh** | [VoetbalPrimeur](https://www.voetbalprimeur.nl/nieuws/1235666/top-tot-flop-ten-hag-aankopen-bij-united-gerangschikt.html) |
| Ángel Di María to Real Madrid, 2010 | Spain | €33m | good | A | yes | [Planet Football](https://www.planetfootball.com/quick-reads/ranking-real-madrids-best-signings-of-the-2010s-bale-modric-kroos) |
| Javier Mascherano to Barcelona, 2010 | Spain | €20m | good | B | yes | [ESPN 2019](https://global.espn.com/football/story/_/id/37578948/real-madrid-barcelona-psg-juventus-bayern-best-worst-transfers-2009) |
| Daniel Carvajal to Real Madrid, 2013 | Spain | €6.5m | good | A | yes | [Planet Football](https://www.planetfootball.com/quick-reads/ranking-real-madrids-best-signings-of-the-2010s-bale-modric-kroos) |
| Marc-André ter Stegen to Barcelona, 2014 | Spain | €12m | good | A | yes | [ESPN 2019](https://global.espn.com/football/story/_/id/37578948/real-madrid-barcelona-psg-juventus-bayern-best-worst-transfers-2009) |
| James Rodríguez to Real Madrid, 2014 | Spain | €75m | bad | B- | **too kind** | [ESPN 2019](https://global.espn.com/football/story/_/id/37578948/real-madrid-barcelona-psg-juventus-bayern-best-worst-transfers-2009) |
| Arda Turan to Barcelona, 2015 | Spain | €34m | bad | D | yes | [ESPN 2019](https://global.espn.com/football/story/_/id/37578948/real-madrid-barcelona-psg-juventus-bayern-best-worst-transfers-2009) |
| André Gomes to Barcelona, 2016 | Spain | €37m | bad | C- | yes | [Sport360](https://amp.sport360.com/article/football/la-liga/331799/la-ligas-top-10-transfers-of-last-10-years-have-they-hit-the-spot-or-missed-the-mark) |
| Vitolo to Atlético, 2017 | Spain | €35.6m | bad | F | yes | [90min ES](https://www.90min.com/es/posts/fichajes-mas-caros-de-simeone-atletico-de-madrid-ordenados-segun-su-rendimiento) |
| Thomas Lemar to Atlético, 2018 | Spain | €72m | mixed | D | **too harsh** | [90min ES](https://www.90min.com/es/posts/fichajes-mas-caros-de-simeone-atletico-de-madrid-ordenados-segun-su-rendimiento) |
| Marcos Llorente to Atlético, 2019 | Spain | €30m | good | A- | yes | [90min ES](https://www.90min.com/es/posts/fichajes-mas-caros-de-simeone-atletico-de-madrid-ordenados-segun-su-rendimiento) |
| Álvaro Morata to Atlético, 2020 | Spain | €35m | mixed | D | **too harsh** | [90min ES](https://www.90min.com/es/posts/fichajes-mas-caros-de-simeone-atletico-de-madrid-ordenados-segun-su-rendimiento) |
| Luis Suárez to Atlético, 2020 | Spain | €9m | good | B+ | yes | [SI](https://www.si.com/soccer/andrea-berta-arsenal-sporting-director-best-worst-signings-ranked) |
| Jérôme Boateng to Bayern, 2011 | Germany | €13.5m | good | A | yes | [ESPN 2019](https://global.espn.com/football/story/_/id/37578948/real-madrid-barcelona-psg-juventus-bayern-best-worst-transfers-2009) |
| Manuel Neuer to Bayern, 2011 | Germany | €30m | good | A | yes | [ESPN 2019](https://global.espn.com/football/story/_/id/37578948/real-madrid-barcelona-psg-juventus-bayern-best-worst-transfers-2009) |
| Pierre-Emerick Aubameyang to Dortmund, 2013 | Germany | €13m | good | A | yes | [Bleacher Report](https://bleacherreport.com/articles/2645476-ranking-borussia-dortmunds-top-10-summer-signings-of-the-past-10-years) |
| Robert Lewandowski to Bayern, 2014 | Germany | free | good | A+ | yes | [ESPN 2019](https://global.espn.com/football/story/_/id/37578948/real-madrid-barcelona-psg-juventus-bayern-best-worst-transfers-2009) |
| Joshua Kimmich to Bayern, 2015 | Germany | €8.5m | good | A+ | yes | [Sportskeeda †](https://www.sportskeeda.com/football/ranking-5-best-bargain-signings-last-decade-world-football-sancho-haaland-mahrez) |
| Leon Goretzka to Bayern, 2018 | Germany | free | good | A+ | yes | [90min](https://www.90min.com/posts/greatest-free-transfers-all-time-ranked-ibrahimovic-pogba-pirlo) |
| Krzysztof Piatek to Hertha, 2019 | Germany | €24m | bad | D | yes | [Heidelberg24 †](https://www.heidelberg24.de/sport/fussball/die-groessten-wintertransferflops-der-bundesliga-zwischen-weltklassestuermern-und-totalausfaellen-zr-94112691.html) |
| Lucas Tousart to Hertha, 2019 | Germany | €25m | bad | D | yes | [Heidelberg24 †](https://www.heidelberg24.de/sport/fussball/die-groessten-wintertransferflops-der-bundesliga-zwischen-weltklassestuermern-und-totalausfaellen-zr-94112691.html) |
| Sadio Mané to Bayern, 2022 | Germany | €32m | bad | B- | **too kind** | [Goal DE](https://www.goal.com/de/listen/die-transfer-flops-der-bundesliga-2022-23-von-alexander-schwolow-bis-sadio-mane/blt2933f5b956268806) |
| Min-jae Kim to Bayern, 2023 | Germany | €50m | bad * | B | **too kind** | [Goal DE](https://www.goal.com/de/listen/auch-bayer-leverkusen-griff-einmal-daneben-die-zehn-groessten-transferflops-der-bundesliga-saison/blt24b24bb667ced8d5) |
| Naby Keïta to Werder, 2023 | Germany | free | bad | F | yes | [Goal DE](https://www.goal.com/de/listen/auch-bayer-leverkusen-griff-einmal-daneben-die-zehn-groessten-transferflops-der-bundesliga-saison/blt24b24bb667ced8d5) |
| Robinho to Milan, 2010 | Italy | €21m | bad | F | yes | [Sport360](https://sport360.com/article/football/serie_a/332907/cristiano-ronaldo-paulo-dybala-and-other-serie-a-hits-and-misses-from-last-10-years) |
| Miroslav Klose to Lazio, 2011 | Italy | free | good | B+ | yes | [90min](https://www.90min.com/posts/greatest-free-transfers-all-time-ranked-ibrahimovic-pogba-pirlo) |
| Angelo Ogbonna to Juventus, 2013 | Italy | €15m | bad | C+ | **too kind** | [ESPN 2019](https://global.espn.com/football/story/_/id/37578948/real-madrid-barcelona-psg-juventus-bayern-best-worst-transfers-2009) |
| Dries Mertens to Napoli, 2013 | Italy | €9.48m | good | B+ | yes | [Sky Italia †](https://sport.sky.it/calciomercato/calciomercato-napoli-acquisti-de-laurentiis) |
| Juan Iturbe to Roma, 2014 | Italy | €24.5m | bad | F | yes | [Sport360](https://sport360.com/article/football/serie_a/332907/cristiano-ronaldo-paulo-dybala-and-other-serie-a-hits-and-misses-from-last-10-years) |
| Kalidou Koulibaly to Napoli, 2014 | Italy | €7.75m | good | A+ | yes | [Sky Italia †](https://sport.sky.it/calciomercato/calciomercato-napoli-acquisti-de-laurentiis) |
| Miralem Pjanic to Juventus, 2015 | Italy | €32m | good | A+ | yes | [ESPN 2019](https://global.espn.com/football/story/_/id/37578948/real-madrid-barcelona-psg-juventus-bayern-best-worst-transfers-2009) |
| Paulo Dybala to Juventus, 2015 | Italy | €41m | good | A- | yes | [Sport360](https://sport360.com/article/football/serie_a/332907/cristiano-ronaldo-paulo-dybala-and-other-serie-a-hits-and-misses-from-last-10-years) |
| Gonzalo Higuaín to Juventus, 2016 | Italy | €90m | bad | B+ | **too kind** | [Sport360](https://sport360.com/article/football/serie_a/332907/cristiano-ronaldo-paulo-dybala-and-other-serie-a-hits-and-misses-from-last-10-years) |
| Milan Skriniar to Inter, 2017 | Italy | €34m | good | A | yes | [Sportskeeda †](https://sportskeeda.com/football/5-best-inter-milan-signing-of-the-last-decade) |
| Thiago Silva to PSG, 2012 | France | €42m | good | B+ | yes | [ESPN 2019](https://global.espn.com/football/story/_/id/37578948/real-madrid-barcelona-psg-juventus-bayern-best-worst-transfers-2009) |
| Zlatan Ibrahimovic to PSG, 2012 | France | €21m | good | A | yes | [ESPN 2019](https://global.espn.com/football/story/_/id/37578948/real-madrid-barcelona-psg-juventus-bayern-best-worst-transfers-2009) |
| Edinson Cavani to PSG, 2013 | France | €64.5m | good | A- | yes | [ESPN 2019](https://global.espn.com/football/story/_/id/37578948/real-madrid-barcelona-psg-juventus-bayern-best-worst-transfers-2009) |
| Gonçalo Guedes to PSG, 2016 | France | €30m | bad | F | yes | [FootballTransfers †](https://www.footballtransfers.com/en/transfer-news/fr-ligue-1/2021/04/buffon-david-luiz-10-worst-psg-transfers-all-time) |
| Grzegorz Krychowiak to PSG, 2016 | France | €27.5m | bad | F | yes | [Sportskeeda †](https://www.sportskeeda.com/football/ranking-5-worst-psg-signings-qsi-era-luiz-jese-draxler) |
| Kylian Mbappé to PSG, 2018 | France | €180m | good | A | yes | [ESPN 2019](https://global.espn.com/football/story/_/id/37578948/real-madrid-barcelona-psg-juventus-bayern-best-worst-transfers-2009) |
| Nemanja Radonjic to Marseille, 2018 | France | €12m | bad * | D | yes | [Maxifoot](https://www.maxifoot.fr/football/article-38327.htm) |
| Darío Benedetto to Marseille, 2019 | France | €14m | bad | B- | **too kind** | [Daily Mercato](https://www.dailymercato.com/news/om-les-10-plus-gros-transferts-de-lhistoire-de-marseille) |
| Gerson to Marseille, 2021 | France | €20m | bad | C+ | **too kind** | [Daily Mercato](https://www.dailymercato.com/news/om-les-10-plus-gros-transferts-de-lhistoire-de-marseille) |
| Niklas Moisander to Ajax, 2012 | Netherlands | €4m | good | B+ | yes | [VoetbalPrimeur](https://www.voetbalprimeur.nl/nieuws/870457/overmars-nog-5-jaar-in-charge-zijn-grootste-miskopen-n-topdeals-bij-ajax.html) |
| Mike van der Hoorn to Ajax, 2013 | Netherlands | €3.8m | bad | C- | yes | [VoetbalPrimeur](https://www.voetbalprimeur.nl/nieuws/870457/overmars-nog-5-jaar-in-charge-zijn-grootste-miskopen-n-topdeals-bij-ajax.html) |
| Siem de Jong to Ajax, 2017 | Netherlands | €2.3m | bad | D | yes | [VoetbalPrimeur](https://www.voetbalprimeur.nl/nieuws/870457/overmars-nog-5-jaar-in-charge-zijn-grootste-miskopen-n-topdeals-bij-ajax.html) |
| Edson Álvarez to Ajax, 2019 | Netherlands | €15m | good | A | yes | [Goal](https://www.goal.com/en/lists/ajax-most-expensive-signings-incoming-transfers/blt8a5727a6bbd6c860) |
| Santiago Giménez to Feyenoord, 2022 | Netherlands | €4m | good | A | yes | [NOS](https://nos.nl/artikel/2611706-de-jaren-van-te-kloese-bij-feyenoord-financiele-klappers-sportieve-achteruitgang) |
| Dávid Hancko to Feyenoord, 2022 | Netherlands | €6m | good | A+ | yes | [NOS](https://nos.nl/artikel/2611706-de-jaren-van-te-kloese-bij-feyenoord-financiele-klappers-sportieve-achteruitgang) |
| Anton Gaaei to Ajax, 2023 | Netherlands | €4.5m | good | B- | yes | [VoetbalPrimeur](https://www.voetbalprimeur.nl/nieuws/1725706/mislintat-12-aankopen-hoeveel-zijn-geslaagd-bij-ajax.html) |
| Josip Sutalo to Ajax, 2023 | Netherlands | €20.5m | mixed | C+ | yes | [VoetbalPrimeur](https://www.voetbalprimeur.nl/nieuws/1725706/mislintat-12-aankopen-hoeveel-zijn-geslaagd-bij-ajax.html) |
| Georges Mikautadze to Ajax, 2023 | Netherlands | €16m | bad | F | yes | [VoetbalPrimeur](https://www.voetbalprimeur.nl/nieuws/1725706/mislintat-12-aankopen-hoeveel-zijn-geslaagd-bij-ajax.html) |
| Carlos Forbs to Ajax, 2023 | Netherlands | €14m | bad | D | yes | [VoetbalPrimeur](https://www.voetbalprimeur.nl/nieuws/1725706/mislintat-12-aankopen-hoeveel-zijn-geslaagd-bij-ajax.html) |
| Diant Ramaj to Ajax, 2023 | Netherlands | €5m | bad | C+ | **too kind** | [VoetbalPrimeur](https://www.voetbalprimeur.nl/nieuws/1725706/mislintat-12-aankopen-hoeveel-zijn-geslaagd-bij-ajax.html) |
| Branco van den Boomen to Ajax, 2023 | Netherlands | free | bad | C | **too kind** | [VoetbalPrimeur](https://www.voetbalprimeur.nl/nieuws/1725706/mislintat-12-aankopen-hoeveel-zijn-geslaagd-bij-ajax.html) |
| Bryan Cristante to Benfica, 2014 | Portugal | €5.2m | bad | D | yes | [Bola na Rede †](https://bolanarede.pt/nacional/sporting/os-5-maiores-flops-do-sl-benfica-da-decada-sporting-cp-x-sl-benfica/4) |
| Giannelli Imbula to Porto, 2015 | Portugal | €20m | bad | D | yes | [Bola na Rede](https://bolanarede.pt/nacional/clubes-portugueses/11-flops-3-grandes/) |
| Julian Weigl to Benfica, 2019 | Portugal | €20m | bad | C | **too kind** | [Bola na Rede](https://bolanarede.pt/nacional/clubes-portugueses/11-flops-3-grandes/) |
| Shoya Nakajima to Porto, 2019 | Portugal | €12m | bad | F | yes | [Bola na Rede](https://bolanarede.pt/nacional/clubes-portugueses/11-flops-3-grandes/) |
| Alan Varela to Porto, 2023 | Portugal | €8m | good * | A+ | yes | [Bola na Rede](https://bolanarede.pt/nacional/clubes-portugueses/10-melhores-contratacoes-nacionais) |
| Orkun Kökcü to Benfica, 2023 | Portugal | €29.7m | good * | B+ | yes | [Bola na Rede](https://bolanarede.pt/nacional/clubes-portugueses/10-melhores-contratacoes-nacionais) |

## Patterns behind the misses

Counts here use the wider list of 275.

**1. Medals rescue flops.** For signings called bad, the model agrees on 85 of 110 who won one trophy or none, but only 8 of 25 who won two or more. Examples: Torres to Chelsea (B-), Werner to Chelsea (B), Götze to Bayern (B), David Luiz to PSG (B-).

**2. Playing a lot hides a poor return on a big fee.** For signings called bad, the model agrees on 54 of 58 with under 2,000 minutes, but only 5 of 24 with 5,000 or more. Dembélé, Griezmann, Grealish, Kepa, João Félix and Mustafi all land between C and B-. Reviewers judge these against the price and the hype; the model sees a regular starter.

**3. League.** See the next section.

**4. Missing sales.** If a sale is not linked to the signing, the model treats the player as having left for nothing.
- 3,802 of 11,714 graded signings have no recorded exit and are not marked as still at the club. Many are genuine, such as retirements.
- Matching by player id instead of name recovers 717 exits. 329 had a fee, and 41 of those were €10m or more.
- Examples: Giménez (Feyenoord to Milan) and Hancko (Feyenoord to Atlético) both count as €0 back, because the name is spelled differently in the two sources.

**5. Missing signings.** The newer source uses short club names that we don't recognise: "Sporting", "Leipzig", "Atlético", "Nott'm Forest", "FC Twente".
- Atlético Madrid and Nottingham Forest show no arrivals after 2022. Sporting, Leipzig and Twente show one each.
- So Gyökeres to Sporting is missing, and Hjulmand to Sporting has no grade.
- Some older signings are absent too, including Vardy to Leicester and McGinn to Aston Villa.

**Checked, no strong pattern:**
- **Position:** defenders 39/53, midfielders 77/94, attackers 90/114, goalkeepers 10/14.
- **Age:** 21 and under 57/66, 22 to 28 132/176, 29 and over 27/33.
- **Free transfers:** only 8 were called bad, and the model matched 4. Too few to say whether the wage stand-in is too low.
- **Loans:** not graded, so not tested.

## Is the Netherlands graded too kindly and England too harshly?

A grade percentile of 50 would be average.

| League | Average percentile | Football | Winning | Money |
|---|---|---|---|---|
| Netherlands | 57.6 | +0.06 | +0.28 | +0.32 |
| France | 51.8 | +0.06 | -0.07 | +0.09 |
| Portugal | 51.7 | -0.09 | +0.26 | +0.24 |
| Germany | 50.9 | +0.08 | -0.09 | +0.06 |
| Spain | 50.7 | +0.08 | +0.04 | -0.10 |
| Italy | 45.8 | -0.14 | -0.07 | -0.04 |
| England | 44.1 | -0.01 | -0.27 | -0.49 |

**Netherlands: yes, somewhat.** All six Dutch misses are too kind and none too harsh (Blind A-, Neres A-, Promes B, Ramaj C+, Van den Boomen C, Zerrouki C). Clear flops and clear hits still come out right. It isn't only Ajax: PSV averages 68 and Heracles 62, while Ajax averages 53.

**England: low on average, but reviewers mostly don't object.** Of 17 English misses, 10 are too kind and 7 too harsh. Four of the harsh ones are 2024 signings, still early in their stay. English clubs pay more and get less back, so part of the gap is real. The model mixes that league-wide habit into each signing's grade.

**Portugal** gets the same help from money and trophies, but its overall average is close to normal.

## Suggested changes

I tried changes 2 to 4 on a temporary copy of the model. Agreement is on the 275; the current score is 216. These cases also suggested the changes, so expect a smaller gain on new ones.

| Version | Agree | Flops caught |
|---|---|---|
| Current | 216 (79%) | 93/135 |
| 1. Link exits by player id | 217 (79%) | 93/135 |
| 2. Compare within the league | 225 (82%) | 100/135 |
| 3. Earned medals | 221 (80%) | 97/135 |
| 4. Forgive losses less | 219 (80%) | 94/135 |
| 1, 2 and 3 together | 230 (84%) | 102/135 |

**1. Fix the links first (data, not model).** Match exits by player id, and add the short club names to the alias list.
- Fixes: money for Giménez and Hancko; brings back Gyökeres, Hjulmand and other missing signings.
- Might break: "Sporting" and "Atlético" are ambiguous names, so match on club id where possible. Kanga to Hertha rises from D to C, which reviewers would dispute.
- Only the exit half was tested. It barely moves agreement, but it corrects facts shown on the site.

**2. Compare each signing with others in the same league.** Add the league to the "what clubs usually get for this price" step.
- Fixes: Promes, Zerrouki, Van den Boomen, Weigl, João Félix, Griezmann. League averages all land between 48 and 52.
- Might break: Sanogo to Arsenal rises from D to C, and Gaaei to Ajax slips from B- to C+. It also assumes every league buys equally well on average, which may not be true. A half-strength version is a sensible middle option, not tested.

**3. Make medals count only as far as the player earned them.** Scale down a positive winning score when the football score is ordinary or poor.
- Fixes: Kovacic, Buffon, Bruno Gaspar and Zerrouki. With change 2, Coutinho moves from C to C-, closer to its D or F target.
- Might break: useful squad players at winning clubs drop a little. No case in the list stopped matching from this change alone.

**4. Optional: forgive transfer losses less.** Good football currently cancels up to 85% of a loss. Lowering that helps with pattern 2.
- Fixes: Umtiti and Zerrouki.
- Might break: it could pull down stars who left for free, such as Lewandowski at Dortmund. He stayed at A in the test.
- Small gain. Leave it until 1 to 3 are in.

Even with 1, 2 and 3, Higuaín, Neymar, Torres, Werner and James still grade well above their reviews. They played well enough or won enough that a lower grade would be a choice about how much price should matter, not a bug fix.

With all three, the other five test cases in GRADING.md keep their current grades.
