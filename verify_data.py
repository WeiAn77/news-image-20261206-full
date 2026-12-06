#!/usr/bin/env python3
"""Validate data.json for the news-image-20261206 full edition.

Checks the broadsheet's data contract before rendering: story counts,
region sums, headline/body/why length caps, verification labels, UTC
times, coordinates, and the date-check strip. Stdlib only.

Usage:
    python3 verify_data.py [data.json]

Exits 0 when every check passes, 1 otherwise, printing each failure.
"""
import json
import re
import sys

HERE = __file__.rsplit("/", 1)[0] if "/" in __file__ else "."
DEFAULT_PATH = HERE + "/data.json"

REGIONS = {
    "North America", "Europe", "East & SE Asia", "Middle East",
    "Sub-Saharan Africa", "South Asia", "North Africa", "Latin America",
    "Oceania", "Global",
}
VERIFY = {"CONFIRMED", "OFFICIAL", "CLAIM"}
UTC_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")

EXPECTED_PANELS = 11
EXPECTED_ALSO = 20
EXPECTED_STATS = 6
EXPECTED_TIMELINE = 7
EXPECTED_EXCLUDED = 13
MAX_HEADLINE = 60
MAX_BODY = 200
MAX_WHY = 70
MAX_EXCLUDED = 50


class Checker:
    """Collects failures; a check that fails records one line."""

    def __init__(self):
        self.failures = []

    def check(self, ok, message):
        if not ok:
            self.failures.append(message)
        return ok

    def eq(self, got, want, message):
        return self.check(got == want, f"{message}: got {got!r}, want {want!r}")

    def report(self):
        if self.failures:
            print(f"FAIL: {len(self.failures)} problem(s)")
            for f in self.failures:
                print(f"  - {f}")
            return 1
        print("OK: data.json passes all checks")
        return 0


def check_panel(c, p, seen_headlines):
    """Validate one illustrated panel (a dict from data.json)."""
    n = p.get("n")
    c.check(isinstance(n, int) and 1 <= n <= EXPECTED_PANELS,
            f"panel n out of range: {n!r}")
    for field in ("city", "topic", "kicker", "headline", "body", "source",
                  "verify", "why", "region", "lat", "lon", "utc"):
        c.check(field in p and p[field] not in (None, ""),
                f"panel {n}: missing or empty {field}")
    headline = p.get("headline", "")
    c.check(len(headline) <= MAX_HEADLINE,
            f"panel {n}: headline {len(headline)} chars > {MAX_HEADLINE}: {headline!r}")
    c.check(len(headline) > 0, f"panel {n}: empty headline")
    body = p.get("body", "")
    c.check(len(body) <= MAX_BODY,
            f"panel {n}: body {len(body)} chars > {MAX_BODY}")
    why = p.get("why", "")
    c.check(len(why) <= MAX_WHY,
            f"panel {n}: why {len(why)} chars > {MAX_WHY}: {why!r}")
    c.check(p.get("verify") in VERIFY,
            f"panel {n}: bad verify label {p.get('verify')!r}")
    c.check(p.get("region") in REGIONS,
            f"panel {n}: unknown region {p.get('region')!r}")
    lat, lon = p.get("lat"), p.get("lon")
    c.check(isinstance(lat, (int, float)) and -90 <= lat <= 90,
            f"panel {n}: bad latitude {lat!r}")
    c.check(isinstance(lon, (int, float)) and -180 <= lon <= 180,
            f"panel {n}: bad longitude {lon!r}")
    c.check(bool(UTC_RE.match(str(p.get("utc", "")))),
            f"panel {n}: bad utc {p.get('utc')!r}")
    kicker = p.get("kicker", "")
    c.check(" - " in kicker,
            f"panel {n}: kicker should be 'CITY - COUNTRY - TOPIC': {kicker!r}")
    lowered = headline.lower()
    c.check(lowered not in seen_headlines,
            f"panel {n}: duplicate headline {headline!r}")
    seen_headlines.add(lowered)


