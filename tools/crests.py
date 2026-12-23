"""Club crests, kit colours and locations: writes web/public/crests/*.png and web/public/clubs.json.

  python tools/crests.py          fetch what is missing, write everything, draw contact sheets
  python tools/crests.py check    list the clubs the site needs that are not in the table

Crests come from github.com/luukhopman/football-logos, or from Wikimedia Commons when the
table says "File:...". "2022-23/Name" picks the crest of that season. A club with no source has no crest and the site draws a monogram.
Downloads are kept in tools/sheets/crest-cache (git-ignored).
"""
import hashlib, io, json, sys, time, urllib.error, urllib.parse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from photos import get, slug

ROOT = Path(__file__).resolve().parent.parent
PUBLIC, SHEETS = ROOT / "web/public", ROOT / "tools/sheets"
CACHE, OUT = SHEETS / "crest-cache", PUBLIC / "crests"
REPO = "luukhopman/football-logos"

# name | monogram | main and second kit colour | crest source | lat lon (only for clubs not in data.json)
TABLE = """
# Germany
1860 Munich | M60 | #6cb4e4 #0b2545 | File:TSV 1860 München.svg
Aachen | AAC | #ffd500 #111111 | File:Alemannia Aachen 2010.svg
Augsburg | FCA | #ba3733 #1f7a45 | FC Augsburg
Bayern Munich | FCB | #dc052d #0066b2 | Bayern Munich
Bielefeld | DSC | #004e95 #ffffff | Arminia Bielefeld
Bochum | BOC | #005ca9 #ffffff | VfL Bochum
Braunschweig | EBS | #fedd00 #00529f |
Cottbus | FCE | #d5001c #ffffff | File:Logo Energie Cottbus.svg
Darmstadt | D98 | #004b93 #ffffff | SV Darmstadt 98
Dortmund | BVB | #fde100 #111111 | Borussia Dortmund
Duisburg | MSV | #1b6cb5 #ffffff | File:Msv duisburg (2017).svg
Düsseldorf | F95 | #da0812 #ffffff | File:Fortuna Düsseldorf.svg
Frankfurt | SGE | #e1000f #111111 | Eintracht Frankfurt
Freiburg | SCF | #e2001a #111111 | SC Freiburg
Greuther Fürth | SGF | #009a44 #ffffff | Greuther Fürth
Hamburg | HSV | #0a5cb0 #ffffff | Hamburger SV
Hannover | H96 | #b3131b #1f8a3b | File:Hannover 96 Logo.svg
Hansa Rostock | FCH | #0083c8 #e30613 | File:F.C. Hansa Rostock Logo.svg
Heidenheim | HDH | #e2001a #003b79 | 1.FC Heidenheim 1846
Hertha Berlin | BSC | #005ca9 #ffffff | Hertha BSC
Hoffenheim | TSG | #1961b5 #ffffff | TSG 1899 Hoffenheim
Holstein Kiel | KSV | #005ca9 #e30613 | Holstein Kiel
Ingolstadt | FCI | #c8102e #111111 |
Kaiserslautern | FCK | #c8102e #ffffff | File:Logo 1 FC Kaiserslautern.svg
Karlsruhe | KSC | #0a4da2 #ffffff | File:Karlsruher SC Logo 2.svg
Köln | KOE | #ed1c24 #ffffff | 1.FC Köln
Leverkusen | B04 | #e32221 #111111 | Bayer 04 Leverkusen
Mainz | M05 | #c3141e #ffffff | 1.FSV Mainz 05
Mönchengladbach | BMG | #ffffff #1a9d49 | Borussia Mönchengladbach
Nürnberg | FCN | #9b1c31 #ffffff | File:1. FC Nürnberg logo.svg
Paderborn | SCP | #005ca9 #111111 | SC Paderborn 07
RB Leipzig | RBL | #ffffff #dd0741 | RB Leipzig
Schalke | S04 | #004d9d #ffffff | FC Schalke 04
St. Pauli | STP | #6b3a24 #ffffff | FC St. Pauli
Stuttgart | VFB | #ffffff #e32219 | VfB Stuttgart
Union Berlin | FCU | #eb1923 #ffd400 | 1.FC Union Berlin
Unterhaching | UHG | #c8102e #1d3f8f |
Werder Bremen | SVW | #1d9053 #ffffff | SV Werder Bremen
Wolfsburg | WOB | #65b32e #ffffff | VfL Wolfsburg
# Netherlands
ADO Den Haag | ADO | #007a3d #ffe100 | ADO Den Haag
AZ Alkmaar | AZ | #d6001c #ffffff | AZ Alkmaar
Ajax | AJX | #d2122e #ffffff | Ajax Amsterdam
Almere City | ALM | #d0021b #111111 | Almere City FC
Cambuur | CAM | #ffdd00 #004a99 | SC Cambuur Leeuwarden
De Graafschap | GRA | #0067b1 #ffffff | File:Logo Betaald Voetbal De Graafschap.svg
Den Bosch | FDB | #0057a8 #ffffff |
Dordrecht | DOR | #007a3d #ffffff |
Emmen | EMM | #d50032 #ffffff | FC Emmen
Excelsior | EXC | #d50032 #111111 | Excelsior Rotterdam
Feyenoord | FEY | #e30613 #ffffff | Feyenoord Rotterdam
Fortuna Sittard | FOR | #ffe100 #007a3d | Fortuna Sittard
Go Ahead Eagles | GAE | #d50032 #ffdd00 | Go Ahead Eagles
Groningen | GRO | #007a3d #ffffff | FC Groningen
Heerenveen | HEE | #0a4ea2 #ffffff | SC Heerenveen
Heracles | HER | #111111 #ffffff | Heracles Almelo
NAC Breda | NAC | #ffe000 #111111 | NAC Breda
NEC Nijmegen | NEC | #d50032 #007a3d | NEC Nijmegen
PEC Zwolle | PEC | #0067b1 #ffffff | PEC Zwolle
PSV | PSV | #ed1c24 #ffffff | PSV Eindhoven
RBC Roosendaal | RBC | #f58220 #0057a8 |
RKC Waalwijk | RKC | #ffe100 #0057a8 | RKC Waalwijk
Roda JC | RJC | #ffdd00 #111111 | File:Roda JC Kerkrade.svg
Sparta Rotterdam | SPA | #e30613 #ffffff | Sparta Rotterdam
Telstar | TEL | #ffffff #0b3d91 | SC Telstar
Twente | TWE | #e30613 #ffffff | FC Twente Enschede
Utrecht | UTR | #e30613 #ffffff | FC Utrecht
VVV-Venlo | VVV | #ffe100 #111111 | File:VVV Venlo.svg
Vitesse | VIT | #ffd700 #111111 | Vitesse Arnhem
Volendam | VOL | #f47b20 #111111 | FC Volendam
Willem II | WII | #d50032 #0b3d91 | Willem II Tilburg
# Portugal
AVS | AVS | #d50032 #ffffff | Avs Futebol
Académica | AAC | #111111 #ffffff |
Alverca | ALV | #d50032 #0b3d91 | FC Alverca
Arouca | ARO | #ffdd00 #0057a8 | FC Arouca
Aves | AVE | #d50032 #ffffff |
Beira-Mar | BEI | #ffdd00 #111111 |
Belenenses | BEL | #1254a1 #ffffff | File:Os Belenenses.png
Belenenses SAD | BSD | #1b5fae #0b1f3f | Belenenses SAD
Benfica | SLB | #e30613 #ffffff | SL Benfica
Boavista | BOA | #111111 #ffffff | Boavista FC
Braga | SCB | #db0a16 #ffffff | SC Braga
Campomaiorense | CAM | #a4123f #0b5d3b |
Casa Pia | CPA | #111111 #ffffff | Casa Pia AC
Chaves | CHA | #0a3a82 #d50032 | GD Chaves
Estoril | EST | #ffe000 #0057a8 | GD Estoril Praia
Estrela da Amadora | EDA | #c8102e #00753b | CF Estrela Amadora
Famalicão | FAM | #0b3d91 #ffffff | FC Famalicão
Farense | FAR | #111111 #ffffff | SC Farense
Feirense | FEI | #1a4fa3 #ffffff |
Gil Vicente | GIL | #d50032 #0b3d91 | Gil Vicente FC
Leixões | LEI | #d50032 #ffffff |
Marítimo | MAR | #007a3d #d50032 | CS Marítimo
Moreirense | MOR | #007a3d #ffffff | Moreirense FC
Nacional | NAC | #111111 #ffffff | CD Nacional
Naval | NAV | #00843d #ffffff |
Olhanense | OLH | #c8102e #111111 |
Paços de Ferreira | PAC | #ffe000 #007a3d | FC Paços de Ferreira
Penafiel | PEN | #c8102e #111111 |
Portimonense | PTM | #111111 #ffffff | Portimonense SC
Porto | FCP | #00428c #ffffff | FC Porto
Rio Ave | RAV | #007a3d #ffffff | Rio Ave FC
Salgueiros | SAL | #d50032 #ffffff |
Santa Clara | STC | #d50032 #ffffff | CD Santa Clara
Sporting CP | SCP | #008057 #ffffff | Sporting CP
Tondela | TON | #ffe000 #007a3d | CD Tondela
Trofense | TRO | #d50032 #0b3d91 |
União Madeira | UNI | #0057a8 #ffd700 |
União de Leiria | ULE | #ffffff #d50032 |
Varzim | VAR | #111111 #ffffff |
Vitória Guimarães | VSC | #ffffff #111111 | Vitória Guimarães SC
Vitória Setúbal | VFC | #00753b #ffffff |
Vizela | VIZ | #0057a8 #ffffff | FC Vizela
# France
AC Ajaccio | ACA | #d50032 #ffffff | AC Ajaccio
Amiens | ASC | #ffffff #111111 |
Angers | SCO | #111111 #ffffff | Angers SCO
Arles | ACA | #ffd200 #0057a8 | File:AC Arles-Avignon logo.png
Auxerre | AJA | #ffffff #0a5cb0 | AJ Auxerre
Bastia | SCB | #0057b8 #ffffff |
Bordeaux | GDB | #001b50 #ffffff | G. Bordeaux
Boulogne | USB | #d50032 #111111 |
Brest | SB | #e30613 #ffffff | Stade Brestois 29
Caen | SMC | #003a8c #d50032 | File:SM Caen.svg
Clermont | CF | #c8102e #1b3f8b | Clermont Foot 63
Dijon | DFC | #d50032 #ffffff |
Évian | ETG | #e4007c #0b2a5b | File:Evian Thonon Gaillard Football Club Croix de Savoie logo (2009–2016).png
GFC Ajaccio | GFC | #d50032 #0b3d91 | File:GFCA Foot.png
Grenoble | GF | #0057b8 #ffffff | File:Logo GF38 (cropped).png
Guingamp | EAG | #d50032 #111111 | File:Logo EA Guingamp 2019.svg
Istres | IST | #5b2d82 #ffffff |
Le Havre | HAC | #6cace4 #0b2545 | Le Havre AC
Le Mans | MUC | #d50032 #ffc72c | Le Mans FC
Lens | RCL | #ffe000 #e30613 | RC Lens
Lille | LIL | #e01e13 #20325f | LOSC Lille
Lorient | FCL | #f58113 #111111 | FC Lorient
Lyon | OL | #ffffff #14387f | Olympique Lyon
Marseille | OM | #ffffff #2faee0 | Olympique Marseille
Metz | FCM | #7a1f3d #ffffff | FC Metz
Monaco | ASM | #e51b22 #ffffff | AS Monaco
Montpellier | MHS | #0b2a6b #f26522 | 2022-23/Montpellier HSC
Nancy | ASN | #ffffff #d50032 |
Nantes | FCN | #fcd405 #00843d | FC Nantes
Nice | OGC | #d50032 #111111 | OGC Nice
Nîmes | NO | #c8102e #ffffff |
PSG | PSG | #004170 #da291c | Paris Saint-Germain
Paris FC | PFC | #0b1f4b #6cace4 | Paris FC
Reims | SDR | #e30613 #ffffff | Stade Reims
Rennes | SRF | #e13327 #111111 | Stade Rennais FC
Saint-Étienne | STE | #00935a #ffffff | AS Saint-Étienne
Sedan | CSS | #00843d #d50032 |
Sochaux | FCS | #ffd700 #0b2a6b |
Strasbourg | RCS | #009fe3 #ffffff | RC Strasbourg Alsace
Toulouse | TFC | #5b2d82 #ffffff | FC Toulouse
Troyes | EST | #0057b8 #ffffff | ESTAC Troyes
Valenciennes | VA | #d50032 #ffffff |
# England
Arsenal | ARS | #ef0107 #ffffff | Arsenal FC
Aston Villa | AVL | #7b003a #95bfe5 | Aston Villa
Birmingham | BIR | #0046a8 #ffffff |
Blackburn | BLB | #0a4aa3 #ffffff |
Blackpool | BPL | #f68712 #ffffff |
Bolton | BOL | #ffffff #1b2f6b |
Bournemouth | BOU | #da291c #111111 | AFC Bournemouth
Bradford | BRA | #7b1e3a #ffb81c |
Brentford | BRE | #e30613 #ffffff | Brentford FC
Brighton | BHA | #0057b8 #ffffff | Brighton & Hove Albion
Burnley | BUR | #6c1d45 #99d6ea | Burnley FC
Cardiff | CAR | #0070b5 #ffffff |
Charlton | CHA | #d4021d #ffffff |
Chelsea | CHE | #034694 #ffffff | Chelsea FC
Coventry | COV | #7ac0ea #0b2545 | Coventry City
Crystal Palace | CRY | #1b458f #c4122e | Crystal Palace
Derby | DER | #ffffff #111111 |
Everton | EVE | #003399 #ffffff | Everton FC
Fulham | FUL | #ffffff #111111 | Fulham FC
Huddersfield | HUD | #0e63ad #ffffff |
Hull | HUL | #f5971d #111111 | Hull City
Ipswich | IPS | #1c4fa1 #ffffff | Ipswich Town
Leeds | LEE | #ffffff #1d428a | Leeds United
Leicester | LEI | #0053a0 #fdbe11 | Leicester City
Liverpool | LIV | #c8102e #ffffff | Liverpool FC
Luton | LUT | #f78f1e #002d62 | Luton Town
Man City | MCI | #6cabdd #1c2c5b | Manchester City
Man United | MUN | #da291c #fbe122 | Manchester United
Middlesbrough | MID | #e11b22 #ffffff |
Newcastle | NEW | #111111 #ffffff | Newcastle United
Norwich | NOR | #fff200 #00a650 | Norwich
Nottingham Forest | NFO | #dd0000 #ffffff | Nottingham Forest
Portsmouth | POR | #0a3fa8 #ffffff |
QPR | QPR | #1d5ba4 #ffffff |
Reading | REA | #004494 #ffffff |
Sheffield United | SHU | #ee2737 #111111 | Sheffield United
Southampton | SOU | #d71920 #ffffff | Southampton FC
Stoke | STK | #e03a3e #ffffff |
Sunderland | SUN | #eb172b #ffffff | Sunderland AFC
Swansea | SWA | #ffffff #111111 |
Tottenham | TOT | #ffffff #132257 | Tottenham Hotspur
Watford | WAT | #fbee23 #111111 | Watford FC
West Brom | WBA | #122f67 #ffffff |
West Ham | WHU | #7a263a #1bb1e7 | West Ham United
Wigan | WIG | #1d59af #ffffff |
Wolves | WOL | #fdb913 #231f20 | Wolverhampton Wanderers
# Spain
Alavés | ALA | #0761af #ffffff | Deportivo Alavés
Albacete | ALB | #ffffff #c8102e |
Almería | ALM | #ee1119 #ffffff | UD Almería
Athletic Bilbao | ATH | #ee2523 #ffffff | Athletic Bilbao
Atlético Madrid | ATM | #cb3524 #ffffff | Atlético de Madrid
Barcelona | FCB | #004d98 #a50044 | FC Barcelona
Celta Vigo | CEL | #8ac3ee #ffffff | Celta de Vigo
Cádiz | CAD | #fbe000 #0045a5 | Cádiz CF
Córdoba | COR | #00863d #ffffff |
Deportivo La Coruña | DEP | #0067b1 #ffffff | Deportivo A Coruña
Eibar | EIB | #1c3f94 #a5123c |
Elche | ELC | #ffffff #05642c | Elche CF
Espanyol | ESP | #007fc8 #ffffff | RCD Espanyol Barcelona
Getafe | GET | #005999 #ffffff | Getafe CF
Gimnàstic | GIM | #8e1537 #ffffff |
Girona | GIR | #cd2534 #ffffff | Girona FC
Granada | GRA | #c8102e #ffffff | Granada CF
Huesca | HUE | #0b3d91 #a5123c |
Hércules | HER | #0067b1 #ffffff |
Las Palmas | LPA | #ffe400 #0053a0 | UD Las Palmas
Leganés | LEG | #ffffff #0b59a5 | CD Leganés
Levante | LEV | #a5123c #004b93 | Levante UD
Mallorca | MLL | #e20613 #111111 | RCD Mallorca
Murcia | MUR | #c8102e #ffffff | File:Real Murcia badge.svg
Málaga | MGA | #1a9ddb #ffffff | Málaga CF
Numancia | NUM | #c8102e #1b3f8b |
Osasuna | OSA | #d91a21 #0a346f | CA Osasuna
Oviedo | OVI | #0047ab #ffffff | Real Oviedo
Racing Santander | RAC | #ffffff #00843d | Racing Santander
Rayo Vallecano | RAY | #ffffff #e53027 | Rayo Vallecano
Real Betis | BET | #0bb363 #ffffff | Real Betis Balompié
Real Madrid | RMA | #ffffff #febe10 | Real Madrid
Real Sociedad | RSO | #0067b1 #ffffff | Real Sociedad
Recreativo | REC | #0057b8 #ffffff |
Sevilla | SEV | #ffffff #d8061b | Sevilla FC
Sporting Gijón | SPG | #d8061b #ffffff |
Tenerife | TEN | #ffffff #0a3a82 | File:CD Tenerife logo.png
Valencia | VCF | #ffffff #ee3524 | Valencia CF
Valladolid | VLL | #5b2d82 #ffffff | Real Valladolid CF
Villarreal | VIL | #ffe667 #005187 | Villarreal CF
Xerez | XER | #0a4aa3 #ffffff |
Zaragoza | ZAR | #ffffff #0a4aa3 |
# Italy
AC Milan | ACM | #fb090b #111111 | AC Milan
Ancona | ANC | #c8102e #ffffff |
Ascoli | ASC | #111111 #ffffff |
Atalanta | ATA | #1e71b8 #111111 | Atalanta BC
Bari | BAR | #ffffff #d50032 | File:FC Bari 1908.png
Benevento | BEN | #ffd200 #c8102e |
Bologna | BOL | #a21c26 #1a2f48 | Bologna FC 1909
Brescia | BRE | #0055a5 #ffffff |
Cagliari | CAG | #a5123c #002350 | Cagliari Calcio
Carpi | CAR | #c8102e #ffffff |
Catania | CAT | #c8102e #5fb6e8 | File:Logo CATANIA FC.svg
Cesena | CES | #ffffff #111111 | File:Logo Cesena FC 2018.png
Chievo | CHV | #ffe100 #0b3d91 |
Como | COM | #0b4da2 #ffffff | Como 1907
Cremonese | CRE | #d50032 #9a9da0 | US Cremonese
Crotone | CRO | #c8102e #0a2f7a |
Empoli | EMP | #00579c #ffffff | FC Empoli
Fiorentina | FIO | #50308f #ffffff | ACF Fiorentina
Frosinone | FRO | #ffdd00 #0057a8 | Frosinone Calcio
Genoa | GEN | #c8102e #0a2a4d | Genoa CFC
Inter | INT | #0068a8 #111111 | Inter Milan
Juventus | JUV | #111111 #ffffff | Juventus FC
Lazio | LAZ | #87d8f7 #ffffff | SS Lazio
Lecce | LEC | #ffdd00 #d50032 | US Lecce
Livorno | LIV | #8a1538 #ffffff | File:AS Livorno.svg
Messina | MES | #ffd200 #c8102e | File:Logo of ACR Messina.svg
Modena | MOD | #ffd200 #0a2a6b | File:Modena FC 2018 (logo).svg
Monza | MON | #e30613 #ffffff | AC Monza
Napoli | NAP | #12a0d7 #ffffff | SSC Napoli
Novara | NOV | #2f8fd0 #ffffff | File:Novara Calcio logo.svg
Palermo | PAL | #f3a6c4 #111111 | File:STEMMAPALERMO1987.png
Parma | PAR | #ffffff #1b2f6b | Parma Calcio 1913
Perugia | PER | #d50032 #ffffff |
Pescara | PES | #009fe3 #ffffff |
Piacenza | PIA | #d50032 #ffffff |
Pisa | PIS | #111111 #0057b8 | Pisa Sporting Club
Reggina | REG | #7b1e3a #ffffff |
Roma | ROM | #8e1f2f #f0bc42 | AS Roma
SPAL | SPA | #6cb4e4 #ffffff | File:SPAL Ferrara.svg
Salernitana | SAL | #7a2230 #ffffff | US Salernitana 1919
Sampdoria | SAM | #1b5497 #ffffff | UC Sampdoria
Sassuolo | SAS | #00a752 #111111 | US Sassuolo
Siena | SIE | #111111 #ffffff |
Spezia | SPE | #ffffff #111111 | Spezia Calcio
Torino | TOR | #8a1e03 #ffffff | Torino FC
Treviso | TRE | #6cb4e4 #ffffff |
Udinese | UDI | #ffffff #111111 | Udinese Calcio
Venezia | VEN | #111111 #f47b20 | Venezia FC
Verona | VER | #ffd200 #002f6c | Hellas Verona
Vicenza | VIC | #ffffff #c8102e | File:LR Vicenza Virtus (logo).svg
# Outside clubs (with city location)
Al-Ahli | AHL | #007a3d #ffffff | File:Alahlilogo.svg | 21.54 39.17
Al-Hilal | HIL | #0057b8 #ffffff | File:Al-Hilal SFC logo.svg | 24.71 46.68
Al-Ittihad | ITT | #ffd700 #111111 | File:Al-Ittihad logo.png | 21.49 39.19
Al-Nassr | NAS | #ffd700 #0057b8 | File:Nassr FC Logo.svg | 24.71 46.68
Al-Qadsiah | QAD | #d50032 #ffd700 | File:Al-Qadsiah Logo.svg | 26.28 50.21
Al-Sadd SC | SAD | #ffffff #111111 | File:Al sadd.gif | 25.27 51.48
Anzhi | ANZ | #ffe100 #007a3d | | 42.98 47.50
Atlético | ATM | #cb3524 #ffffff | Atlético de Madrid | 40.44 -3.60
Atlético-PR | CAP | #c8102e #111111 | File:Clube Atlético Paranaense logo (2002–2018).svg | -25.45 -49.28
BJ Guoan | BJG | #007a3d #ffffff | | 39.93 116.45
Barça U19 | FCB | #004d98 #a50044 | FC Barcelona | 41.38 2.12
Boca Juniors | BOC | #0a3a82 #ffd200 | File:Escudo del Club Atlético Boca Juniors 2012.svg | -34.64 -58.36
Bröndby IF | BIF | #ffe100 #0053a0 | Bröndby IF | 55.65 12.42
CSKA Moscow | CSK | #d50032 #0a3a82 | CSKA Moscow | 55.79 37.52
Corinthians | COR | #ffffff #111111 | | -23.55 -46.47
Cruzeiro | CRU | #0a4aa3 #ffffff | File:Cruzeiro Esporte Clube (logo).svg | -19.87 -43.97
Danubio FC | DAN | #ffffff #111111 | File:Escudo Danubio.svg | -34.84 -56.13
Dinamo Batumi | BAT | #0057b8 #ffffff | | 41.65 41.64
Dinamo Moscow | DYN | #0a4aa3 #ffffff | Dynamo Moscow | 55.79 37.56
Dinamo Zagreb | DZG | #0a4aa3 #ffffff | GNK Dinamo Zagreb | 45.82 16.02
Dynamo Kyiv | DYK | #ffffff #0057b8 | Dynamo Kyiv | 50.45 30.53
FC Luzern | LUZ | #0067b1 #ffffff | FC Luzern | 47.03 8.31
FC Sion | SIO | #ffffff #d50032 | FC Sion | 46.23 7.38
FC Zürich | FCZ | #ffffff #0057a8 | FC Zürich | 47.38 8.50
FK Lyn | LYN | #d50032 #ffffff | | 59.95 10.73
Fenerbahce | FB | #ffed00 #163962 | Fenerbahce | 40.99 29.04
Flamengo | FLA | #c8102e #111111 | File:Clube de Regatas do Flamengo logo.svg | -22.91 -43.23
GZ Evergrande | GZE | #d50032 #ffd200 | | 23.14 113.32
Galatasaray | GS | #a90432 #fdb912 | Galatasaray | 41.10 28.99
Independiente | IND | #e30613 #ffffff | File:Escudo del Club Atlético Independiente.svg | -34.67 -58.37
Internacional | INT | #d50032 #ffffff | File:Sport Club Internacional logo.svg | -30.07 -51.24
Jaguares | JAG | #f58220 #111111 | | 16.75 -93.12
KRC Genk | GNK | #0057b8 #ffffff | KRC Genk | 51.00 5.53
Leipzig | RBL | #ffffff #dd0741 | RB Leipzig | 51.35 12.35
Madureira-RJ | MAD | #ffd200 #1d5fae | File:Madureira Esporte Clube.svg | -22.87 -43.34
Nott'm Forest | NFO | #dd0000 #ffffff | Nottingham Forest | 52.94 -1.13
Orlando Pirates | ORL | #111111 #ffffff | | -26.24 27.93
Palmeiras | PAL | #006437 #ffffff | File:Palmeiras logo.svg | -23.53 -46.68
Panathinaikos | PAO | #007a3d #ffffff | Panathinaikos | 37.99 23.75
RB Salzburg | RBS | #ffffff #d50032 | Red Bull Salzburg | 47.82 13.00
RM Castilla | RMC | #ffffff #febe10 | Real Madrid | 40.48 -3.61
RSC Anderlecht | AND | #4d2a84 #ffffff | RSC Anderlecht | 50.83 4.30
Racing Club | RAC | #6cb4e4 #ffffff | File:Escudo de Racing Club (2014).svg | -34.67 -58.37
Rangers | RAN | #1b458f #ffffff | Rangers FC | 55.85 -4.31
River Plate | RIV | #ffffff #e30613 | File:Club Atlético River Plate logo.svg | -34.55 -58.45
Rubin Kazan | RUB | #8a1538 #00843d | Rubin Kazan | 55.82 49.16
SD Amorebieta | AMO | #0a4aa3 #ffffff | | 43.22 -2.73
SH SIPG | SIP | #d50032 #ffffff | | 31.18 121.44
Santos FC | SAN | #ffffff #111111 | File:Santos logo.svg | -23.95 -46.34
Shakhtar D. | SHD | #f58220 #111111 | Shakhtar Donetsk | 48.02 37.81
Spartak Moscow | SPM | #d50032 #ffffff | Spartak Moscow | 55.82 37.44
Sporting | SCP | #008057 #ffffff | Sporting CP | 38.76 -9.16
Standard Liège | STL | #d50032 #ffffff | Standard Liège | 50.61 5.54
São Paulo | SPF | #ffffff #d50032 | File:Brasao do Sao Paulo Futebol Clube.svg | -23.60 -46.72
Tokyo Verdy | VER | #00843d #ffd200 | | 35.66 139.53
Tours FC | TFC | #6cb4e4 #111111 | | 47.38 0.73
Vancouver | VAN | #ffffff #00245e | File:VAN Logo PRI FC RGB 2160x2160.png | 49.28 -123.11
Zenit S-Pb | ZEN | #0091d4 #ffffff | Zenit St. Petersburg | 59.97 30.22
# More outside clubs shown on maps
1.FC Magdeburg | FCM | #0057b8 #ffffff | | 52.13 11.67
AEK Athens | AEK | #ffd700 #111111 | AEK Athens | 38.04 23.74
AS Lyon-Duchère | ASD | #d50032 #ffd200 | | 45.79 4.80
ASEC Mimosas | ASE | #ffd700 #111111 | | 5.35 -3.98
Ajax Cape Town | ACT | #d50032 #ffffff | | -33.92 18.51
Al-Ahli (UAE) | AHL | #d50032 #ffffff | | 25.28 55.36
Al-Gharafa SC | GHA | #ffd700 #0057b8 | | 25.35 51.45
Al-Rayyan SC | RAY | #c8102e #111111 | | 25.33 51.34
América | AME | #ffe66d #0a2a6b | | 19.30 -99.15
Atl. Madrid B | ATM | #cb3524 #ffffff | Atlético de Madrid | 40.44 -3.60
Basaksehir | IBF | #f26522 #0b2a5b | Istanbul Basaksehir FK | 41.12 28.81
Besiktas | BJK | #111111 #ffffff | Besiktas JK | 41.04 28.99
Burgos CF | BUR | #ffffff #111111 | | 42.34 -3.68
CD Castellón | CAS | #ffffff #111111 | | 39.99 -0.04
Cannes | ASC | #d50032 #ffffff | | 43.55 6.96
Clermont FA | CF | #c8102e #1b3f8b | Clermont Foot 63 | 45.82 3.12
Dnipro | DNI | #0057b8 #ffffff | | 48.46 35.03
Exc. Mouscron | MOU | #d50032 #ffffff | | 50.74 3.21
FC Bayern U19 | FCB | #dc052d #0066b2 | Bayern Munich | 48.20 11.62
FC Gueugnon | FCG | #ffd700 #0057b8 | | 46.60 4.06
Grasshoppers | GCZ | #0057b8 #ffffff | Grasshopper Club Zurich | 47.40 8.49
LB Châteauroux | LBC | #d50032 #0a3a82 | | 46.81 1.72
Lib.-St.-Seurin | LSS | #6cb4e4 #ffffff | | 44.92 -0.24
Loko Moscow | LOK | #d50032 #00753b | Lokomotiv Moscow | 55.80 37.74
Los Angeles | LAG | #ffffff #00245d | | 33.86 -118.26
Louh.-Cuiseaux | LCU | #d50032 #ffd200 | | 46.63 5.22
Maccabi Haifa | MHA | #007a3d #ffffff | Maccabi Haifa | 32.78 34.97
Marília | MAC | #6cb4e4 #ffffff | | -22.21 -49.95
Miami | MIA | #f7b5cd #111111 | | 26.19 -80.16
New York City | NYC | #6cace4 #041e42 | | 40.83 -73.93
Plateau United | PLU | #0057b8 #ffffff | | 9.90 8.86
Servette FC | SER | #8a1538 #ffffff | Servette FC | 46.18 6.13
Sutjeska Niksic | SUT | #0057b8 #ffffff | | 42.77 18.95
Tigre | TIG | #0a3a82 #d50032 | | -34.45 -58.54
Tigres UANL | TIG | #fdb913 #0a4aa3 | | 25.72 -100.31
Toronto | TOR | #b81137 #455560 | | 43.63 -79.42
Trabzonspor | TS | #7b1e3a #5fb6e8 | Trabzonspor | 41.00 39.65
Boca Juniors II | BOC | #0a3a82 #ffd200 | File:Escudo del Club Atlético Boca Juniors 2012.svg | -34.64 -58.36
Bristol City | BRC | #e21c38 #ffffff | | 51.44 -2.62
Ituano | ITU | #d50032 #111111 | | -23.26 -47.30
Olymp. Lyon B | OL | #ffffff #14387f | Olympique Lyon | 45.77 4.98
Rochdale | ROC | #1d4f9c #111111 | | 53.62 -2.18
Sparta Prague | SPA | #8a1538 #ffffff | AC Sparta Prague | 50.10 14.42
"""


