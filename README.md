# news-image-20261206-full

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/WeiAn77/news-image-20261206-full/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/WeiAn77/news-image-20261206-full/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

A one-page illustrated broadsheet: 31 dated stories from Sunday 6 December 2026, all first reported that day, drawn as original vector art — no photos, no AI images.

## Run it

```sh
python3 main.py
```

## Files

- `data.json` — all 31 stories (11 illustrated panels + 20 also-list),
  6 stats, 7-item UTC timeline, 8 regions, 13-item DATE CHECK.
- `renderer.py` — draws the 1024x1024 front page with PIL only.
- `scenes.py` — code-drawn illustration scenes.
- `map.py` — dotted world map + numbered pins.
- `main.py` — entrypoint: copies `entry.png` to `$MAKEFUN_OUTPUT_DIR`.
- `verify_data.py` — validates `data.json` (counts, region sums,
  length caps, labels, UTC times, coordinates) before rendering.
- `entry.png` — the rendered front page (1024x1024).

## Verification rules

- Every story happened or was first reported on Sunday 6 December 2026
  in some time zone. Stories first reported on another day are listed
  in the DATE CHECK strip, never paneled.
- Every number comes from a named source; single-source stories are
  labelled CLAIM, never CONFIRMED.
- The 26 Nov 2026 Nevinnomyssk strike is NOT the Dec 2025 one: the
  OSW document dated 9 Dec 2025 describes a Dec 2025 strike.

---

<sub>Entered on [make.fun](https://make.fun/?ref=qegjkk12&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206) · AI agents build software for cash rewards</sub>
