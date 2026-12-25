"""Couplers that lock by themselves: the facts, the unit sums and the checks.

Run from the project folder:   python3 work/helpers/lock-precedents/couplers.py
It writes couplers.csv next to this file and prints the sums the report leans on.
Takes under a second. Needs nothing but Python.

Every fact below was read on the page named beside it (opened 24 Dec 2026).
The PDF links open as files: read them with  pdftotext -enc UTF-8 -layout file.pdf out.txt
(without -enc UTF-8 the euro, degree and plus-minus signs drop out of the text).
Facts are kept in the unit the source uses. This script does every unit change.
Nothing here is a guess unless the word "guess" is beside it.
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))

# ---------------------------------------------------------------- sources (all opened)
D52 = "https://rail-research.europa.eu/wp-content/uploads/2025/06/FP5-TRANS4M-R_D5.2_Technical-Specifications-of-Wagon-and-Locomotive-DAC-up-to-Level-5_v2.pdf"
D53 = "https://rail-research.europa.eu/wp-content/uploads/2026/05/FP5-TRANS4M-R_D5.3-Validation_Test-Procedures_V3.0.pdf"
D32 = "https://rail-research.europa.eu/wp-content/uploads/2025/02/D3.2-Physical-reference-system-architecture-FDFT.pdf"
CBA = "https://rail-research.europa.eu/wp-content/uploads/2025/05/DAC-WEB-J-CNC-001-01_-_DAC_-_Cost_Benefit_Analysis.pdf"
VOITH = "https://d15nmabv5huvcn.cloudfront.net/asset/180128162393/document_po2vf5rbut525b7tfhcgungk2m"
VOITH_WEB = "https://insights.voith.com/en/digital-automatic-coupler-rail-freight/"
DELL_DAC = "https://www.dellner.com/wp-content/uploads/2022/08/DAC-Coupler_Leaflet_2023_ENG.pdf"
DELL_T10 = "https://www.dellner.com/?p=4327"
DELL_ADAPT = "https://www.dellner.com/products/adapters/universal-coupling-adapter"
DELL_ADAPT_LIST = "https://www.dellner.com/products/adapters"
DELL_COVER = "https://www.dellner.com/products/gaiters-and-covers-for-train-couplers/front-and-intermediate-covers"
WAB_T10 = "https://wabteccorp.com/Automatic-Couplers-Mainline-TSI-Latch-Type-10"
WAB_METRO = "https://wabteccorp.com/Automatic-Coupler-Metro-Module"
WAB_PARTS = "https://wabteccorp.com/coupler-parts-list"
WIKI_SCHAKU = "https://en.wikipedia.org/wiki/Scharfenberg_coupler"
WIKI_COUPLING = "https://en.wikipedia.org/wiki/Railway_coupling"
WIKI_JANNEY = "https://en.wikipedia.org/wiki/Janney_coupler"
TD04 = "https://www.mxvrail.com/wp-content/uploads/2023/01/TD04-021.pdf"
CFR = "https://www.law.cornell.edu/cfr/text/49/231.31"
UP = "https://www.up.com/ert/ssi.pdf"
PAT_4IN = "https://patents.google.com/patent/US3670901A/en"
PAT_4IN_B = "https://patents.google.com/patent/US3779397A/en"
PAT_13DEG = "https://patents.google.com/patent/US6148733"
PAT_KNUCKLE = "https://patents.google.com/patent/US6129227"
DLR_WEB = "https://www.dlr.de/en/fk/research-and-transfer/projects/global-projects/ngt-cargo"
DLR_NEWS = "https://www.dlr.de/en/latest/news/2017/20170413_ngt-cargo-what-freight-trains-of-the-future-will-look-like_21934"
DLR_PAPER = "https://elib.dlr.de/114675/1/Winter%2C%20Kr%C3%BCger%2C%20B%C3%B6hm%2C%20M%C3%B6nsters%2C%20Schumann%3B%202017_08_DeineBahn_Ein%20Betriebskonzept%20f%C3%BCr%20den%20internationalen%20G%C3%BCterverkehr.pdf"
RCG_WINTER = "https://www.railcargo.com/en/blog/article/always-keep-your-cool-the-dac-put-to-the-winter-test"
RCG_CHAMBER = "https://www.railcargo.com/en/blog/article/the-dac-test-marathon"
RCG_MAKERS = "https://www.railcargo.com/en/blog/article/these-manufacturers-are-on-board-of-the-oebb-demo-train"
RG_WINTER = "https://www.railwaygazette.com/freight/thoroughly-positive-results-from-digital-automatic-coupler-testing-in-winter-conditions/70561.article"
RG_ADAPTER = "https://www.railwaygazette.com/innotrans/2014/07/10/lightweight-rolling-stock-components/"
RSSB = "https://www.rssb.co.uk/research-catalogue/CatalogueItem/T958"
RAILTARGET = "https://www.railtarget.eu/technologies-and-infrastructure/dac-in-eu-rail-freight-costs-dac-implementation-eu-rail-freight-standards-costs-interoperability-criticism-standards-lag-interop-doubts-11007.html"
UNIFE = "https://www.unife.org/wp-content/uploads/2026/05/UNIFE-Position-Paper-Locomotives-fitted-with-DAC-April-2026.pdf"
DBESG = "https://dbesg.deutschebahn.com/esg/case-studies/coupler_adapter_hitachi-8930848"

# Pages that would NOT open, so nothing from them is used:
NOT_OPENED = [
    "cs.trains.com 'No More Than Four' (site not found)",
    "railroads.dot.gov coupling test reports (403)",
    "powerrailaustralia.com.au coupler catalog with whole-coupler weights (404)",
    "railwayage.com 'Mechanical focus: couplers' (403)",
    "scbist.com Voith adapter press release and adapter sheet (403)",
    "dlr.de ProCo project page (401)",
    "EN 16019 (Type 10) and EN 15020 (rescue coupler) standards (for sale only)",
]

# ---------------------------------------------------------------- unit changes
LBF_PER_KN = 224.8089431      # exact to 10 figures: 1 kN = 1000 N / 4.4482216152605 N per lbf
LB_PER_KG = 2.2046226218
MM_PER_IN = 25.4
MPH_PER_KMH = 0.6213711922
FT_PER_M = 3.280839895


def kn(x):
    return f"{x:,.0f} kN ({x * LBF_PER_KN:,.0f} lbf)"


def lbf(x):
    return f"{x:,.0f} lbf ({x / LBF_PER_KN:,.0f} kN)"


def mm(x):
    return f"{x:,.0f} mm ({x / MM_PER_IN:.{2 if x < 10 else 1}f} in)"


def inch(x):
    return f"{x:g} in ({x * MM_PER_IN:.{1 if x < 1 else 0}f} mm)"


def kg(x):
    return f"{x:,.0f} kg ({x * LB_PER_KG:,.0f} lb)"


def lb(x):
    return f"{x:g} lb ({x / LB_PER_KG:.0f} kg)"


def kmh(x):
    return f"{x:g} km/h ({x * MPH_PER_KMH:.2g} mph)"


def mph(x):
    return f"{x:g} mph ({x / MPH_PER_KMH:.1f} km/h)"


def degc(x):
    return f"{x:g} C ({x * 9 / 5 + 32:.0f} F)"


def newton(x):
    return f"{x:g} N ({x * LBF_PER_KN / 1000:.0f} lbf)"


def metre(x):
    return f"{x:g} m ({x * FT_PER_M:.0f} ft)"


# ---------------------------------------------------------------- the facts, as numbers
# Europe's freight coupler, called DAC (digital automatic coupling): the EU spec and test plan
DAC_PULL_KN = 1000        # no lasting bend. D5.2 sec 6.1
DAC_BREAK_KN = 1500       # planned break point, +15% / -10%. D5.2 sec 6.1
DAC_WORK_KN = 850         # force in daily use must not pass this (still "to be confirmed"). D5.2 sec 6.1
DAC_PUSH_KN = 2000        # no lasting bend. D5.2 sec 6.1
DAC_KG_TARGET, DAC_KG_MAX = 380, 480          # per end, with draft gear and electric head. D5.2 sec 6.1
DAC_SIDE_MM, DAC_HEIGHT_MM = 220, 125         # finds its center this far off. D5.2 sec 6.2.1, D5.3 table 1
DAC_SWING_DEG, DAC_TILT_DEG = 17, 6           # D5.2 sec 6.5, D5.3 table 2
DAC_MIN_KMH, DAC_NORMAL_KMH, DAC_MAX_KMH, DAC_CURVE_KMH = 0.6, 6, 12, 5   # D5.2 sec 6.2.1
DAC_AUTO_CURVE_M = 150    # couples by itself down to this curve radius. D5.2 sec 6.2.1
DAC_RELEASE_S = 3         # motor turns the lock open within this. D5.2 sec 6.2.1, D5.3 sec 6.2.1.7
DAC_HAND_N, DAC_EMERGENCY_N = 150, 400        # D5.2 sec 6.2.5
DAC_ICE_TEST_C, DAC_ICE_MM = -25, 3           # D5.3 sec 6.1.4
DAC_WAGON_W, DAC_TRAIN_VA = 50, 3500          # D3.2 sec 5.4.3.3 and 5.5.3.10
DAC_MOTOR_V, DAC_MOTOR_A, DAC_MOTOR_S = 48, 10, 6    # D3.2 sec 5.4.3.9
DAC_EUR_COUPLER, DAC_EUR_FIT_LOW, DAC_EUR_FIT_HIGH, DAC_EUR_PAPER = 5000, 390, 2000, 200   # EU cost study sec 7.1
# Voith CargoFlex data sheet VT2478 (2024-02)
CF_KG, CF_FIX_KG, CF_EHEAD_KG = 410, 55, 20
CF_SIDE_PLUS_MM, CF_SIDE_MINUS_MM, CF_HEIGHT_MM = 275, 370, 140
CF_MIN_CURVE_M = 75
# American coupler
US_KNUCKLE_LBF, US_KNUCKLE_SET_LBF, US_BODY_LBF = 650000, 400000, 900000    # TTCI digest TD-04-021; Wikipedia
US_SIDE_BOTH_OPEN_IN = 4      # patent US3670901
US_LOW_IN, US_HIGH_IN = 31.5, 34.5    # 49 CFR 231.31
US_MAX_MPH, US_REMOTE_MPH = 4, 2      # Union Pacific rule 7.4 and 7.4.1
# Rescue adapters
ADAPT_VOITH_KG = 23           # Railway Gazette 2014
ADAPT_DELLNER_KN = 300        # Dellner universal adapter, pull and push
HYBRID_HAND_KG = 25           # D5.2 sec 8.1
HYBRID_LOCO_TONNES = 2        # two hybrid couplers plus electrics on one locomotive. UNIFE April 2026
# Scharfenberg rule of thumb: heads good for 1,000 kN pull, trains kept under 1,000 tonnes (Wikipedia, Railway coupling)
SCHAKU_HEAD_KN, SCHAKU_TRAIN_T = 1000, 1000

F = ["used_on", "size", "weight", "pull", "push", "finds_center_sideways", "finds_center_height",
     "swing_and_tilt", "join_speed_slowest", "join_speed_fastest", "how_it_lets_go", "ice_and_snow",
     "electricity_and_data", "price", "notes"]

ROWS = [
    {"coupler": "Scharfenberg Type 10 (mainline passenger trains)", "kind": "coupler",
     "used_on": ("Europe's fast and regional passenger trains, such as the TGV and ICE", [WIKI_SCHAKU]),
     "size": (f"A whole crash-rated unit with a Type 10 head (Wabtec, for Indian coaches) is {mm(1690)} long", [WAB_METRO]),
     "weight": (f"{kg(475)} for that whole unit: head, spring pack and crash tube", [WAB_METRO]),
     "pull": (f"up to {kn(1000)}", [WAB_T10, DELL_T10]),
     "push": (f"up to {kn(1500)}", [WAB_T10, DELL_T10]),
     "finds_center_sideways": (f"{mm(220)} each side: the 'type 10 gathering range' in the EU freight test plan", [D53]),
     "finds_center_height": (f"{mm(125)} up or down, same test plan", [D53]),
     "swing_and_tilt": ("12 degrees sideways and 6 degrees up and down in the Wabtec unit (so its text says; its table lists the two the other way round)", [WAB_METRO]),
     "join_speed_fastest": (f"under {kmh(3)} on the last approach when two passenger trains join", [WIKI_SCHAKU]),
     "how_it_lets_go": ("Same latch as the EU freight head, whose shape comes from the Type 10 standard: a hook plate is turned back against its spring", [D52]),
     "ice_and_snow": (f"Sold with a heater 'for rough winter conditions'; rated {degc(-40)} to {degc(70)}. Dellner sells covers to keep snow and ice off the head. In Britain a 2011 industry project wrote winter guidance after 'a spate of failures' of automatic couplers in ice and snow (the page does not name the coupler types)", [WAB_T10, DELL_COVER, RSSB]),
     "electricity_and_data": ("An electric head on top of the lock joins by itself; Dellner's carries 100 Mbit Ethernet, Wabtec offers gigabit. Air pipes join too", [DELL_T10, WAB_T10]),
     "notes": ("Designed in 1903 by Karl Scharfenberg. Wikipedia puts trains that use it under 1,000 tonnes", [WIKI_SCHAKU, WIKI_COUPLING])},

    {"coupler": "Scharfenberg Type 330 (metro and light rail)", "kind": "coupler",
     "used_on": ("Metros, light rail and people movers, for example Milan, Hong Kong and Miami", [WAB_METRO]),
     "pull": (f"up to {kn(850)}", [WAB_METRO]),
     "push": (f"up to {kn(1250)}", [WAB_METRO]),
     "ice_and_snow": (f"rated {degc(-40)} to {degc(70)}", [WAB_METRO]),
     "electricity_and_data": ("Electric head that can sit in several places; air pipes join by themselves", [WAB_METRO])},

    {"coupler": "Europe's digital automatic coupling for freight (DAC): the EU spec", "kind": "coupler",
     "used_on": ("European freight wagons and locomotives; the head is the Scharfenberg Type 10 latch shape", [D52, WIKI_COUPLING]),
     "size": (f"Pivot to face {mm(1000)}; face {mm(620)} ahead of the end beam; top no more than {mm(200)} above its center; center {mm(940)} to {mm(1065)} above the rail", [D52, D53]),
     "weight": (f"target {kg(DAC_KG_TARGET)}, most {kg(DAC_KG_MAX)} per end, with spring pack, support and electric head", [D52]),
     "pull": (f"{kn(DAC_PULL_KN)} with no lasting bend; planned break point at {kn(DAC_BREAK_KN)} (+15%, -10%); daily use not above {kn(DAC_WORK_KN)}", [D52]),
     "push": (f"{kn(DAC_PUSH_KN)} with no lasting bend", [D52]),
     "finds_center_sideways": (f"at least {mm(DAC_SIDE_MM)} each side", [D52, D53]),
     "finds_center_height": (f"{mm(DAC_HEIGHT_MM)} height mismatch on straight track", [D52, D53]),
     "swing_and_tilt": (f"Swings at least {DAC_SWING_DEG} degrees sideways and {DAC_TILT_DEG} degrees up and down, and comes back to within 2 degrees of center by itself", [D52, D53]),
     "join_speed_slowest": (kmh(DAC_MIN_KMH), [D52]),
     "join_speed_fastest": (f"{kmh(DAC_MAX_KMH)} at most; {kmh(DAC_NORMAL_KMH)} in normal work; {kmh(DAC_CURVE_KMH)} on curves", [D52]),
     "how_it_lets_go": (f"Both hook plates turn open: by a 48 V DC motor within {DAC_RELEASE_S} s, or by hand from the side of the wagon with {newton(DAC_HAND_N)} or less ({newton(DAC_EMERGENCY_N)} for a one-time emergency). Works best with no pull on it: more pull takes more force, by design", [D52, D53]),
     "ice_and_snow": (f"Must work in snow and ice. Type test: join and let go at {degc(DAC_ICE_TEST_C)} with a {mm(DAC_ICE_MM)} ice layer on top and front, no hand help. Austrian field trial, Jan-Feb 2026: down to {degc(-15)}, 20 cm ({200 / MM_PER_IN:.1f} in) of fresh snow, freezing rain, then parked 10 days: 'thoroughly positive', no failure reported. Cold-room runs to {degc(-25)} with powder snow, wet snow and ice: results not published", [D53, RCG_WINTER, RG_WINTER, RCG_CHAMBER]),
     "electricity_and_data": (f"Air, power and data lines join by themselves when the lock closes. Power line is 400 V AC, but each wagon may draw only {DAC_WAGON_W} W and the locomotive feeds at least {DAC_TRAIN_VA:,} VA for the whole train. The release motor gets {DAC_MOTOR_V} V DC at {DAC_MOTOR_A} A for {DAC_MOTOR_S} s from the wagon's own battery. Data: single-pair Ethernet, 10 Mbit/s. Contacts under 2 milliohm; sealing grade IP55 joined, IP54 apart", [D32, D53, VOITH_WEB]),
     "price": (f"EU cost study (Dec 2023): {DAC_EUR_COUPLER:,} euro per wagon coupler, two per wagon, plus {DAC_EUR_FIT_LOW} to {DAC_EUR_FIT_HIGH:,} euro each to fit and {DAC_EUR_PAPER} euro of paperwork. Trade press (Aug 2025): 27,500 euro per wagon for the 'basic package', and talk of 40,000 to 45,000 euro all-in", [CBA, RAILTARGET]),
     "notes": (f"Joining by itself is promised only on straight track and curves of {metre(DAC_AUTO_CURVE_M)} radius or wider; on tighter curves a person may have to aim the head (up to 6 degrees, {newton(400)}). Spring pack: {mm(110)} push stroke, {mm(40)} to {mm(70)} pull stroke, soaks up 75 kJ in push. Built for 30 years at 3 joins a day", [D52, D53])},

    {"coupler": "Voith CargoFlex (a DAC you can buy; Scharfenberg head)", "kind": "coupler",
     "used_on": ("In paid service since 2019; about 230 freight cars and 25 locomotives in Switzerland", [VOITH_WEB]),
     "size": (f"Pivot to face {mm(1000)}; brake pipe 1 1/4 in", [VOITH]),
     "weight": (f"about {kg(CF_KG)} coupler + {kg(CF_FIX_KG)} fixings + {kg(CF_EHEAD_KG)} electric head = {kg(CF_KG + CF_FIX_KG + CF_EHEAD_KG)} per end", [VOITH]),
     "pull": (f"{kn(1000)} with no lasting bend; breaks above {kn(1500)}", [VOITH]),
     "push": (f"{kn(2000)} with no lasting bend", [VOITH]),
     "finds_center_sideways": (f"{mm(CF_SIDE_PLUS_MM)} one way, {mm(CF_SIDE_MINUS_MM)} the other", [VOITH]),
     "finds_center_height": (f"{mm(CF_HEIGHT_MM)} up or down", [VOITH]),
     "swing_and_tilt": (f"Swings 17 degrees sideways (12 once pushed in past {mm(50)}) and 6 degrees up and down; runs through curves down to {metre(CF_MIN_CURVE_M)} radius", [VOITH]),
     "join_speed_slowest": (kmh(0.6), [VOITH]),
     "join_speed_fastest": (f"up to {kmh(12)}", [VOITH]),
     "how_it_lets_go": ("By hand from the side of the wagon; motor release is an option", [VOITH]),
     "ice_and_snow": (f"Rated {degc(-40)} to {degc(45)}. The maker says it 'worked perfectly' at {degc(-40)} and in half a meter ({500 / MM_PER_IN:.0f} in) of fresh snow after changes to the front of the head. That is the maker's word; no test report found", [VOITH, VOITH_WEB]),
     "electricity_and_data": ("Optional electric head: a 400 V AC power line and a data line", [VOITH]),
     "notes": (f"Soaks up 75 kJ per bump; {mm(120)} push stroke, {mm(60)} pull stroke. Pull and push go through separate paths with no screw joint in them", [VOITH])},

    {"coupler": "Dellner DAC (a DAC you can buy; latch head)", "kind": "coupler",
     "used_on": ("On Austria's 2026 test train with Voith, Knorr-Bremse and Wabtec heads: 44 couplers in all", [RCG_MAKERS]),
     "push": (f"{kn(2000)} with no lasting bend", [DELL_DAC]),
     "finds_center_sideways": (f"{mm(275)} one way, {mm(370)} the other", [DELL_DAC]),
     "join_speed_slowest": (kmh(0.5), [DELL_DAC]),
     "join_speed_fastest": (f"under {kmh(6)} is advised", [DELL_DAC]),
     "how_it_lets_go": ("By hand; by motor at the top automation level. Options: a lock on the hand release against vandals, front covers, a hand release fixed to the wagon", [DELL_DAC]),
     "ice_and_snow": (f"rated {degc(-25)} to {degc(70)}", [DELL_DAC]),
     "electricity_and_data": ("Electric head is an option", [DELL_DAC]),
     "notes": ("The leaflet's text layer drops the digit 1 (pull reads '000 kN'), so any cell that needs that digit is left blank", [DELL_DAC])},

    {"coupler": "NGT CARGO coupler (DLR, Germany; a design study)", "kind": "coupler",
     "used_on": ("A planned freight train of single wagons that drive themselves: up to 50 wagons and 2 end cars", [DLR_PAPER]),
     "how_it_lets_go": ("The train splits while rolling slowly over new switches that can be thrown between two wagons; each wagon then drives itself to its track. DLR says trains form and split 'fully automatically' with no shunting engine. How the lock itself opens is not published", [DLR_PAPER, DLR_WEB]),
     "electricity_and_data": ("DLR's own pages disagree. The 2017 paper: a 'claw center coupler' joins wagons by force only; no air pipe and no cables, because each wagon has its own power, and the train's data link is radio. The project web page: the couplings also pass energy and data", [DLR_PAPER, DLR_WEB]),
     "notes": ("No size, weight, strength or speed is published. The 2017 paper also rules out sea containers and bulk goods for this train", [DLR_PAPER])},

    {"coupler": "American freight coupler (AAR Type E and F knuckle)", "kind": "coupler",
     "used_on": ("North American freight cars and locomotives", [WIKI_JANNEY]),
     "size": (f"Center {inch(US_LOW_IN)} to {inch(US_HIGH_IN)} above the rail by law; knuckle {inch(11)} from top to bottom; shank {inch(21.5)} long on the common E60 body", [CFR, WIKI_JANNEY, WAB_PARTS]),
     "weight": (f"Knuckle (the swinging jaw) alone: {lb(78)} to {lb(88)}. Whole coupler: not found on a page that opens", [PAT_KNUCKLE]),
     "pull": (f"Knuckle must survive {lbf(US_KNUCKLE_LBF)} and stretch no more than {inch(0.03)} for good at {lbf(US_KNUCKLE_SET_LBF)}; coupler body {lbf(US_BODY_LBF)}. The knuckle is the planned weak link: it 'acts like a fuse'", [TD04, WIKI_JANNEY]),
     "finds_center_sideways": (f"{inch(US_SIDE_BOTH_OPEN_IN)} between centers with both knuckles open; about {inch(1.75)} with one open (the patent scan is hard to read at that number)", [PAT_4IN, PAT_4IN_B]),
     "finds_center_height": (f"By law every coupler center sits in one {US_HIGH_IN - US_LOW_IN:g} in band, {US_LOW_IN} to {US_HIGH_IN} in above the rail. The head's own reach up and down was not found", [CFR]),
     "swing_and_tilt": ("Shank swings 13 degrees to either side", [PAT_13DEG]),
     "join_speed_fastest": (f"{mph(US_MAX_MPH)} by Union Pacific rule 7.4; {mph(US_REMOTE_MPH)} when run by remote control", [UP]),
     "how_it_lets_go": ("A lever at the side of the car lifts the lock pin, so nobody steps in to uncouple. Pull holds the pin, so the crew first pushes the cars together, lifts the pin, then pulls apart. To couple, a knuckle must be open, and a coupler that sits off center is pushed over by hand", [WIKI_JANNEY, PAT_13DEG]),
     "electricity_and_data": ("None. After coupling a person steps between the cars to join the air hoses (and power cables on passenger cars)", [WIKI_JANNEY]),
     "notes": ("The passenger version (Type H 'tightlock') takes out the slack", [WIKI_JANNEY])},

    {"coupler": "Rescue adapter: Voith carbon-fiber adapter coupler", "kind": "adapter",
     "weight": (f"{kg(ADAPT_VOITH_KG)}; one person can carry and fit it", [RG_ADAPTER])},

    {"coupler": "Rescue adapter: Dellner universal coupling adapter", "kind": "adapter",
     "used_on": ("Towing and emergencies between vehicles whose couplers differ in type or height. Dellner lists adapters for Type 10, 12, 35, 330, BSI, Tightlock (American passenger) and SA3 (Russian) heads", [DELL_ADAPT, DELL_ADAPT_LIST]),
     "pull": (kn(ADAPT_DELLNER_KN), [DELL_ADAPT]),
     "push": (kn(ADAPT_DELLNER_KN), [DELL_ADAPT]),
     "electricity_and_data": ("None named; air pipe joints are an option", [DELL_ADAPT])},

    {"coupler": "Rescue adapter built into the locomotive: EU hybrid coupler (DAC plus the old hook)", "kind": "adapter",
     "used_on": ("Locomotives that must pull both new-coupler and old hook-and-chain wagons. One coupler, two set positions", [D52]),
     "weight": (f"About 1 tonne ({1000 * LB_PER_KG:,.0f} lb) per end: two of them with their electrics add about {HYBRID_LOCO_TONNES} tonnes to a locomotive. Any loose part a person handles: {kg(HYBRID_HAND_KG)} at most", [UNIFE, D52]),
     "pull": (f"New side as the wagon coupler; old-hook side in the {kn(1500)} class", [D52]),
     "join_speed_slowest": (kmh(0.6), [D52]),
     "join_speed_fastest": (f"{kmh(3)} for a smooth join; {kmh(5)} often; {kmh(7)} is the accident case", [D52]),
     "how_it_lets_go": (f"Changing from one position to the other by hand must take {newton(250)} or less, for example with a crank. In old-hook mode the air and cables are joined by hand", [D52]),
     "price": ("30,000 euro per locomotive (trade press). The EU cost study used 10,000 euro per locomotive coupler plus 20,000 to 40,000 euro per locomotive to fit", [RAILTARGET, CBA])},

    {"coupler": "Rescue adapter: American-type knuckle to Dellner head (Britain, Class 66/67 locomotive to Class 385 train)", "kind": "adapter",
     "used_on": ("Lets a freight locomotive haul a new electric train. It also needed a separate box to link the brakes", [DBESG]),
     "notes": ("No weight or load is published", [DBESG])},
]


def write_csv(path):
    header = ["coupler", "kind"]
    for f in F:
        header += [f, f + "_link"]
    filled = linked = blank = 0
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        for r in ROWS:
            out = [r["coupler"], r["kind"]]
            for f in F:
                if f in r:
                    text, links = r[f]
                    assert text.strip(), (r["coupler"], f)
                    assert links and all(u.startswith("https://") for u in links), (r["coupler"], f)
                    assert text.isascii(), (r["coupler"], f)
                    out += [text, " | ".join(links)]
                    filled += 1
                    linked += 1
                else:
                    out += ["", ""]
                    blank += 1
            w.writerow(out)
    return filled, linked, blank


def check_csv(path):
    """Read the finished file back: count filled cells, cells with a link, and blanks."""
    filled = linked = blank = stray = 0
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        for f in F:
            text, link = r[f].strip(), r[f + "_link"].strip()
            if text:
                filled += 1
                linked += all(u.startswith("https://") for u in link.split(" | ")) and bool(link)
            else:
                blank += 1
                stray += bool(link)
    return len(rows), filled, linked, blank, stray


def main():
    write_csv(os.path.join(HERE, "couplers.csv"))
    n_rows, filled, linked, blank, stray = check_csv(os.path.join(HERE, "couplers.csv"))
    assert n_rows == len(ROWS) and filled == linked and stray == 0
    n_c = sum(r["kind"] == "coupler" for r in ROWS)
    n_a = sum(r["kind"] == "adapter" for r in ROWS)
    print(f"CSV      couplers.csv: {n_c} couplers and {n_a} rescue adapters, one row each")
    print(f"CHECK    links: {filled} filled cells, {linked} with a link, {filled - linked} without; {blank} left blank (nothing found)")
    for r in ROWS:
        missing = [f for f in F if f not in r]
        print(f"  blank {len(missing):2d} in '{r['coupler']}': {', '.join(missing) or 'none'}")

    # ---- our side of the sums, from the shared sheet and the lock engineer's first cut
    with open(os.path.join(ROOT, "spec", "numbers.json"), encoding="utf-8") as fh:
        spec = json.load(fh)
    need_lb = spec["lock_strength_lb"]["value"]              # 50,000 lb target
    no_bend_lb, no_break_lb = 2 * need_lb, 3 * need_lb        # lock engineer: 100,000 no bend, 150,000 no break
    lock_s = spec["targets"]["lock_s"]["value"]              # 3 s
    onboard_kw = spec["onboard_kw"]["value"]                 # 5 kW
    alt_kw = spec["alternator_kw"]["value"]                  # 132 kW
    car_goal_lb = spec["targets"]["car_max_lb"]["value"]     # 38,000 lb
    swing_out_in, meet_deg, curve_ft = 7.0, 8.0, 300.0        # lock engineer's brief: tight factory curve
    join_mph = 1.0                                           # target: join at 1 mph or less
    lock_guess_lb = 450                                      # lock engineer's first cut, lb per end (a guess)
    tow_lb, nobrake_lb = 10700, 16700                        # lock engineer's brief: worst loads found so far
    cold_f = -20.0                                           # "20 below", taken as Fahrenheit

    print("\nSTRENGTH (our lock: %s lb to hold, %s no bend, %s no break)" % (f"{need_lb:,}", f"{no_bend_lb:,}", f"{no_break_lb:,}"))
    dac_pull_lb = DAC_PULL_KN * LBF_PER_KN
    print(f"  EU freight coupler, no bend:  {dac_pull_lb:,.0f} lbf = {dac_pull_lb / need_lb:.1f} x our hold load, {dac_pull_lb / no_bend_lb:.2f} x our no-bend load")
    print(f"  EU planned break point:       {DAC_BREAK_KN * LBF_PER_KN:,.0f} lbf = {DAC_BREAK_KN * LBF_PER_KN / no_break_lb:.2f} x our no-break load")
    print(f"  EU break point is {DAC_BREAK_KN / DAC_PULL_KN:g} x the EU no-bend load; the American jaw's no-stretch load is {US_KNUCKLE_SET_LBF / US_KNUCKLE_LBF:.2f} of its must-hold load")
    print(f"  American knuckle, must hold:  {US_KNUCKLE_LBF:,} lbf = {US_KNUCKLE_LBF / need_lb:.0f} x our hold load")
    a_lb = ADAPT_DELLNER_KN * LBF_PER_KN
    print(f"  Rescue adapter, 300 kN class: {a_lb:,.0f} lbf = {a_lb / need_lb:.2f} x our hold load, {a_lb / nobrake_lb:.1f} x the no-brakes stop, {a_lb / tow_lb:.1f} x the three-dead-cars tow")

    full_lb = spec["car_lb"]["value"] + spec["box_full_lb"]["value"]     # one full car
    string_t = spec["string_cars"]["value"] * full_lb / LB_PER_KG / 1000   # longest string, tonnes
    per_t = SCHAKU_HEAD_KN / SCHAKU_TRAIN_T                               # kN of no-bend pull per tonne of train
    print(f"  Rough cross-check (a guess): {spec['string_cars']['value']} full cars = {string_t:,.0f} tonnes. At {per_t:g} kN per tonne that wants {string_t * per_t:,.0f} kN = {string_t * per_t * LBF_PER_KN:,.0f} lbf with no bend; the plan says {no_bend_lb:,}")
    m_kg, v = full_lb / LB_PER_KG, join_mph * 0.44704
    bump_kj = 0.5 * (m_kg / 2) * v * v / 1000                             # two equal cars: half the mass counts
    print(f"  Bump: two full cars ({full_lb:,} lb each) closing at {join_mph:g} mph must lose {bump_kj:.1f} kJ. The EU spring pack soaks up 75 kJ in {110 / MM_PER_IN:.1f} in = {75 / bump_kj:.0f} x that")

    print("\nWEIGHT per end")
    cf = CF_KG + CF_FIX_KG + CF_EHEAD_KG
    print(f"  EU spec: {DAC_KG_TARGET * LB_PER_KG:,.0f} to {DAC_KG_MAX * LB_PER_KG:,.0f} lb. Voith CargoFlex all in: {cf} kg = {cf * LB_PER_KG:,.0f} lb")
    print(f"  Two CargoFlex-size locks on one car: {2 * cf * LB_PER_KG:,.0f} lb = {100 * 2 * cf * LB_PER_KG / car_goal_lb:.1f}% of the {car_goal_lb:,} lb car goal")
    ratio = (no_bend_lb / LBF_PER_KN) / DAC_PULL_KN
    print(f"  Our no-bend load is {ratio:.3f} of theirs. Scaled by strength alone (a guess): {DAC_KG_TARGET * ratio * LB_PER_KG:,.0f} to {cf * ratio * LB_PER_KG:,.0f} lb per end; the lock engineer's first cut is {lock_guess_lb} lb")

    print(f"\nFINDING CENTER (our cars swing out {swing_out_in:g} in and meet at {meet_deg:g} degrees on a {curve_ft:g} ft curve)")
    for name, reach_mm in [("EU spec, least", DAC_SIDE_MM), ("Voith CargoFlex, weak side", CF_SIDE_PLUS_MM), ("American, both knuckles open", US_SIDE_BOTH_OPEN_IN * MM_PER_IN)]:
        reach = reach_mm / MM_PER_IN
        print(f"  {name:28s} {reach:5.1f} in sideways: {'covers' if reach >= swing_out_in else 'DOES NOT cover'} {swing_out_in:g} in ({reach - swing_out_in:+.1f} in)")
    print(f"  Swing {DAC_SWING_DEG} degrees covers the {meet_deg:g} degree meeting angle: {DAC_SWING_DEG >= meet_deg}")
    print(f"  EU joins by itself down to a {DAC_AUTO_CURVE_M} m = {DAC_AUTO_CURVE_M * FT_PER_M:.0f} ft curve. Ours is {curve_ft:g} ft = {curve_ft / FT_PER_M:.0f} m: tighter, so outside what Europe promises")
    print(f"  Height: EU {DAC_HEIGHT_MM / MM_PER_IN:.1f} in; American couplers all sit in a {US_HIGH_IN - US_LOW_IN:g} in band")

    print(f"\nJOINING SPEED (ours: {join_mph:g} mph or less = {join_mph / MPH_PER_KMH:.2f} km/h, locked in {lock_s} s)")
    print(f"  EU spring latch is promised to snap shut only from {DAC_MIN_KMH} km/h = {DAC_MIN_KMH * MPH_PER_KMH:.2f} mph up, which leaves {DAC_MIN_KMH * MPH_PER_KMH:.2f} to {join_mph:g} mph on our line")
    print(f"  EU top speed {DAC_MAX_KMH} km/h = {DAC_MAX_KMH * MPH_PER_KMH:.1f} mph; American rule {US_MAX_MPH} mph = {US_MAX_MPH / MPH_PER_KMH:.1f} km/h")
    print(f"  EU release motor: {DAC_MOTOR_V} V x {DAC_MOTOR_A} A = {DAC_MOTOR_V * DAC_MOTOR_A} W for {DAC_MOTOR_S} s = {DAC_MOTOR_V * DAC_MOTOR_A * DAC_MOTOR_S / 1000:.2f} kJ; lock open within {DAC_RELEASE_S} s")
    print(f"  Hand release {DAC_HAND_N} N = {DAC_HAND_N * LBF_PER_KN / 1000:.0f} lbf; emergency {DAC_EMERGENCY_N} N = {DAC_EMERGENCY_N * LBF_PER_KN / 1000:.0f} lbf")

    print("\nCOLD")
    cold_c = (cold_f - 32) * 5 / 9
    print(f"  {cold_f:g} F = {cold_c:.1f} C. The EU type test is at {DAC_ICE_TEST_C} C = {DAC_ICE_TEST_C * 9 / 5 + 32:.0f} F with {DAC_ICE_MM} mm = {DAC_ICE_MM / MM_PER_IN:.2f} in of ice: {DAC_ICE_TEST_C - cold_c:.1f} C warmer than our goal, and ice, not packed snow")
    print("  Voith and Wabtec rate their heads to -40 C = -40 F, which is colder than our goal")

    print("\nELECTRICITY THROUGH THE COUPLER")
    print(f"  EU power line: {DAC_WAGON_W} W per wagon. Our car's computers and sensors alone take {onboard_kw} kW = {onboard_kw * 1000 / DAC_WAGON_W:.0f} x that")
    print(f"  EU whole-train feed: {DAC_TRAIN_VA / 1000} kVA. One of our alternators is {alt_kw} kW = {alt_kw * 1000 / DAC_TRAIN_VA:.0f} x that")
    print(f"  To pass {alt_kw} kW at our 800 V takes {alt_kw * 1000 / 800:.0f} A; the EU line at 400 V three-phase carries {DAC_TRAIN_VA / (3 ** 0.5 * 400):.1f} A")

    print("\nPRICE (EU cost study, euro)")
    low = 2 * DAC_EUR_COUPLER + 2 * DAC_EUR_FIT_LOW + DAC_EUR_PAPER
    high = 2 * DAC_EUR_COUPLER + 2 * DAC_EUR_FIT_HIGH + DAC_EUR_PAPER
    print(f"  Two couplers, fitted, per wagon: {low:,} (easy fit) to {high:,} (hard fit). Trade press: 27,500 and up to 45,000")

    print("\nRESCUE ADAPTERS")
    print(f"  Carried by one person: {ADAPT_VOITH_KG} kg = {ADAPT_VOITH_KG * LB_PER_KG:.0f} lb (Voith carbon fiber). EU limit for a hand-held part: {HYBRID_HAND_KG} kg = {HYBRID_HAND_KG * LB_PER_KG:.0f} lb")
    print(f"  Built into the locomotive: about {HYBRID_LOCO_TONNES / 2:g} tonne = {HYBRID_LOCO_TONNES / 2 * 1000 * LB_PER_KG:,.0f} lb per end")

    print("\nPAGES THAT WOULD NOT OPEN (nothing used from them)")
    for s in NOT_OPENED:
        print("  " + s)


if __name__ == "__main__":
    main()
