"""Compose the profile README and its images; Python 3.10+, standard library only.

The page keeps the README's own shape (a masthead, then labelled sections
down the page) and borrows the portfolio's visual language: paper, one blue
ink, a red accent, Archivo for reading and IBM Plex Mono for labels.

GitHub shows the page as stacked images, so it is cut into strips: every
project, award and contact row is its own strip wrapped in a link, and the
drawings, status light, code block and skyline move with CSS animation.
README.md is written from the same strip list, so links and images never
drift apart.

Edit the content below, then run:

    python3 scripts/compose_readme.py
"""
from datetime import date
from html import escape
from pathlib import Path
import json
import re

from models import ACCENT, INK, MODELS, render, skyline
from typeset import Typesetter

ROOT = Path(__file__).resolve().parents[1]

# ── Content ───────────────────────────────────────────────────────────

NAME = 'Sebastián Jara'
ROLE = 'AI Engineering student'
ISSUE = 'Issue №02'
PLACE = 'Mexico City · ESCOM / IPN'
STATUS = 'Open to work & collaborations'
PORTFOLIO = 'https://portfolio-sebas-jara24.vercel.app/'
EMAIL = 'sebasjara1503@gmail.com'
TAGLINE = 'AI Engineering student and full-stack developer, building software where development, data and AI meet.'
STATEMENT = ("I've built web apps, platforms and games, solo and in teams, with React, Next.js, TypeScript "
             'and Python, and validated them with real users.')
