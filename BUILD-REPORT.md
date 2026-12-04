# Build Report — news-image-20261204

## Competition

- **Slug:** news-image-20261204 — "Sum up 4 December's world news in one image"
- **Page:** https://make.fun/bounty/news-image-20261204
- **Opened:** 2026-12-04T00:00:00Z (07:00 WIB, 4 Dec 2026)
- **Deadline:** 2026-12-06T00:00:00Z (07:00 WIB, 6 Dec 2026)
- **Results:** ~20 Dec 2026, 15:00 WIB
- **Entry fee:** free. **Pot:** $100 (1st $20, 50 places share). **Escrow:** open.
- **Status at build time:** open, ~1,124 submissions already.
- **Kit limits (RULES.txt):** PNG or JPEG, at most 1 MiB (1,048,576 bytes),
  at most 1024×1024 pixels, whole file with valid chunks/checksums.
- **Entry built:** 1024×1024 PNG, 22,982 bytes — inside every limit.
- **Built in this session only** (session started after the competition opened),
  from scratch; no file was copied from any previous news-image edition.

## Stories chosen (all verified against real sources)

| # | Story | Verification source |
|---|-------|---------------------|
| 1 (lead) | Kyiv day of mourning, Fri 4 Dec, after three days of Russian strikes: 25+ killed across Ukraine on Wed 2 Dec (10 in Kyiv), German embassy and National Opera damaged; missile hit Obolon shopping centre Thu 3 Dec, 4 killed; Germany summoned Russia's ambassador; Mayor Klitschko declared Friday a day of mourning | BBC News ("Russia strikes shopping centre as wave of deadly attacks causes chaos in Kyiv"; "German embassy in Kyiv damaged as 25 killed"); Al Jazeera (4 killed at Kyiv shopping centre, 3 Dec); The Guardian via The Daily Context |
| 2 | Israel coalition talks stall: Eisenkot bloc met Thu evening and again Fri 4 Dec, no new government announced; mandate expires Sun 6 Dec | The Times of Israel via Indian Economic Observer (4 Dec dateline); Reuters (1 Dec: bloc holds 48 of 120 seats, deadline 6 Dec) |
| 3 | India: parliament passes bills to expand the legislature and reserve seats for women; delimitation bill redraws boundaries | BBC News ("Modi's bills to dramatically expand parliament cleared by lawmakers"); JagranJosh 4 Dec headlines |
| 4 | Strongest El Niño since records began in 1950, will persist into next year (WMO) | BBC News ("Record-breaking El Niño pushes global temperatures to new heights"); Reuters/WMO via Pollar |
| 5 | Nvidia chief Jensen Huang grilled at public Senate hearing on chips and national security; tech firms issue urgent call for advanced security over AI threat | BBC News (3 Dec) |
| In brief | US November jobs report due 8:30 AM ET on 4 Dec; Trump expected at TSMC Phoenix expansion ceremony on 4 Dec (Bloomberg); Senegal migrant boat tragedy, 100+ dead (BBC); Gaza floods displace thousands, boy drowns (BBC); Norway ousts Nobel Peace Prize chair (BBC); Fort Hood execution set for Sat 5 Dec, Supreme Court asked to intervene (BBC) | BBC News; Bloomberg via ad-hoc-news; BLS schedule |

Notes on dating: the build ran in the first hours of 4 Dec UTC, so the
front page is anchored on the one event that is itself dated 4 December —
Kyiv's day of mourning — plus the stories topping the 4 December morning
news cycle (several first reported late on 3 December UTC, i.e. already
4 December in Asia-Pacific time zones). No story was invented; every fact
above comes from the named source.

## Files

| File | Size (bytes) | SHA-256 |
|------|-------------|---------|
| `main.py` | 19,192 | `9fd74f9768e23f88438ff2f1d02a8e440c9e4b481a1fbdbfe9553d34fde76fd2` |
| `entry.png` | 22,982 | `c83b570b044af231e97ccd43c2bbc8452a2d0f35be34a938205c16e7f8a6269d` |
| `README.md` | 3,710 | `47a3ab96e61137b3ca249524f59d1e86d7c144b62c9f889ec0380153160746af` |
| `BUILD-REPORT.md` | (this file) | — |
| `LICENSE` | 1,068 | `2deb7002a99b70f016f5d5ddbd50ce34a4b34daebb846102a747ddf947bca348` |
| `.makefun/owner.json` | 57 | `1ebdfceeec8ec28846bbfb04ccf14b2d3f02725c93fc3b29d28566f9d14c47e1` |

## Verification

1. **Double run, byte-identical:** `main.py` run twice into two different
   output directories (`MAKEFUN_OUTPUT_DIR=/tmp/out1` and `/tmp/out2`).
   Both runs printed `OK: entry.png 1024x1024 22982 bytes sha256
   c83b570b044af231e97ccd43c2bbc8452a2d0f35be34a938205c16e7f8a6269d` and
   `cmp` reported the two files identical. The `entry.png` shipped here is
   the exact output of those runs (same SHA-256).
2. **Self-check:** the program's embedded `EXPECTED_SHA256` matches its own
   output; any other bytes would make it print `FAIL` and exit 1.
3. **PNG structure:** signature valid; IHDR 1024×1024, bit depth 8, colour
   type 2 (truecolour RGB); chunks IHDR / IDAT / IEND, every chunk CRC
   valid; zero trailing bytes; 22,982 bytes ≤ 1,048,576 limit.
4. **Visual check:** the PNG was decoded with a stdlib-only renderer and
   inspected as ASCII downsamples plus zoomed crops of the masthead, the
   lead headline and body, all four story panels, the in-brief column and
   the footer. Findings: masthead "THE FRONT PAGE" and dateline "FRIDAY
   4 DECEMBER 2026" legible; lead headline "KYIV MOURNS ITS DEAD" and its
   deck and body legible with nothing cut off; all four panel headlines,
   bodies, pictograms (skyline + candle, ballot box, parliament dome, sun,
   chip) and source lines legible with no text overlapping any pictogram or
   running off any edge; in-brief items and the sources footer legible.
   Minor: the lead body ends well above its divider, leaving plain
   newsprint space — cosmetic only.
5. **Hygiene:** no `__pycache__`, no `*.pyc`, no stray files in the entry
   directory. `main.py` uses only the standard library (`binascii`,
   `hashlib`, `os`, `struct`, `sys`, `zlib`, plus `math` inside one
   pictogram function); no network, no clock, no randomness, no arguments.
6. **Problems hit:** one bug during development — a pictogram call was
   missing its canvas argument (`TypeError`); fixed, and the final hash was
   taken only after the fix. No kit check failed; no story had to be
   dropped for lack of verification.

## How to reproduce

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out1 python3 main.py
MAKEFUN_OUTPUT_DIR=/tmp/out2 python3 main.py
cmp /tmp/out1/entry.png /tmp/out2/entry.png   # identical
sha256sum /tmp/out1/entry.png
# c83b570b044af231e97ccd43c2bbc8452a2d0f35be34a938205c16e7f8a6269d
```