def check_also(c, a, seen_headlines):
    """Validate one also-list story."""
    n = a.get("n")
    c.check(isinstance(n, int) and EXPECTED_PANELS < n <= EXPECTED_PANELS + EXPECTED_ALSO,
            f"also n out of range: {n!r}")
    for field in ("city", "headline", "source", "region"):
        c.check(field in a and a[field] not in (None, ""),
                f"also {n}: missing or empty {field}")
    c.check(a.get("region") in REGIONS,
            f"also {n}: unknown region {a.get('region')!r}")
    headline = a.get("headline", "")
    c.check(len(headline) <= MAX_HEADLINE,
            f"also {n}: headline {len(headline)} chars > {MAX_HEADLINE}: {headline!r}")
    lowered = headline.lower()
    c.check(lowered not in seen_headlines,
            f"also {n}: duplicate headline {headline!r}")
    seen_headlines.add(lowered)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PATH
    c = Checker()
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    # Edition identity.
    c.eq(data.get("edition_date"), "2026-12-06", "edition_date")
    c.eq(data.get("day_name"), "Sunday", "day_name")
    c.eq(data.get("title"), "THE WORLD IN ONE DAY", "title")
    c.check(bool(data.get("sources")),
            "sources line is empty")

    # Panels: 11 illustrated stories, numbered 1..11.
    panels = data.get("panels", [])
    c.eq(len(panels), EXPECTED_PANELS, "panel count")
    c.eq(sorted(p.get("n") for p in panels), list(range(1, EXPECTED_PANELS + 1)),
         "panel numbers")
    seen_headlines = set()
    for p in panels:
        check_panel(c, p, seen_headlines)

    # Also list: 20 more stories, numbered 12..31, no duplicates.
    also = data.get("also", [])
    c.eq(len(also), EXPECTED_ALSO, "also count")
    c.eq(sorted(a.get("n") for a in also),
         list(range(EXPECTED_PANELS + 1, EXPECTED_PANELS + EXPECTED_ALSO + 1)),
         "also numbers")
    for a in also:
        check_also(c, a, seen_headlines)

    # Regions: counts must sum to panels + also, and match the stories.
    regions = data.get("regions", [])
    total = sum(r.get("count", 0) for r in regions)
    c.eq(total, len(panels) + len(also), "region counts sum")
    counted = {}
    for p in panels:
        counted[p.get("region")] = counted.get(p.get("region"), 0) + 1
    for a in also:
        counted[a.get("region")] = counted.get(a.get("region"), 0) + 1
    for r in regions:
        c.eq(counted.get(r.get("name"), 0), r.get("count"),
             f"region {r.get('name')} count vs panels")
        c.check(r.get("name") in REGIONS,
                f"unknown region name {r.get('name')!r}")
    c.check(len(regions) >= 8, f"only {len(regions)} regions, want at least 8")

    # Stats strip: exactly 6 numbers.
    stats = data.get("stats", [])
    c.eq(len(stats), EXPECTED_STATS, "stat count")
    for s in stats:
        c.check(bool(s.get("value")) and bool(s.get("label")),
                f"stat missing value/label: {s!r}")

    # Timeline: exactly 7 items, HH:MM, in chronological order.
    timeline = data.get("timeline", [])
    c.eq(len(timeline), EXPECTED_TIMELINE, "timeline count")
    times = [t.get("time", "") for t in timeline]
    for t in times:
        c.check(bool(UTC_RE.match(str(t))), f"timeline bad time {t!r}")
    c.check(times == sorted(times), f"timeline not chronological: {times}")
    for t in timeline:
        c.check(bool(t.get("event")), f"timeline missing event: {t!r}")

    # Date check: exactly 13 exclusions, each short enough for the strip.
    excluded = data.get("date_check", {}).get("excluded", [])
    c.eq(len(excluded), EXPECTED_EXCLUDED, "date-check count")
    for e in excluded:
        c.check(len(e) <= MAX_EXCLUDED,
                f"date-check item {len(e)} chars > {MAX_EXCLUDED}: {e!r}")

    # Summary of what was validated.
    print(f"panels={len(panels)} also={len(also)} "
          f"stories={len(panels) + len(also)} regions={len(regions)} "
          f"stats={len(stats)} timeline={len(timeline)} "
          f"excluded={len(excluded)}")
    return c.report()


if __name__ == "__main__":
    sys.exit(main())