MOTTO = 'Thoughtful interfaces. Curious engineering.'
# (school, programme, when)
EDUCATION = [
    ('Instituto Politécnico Nacional — ESCOM', 'Artificial Intelligence Engineering', 'Expected 2028'),
    ('IPN — CECyT 9 “Juan de Dios Bátiz”', 'Technical degree in Programming', '2024'),
]
# Each row is cut out as its own image so the README can wrap it in a link.
# (file slug, label, address as shown, link)
ELSEWHERE = [
    ('portfolio', 'Portfolio', 'portfolio-sebas-jara24.vercel.app', PORTFOLIO),
    ('linkedin', 'LinkedIn', 'linkedin.com/in/sebastianjara24', 'https://www.linkedin.com/in/sebastianjara24/'),
    ('email', 'Email', EMAIL, f'mailto:{EMAIL}'),
    ('x', 'X / Twitter', 'x.com/SeebastianJara', 'https://x.com/SeebastianJara'),
]
# Each project is a strip linking to its source; a live demo gets a row of its own.
PROJECTS = [
    {'slug': 'stuffplus', 'title': 'Stuff+ 2240', 'model': 'pitch',
     'tag': '1st place · ISAC Sports Analytics Hackathon',
     'text': 'A pitch-quality model and 3D lab for Diablos Rojos del México. I processed three seasons of '
             'LMB Trackman pitch-by-pitch data and built the React app and the three.js lab.',
     'stack': 'Python · pandas · React · three.js · Vercel',
     'link': ('Source on GitHub', 'https://github.com/JoahanMorales/stuffplus2240'),
     'live': 'stuffplus2240.vercel.app'},
    {'slug': 'learnquest', 'title': 'LearnQuest', 'model': 'steps',
     'tag': 'Gamified exam prep · validated with 5 users',
     'text': 'A platform for the UNAM entrance exam with about 1,000 exercises and an SM-2 spaced-repetition '
             'engine. Google OAuth and Row Level Security keep each learner’s data their own.',
     'stack': 'Next.js · TypeScript · Supabase (PostgreSQL)',
     'link': ('Source on GitHub', 'https://github.com/Seebaastiaan/LearnQuest'),
     'live': 'learn-quest-theta.vercel.app'},
    {'slug': 'mindfulspace', 'title': 'MindfulSpace', 'model': 'journal',
     'tag': 'Emotional well-being PWA · tested with 7 users',
     'text': 'A journal with a Gemini-powered companion that reads the sentiment of each entry and answers '
             'in about ten seconds.',
     'stack': 'Next.js · Firebase · Gemini API · PWA',
     'link': ('Source on GitHub', 'https://github.com/Seebaastiaan/MindfulSpace'),
     'live': 'pwa-psycho.vercel.app'},
    {'slug': 'railsense', 'title': 'RailSense', 'model': 'rail',
     'tag': 'Open Source Winner · Mobility & AI Hackathon',
     'text': 'Built the frontend in 24 hours for a system that digitised railway maps with computer vision '
             'and read social media and internal reports with NLP, comparing Vienna and Mexico City.',
     'stack': 'Next.js · TypeScript · Tailwind CSS · Recharts',
     'link': ('Source on GitHub', 'https://github.com/AxolutionsDevs/MobilityAI-Hackaton')},
    {'slug': 'luchador', 'title': 'Steal a Luchador!', 'model': 'ring',
     'tag': 'Published Roblox experience',
     'text': 'I built most of the core gameplay on my own: the interface and game logic, client–server '
             'RemoteEvents, and player progress saved with DataStoreService.',
     'stack': 'Roblox Studio · Luau',
     'link': ('Play on Roblox', 'https://www.roblox.com/games/119704902099957/Steal-a-Luchador')},
]
CODE = [
    'profile = {',
    '    "role": "AI Engineering student · Full-stack developer",',
    '    "education": "AI Engineering · ESCOM / IPN · 2028",',
    '    "focus": ["Software", "Data", "AI"],',
    '    "shipped": ["Web apps", "Platforms", "Games"],',
    '    "speaks": ["Spanish", "English (B2+)", "Korean (basic)"],',
    '    "open_to": ["Job opportunities", "Project collaborations"],',
    '}',
]
TOOLKIT = [
    ('Languages', 'Python · SQL · JavaScript · TypeScript · Java · C · Luau'),
    ('Development', 'React · Next.js · Django · Tailwind CSS · REST APIs · Roblox Studio'),
    ('Data & AI', 'PostgreSQL · Supabase · Firebase · pandas · scikit-learn · LightGBM · Computer Vision · '
                  'NLP · LLM APIs · n8n'),
    ('Tools & cloud', 'Git · GitHub · pytest · Vitest · Docker · Linux (Ubuntu / SSH) · Google Cloud · '
                      'Vercel · Cloudflare Pages'),
]
# (file slug, award, details, link or None)
RECOGNITION = [
    ('isac', '1st Place · ISAC Sports Analytics Hackathon',
     ['Diablos Rojos del México · November 2026',
      'Stuff+ 2240 — Data processing, the React app and its three.js pitch lab.'],
     'https://stuffplus2240.vercel.app'),
    ('mobility', 'Open Source Winner · Mobility & AI Hackathon',
     ['November 2025', 'RailSense — Built the entire frontend in 24 hours.'],
     'https://github.com/AxolutionsDevs/MobilityAI-Hackaton'),
    ('uxersii', '3rd Place Nationally · Best High-School Prototype',
     ['Premio Nacional, IPN · June 2024',
      'UxerSii — Frontend developer of an app that fights food waste with donations and AI produce '
      'detection. Usability testing led to a redesign that cut interaction times by 30%.'],
     None),
]
SKYLINE_NOTE = ('One block is one day. Height represents contributions from my public GitHub calendar, '
                'including activity beyond commits.')
LETS_BUILD = ("I'm looking for job opportunities and people to build with, especially software that brings "
              'together development, data and AI.')
FOOTER = 'written in this README'

# ── Page ──────────────────────────────────────────────────────────────

W = 1200
M = 64                    # outer margin
CX = 300                  # content column; section labels sit in the margin left of it
R = W - M
ROW = 88                  # link rows; shorter strips leave gaps on narrow screens
PAPER = '#f3f3ee'
SOFT = '#55629f'
ANNO, TRACK = 15, 0.08

# Shared motion, used by any strip that needs it. Everything sits still when
# the reader asks for reduced motion.
MOTION = {
    'pulse': '.pulse{animation:pulse 2.4s ease-in-out infinite}@keyframes pulse{50%{opacity:.2}}',
    'nudge': ('.nudge{animation:nudge 3.6s ease-in-out infinite}'
              '@keyframes nudge{0%,78%,100%{transform:none}86%{transform:translate(4px,-4px)}}'),
    # Lines rest visible; each cycle they clear top to bottom and type back in.
    'type': ('.type{animation:type 11s steps(1) infinite both}'
             '@keyframes type{0%{opacity:1}86%{opacity:0}}'),
    'blink': '.blink{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}',
}