def table():
    rows = {}
    for line in TABLE.strip().splitlines():
        if line.startswith("#"):
            continue
        name, mono, colours, src, *loc = [c.strip() for c in line.split("|")]
        c1, c2 = colours.split()
        rows[name] = dict(mono=mono, c1=c1, c2=c2, src=src, loc=[float(v) for v in loc[0].split()] if loc else None)
    return rows


def needed(d):
    """Our clubs, plus outside clubs in the biggest deals of a season or the best graded deals."""
    deals, rows = d["deals"], []
    for y in range(d["first"], d["last"] + 1):
        rows += sorted((x for x in deals if x[6] == y and x[8] == 0), key=lambda x: -x[9])[:25]
    graded = sorted((x for x in deals if x[12]), key=lambda x: -x[12][1])
    for kind in (0, 1):
        rows += [x for x in graded if x[8] == kind][:40]
    return [c["name"] for c in d["clubs"]] + sorted({x[5] for x in rows if x[3] < 0 or x[4] < 0})


def cached(url, name, pause=0.2):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / name
    if not f.exists():
        f.write_bytes(get(url))
        time.sleep(pause)
    return f.read_bytes()


def repo_paths():
    """File name -> path of its newest version (logos/ is the current season)."""
    tree = json.loads(cached(f"https://api.github.com/repos/{REPO}/git/trees/HEAD?recursive=1", "tree.json"))["tree"]
    paths = [x["path"] for x in tree if x["path"].endswith(".png")]
    paths.sort(key=lambda p: "9" if p.startswith("logos/") else p.split("/")[1])
    newest = {p.split("/")[-1][:-4]: p for p in paths}
    return newest | {p.split("/")[1] + "/" + p.split("/")[-1][:-4]: p for p in paths if p.startswith("history/")}


