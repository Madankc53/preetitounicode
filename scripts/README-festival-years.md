# Making next year's festival pages

`scripts/make_festival_year.py` copies last year's page for the fixed-date festivals
(Prithvi Jayanti, Martyrs' Day, Democracy Day, Maghe Sankranti, Christmas) and updates every
date, weekday, BS/AD year, countdown target, JSON-LD date and the by-year table from `scripts/bs_data.py`.

1. Draft (hidden from search):   `python3 scripts/make_festival_year.py all 2084`
2. Open each `2084/<slug>.html`, resolve every `<!--REVIEW ...-->` marker (holiday-list claims,
   weekday-dependent sentences), and fix the same sentences inside the JSON-LD block.
3. When the government holiday list for the year is out and the wording matches it:
   `python3 scripts/make_festival_year.py all 2084 --publish --holiday-confirmed`
   (adds the page to sitemap.xml, switches robots to index, adds a "Next year" link on last year's page).
4. Run `python3 scripts/check_site.py`, then open a PR.

Not covered: lunar festivals (Holi, Shivaratri, Lhosar, Dashain, Tihar...). Their dates come from the
government holiday list, so copy and edit those pages by hand.
