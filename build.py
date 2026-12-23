#!/usr/bin/env python3
"""Baut die Raumklima-Website aus src/page.html.

  python3 build.py              docs/index.html    – lädt die Daten live vom Zweig `daten` (GitHub Pages)
  python3 build.py --snapshot   dist/artifact.html – mit eingebettetem Datenstand (für das claude.ai-Artifact)

Die Daten auf dem Zweig `daten` (daten.json, stand.json) schreibt seit 23.12.2026 die Ausfuhr aus der
Loxone-Datenbank in WSL (raumklima-ausfuhr). Bis dahin kamen sie aus dem Google Sheet „loxone_climate“.
"""
import argparse
import json
import pathlib
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
DATA_URL = 'https://raw.githubusercontent.com/danielstammler/raumklima/daten/daten.json'
LIVE_URL = 'https://danielstammler.github.io/raumklima/'
FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
           "%3Cpath d='M3 15 16 4l13 11v13H3z' fill='%2311151a'/%3E"
           "%3Crect x='13' y='16' width='6' height='12' rx='1' fill='%23eb6834'/%3E%3C/svg%3E")

WEB_HEAD = f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
<meta name="description" content="Live-Ansicht der Loxone-Klimadaten: Ist- und Solltemperaturen, Luftfeuchte und Ventilöffnungen aller Räume.">
<meta name="theme-color" content="#f1f3f5" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0c0f12" media="(prefers-color-scheme: dark)">
<link rel="icon" href="{FAVICON}">
<style>html{{-webkit-text-size-adjust:100%;text-size-adjust:100%}}:root{{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}}</style>
'''


def build(snapshot):
    page = (ROOT / 'src' / 'page.html').read_text(encoding='utf-8')
    if snapshot:
        with urllib.request.urlopen(DATA_URL, timeout=60) as res:
            data = json.load(res)
        if not isinstance(data.get('tables'), dict):
            raise SystemExit(f'{DATA_URL}: keine Tabellen')
        blob = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
        page = page.replace('<!--@@SNAPSHOT@@-->', f'<script type="application/json" id="rk-snapshot">{blob}</script>')
        page = page.replace('/*@@CONFIG@@*/', 'window.RK_CONFIG = ' + json.dumps({'mode': 'snapshot', 'liveUrl': LIVE_URL}) + ';')
        out = ROOT / 'dist' / 'artifact.html'
        rows = {k: v.count('\n') - 1 for k, v in data['tables'].items()}
        print('Datenstand', data.get('latest_measurement_utc'), 'eingebettet:', ', '.join(f'{k} {n}' for k, n in rows.items()))
    else:
        page = page.replace('<!--@@SNAPSHOT@@-->', '')
        page = page.replace('/*@@CONFIG@@*/', 'window.RK_CONFIG = {"mode": "live"};')
        cut = page.index('</style>') + len('</style>')
        page = WEB_HEAD + page[:cut] + '\n</head>\n<body>\n' + page[cut:].lstrip('\n') + '</body>\n</html>\n'
        out = ROOT / 'docs' / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding='utf-8')
    print(f'{out.relative_to(ROOT)}: {out.stat().st_size / 1024:.0f} KB')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--snapshot', action='store_true', help='Datenstand einbetten (für das Artifact)')
    build(ap.parse_args().snapshot)