def fetch(src, paths):
    if src.startswith("File:"):
        name = src[5:].replace(" ", "_")
        name = name[0].upper() + name[1:]
        h = hashlib.md5(name.encode()).hexdigest()
        q = urllib.parse.quote(name)
        base = "https://upload.wikimedia.org/wikipedia/commons"
        url = f"{base}/thumb/{h[0]}/{h[:2]}/{q}/330px-{q}" + (".png" if name.lower().endswith(".svg") else "")
        try:
            return cached(url, h + ".png", 1.5)
        except urllib.error.HTTPError as e:
            if e.code not in (400, 404):
                raise
        return cached(f"{base}/{h[0]}/{h[:2]}/{q}", h + ".png", 1.5)  # the original is smaller than the thumbnail
    p = paths[src]
    return cached(f"https://raw.githubusercontent.com/{REPO}/HEAD/" + urllib.parse.quote(p),
                  hashlib.md5(p.encode()).hexdigest() + ".png")


def save(raw, f):
    im = Image.open(io.BytesIO(raw)).convert("RGBA")
    im.putalpha(im.getchannel("A").point(lambda a: a if a > 24 else 0))  # drop faint halos
    im = im.crop(im.getchannel("A").getbbox())
    im.thumbnail((160, 160), Image.LANCZOS)
    im.quantize(256, method=Image.Quantize.FASTOCTREE).save(f, optimize=True)