T = Typesetter()
out = []          # lettering and drawings, in paint order
hair = []         # hairlines, as path fragments
styles = []       # CSS for the drawings' moving parts
defs = []         # clip paths
y = 0

# GitHub cannot put a link inside an image, so the page is cut into strips
# that the README stacks flush: plain strips, and one strip per link.
strips = []       # finished strips, top to bottom
strip = {'name': 'profile-top', 'top': 0, 'label': '', 'href': PORTFOLIO}


def cut(at, name, label='', href=None):
    """End the current strip at `at` and start the next one there."""
    global out, hair, styles, defs, strip
    strips.append({**strip, 'bottom': at, 'out': out, 'hair': hair, 'styles': styles, 'defs': defs,
                   'glyphs': T.defs()})
    out, hair, styles, defs = [], [], [], []
    T.used = {}
    strip = {'name': name, 'top': at, 'label': label, 'href': href}


def boundary(name, label='', href=None, x0=M):
    """A hairline at y that closes the current strip, and the next strip below it."""
    rule(x0, R, y)
    cut(y + 1, name, label, href)


def moving(kind, body, delay=0.0):
    """Wrap a drawn element in one of the shared motions."""
    if MOTION[kind] not in styles:
        styles.append(MOTION[kind])
    style = f' style="animation-delay:{delay:.2f}s"' if delay else ''
    return f'<g class="{kind}"{style}>{body}</g>'


def anno(value, x, y, fill=INK, medium=False, anchor='start', size=ANNO):
    """Label lettering: mono, uppercase, tracked."""
    return T.line(value.upper(), x, y, 'monomed' if medium else 'mono', size, fill, TRACK, anchor)


def anno_width(value, size=ANNO):
    return T.width(value.upper(), 'mono', size, TRACK)


def arrow(x, y, delay=0.0, size=20):
    """The ↗ that marks a strip as a link; it nudges now and then."""
    return moving('nudge', T.line('↗', x, y, 'mono', size, INK, anchor='end'), delay)


def copy(value, x, y, width, face='text', size=24, leading=36, fill=INK, track=0.0, balance=False):
    """A wrapped paragraph; returns the baseline of its last line."""
    for index, line in enumerate(T.wrap(value, face, size, width, track, balance)):
        if index:
            y += leading
        out.append(T.line(line, x, y, face, size, fill, track))
    return y


def rule(x0, x1, y):
    hair.append(f'M{x0} {y}H{x1}')


def section(label, ruled=True):
    """A hairline across the page and the section's label in the margin.

    Returns the baseline shared by the label and the section's first line.
    """
    if ruled:
        rule(M, R, y)
    line, lines = '', []
    for word in label.split():  # labels wrap inside the margin column
        if line and anno_width(f'{line} {word}') > CX - M - 24:
            lines.append(line)
            line = word
        else:
            line = f'{line} {word}'.strip()
    for index, text in enumerate(lines + [line]):
        out.append(anno(text, M, y + 50 + index * 22, medium=True))
    return y + 50


def link_row(label, address, delay=0.0, x=CX):
    """One link row from y: label, address and arrow; the next boundary rules it off."""
    global y
    out.append(anno(label, x, y + 49, SOFT))
    out.append(T.line(address, x + 170, y + 53, 'text', 27, INK))
    out.append(arrow(R, y + 52, delay))
    y += ROW - 1


def domain(url):
    return re.sub(r'^(https?://|mailto:)(www\.)?', '', url).rstrip('/')


# ── Data ──────────────────────────────────────────────────────────────

days = json.loads((ROOT / 'assets/contributions.json').read_text(encoding='utf-8'))['days']
total = sum(day['count'] for day in days)
peak = max(day['count'] for day in days)
streak = best = 0
for day in days:
    streak = streak + 1 if day['count'] else 0
    best = max(best, streak)
updated = days[-1]['date']
year = updated[:4]
first_weekday = (date.fromisoformat(days[0]['date']).weekday() + 1) % 7  # Sunday = 0

# ── Masthead (links to the portfolio) ─────────────────────────────────

