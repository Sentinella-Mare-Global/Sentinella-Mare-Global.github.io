# Legal entity setup (EU / US)

One file controls which company is named where: `_legal/entity.json`.

**To change a detail (enterprise number, VAT, phone, address) or move EU services to a BV:**
1. Edit the `eu` block in `_legal/entity.json`.
2. Run `python3 _legal/build.py` from the repo root.
3. Review the diff, then commit.

The script regenerates the EU Legal Notice, Privacy Policy, Terms, and both Cookie Policies from `_legal/templates/`,
and refreshes the footer entity line, the region-specific legal links and the cookie-banner link on every page.
Values in `[square brackets]` are placeholders and show highlighted on the page until replaced.

The US documents (`/legalnotice/`, `/privacypolicy/`, `/legalterms/`) are hand-edited pages. The DPA and
Accessibility Statement are shared by both regions. The `_legal` folder is not published (leading underscore).
