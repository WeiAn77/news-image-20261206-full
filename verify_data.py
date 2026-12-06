"""Validate data.json for the news-image-20261206 full edition.

Checks the broadsheet's data contract before rendering: story counts,
region sums, headline/body/why length caps, verification labels, UTC
times, coordinates, and the date-check strip. Standard library only.

Usage:
    python3 verify_data.py [data.json]

Exits 0 when every check passes, 1 otherwise, printing each failure.
"""
import json
import re
import sys

HERE = __file__.rsplit("/", 1)[0] if "/" in __file__ else "."
DEFAULT_PATH = HERE + "/data.json"

KNOWN_REGIONS = {
    "North America", "Europe", "East & SE Asia", "Middle East",
    "Sub-Saharan Africa", "South Asia", "North Africa", "Latin America",
    "Oceania", "Global",
}
KNOWN_LABELS = {"CONFIRMED", "OFFICIAL", "CLAIM"}
TIME_RE = re.compile(r"^([01][0-9]|2[0-3]):[0-5][0-9]$")

WANT_PANELS = 11
WANT_ALSO = 20
WANT_STATS = 6
WANT_TIMELINE = 7
WANT_EXCLUDED = 13
HEADLINE_MAX = 60
BODY_MAX = 200
WHY_MAX = 70
EXCLUDED_MAX = 50


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PATH
    problems = []

    def bad(condition, message):
        if not condition:
            problems.append(message)

    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    # Edition identity.
    bad(data.get("edition_date") == "2026-12-06",
        "edition_date is %r, want '2026-12-06'" % data.get("edition_date"))
    bad(data.get("day_name") == "Sunday",
        "day_name is %r, want 'Sunday'" % data.get("day_name"))
    bad(data.get("title") == "THE WORLD IN ONE DAY",
        "title is %r" % data.get("title"))
    bad(bool(data.get("sources")), "sources line is empty")

    # Panels: 11 illustrated stories, numbered 1..11.
    panels = data.get("panels", [])
    bad(len(panels) == WANT_PANELS,
        "panel count is %d, want %d" % (len(panels), WANT_PANELS))
    bad(sorted(p.get("n") for p in panels) == list(range(1, WANT_PANELS + 1)),
        "panel numbers are not 1..%d" % WANT_PANELS)
    seen = set()
    for p in panels:
        n = p.get("n")
        for field in ("city", "topic", "kicker", "headline", "body",
                      "source", "verify", "why", "region", "lat", "lon",
                      "utc"):
            bad(field in p and p[field] not in (None, ""),
                "panel %s: missing or empty %s" % (n, field))
        headline = p.get("headline", "")
        bad(0 < len(headline) <= HEADLINE_MAX,
            "panel %s: headline %d chars" % (n, len(headline)))
        bad(len(p.get("body", "")) <= BODY_MAX,
            "panel %s: body over %d chars" % (n, BODY_MAX))
        bad(len(p.get("why", "")) <= WHY_MAX,
            "panel %s: why over %d chars" % (n, WHY_MAX))
        bad(p.get("verify") in KNOWN_LABELS,
            "panel %s: bad verify label %r" % (n, p.get("verify")))
        bad(p.get("region") in KNOWN_REGIONS,
            "panel %s: unknown region %r" % (n, p.get("region")))
        lat, lon = p.get("lat"), p.get("lon")
        bad(isinstance(lat, (int, float)) and -90 <= lat <= 90,
            "panel %s: bad latitude %r" % (n, lat))
        bad(isinstance(lon, (int, float)) and -180 <= lon <= 180,
            "panel %s: bad longitude %r" % (n, lon))
        bad(bool(TIME_RE.match(str(p.get("utc", "")))),
            "panel %s: bad utc %r" % (n, p.get("utc")))
        bad(" - " in p.get("kicker", ""),
            "panel %s: kicker should be 'CITY - COUNTRY - TOPIC'" % n)
        lowered = headline.lower()
        bad(lowered not in seen,
            "panel %s: duplicate headline %r" % (n, headline))
        seen.add(lowered)

    # Also list: 20 more stories, numbered 12..31, no duplicates.
    also = data.get("also", [])
    bad(len(also) == WANT_ALSO,
        "also count is %d, want %d" % (len(also), WANT_ALSO))
    bad(sorted(a.get("n") for a in also)
        == list(range(WANT_PANELS + 1, WANT_PANELS + WANT_ALSO + 1)),
        "also numbers are not 12..31")
    for a in also:
        n = a.get("n")
        for field in ("city", "headline", "source", "region"):
            bad(field in a and a[field] not in (None, ""),
                "also %s: missing or empty %s" % (n, field))
        bad(a.get("region") in KNOWN_REGIONS,
            "also %s: unknown region %r" % (n, a.get("region")))
        bad(len(a.get("headline", "")) <= HEADLINE_MAX,
            "also %s: headline over %d chars" % (n, HEADLINE_MAX))
        lowered = a.get("headline", "").lower()
        bad(lowered not in seen,
            "also %s: duplicate headline" % n)
        seen.add(lowered)

    # Regions: counts must sum to panels + also, and match the stories.
    regions = data.get("regions", [])
    total = sum(r.get("count", 0) for r in regions)
    bad(total == len(panels) + len(also),
        "region counts sum to %d, want %d" % (total, len(panels) + len(also)))
    counted = {}
    for story in panels + also:
        name = story.get("region")
        counted[name] = counted.get(name, 0) + 1
    for r in regions:
        bad(counted.get(r.get("name"), 0) == r.get("count"),
            "region %r count %r vs stories %r"
            % (r.get("name"), r.get("count"), counted.get(r.get("name"), 0)))
        bad(r.get("name") in KNOWN_REGIONS,
            "unknown region name %r" % r.get("name"))
    bad(len(regions) >= 8,
        "only %d regions, want at least 8" % len(regions))

    # Stats strip: exactly 6 numbers.
    stats = data.get("stats", [])
    bad(len(stats) == WANT_STATS,
        "stat count is %d, want %d" % (len(stats), WANT_STATS))
    for s in stats:
        bad(bool(s.get("value")) and bool(s.get("label")),
            "stat missing value/label: %r" % (s,))

    # Timeline: exactly 7 items, HH:MM, in chronological order.
    timeline = data.get("timeline", [])
    bad(len(timeline) == WANT_TIMELINE,
        "timeline count is %d, want %d" % (len(timeline), WANT_TIMELINE))
    times = [t.get("time", "") for t in timeline]
    for t in times:
        bad(bool(TIME_RE.match(str(t))), "timeline bad time %r" % t)
    bad(times == sorted(times),
        "timeline not chronological: %r" % (times,))
    for t in timeline:
        bad(bool(t.get("event")), "timeline missing event: %r" % (t,))

    # Date check: exactly 13 exclusions, each short enough for the strip.
    excluded = data.get("date_check", {}).get("excluded", [])
    bad(len(excluded) == WANT_EXCLUDED,
        "date-check count is %d, want %d" % (len(excluded), WANT_EXCLUDED))
    for e in excluded:
        bad(len(e) <= EXCLUDED_MAX,
            "date-check item %d chars > %d: %r" % (len(e), EXCLUDED_MAX, e))

    print("panels=%d also=%d stories=%d regions=%d stats=%d timeline=%d "
          "excluded=%d" % (len(panels), len(also), len(panels) + len(also),
                           len(regions), len(stats), len(timeline),
                           len(excluded)))
    if problems:
        print("FAIL: %d problem(s)" % len(problems))
        for problem in problems:
            print("  - " + problem)
        return 1
    print("OK: data.json passes all checks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