out.append(anno(f'{ISSUE} · {year}', M, 68, SOFT))
status_x = R - anno_width(STATUS)
out.append(moving('pulse', f'<rect x="{status_x - 19:.1f}" y="57.5" width="8" height="8" fill="{ACCENT}"/>'))
out.append(anno(STATUS, status_x, 68))

name_size, name_track = 140, -0.035
while T.width(NAME, 'display', name_size, name_track) > R - M:
    name_size -= 1
out.append(T.line(NAME, M - name_size * 0.045, 68 + 44 + name_size * 0.78, 'display', name_size, INK, name_track))
y = 68 + 44 + name_size * 0.78 + 62
y = copy(TAGLINE, M, y, R - M, 'light', 32, 42, INK, -0.012, balance=True)
out.append(anno(PLACE, M, y + 46, SOFT))
out.append(anno('Portfolio', R - 30, y + 46, anchor='end'))
out.append(arrow(R, y + 47, size=16))
y = round(y + 46 + 44)

# ── About ─────────────────────────────────────────────────────────────

boundary('profile-about', 'About and education')
base = section('About', ruled=False)
base = copy(STATEMENT, CX, base, R - CX, size=27, leading=38)
out.append(anno(MOTTO, CX, base + 38, SOFT))
y = base + 38 + 46

# ── Education ─────────────────────────────────────────────────────────

base = section('Education')
for index, (school, programme, when) in enumerate(EDUCATION):
    out.append(T.line(school, CX, base + 2, 'title', 26, INK, -0.02))
    out.append(anno(when, R, base, SOFT, anchor='end', size=14))
    base = copy(programme, CX, base + 38, R - CX, size=22.5, leading=33, fill=SOFT)
    if index < len(EDUCATION) - 1:
        base += 56
y = base + 50

# ── Elsewhere ─────────────────────────────────────────────────────────

for index, (slug, label, address, href) in enumerate(ELSEWHERE):
    boundary(f'row-{slug}', f'{label}: {address}', href, x0=M if not index else CX)
    if not index:
        section('Elsewhere', ruled=False)
    link_row(label, address, index * 0.25)

# ── Work ──────────────────────────────────────────────────────────────

ART_W, ART_H = 250, 172
for number, project in enumerate(PROJECTS, 1):
    cta, href = project['link']
    boundary(f'profile-work-{project["slug"]}', f'{project["title"]} — {cta}', href, x0=M if number == 1 else CX)
    if number == 1:
        section('Work', ruled=False)
    base = y + 50
    top = y
    out.append(anno(f'{number:02d}', CX, base, SOFT))
    out.append(T.line(project['title'], CX + 52, base + 2, 'title', 33, INK, -0.02))
    measure = R - CX - 52 - ART_W - 40
    tag = copy(project['tag'].upper(), CX + 52, base + 38, measure, 'monomed', 13, 20, ACCENT, TRACK)
    line = copy(project['text'], CX + 52, tag + 38, measure, size=22.5, leading=33)
    out.append(anno(project['stack'], CX + 52, line + 38, SOFT, size=14))
    out.append(anno(f'{cta} ↗', CX + 52, line + 76, medium=True, size=14))
    bottom = max(line + 76, top + 28 + ART_H) + 40
    drawing = render(MODELS[project['model']](), ART_W, ART_H, R - ART_W / 2, (top + bottom) / 2 + 4,
                     f'c{number}_', stroke=1.15)
    out.append(drawing['svg'])
    defs.append(drawing['defs'])
    styles.append(drawing['css'])
    y = bottom
    if project.get('live'):
        boundary(f'row-live-{project["slug"]}', f'{project["title"]} — live demo: {project["live"]}',
                 f'https://{project["live"]}', x0=CX)
        link_row('Live demo', project['live'], number * 0.3, x=CX + 52)

# ── About, in code · Toolkit ──────────────────────────────────────────