def sheets(clubs):
    font = ImageFont.load_default(13)
    items, cols, w, h, per = list(clubs.items()), 10, 150, 140, 80
    for n in range(0, len(items), per):
        part = items[n:n + per]
        im = Image.new("RGB", (cols * w, -(-len(part) // cols) * h), "#c9ced6")
        dr = ImageDraw.Draw(im)
        for i, (s, c) in enumerate(part):
            x, y = i % cols * w, i // cols * h
            if c["crest"]:
                t = Image.open(OUT / f"{s}.png").convert("RGBA")
                t.thumbnail((84, 84))
                im.paste(t, (x + 6, y + 6), t)
            else:
                dr.text((x + 20, y + 40), "none", "#777777", font)
            dr.rectangle((x + 98, y + 8, x + 140, y + 42), c["c1"], "#888888")
            dr.rectangle((x + 98, y + 42, x + 140, y + 76), c["c2"], "#888888")
            dr.text((x + 100, y + 78), c["mono"], "#000000", font)
            dr.text((x + 6, y + 98), s[:22], "#000000", font)
        im.save(SHEETS / f"crests-{n // per + 1}.png")


def main():
    d = json.load(open(PUBLIC / "data.json", encoding="utf8"))
    rows, names = table(), needed(d)
    names += [n for n in rows if rows[n]["loc"] and n not in names]
    missing = [n for n in names if n not in rows]
    if missing:
        print("not in the table:", missing)
    if "check" in sys.argv:
        return
    where = {c["name"]: (c["lat"], c["lon"]) for c in d["clubs"]}
    paths, clubs = repo_paths(), {}
    OUT.mkdir(exist_ok=True)
    for name in names:
        if name not in rows:
            continue
        r, s = rows[name], slug(name)
        if r["src"]:
            save(fetch(r["src"], paths), OUT / f"{s}.png")
        else:
            (OUT / f"{s}.png").unlink(missing_ok=True)
        lat, lon = where.get(name) or r["loc"]
        clubs[s] = dict(name=name, crest=bool(r["src"]), c1=r["c1"], c2=r["c2"], mono=r["mono"], lat=lat, lon=lon)
    (PUBLIC / "clubs.json").write_text(json.dumps(clubs, ensure_ascii=False, separators=(",", ":")), encoding="utf8")
    sheets(clubs)
    print(len(clubs), "clubs,", sum(c["crest"] for c in clubs.values()), "with a crest")


if __name__ == "__main__":
    main()
