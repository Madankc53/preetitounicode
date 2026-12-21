#!/usr/bin/env python3
"""Fetch the daily gold and silver rate published by FENEGOSIDA (Federation of Nepal Gold
and Silver Dealers' Association) and write data/gold-silver.json.

The fenegosida.org website is a JavaScript app; its price box is filled from the site's own public
JSON endpoint (https://api.fenegosida.org/api/website/v1/Dashboard/today), which returns four rows:
hallmarked (छापावाल) gold and silver, each per 10 grams and per 1 tola. This script reads that
endpoint once per run. The dates in the file are the dates the dealers published the rate (not the
fetch date): FENEGOSIDA does not publish on Saturdays and holidays.

Fails closed: if the endpoint cannot be read, a row is missing, the 10 g and tola rows disagree, or
a number looks implausible, the existing file is left untouched and the script exits non-zero.
GOLD_URL / GOLD_OUT can be overridden for testing.
"""
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.request

URL = os.environ.get("GOLD_URL", "https://api.fenegosida.org/api/website/v1/Dashboard/today")
OUT = os.environ.get("GOLD_OUT", os.path.join(os.path.dirname(__file__), "..", "data", "gold-silver.json"))
TOLA_G = 11.6638038  # grams per tola
DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")


def parse(rows):
    """Return (gold_tola, silver_tola, gold_prev, silver_prev, source_date, gold_10g, silver_10g)."""
    found = {}
    for r in rows:
        t = str(r.get("rateType", "")).translate(DIGITS)
        if "तेजाबी" in t:  # tejabi (unhallmarked) gold rows were added with a placeholder 1.0 rate; we publish hallmarked gold only
            continue
        metal = "gold" if "सुन" in t else ("silver" if "चाँदी" in t else None)
        if not metal:
            continue
        unit = "tola" if "तोला" in t else ("10g" if "ग्राम" in t else None)
        if unit is None or not re.search(r"\b(1|10)\b", t):
            continue
        found.setdefault((metal, unit), r)  # first matching row wins; later look-alike rows never overwrite it
    need = [("gold", "tola"), ("silver", "tola"), ("gold", "10g"), ("silver", "10g")]
    missing = [k for k in need if k not in found]
    if missing:
        raise ValueError("price not found in response: %s" % missing)
    g, s_ = found[("gold", "tola")], found[("silver", "tola")]
    for key, row in found.items():
        for f in ("todayBaseRatePerGram",):
            if not isinstance(row.get(f), (int, float)):
                raise ValueError("bad number for %s" % (key,))
    d = g.get("todayDate") or s_.get("todayDate")
    day = dt.datetime.fromisoformat(d.replace("Z", "+00:00")).astimezone(dt.timezone(dt.timedelta(hours=5, minutes=45))).date()
    gold, silver = float(g["todayBaseRatePerGram"]), float(s_["todayBaseRatePerGram"])
    # the 10 g rows must agree with the tola rows (guards against a wrong or swapped row)
    for tola, ten, name in ((gold, float(found[("gold", "10g")]["todayBaseRatePerGram"]), "gold"),
                            (silver, float(found[("silver", "10g")]["todayBaseRatePerGram"]), "silver")):
        if abs(tola / TOLA_G * 10 - ten) / ten > 0.01:
            raise ValueError("%s 10g and tola rates disagree (%s vs %s)" % (name, ten, tola))
    prev = lambda row: float(row["yestardayBaseRatePerGram"]) if isinstance(row.get("yestardayBaseRatePerGram"), (int, float)) else None
    return int(round(gold)), int(round(silver)), prev(g), prev(s_), day, float(found[("gold", "10g")]["todayBaseRatePerGram"]), float(found[("silver", "10g")]["todayBaseRatePerGram"])


def validate(gold, silver):
    if gold is None or silver is None:
        raise ValueError("price not found")
    if not (10_000 <= gold <= 2_000_000):
        raise ValueError("gold price out of plausible range: %s" % gold)
    if not (100 <= silver <= 100_000):
        raise ValueError("silver price out of plausible range: %s" % silver)
    if silver * 20 > gold:
        raise ValueError("silver/gold ratio implausible")
    if os.path.exists(OUT):
        try:
            prev = json.load(open(OUT, encoding="utf-8"))
            pg = prev["gold_per_tola"]
            if abs(gold - pg) / pg > 0.15:
                raise ValueError("gold moved more than 15%% in one update (%s -> %s); refusing to publish" % (pg, gold))
        except (KeyError, ValueError, TypeError) as e:
            if "refusing" in str(e):
                raise


def main():
    rows = None
    try:
        req = urllib.request.Request(URL, headers={"User-Agent": "thenepal.io-rates-updater (+https://converter.thenepal.io)", "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            rows = json.loads(r.read().decode("utf-8"))
        if not isinstance(rows, list):
            raise ValueError("unexpected response shape")
        gold, silver, gold_prev, silver_prev, day, gold10, silver10 = parse(rows)
        validate(gold, silver)
        today_nst = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=5, minutes=45)).date()
        if not (0 <= (today_nst - day).days <= 10):
            raise ValueError("rate date %s is not within the last 10 days" % day)
    except Exception as e:  # noqa: BLE001
        print("Gold/silver update failed, file left unchanged: %s" % e, file=sys.stderr)
        try:  # diagnostic only: show the response shape so a changed API format can be fixed quickly
            print("response sample: %s" % json.dumps(rows, ensure_ascii=False)[:1800], file=sys.stderr)
        except Exception:  # noqa: BLE001
            pass
        return 1
    now = dt.datetime.now(dt.timezone.utc)
    out = {
        "source": "FENEGOSIDA",
        "source_url": "https://www.fenegosida.org/",
        "gold_per_tola": gold,
        "silver_per_tola": silver,
        "gold_per_tola_previous": int(round(gold_prev)) if gold_prev else None,
        "silver_per_tola_previous": int(round(silver_prev)) if silver_prev else None,
        "gold_per_10g": int(round(gold10)),
        "silver_per_10g": int(round(silver10)),
        "currency": "NPR",
        "fetched_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "date": day.isoformat(),  # the date FENEGOSIDA published this rate
    }
    os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    os.replace(tmp, OUT)
    print("wrote gold=%s silver=%s for %s" % (gold, silver, day))
    return 0


if __name__ == "__main__":
    sys.exit(main())