boundary('profile-skills', 'About, in code, and toolkit')
base = section('About, in code', ruled=False)
code_size = 18
advance = code_size * 0.6
box_top = base - 30
for index, source in enumerate(CODE):
    line = base + 8 + index * 31
    out.append(T.line(f'{index + 1}', CX + 40, line, 'mono', 13, SOFT, anchor='end'))
    x = CX + 64
    typed = ''
    # Values in ink; keys, brackets and punctuation in the softer ink.
    for part in re.split(r'("[^"]*"(?!:))', source):
        if part.strip():
            lead = len(part) - len(part.lstrip())
            fill = INK if part.startswith('"') or '=' in part else SOFT
            typed += T.line(part.strip(), x + lead * advance, line, 'mono', code_size, fill)
        x += len(part) * advance
    out.append(moving('type', typed, index * 0.32))
last = base + 8 + (len(CODE) - 1) * 31
out.append(moving('blink', f'<rect x="{CX + 64 + advance * 1.5:.1f}" y="{last - 15}" width="{advance:.1f}" '
                           f'height="19" fill="{ACCENT}"/>'))
box_bottom = last + 26
hair.append(f'M{CX} {box_top}H{R}V{box_bottom}H{CX}ZM{CX + 52} {box_top}V{box_bottom}')
y = box_bottom + 50

base = section('Toolkit')
for index, (group, items) in enumerate(TOOLKIT):
    out.append(anno(group, CX, base, SOFT))
    # No-break spaces keep each item whole and its separator on the item's line.
    kept = ' · '.join(item.replace(' ', ' ') for item in items.split(' · '))
    base = copy(kept, CX, base + 40, R - CX, size=25, leading=36)
    if index < len(TOOLKIT) - 1:
        base += 54
y = base + 50

# ── Recognition ───────────────────────────────────────────────────────

for index, (slug, award, details, href) in enumerate(RECOGNITION):
    if not index:
        boundary(f'profile-award-{slug}', award, href)
        base = section('Recognition', ruled=False)
    else:
        cut(base - 44, f'profile-award-{slug}', award, href)
    out.append(moving('pulse', f'<rect x="{CX}" y="{base - 16}" width="9" height="9" fill="{ACCENT}"/>',
                      index * 0.6))
    line = copy(award, CX + 26, base + 2, R - CX - 26 - (40 if href else 0), 'title', 30, 40, INK, -0.02)
    if href:
        out.append(arrow(R, base, index * 0.4))
    for detail_index, detail in enumerate(details):
        line = copy(detail, CX + 26, line + (42 if not detail_index else 34), R - CX - 26, size=22.5, leading=33,
                    fill=SOFT if not detail_index else INK)
    if href:
        out.append(anno(domain(href), CX + 26, line + 38, medium=True, size=13))
        line += 38
    base = line + 62
y = base - 62 + 50

# ── Contribution skyline ──────────────────────────────────────────────

base = section('Contribution skyline')
stat_y = base + 22 + 60
for label, value in (('Total', f'{total:,}'), ('Peak / day', str(peak)), ('Longest streak', f'{best} days')):
    out.append(anno(label, M, stat_y, SOFT, size=13))
    out.append(T.line(value, M, stat_y + 42, 'title', 34, INK, -0.02))
    stat_y += 96
SKY_H = 330
sky_top = base - 34
city = skyline(days, first_weekday, R - CX, SKY_H, (CX + R) / 2, sky_top + SKY_H / 2)
months = 'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()
ticks = ''
for when, (mx, my) in city['months'][1:]:
    ticks += f'M{mx:.1f} {my + 5:.1f}v8'
    out.append(anno(months[int(when[5:7]) - 1], mx, my + 31, SOFT, anchor='middle', size=11.5))
out.append(f'<path d="{ticks}" stroke="{SOFT}"/>')
out.append(city['svg'])
styles.append(city['css'])
(px, py), peak_day = city['peak']
label = f'Peak · {peak_day["count"]} · {peak_day["date"]}'
side = -1 if px + 36 + anno_width(label, 13.5) > R else 1  # letter towards the open side
out.append(f'<path d="M{px:.1f} {py - 6:.1f}V{sky_top + 14}h{14 * side}" fill="none" stroke="{ACCENT}" stroke-width="1.3"/>')
out.append(moving('pulse', f'<rect x="{px - 2.5:.1f}" y="{py - 8.5:.1f}" width="5" height="5" fill="{ACCENT}"/>'))
out.append(anno(label, px + 22 * side, sky_top + 19, ACCENT, medium=True, size=13.5,
                anchor='end' if side < 0 else 'start'))
