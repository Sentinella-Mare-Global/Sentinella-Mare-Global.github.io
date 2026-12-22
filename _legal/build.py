#!/usr/bin/env python3
"""Rebuild the entity-driven parts of the site from _legal/entity.json.

Run from the repo root:   python3 _legal/build.py

It (1) renders the EU legal pages and both cookie policies from _legal/templates,
(2) refreshes the footer entity line, the region-specific legal links and the
cookie-banner link on every page that carries the marker comments.
To move EU services to a BV: edit the "eu" block in entity.json, then run this.
"""
import json, re, pathlib, html

ROOT = pathlib.Path(__file__).resolve().parent.parent
T = ROOT / '_legal' / 'templates'
cfg = json.loads((ROOT / '_legal' / 'entity.json').read_text())

def esc(v):
    v = str(v)
    if v.startswith('[') and '[' in v:
        return v  # placeholders handled in ph()
    return v

def ph(v):
    """Wrap [bracketed placeholders] so they show highlighted on the page."""
    return re.sub(r'\[[^\]]+\]', lambda m: '<span class="legal-ph">%s</span>' % m.group(0), str(v))

def fill(text, region=None):
    def sub(m):
        scope, key = m.group(1), m.group(2)
        if scope == 'updated' or key is None:
            return cfg['updated']
        d = cfg[region if scope == 'r' else scope]
        return ph(d[key])
    text = re.sub(r'\{\{(r|eu|us)\.(\w+)\}\}', sub, text)
    return text.replace('{{updated}}', cfg['updated'])

cfg['eu']['vat_line'] = '<br>\n  VAT number: ' + cfg['eu']['vat'] if cfg['eu']['vat'] else ''

# ---- 1. generated documents ------------------------------------------------
shell = (T / 'shell.html').read_text()
DOCS = [  # template, output dir, region, title, description
    ('cookies.html', 'cookiepolicy', 'us', 'Cookie Policy', 'Cookie Policy for sentinellaglobal.com: what cookies and local storage we use, how Google Analytics is consent-gated, and how to change your choice.'),
    ('cookies.html', 'eu/cookiepolicy', 'eu', 'Cookie Policy (EU)', 'Cookie Policy for the EU services of Sentinella: what cookies and local storage we use, how Google Analytics is consent-gated, and how to change your choice.'),
    ('eu-notice.html', 'eu/legalnotice', 'eu', 'Legal Notice / Imprint (EU)', 'Legal Notice for the EU services of Sentinella, operated by James Davies: business address, enterprise number, VAT number and contact details.'),
    ('eu-privacy.html', 'eu/privacypolicy', 'eu', 'Privacy Policy (EU)', 'Privacy Policy for the EU services of Sentinella: what personal data we collect, why, who we share it with, and your GDPR rights.'),
    ('eu-terms.html', 'eu/legalterms', 'eu', 'Terms & Conditions (EU)', 'Terms & Conditions for the EU services of Sentinella: use of the Sentinella Mare platform by business customers, governed by Belgian law.'),
]
for tpl, out, region, title, desc in DOCS:
    body = fill((T / tpl).read_text(), region)
    page = (shell.replace('{{content}}', body).replace('{{title}}', html.escape(title, quote=False))
                 .replace('{{description}}', html.escape(desc)).replace('{{path}}', '/' + out + '/'))
    dest = ROOT / out / 'index.html'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(page)

# ---- 2. marker blocks on every page ---------------------------------------
def entity_line():
    eu = cfg['eu']['footer_line'].format(**{k: ph(v) for k, v in cfg['eu'].items()})
    return '<p class="footer-entity">%s</p>' % eu

LINKS = [('legalnotice', 'Legal Notice'), ('privacypolicy', 'Privacy Policy'), ('cookiepolicy', 'Cookie Policy'),
         ('legalterms', 'Terms'), ('dpa', 'DPA'), ('accessibility', 'Accessibility')]
SHARED = {'dpa', 'accessibility'}  # one document for both regions

def legal_links(has_banner):
    out = ['<div class="footer-legal-links">']
    for reg, cls in (('eu', 'rg-eu'), ('us', 'rg-us')):
        pre = cfg[reg]['prefix']
        for slug, label in LINKS:
            href = '/%s/' % slug if slug in SHARED else '%s/%s/' % (pre, slug)
            out.append('      <a href="%s" class="footer-legal-link %s">%s</a>' % (href, cls, label))
    if has_banner:
        out.append("      <button onclick=\"if(typeof smOpenCookieSettings==='function')smOpenCookieSettings();\" class=\"footer-legal-link\">Cookie Settings</button>")
    out.append('    </div>')
    return '\n'.join(out)

def cookie_link():
    return ('<a class="rg-eu" href="%s/cookiepolicy/">Cookie Policy</a><a class="rg-us" href="%s/cookiepolicy/">Cookie Policy</a>'
            % (cfg['eu']['prefix'], cfg['us']['prefix']))

def block(name, content):
    return '<!--%s-->%s<!--/%s-->' % (name, content, name)

changed = 0
for f in sorted(ROOT.rglob('index.html')):
    rel = f.relative_to(ROOT)
    if rel.parts[0] in ('node_modules', '_legal', 'drafts'): continue
    s = f.read_text(); o = s
    if '<!--ENTITY:FOOTER-->' not in s: continue
    has_banner = 'id="sm-cookie-banner"' in s
    s = re.sub(r'<!--ENTITY:FOOTER-->.*?<!--/ENTITY:FOOTER-->', lambda m: block('ENTITY:FOOTER', entity_line()), s, flags=re.S)
    s = re.sub(r'<!--LEGAL:LINKS-->.*?<!--/LEGAL:LINKS-->', lambda m: block('LEGAL:LINKS', '\n    ' + legal_links(has_banner) + '\n    '), s, flags=re.S)
    s = re.sub(r'<!--COOKIELINK-->.*?<!--/COOKIELINK-->', lambda m: block('COOKIELINK', cookie_link()), s, flags=re.S)
    if s != o:
        f.write_text(s); changed += 1
print('generated %d documents; refreshed markers in %d pages' % (len(DOCS), changed))
