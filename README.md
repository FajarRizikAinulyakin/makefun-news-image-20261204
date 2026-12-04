# Front Page: Friday 4 December 2026

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/FajarRizikAinulyakin/makefun-news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/FajarRizikAinulyakin/makefun-news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A one-image front page summing up the world news of **Friday 4 December 2026**,
drawn by a deterministic, standard-library-only Python program. No network, no
clock, no randomness: the same program always produces the same image, byte
for byte.

![Front Page: Friday 4 December 2026](entry.png)

## The day's news

- **Kyiv mourns its dead (lead).** Friday 4 December is a day of mourning in
  the Ukrainian capital after three days of Russian strikes: at least 25
  people killed across Ukraine on Wednesday, 10 of them in Kyiv, where a drone
  blast damaged the German embassy and the National Opera; on Thursday a
  missile hit a shopping centre in the Obolon district, killing four more.
  Germany summoned Russia's ambassador. — *BBC News, Al Jazeera, The Guardian*
- **Israel: coalition talks stall.** Gadi Eisenkot's bloc met on Thursday
  evening and again on Friday but announced no new government; the former
  general, tasked with replacing Benjamin Netanyahu after October's
  inconclusive election, needs a deal with ultra-Orthodox parties before his
  mandate expires on Sunday 6 December. — *The Times of Israel, Reuters*
- **India: parliament grows, women win seats.** Both houses have passed bills
  to expand the legislature and reserve seats for women, a landmark reform
  pushed by Prime Minister Narendra Modi; the delimitation bill redraws
  constituency boundaries for the first time in decades. — *BBC News*
- **Climate: strongest El Niño on record.** The World Meteorological
  Organization says the current El Niño is the strongest since records began
  in 1950 and will persist into next year, prolonging extreme heat, floods
  and drought. — *BBC News, WMO*
- **Technology: Huang grilled in Congress.** Nvidia chief Jensen Huang faced
  a public Senate hearing on chips and national security; separately, tech
  firms issued an urgent call for advanced security against the growing AI
  threat. — *BBC News*
- **In brief:** US November jobs report due at 8:30 AM ET; Trump expected at
  the TSMC Phoenix expansion ceremony; Senegal mourns more than 100 lost in a
  migrant boat tragedy; Gaza floods displace thousands; Norway ousts its Nobel
  Peace Prize chair; the Fort Hood execution is set for Saturday.

## The program

`main.py` draws the whole page with a hand-rolled 5×7 bitmap font and
hand-rolled pictograms (Kyiv skyline with a remembrance candle, a ballot box,
a parliament dome, a blazing sun, a microchip), then encodes a 1024×1024 PNG
with a hand-rolled encoder (`zlib` + `struct`). It self-checks its output
against an embedded `EXPECTED_SHA256` and prints `OK` only when the bytes
match exactly.

## How to run it

```sh
python3 main.py
# writes entry.png to $MAKEFUN_OUTPUT_DIR (default /output)
```

## Files

- `main.py` — the program (standard library only)
- `entry.png` — the exact output of `main.py`
- `README.md` — this file
- `BUILD-REPORT.md` — competition facts, sources, and verification results
- `LICENSE` — MIT license