line = copy(SKYLINE_NOTE, CX, sky_top + SKY_H + 34, R - CX, size=21, leading=31, fill=SOFT)
out.append(anno(f'{days[0]["date"]} — {days[-1]["date"]} · refreshed daily by GitHub Actions', CX, line + 38,
                SOFT, size=13))
y = max(line + 38, stat_y - 54) + 50

# ── Let's build (links to email) ──────────────────────────────────────

boundary('profile-contact', f"Let's build — write to {EMAIL}", f'mailto:{EMAIL}')
base = section("Let's build", ruled=False)
y = copy(LETS_BUILD, CX, base + 6, R - CX, 'light', 34, 46, INK, -0.012, balance=True)
out.append(anno(f'Write to me · {EMAIL}', CX, y + 50, medium=True))
out.append(arrow(R, y + 51))
y += 50 + 52

rule(M, R, y)
out.append(anno(f'{ISSUE} · {year} · {FOOTER}', M, y + 42, SOFT, size=13.5))
out.append(anno(f'Updated {updated}', R, y + 42, SOFT, anchor='end', size=13.5))
H = round(y + 78)

# ── Assembly ──────────────────────────────────────────────────────────

description = (
    f'{NAME} — {ROLE}. {TAGLINE} {STATEMENT} {MOTTO} Education: '
    + ' '.join(f'{school}, {programme} ({when}).' for school, programme, when in EDUCATION) + ' Work: '
    + ' '.join(f'{i}. {p["title"]} — {p["tag"]}. {p["text"]} ({p["stack"]}).' for i, p in enumerate(PROJECTS, 1))
    + ' Toolkit: ' + '; '.join(f'{group}: {items}' for group, items in TOOLKIT) + '. Recognition: '
    + ' '.join(f'{award} — {"; ".join(details)}.' for _, award, details, _ in RECOGNITION)
    + f' Contribution skyline: {total} contributions from {days[0]["date"]} to {days[-1]["date"]}, '
    f'peak {peak} in a day, longest streak {best} days. {LETS_BUILD}')

cut(H, '')
written = set()
for index, part in enumerate(strips):
    top, height = part['top'], part['bottom'] - part['top']
    title = f'{NAME} — {ROLE}' if not index else part['label']
    desc = f'<desc>{escape(description)}</desc>' if not index else ''
    motion = ''.join(dict.fromkeys(part['styles']))
    style = f'<style>@media (prefers-reduced-motion:no-preference){{{motion}}}</style>' if motion else ''
    (ROOT / f'assets/{part["name"]}.svg').write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 {top} {W} {height}" '
        f'role="img"><title>{escape(title)}</title>{desc}{style}'
        f'<defs>{"".join(part["defs"])}{part["glyphs"]}</defs>'
        # The page's paper and border, drawn whole and cropped by each strip.
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" fill="{PAPER}" stroke="{INK}" stroke-opacity=".26"/>'
        f'<path d="M0 5H{W}" stroke="{INK}" stroke-width="10"/>'
        f'<path d="{"".join(part["hair"])}" fill="none" stroke="{INK}" stroke-opacity=".26"/>'
        + ''.join(part['out']) + '</svg>', encoding='utf-8', newline='\n')
    written.add(f'{part["name"]}.svg')

# Strips from an earlier layout would linger in assets/ otherwise.
for stale in [*ROOT.glob('assets/profile-*.svg'), *ROOT.glob('assets/row-*.svg')]:
    if stale.name not in written:
        stale.unlink()

# The README stacks the strips flush; whitespace between them would open gaps.
summary = (f'{NAME} — {ROLE} at ESCOM / IPN and full-stack developer. Open to job opportunities and '
           'project collaborations. Opens the portfolio.')
tags = []
for index, part in enumerate(strips):
    alt = escape(summary if not index else part['label'], quote=True)
    img = f'<img src="./assets/{part["name"]}.svg" align="top" alt="{alt}">'
    tags.append(f'<a href="{escape(part["href"], quote=True)}">{img}</a>' if part['href'] else img)
(ROOT / 'README.md').write_text(f'<p>{"".join(tags)}</p>\n', encoding='utf-8', newline='\n')

print(f'Composed profile: {W} × {H} in {len(strips)} strips, updated {updated}')
