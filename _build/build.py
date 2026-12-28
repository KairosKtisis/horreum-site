#!/usr/bin/env python3
"""horreum.cloud page generator (v4, "the Atlas").

Run from the repo root:  python3 _build/build.py
Writes every .html page at the root from the shell and page bodies below. Legal pages take their
text from _build/legal/*.html, which is the wording the store listings point at: restyle freely,
do not reword. If you hand-edit a generated page, don't run this afterwards.

Product shots live in assets/shots/. To swap one, replace the file and update SHOTS (size, alt).
"""
import os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = '49'
APPSTORE = 'https://apps.apple.com/us/app/id6812951302'
PLAY = 'https://play.google.com/store/apps/details?id=cloud.horreum.app'
APP = 'https://app.horreum.cloud'
MAIL = 'gabriel@horreum.cloud'

# key: (file, width, height, frame, alt, os).  frame: 'framed' (device drawn into the image, as the Midnight set is)
# or 'iphone' | 'android' for a bare screen that gets a CSS body.  os: 'iphone' | 'android', shown in captions.
# Source: Midnight-theme frames in /home/claude/site-shots/frames, resized to 620px wide.
SHOTS = {
    'locker':     ('n-iphone-m01-locker.webp', 620, 1278, 'framed', 'Locker page on iPhone in the night theme: a dark wood cabinet holding four bottles, with 23 bottles and 19 wines counted above', 'iphone'),
    'atlas':      ('n-android-m02-atlas.webp', 620, 1322, 'framed', 'Atlas on an Android phone: a globe at night with gold pins over Napa Valley, Champagne and Mendoza', 'android'),
    'collection': ('n-iphone-m04-collection-bottles.webp', 620, 1278, 'framed', 'Collection on iPhone: label-less bottle renders beside each wine’s name, region and tasting note', 'iphone'),
    'history':    ('n-iphone-m06-history.webp', 620, 1278, 'framed', 'History on iPhone: a bottle enjoyed with a five-star review, a year-in-the-cellar summary and bottles added to a locker', 'iphone'),
    'scan-a':     ('n-android-s01-scan.webp', 620, 1322, 'framed', 'Staff Scan screen on an Android phone: a large Scan now button, with a field to type a tag code instead', 'android'),
    'scan':       ('n-iphone-s01-scan.webp', 620, 1278, 'framed', 'Staff Scan screen on iPhone: a large Scan now button, with a field to type a tag code instead', 'iphone'),
    'find-a':     ('n-android-s02-find.webp', 620, 1322, 'framed', 'Find a bottle on an Android phone: a member’s Cabernet, its locker number, three bottles listed by storage spot and tag code, and a Scan a tag button', 'android'),
    'find':       ('n-iphone-s02-find.webp', 620, 1278, 'framed', 'Find a bottle on iPhone: a member’s Cabernet, its locker number, three bottles listed by storage spot and tag code, and a Scan a tag button', 'iphone'),
    'overview':   ('n-iphone-s03-overview.webp', 620, 575, 'framed', 'Top of a manager’s overview on iPhone: open requests and pulls needing approval', 'iphone'),
}
SHOTS_OVERRIDE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots.py')
if os.path.exists(SHOTS_OVERRIDE):
    exec(open(SHOTS_OVERRIDE).read())

OS_NAME = {'iphone': 'iPhone', 'android': 'Android'}

# key -> (mp4, poster): a short muted loop laid exactly over the screen of that framed shot. site.js starts it
# when it scrolls into view and leaves the poster under reduced motion.
FILMS = {'locker': ('locker-open.mp4', 'locker-open-poster.webp')}

def phone(key, cls='', eager=False, film=True):
    f, w, h, dev, alt = SHOTS[key][:5]
    vid = ''
    if film and key in FILMS:
        vid = ('<video class="screen-film" muted loop playsinline preload="none" poster="/assets/shots/%s?v=%s" data-film aria-hidden="true" tabindex="-1" disablepictureinpicture>'
               '<source src="/assets/shots/%s?v=%s" type="video/mp4"></video>') % (FILMS[key][1], V, FILMS[key][0], V)
    c = 'phone' + (' phone--android' if dev == 'android' else '') + (' phone--framed' if dev == 'framed' else '') + (' ' + cls if cls else '')
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return ('<div class="%s"><div class="phone-body"><img src="/assets/shots/%s?v=%s" width="%d" height="%d" %s decoding="async" alt="%s">%s</div></div>'
            % (c, f, V, w, h, load, html.escape(alt, quote=True), vid))

def os_of(key):
    d = SHOTS[key][3]
    if len(SHOTS[key]) > 5: d = SHOTS[key][5]
    return OS_NAME.get(d, '')

def fig(key, title=None, text=None, cls=''):
    cap = ''
    if title:
        o = os_of(key)
        cap = '<figcaption><b>%s%s</b>%s</figcaption>' % (title, ('<span class="os">%s</span>' % o) if o else '', text or '')
    return '<figure>%s%s</figure>' % (phone(key, cls), cap)

APPLE_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12.152 6.896c-.948 0-2.415-1.078-3.96-1.04-2.04.027-3.91 1.183-4.961 3.014-2.117 3.675-.546 9.103 1.519 12.09 1.013 1.454 2.208 3.09 3.792 3.039 1.52-.065 2.09-.987 3.935-.987 1.831 0 2.35.987 3.96.948 1.637-.026 2.676-1.48 3.676-2.948 1.156-1.688 1.636-3.325 1.662-3.415-.039-.013-3.182-1.221-3.22-4.857-.026-3.04 2.48-4.494 2.597-4.559-1.429-2.09-3.623-2.324-4.39-2.376-2-.156-3.675 1.09-4.61 1.09zM15.53 3.83c.843-1.012 1.4-2.427 1.245-3.83-1.207.052-2.662.805-3.532 1.818-.78.896-1.454 2.338-1.273 3.714 1.338.104 2.715-.688 3.559-1.701"/></svg>'
PLAY_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#00d7fe" d="M1.337.924a1.486 1.486 0 0 0-.112.568v21.017c0 .217.045.419.124.6l11.155-11.087L1.337.924z"/><path fill="#00f076" d="M13.544 10.989l3.258-3.238L3.45.195a1.466 1.466 0 0 0-.946-.179l11.04 10.973z"/><path fill="#ff3a44" d="M13.544 13.056l-11 10.933c.298.036.612-.016.906-.183l13.324-7.54-3.23-3.21z"/><path fill="#ffd500" d="M22.018 13.298l-3.919 2.218-3.515-3.493 3.543-3.521 3.891 2.202a1.49 1.49 0 0 1 0 2.594z"/></svg>'

def stores(cls=''):
    return ('<div class="stores%s">'
            '<a class="store" href="%s" aria-label="Download on the App Store">%s<span><small>Download on the</small>App Store</span></a>'
            '<a class="store" href="%s" aria-label="Get it on Google Play">%s<span><small>Get it on</small>Google Play</span></a>'
            '</div>') % ((' ' + cls) if cls else '', APPSTORE, APPLE_SVG, PLAY, PLAY_SVG)

NAV = [('/venues', 'Venues'), ('/members', 'Members'), ('/about', 'About')]

def shell(path, title, desc, body, *, home=False, dock=True, index=True, scripts='', head='', dock_cta=None):
    url = 'https://horreum.cloud' + ('' if path == '/' else path)
    if path == '/': url += '/'
    t, d = html.escape(title, quote=True), html.escape(desc, quote=True)
    nav = ''.join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if h == path else '', n) for h, n in NAV)
    robots = '' if index else '<meta name="robots" content="noindex">\n'
    dock_html = ('<div class="dock"><span class="brand"><img src="/assets/img/glyph.svg" alt="" width="24" height="24">Horreum</span>%s</div>'
                 % (dock_cta or '<a class="btn btn--sm" href="/contact">Request a demo</a>')) if dock else ''
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{t}</title>
<meta name="description" content="{d}">
{robots}<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Horreum">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="https://horreum.cloud/assets/img/og.jpg?v={V}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Horreum: the Atlas globe at night with a gold pin over Champagne, beside the line “Your wine lockers hold the world.”">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="https://horreum.cloud/assets/img/og.jpg?v={V}">
<meta name="theme-color" content="#070a12">
<meta name="color-scheme" content="dark">
<link rel="icon" href="/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/schibsted-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={V}">
<script>document.documentElement.className='js';</script>
{head}</head>
<body{'' if dock else ' class="no-dock"'}>
<a class="skip" href="#main">Skip to content</a>
<header class="top">
  <div class="wrap">
    <a class="brand" href="/" aria-label="Horreum home"><img src="/assets/img/glyph.svg" alt="" width="30" height="30">Horreum</a>
    <nav aria-label="Main">{nav}</nav>
    <div class="right">
      <a class="signin" href="{APP}">Sign in</a>
      <a class="btn btn--sm" href="/contact">Request a demo</a>
    </div>
    <button class="menu-btn" type="button" data-menu aria-expanded="false" aria-controls="menu">Menu</button>
  </div>
</header>
<div class="sheet" id="menu">
  <div class="bar">
    <a class="brand" href="/" aria-label="Horreum home"><img src="/assets/img/glyph.svg" alt="" width="27" height="27">Horreum</a>
    <button class="menu-btn" type="button" data-menu aria-expanded="false" aria-controls="menu">Close</button>
  </div>
  <nav aria-label="Menu">
    <a href="/venues">Venues</a><a href="/members">Members</a><a href="/about">About</a>
    <a class="minor" href="/support">Support</a><a class="minor" href="/security">Security</a>
  </nav>
  <div class="actions">
    <a class="btn" href="/contact">Request a demo</a>
    <a class="btn btn--line" href="{APP}">Sign in</a>
  </div>
</div>

<main id="main">
{body.strip()}
</main>

<footer class="foot">
  <div class="wrap">
    <div>
      <a class="brand" href="/"><img src="/assets/img/glyph.svg" alt="" width="30" height="30">Horreum</a>
      <p class="about">Wine locker software for restaurants and country clubs, with an app for their members.</p>
      {stores()}
    </div>
    <nav aria-label="Product"><h2>Product</h2><a href="/venues">Venues</a><a href="/members">Members</a><a href="/contact">Demo</a><a href="{APP}">Sign in</a></nav>
    <nav aria-label="Company"><h2>Company</h2><a href="/about">About</a><a href="/contact?kind=contact">Contact</a><a href="/support">Support</a></nav>
    <nav aria-label="Legal"><h2>Legal</h2><a href="/security">Security</a><a href="/privacy">Privacy</a><a href="/terms">Terms</a><a href="/delete-account">Delete account</a></nav>
    <p class="legal">© <span data-hz="year">2026</span> HORREUM LLC, Grand Rapids, Michigan</p>
  </div>
</footer>

{dock_html}
<div class="upright" role="alert">Turn your phone upright</div>
<script src="/assets/site.js?v={V}" defer></script>
{scripts}</body>
</html>
'''

def close(h2='See it on your floor.', sub='A thirty-minute walkthrough with the person who built it.'):
    return f'''
<section class="band close">
  <div class="wrap">
    <div>
      <h2>{h2}</h2>
      <p class="sub">{sub}</p>
      <div class="cta">
        <a class="btn" href="/contact">Request a demo</a>
        <a class="link" href="mailto:{MAIL}">{MAIL}</a>
      </div>
    </div>
    <dl class="facts">
      <div><dt>Pricing</dt><dd><a href="/contact?kind=pricing">Contact for pricing</a></dd></div>
      <div><dt>Apps</dt><dd>App Store and Google Play</dd></div>
      <div><dt>Branding</dt><dd>Your venue’s name throughout</dd></div>
    </dl>
  </div>
</section>'''

PAGES = {}

# Structured data, as on the previous site (home only).
JSONLD = ('<script type="application/ld+json">{"@context": "https://schema.org", "@type": "Organization", "name": "Horreum", "legalName": "HORREUM LLC", "url": "https://horreum.cloud", "logo": "https://horreum.cloud/assets/img/icon-512.png", "email": "gabriel@horreum.cloud", "address": {"@type": "PostalAddress", "addressLocality": "Grand Rapids", "addressRegion": "MI", "addressCountry": "US"}, "sameAs": []}</script>\n'
          '<script type="application/ld+json">{"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Horreum", "applicationCategory": "BusinessApplication", "operatingSystem": "Web, iOS, Android", "description": "Wine locker management for restaurants and country clubs, with a member app.", "url": "https://app.horreum.cloud", "publisher": {"@type": "Organization", "name": "HORREUM LLC"}}</script>\n')

# ── Home ─────────────────────────────────────────────────────────────────────
PAGES['index'] = dict(path='/', title='Horreum: wine locker programs, run from a phone',
    desc='Horreum runs a venue’s wine locker program. Staff stock and pull QR-tagged bottles from their phones; members see every bottle they keep with you, pinned to where it was grown.',
    scripts='<script src="/assets/globe.js?v=%s" defer></script>\n' % V, head=JSONLD,
    body=f'''
<section class="hero">
  <div class="atlas" aria-hidden="true">
    <canvas id="atlas-canvas"></canvas>
    <div class="atlas-label" id="atlas-label">
      <span class="ring"></span>
      <span class="text"><span class="atlas-place"></span><span class="atlas-bottle"></span></span>
    </div>
  </div>
  <div class="wrap">
    <h1>Your wine lockers hold the world.</h1>
    <p class="lede">Horreum runs your locker program and puts each member’s bottles in an app.</p>
    <div class="cta">
      <a class="btn" href="/contact">Request a demo</a>
      <a class="link" href="#venues">See how it works</a>
    </div>
  </div>
  {stores()}
</section>

<section class="band venue" id="venues">
  <div class="wrap">
    <div class="words">
      <h2>Staff run it from phones they already carry.</h2>
      <p class="intro">A wine locker program keeps members’ bottles at your venue between visits. Running one well takes real care. Horreum keeps that care and takes record keeping off your team’s hands.</p>
      <ol class="life">
        <li><b>Tag</b>Horreum ships QR tags to your venue. One goes on each bottle.</li>
        <li><b>Stock</b>Scan a bottle’s tag, then pick its wine from your catalog or enter its basics. That bottle now sits in its member’s locker.</li>
        <li><b>Pull</b>Scan again when a bottle is opened. Each pull is recorded against that exact bottle, whether poured in-house or boxed to go.</li>
        <li><b>Answer</b>Members request bottles from your list and message your team. Requests wait in one queue until someone fulfills them.</li>
      </ol>
      <p class="more"><a class="link" href="/venues">More for venues</a></p>
    </div>
    <div class="shots swipe">
      {fig('find-a', 'Find a bottle', 'Whose they are, where each one sits, which tag each wears.')}
      {fig('scan', 'Scan', 'One button to stock a bottle or log a pull.')}
    </div>
  </div>
</section>

<section class="band member" id="members">
  <div class="wrap">
    <div class="split-head">
      <h2>Members get a locker they can open from anywhere.</h2>
      <div>
        <p class="intro">It carries your venue’s name and your wine list. They see their own bottles, kept well, and a reason to add another.</p>
        <p class="more"><a class="link" href="/members">More for members</a></p>
      </div>
    </div>
    <div class="row4 swipe">
      {fig('locker', 'Locker', 'Their bottles in a cabinet that opens with a twist of its lock.')}
      {fig('atlas', 'Atlas', 'NASA imagery, with a pin wherever their wines were grown.')}
      {fig('collection', 'Collection', 'Every bottle with its tasting note, ready to print or share.')}
      {fig('history', 'History', 'Bottles enjoyed and rated, with keepsake photos.')}
    </div>
  </div>
</section>
{close()}
''')

# ── Venues ───────────────────────────────────────────────────────────────────
QR = ('<svg viewBox="0 0 21 21" aria-hidden="true" shape-rendering="crispEdges"><path fill="#10131b" d="'
      'M0 0h7v7H0zM14 0h7v7h-7zM0 14h7v7H0z"/><path fill="#f3efe6" d="M1 1h5v5H1zM15 1h5v5h-5zM1 15h5v5H1z"/>'
      '<path fill="#10131b" d="M2 2h3v3H2zM16 2h3v3h-3zM2 16h3v3H2zM8 0h1v2H8zM10 1h2v1h-2zM12 3h1v3h-1zM8 4h2v1H8zM9 6h2v2H9zM0 8h2v1H0zM3 9h2v1H3zM6 8h1v3H6z'
      'M8 10h3v1H8zM12 8h2v2h-2zM15 9h1v2h-1zM17 8h2v1h-2zM20 9h1v3h-1zM0 11h1v2H0zM2 12h3v1H2zM9 12h1v3H9zM11 12h2v2h-2zM14 12h2v1h-2zM17 11h2v2h-2z'
      'M8 16h2v1H8zM11 15h1v3h-1zM13 15h3v2h-3zM17 14h1v2h-1zM19 15h2v1h-2zM8 18h1v3H8zM10 19h2v1h-2zM13 18h1v3h-1zM15 18h2v1h-2zM18 17h2v2h-2zM15 20h3v1h-3zM20 20h1v1h-1z"/></svg>')

PAGES['venues'] = dict(path='/venues', title='Horreum for venues: run a wine locker program from your team’s phones',
    desc='One record of members, lockers and every bottle. Staff scan a QR tag to stock or pull; managers see what moved. For restaurants and country clubs with wine locker programs.',
    body=f'''
<section class="head head--split">
  <div class="wrap">
    <div>
      <h1>Run your locker program from your team’s phones.</h1>
      <p class="lede">One record of members, lockers and every bottle. Staff scan a QR tag to stock or pull. Managers see what moved and what’s waiting.</p>
      <div class="cta">
        <a class="btn" href="/contact">Request a demo</a>
        <a class="link" href="/contact?kind=pricing">Contact for pricing</a>
      </div>
    </div>
    <figure class="lit">{phone('scan-a', eager=True)}</figure>
  </div>
</section>

<section class="band trace" id="bottle">
  <div class="wrap">
    <div class="trace-fig" aria-hidden="true">
      <div class="bottle">
        <img src="/assets/img/bottle-tag.webp?v={V}" width="480" height="1584" alt="" decoding="async">
        <img class="num" src="/assets/img/bottle-tag-7.webp?v={V}" width="480" height="1584" alt="" decoding="async">
      </div>
      <p class="state">
        <span class="on"><b>Tag HRM-K7M2QXA</b>On a bottle, not yet in a locker</span>
        <span><b>Locker 7</b>Sitting in bar cooler</span>
        <span><b>Pulled Saturday, 7:52 pm</b>Poured in-house, approved by a manager</span>
        <span><b>Tag HRM-K7M2QXA</b>Reclaimed, ready for another bottle</span>
      </p>
    </div>
    <div>
      <h2>One bottle, start to finish.</h2>
      <p class="intro">Every bottle in your program wears a QR tag. Follow one.</p>
      <div class="trace-strip" aria-hidden="true">
        <span class="pic">
          <img src="/assets/img/bottle-tag-side.webp?v={V}" width="405" height="240" alt="" decoding="async">
          <img class="num" src="/assets/img/bottle-tag-side-7.webp?v={V}" width="405" height="240" alt="" decoding="async">
        </span>
        <p class="state">
          <span class="on"><b>Tag HRM-K7M2QXA</b>On a bottle, not yet in a locker</span>
          <span><b>Locker 7</b>Sitting in bar cooler</span>
          <span><b>Pulled Saturday, 7:52 pm</b>Approved by a manager</span>
          <span><b>Tag HRM-K7M2QXA</b>Ready for another bottle</span>
        </p>
      </div>
      <ol class="steps" style="margin-top:clamp(40px,5vw,72px)">
        <li>
          <h3>Tag</h3>
          <p>Horreum ships QR tags to your venue, already registered to you. One goes on each bottle.</p>
          <p class="now"><b>Tag HRM-K7M2QXA</b> on a bottle, not yet in a locker</p>
        </li>
        <li>
          <h3>Stock</h3>
          <p>Scan its tag, then pick that wine from your catalog or enter its basics. Choose a locker and where it physically sits: bar cooler, walk‑in, cellar. The locker number goes on the tag in wet‑erase marker.</p>
          <p class="now"><b>Locker 7</b> sitting in bar cooler</p>
        </li>
        <li>
          <h3>Pull</h3>
          <p>Scan again when it’s opened, and that exact bottle leaves its locker, poured in-house or boxed to go. Servers submit a pull; a manager approves it.</p>
          <p class="now"><b>Pulled Saturday, 7:52 pm</b> approved by a manager</p>
        </li>
        <li>
          <h3>Reuse</h3>
          <p>A pulled bottle’s tag comes back. Wipe the number away, reclaim it, and it’s ready for another bottle.</p>
          <p class="now"><b>Tag HRM-K7M2QXA</b> ready for another bottle</p>
        </li>
      </ol>
    </div>
  </div>
</section>

<section class="band moment">
  <div class="wrap">
    <div>
      <p class="big">At 7:45 on a Saturday, a member asks for their Cabernet.</p>
      <p class="intro">They tap it in their collection and show your server a code. One scan names its locker, where it sits and which tag it wears.</p>
      <p class="intro">Scan a bottle in hand and Horreum confirms it, or tells you it belongs to someone else. A wrong bottle never leaves your cooler.</p>
    </div>
    {fig('find', 'Find a bottle', 'Whose they are, where each one sits, which tag each wears.', cls='lit')}
  </div>
</section>

<section class="band duo">
  <div class="wrap">
    <div>
      <h2>Managers see your whole program at once.</h2>
      <dl class="spec">
        <div><dt>Roles and approvals</dt><dd>Each account carries its own permissions: add bottles, log pulls, approve pulls, edit your catalog, manage tags. Floor staff submit and managers approve.</dd></div>
        <div><dt>Activity</dt><dd>Every add, pull, request and change, with who did it and when. Corrections are new entries, so history stays intact.</dd></div>
        <div><dt>Catalog and notes</dt><dd>Your list with vintages, varietals and regions. Horreum writes a guest-ready tasting note for every wine.</dd></div>
        <div><dt>Members</dt><dd>Add a member and send an invitation; they set up their account with a code sent to their email. Announcements reach everyone. Conversations stay one to one.</dd></div>
        <div><dt>Payments, if you want them</dt><dd>Members can pay for requested bottles in their app through your own Stripe account. Or keep invoicing as you do now.</dd></div>
        <div><dt>Your brand</dt><dd>Your logo and themes on members’ phones, your locker finish in their locker.</dd></div>
      </dl>
    </div>
    <figure class="peek">{phone('overview')}<figcaption><b>Overview<span class="os">iPhone</span></b>Open requests and pulls waiting on approval come first.</figcaption></figure>
  </div>
</section>

<section class="band setup">
  <div class="wrap">
    <div class="split-head">
      <h2>Members are imported. Bottles are scanned in.</h2>
      <p class="intro">We import your member and locker records from wherever they live today: a spreadsheet, a binder, a PDF from your last count. Bottles are different. Each one is tagged and scanned into its locker by hand. That’s real work, and it’s why your record is exact from day one.</p>
    </div>
    <ul class="plain" style="margin-top:44px">
      <li>Plan on a couple of minutes a bottle, more when a wine is new to your catalog. Several hundred bottles is a few afternoons for two people.</li>
      <li>Your first tags arrive registered to your venue.</li>
      <li>Staff accounts are created with the right roles. Members are invited when you say so.</li>
      <li>All you need is phones your team already carries.</li>
    </ul>
  </div>
</section>
{close()}
''')

# ── Members ──────────────────────────────────────────────────────────────────
def feature(key, h2, text, flip=False, extra=''):
    return f'''
<section class="band feature{' feature--flip' if flip else ''}">
  <div class="wrap">
    <figure class="lit">{phone(key)}</figure>
    <div>
      <h2>{h2}</h2>
      <p class="intro">{text}</p>{extra}
    </div>
  </div>
</section>'''

PAGES['members'] = dict(path='/members', title='Horreum for members: your wine locker on your phone',
    dock_cta='<a class="btn btn--sm" href="#start" data-store>Get the app</a>',
    desc='If your venue keeps wine for you, Horreum shows every bottle in your locker, where it was grown and what you’ve opened. For iPhone and Android.',
    body=f'''
<section class="door door--hero">
  <img src="/assets/img/facade-night.webp?v={V}" width="880" height="1380" alt="Horreum’s sign-in screen: a brick storehouse front at night, two lanterns lit beside its door, Horreum lettered on a stone plaque above" fetchpriority="high" decoding="async">
  <div class="wrap">
    <h1>Your bottles, wherever you are.</h1>
    <p class="lede">If your venue keeps wine for you, Horreum is how you see it: every bottle in your locker, where it was grown and what you’ve opened.</p>
    <div class="cta">{stores()}</div>
    <p class="note" style="margin-top:22px;max-width:25em">You come in through this door. It’s lit by the real sun and moon at your time of day, in your venue’s weather.</p>
  </div>
</section>
{feature('locker', 'Your locker, as a room you can open.', 'Your bottles stand in a cabinet set in a plaster wall, in light that follows the sun. Twist its lock and it opens.')}
{feature('atlas', 'See where each bottle was grown.', 'Atlas is a globe built from NASA imagery, with a gold pin on every region your bottles come from. Turn it, zoom in and request a bottle from somewhere you haven’t tried.', flip=True)}
{feature('collection', 'Every bottle comes with its story.', 'Each wine carries a tasting note and an account of its people and place. Your whole collection prints or shares as one sheet.')}
{feature('history', 'What you opened, and how it was.', 'Rate a bottle, keep a line about that evening and hold on to a keepsake photo if your venue took one.', flip=True)}

<section class="band table">
  <div class="wrap">
    <h2>At your table.</h2>
    <dl class="spec">
      <div><dt>Have a bottle brought out</dt><dd>Tap a bottle and show your server its code. They scan it and go straight to your bottle.</dd></div>
      <div><dt>Request a bottle</dt><dd>Ask for one from your venue’s list. Your venue confirms it and it lands in your locker.</dd></div>
      <div><dt>Message your venue</dt><dd>Send its team a note. Announcements from your venue arrive in your app.</dd></div>
    </dl>
  </div>
</section>

<section class="band start" id="start">
  <div class="wrap">
    <div>
      <h2>Getting started takes a minute.</h2>
      <div class="cta" style="margin-top:30px">{stores()}</div>
      <p class="more"><a class="link" href="{APP}">Sign in on the web</a></p>
    </div>
    <ol class="steps">
      <li><h3>Your venue invites you</h3><p>An email arrives once your venue sets up your locker.</p></li>
      <li><h3>Get the app</h3><p>Download Horreum for iPhone or Android. It also runs in a browser at app.horreum.cloud.</p></li>
      <li><h3>Confirm it’s you</h3><p>Enter your email and a six-digit code we send, then choose a password.</p></li>
    </ol>
  </div>
</section>

<section class="band close">
  <div class="wrap">
    <div>
      <h2>Not a member yet? Ask your venue about lockers.</h2>
      <p class="sub">Horreum comes through venues that keep wine for their members. If yours doesn’t offer it yet, we’d be glad to talk with them.</p>
      <div class="cta">
        <a class="btn" href="/contact?kind=contact">Introduce us</a>
        <a class="link" href="/support">Help for members</a>
      </div>
    </div>
  </div>
</section>
''')

# ── About ────────────────────────────────────────────────────────────────────
PAGES['about'] = dict(path='/about', title='About Horreum',
    desc='Horreum is wine locker software for restaurants and country clubs, founded by Gabriel Collins. HORREUM LLC, Grand Rapids, Michigan.',
    body=f'''
<section class="head">
  <div class="wrap">
    <h1>About Horreum</h1>
    <p class="lede">Wine locker software for restaurants and country clubs, made in Grand Rapids, Michigan.</p>
    <div class="founder">
      <div class="prose">
        <h2>What Horreum does</h2>
        <p>A locker program runs on care. Someone has to know what sits in each locker, where each bottle is, what was opened and when. Members, meanwhile, rarely get to see what they keep.</p>
        <p>Horreum does both jobs. Venues get one exact record to work from. Members get an app that makes their collection something to enjoy.</p>

        <h2>Founder</h2>
        <p>Gabriel Collins founded Horreum and built it.</p>
        <p>He has worked in fine dining since 2022: support roles, serving, bartending, running expo, all before becoming a floor manager in 2025.</p>
        <p class="sign">Gabriel Collins<span>Managing Member, HORREUM</span></p>

        <h2>Name</h2>
        <p>A <i>horreum</i> was a Roman storehouse: a fortified building for grain, oil and wine, run on careful ledgers. Our glyph is a storehouse front with a pediment, two columns and a bar across its door.</p>

        <h2>Company</h2>
        <p>HORREUM LLC is a Michigan company based in Grand Rapids, founded in 2026. It is founder-owned.</p>
        <div class="cta" style="margin-top:28px">
          <a class="btn" href="/contact">Request a demo</a>
          <a class="link" href="mailto:{MAIL}">{MAIL}</a>
        </div>
      </div>
      <div class="still"><img src="/assets/img/globe-still.webp?v={V}" width="720" height="720" alt="Horreum’s Atlas globe at night, city lights across Europe and a gold pin over Champagne" loading="lazy" decoding="async"></div>
    </div>
  </div>
</section>
''')

# ── Contact ──────────────────────────────────────────────────────────────────
PAGES['contact'] = dict(path='/contact', title='Request a demo of Horreum', dock=False,
    desc='See Horreum on your floor: a thirty-minute walkthrough with the person who built it. Contact for pricing. gabriel@horreum.cloud',
    body=f'''
<section class="head contact">
  <div class="wrap">
    <div class="words">
      <h1 data-kind-h>See it on your floor.</h1>
      <p class="lede" data-kind-p>A thirty-minute walkthrough with the person who built it, on a call or at your venue if you’re in West Michigan.</p>
    </div>
    <form class="form" data-lead="demo" novalidate>
      <input type="hidden" name="kind" value="demo">
      <div class="row2">
        <label class="field"><span>Your name</span><input name="name" autocomplete="name" required></label>
        <label class="field"><span>Email</span><input name="email" type="email" autocomplete="email" inputmode="email" required></label>
      </div>
      <label class="field"><span>Venue</span><input name="venue" autocomplete="organization" placeholder="Restaurant or club"></label>
      <label class="field"><span>Anything we should know</span><textarea name="message" placeholder="How you run your program today"></textarea></label>
      <label class="hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>
      <div class="form-msg" role="alert"></div>
      <button class="btn" type="submit">Send</button>
      <p class="note">By sending, you agree to our <a href="/privacy">privacy policy</a>. No newsletters, no lists.</p>
    </form>
    <dl class="aside">
        <div><dt>Email</dt><dd><a class="u" href="mailto:{MAIL}">{MAIL}</a></dd></div>
        <div><dt>Pricing</dt><dd>Contact for pricing. Ask here or by email.</dd></div>
        <div><dt>Replies</dt><dd>Within one business day, from Gabriel Collins, founder.</dd></div>
        <div><dt>Already using it?</dt><dd><a class="u" href="/support">Support for members and staff</a></dd></div>
    </dl>
  </div>
</section>
''')

# ── Pricing (kept so old links work; folded into contact) ────────────────────
PAGES['pricing'] = dict(path='/pricing', title='Horreum pricing: contact for pricing', index=False,
    head='<meta http-equiv="refresh" content="0; url=/contact?kind=pricing">\n',
    desc='Contact Horreum for pricing.',
    body=f'''
<section class="head center">
  <div class="wrap">
    <h1>Contact for pricing.</h1>
    <p class="lede">Tell us about your program and we’ll be in touch within one business day.</p>
    <div class="cta">
      <a class="btn" href="/contact?kind=pricing">Contact for pricing</a>
      <a class="link" href="mailto:{MAIL}">{MAIL}</a>
    </div>
  </div>
</section>
''')

# ── Support ──────────────────────────────────────────────────────────────────
def faq(items):
    return '<div class="faq">\n' + '\n'.join('<details><summary>%s</summary><div class="a"><p>%s</p></div></details>' % (q, a) for q, a in items) + '\n</div>'

MEMBER_FAQ = [
 ('How do I sign in for the first time?', 'Open the app, tap <b>Set up your account</b> and enter the email address your venue has on file. We email you a six-digit code. Enter it, choose a password, and you are in. Nothing in your invitation email can expire; a fresh code is sent whenever you ask for one.'),
 ('I forgot my password.', 'Tap <b>Forgot password</b> on the sign-in screen. We send a code to your email; enter it and choose a new password. To change your password while signed in, open your profile, tap <b>Change password</b> and confirm with a code in the same way.'),
 ('How do I get it on my phone?', 'Horreum is an app for iPhone and Android: find it on the App Store or Google Play. It also runs in a browser at app.horreum.cloud. On iPhone, open it in Safari, tap <b>Share</b>, then <b>Add to Home Screen</b>. On Android, tap <b>Install app</b> when prompted, or choose it from your browser menu.'),
 ('How do I have a bottle brought to my table?', 'Open your collection, tap a bottle and show its code to your server. They scan it and go straight to your bottle. If you have several of one wine, any of them will do.'),
 ('Where do tasting notes come from?', 'Horreum writes a tasting note for every wine on the platform: palate first, then a story of its people and place. Notes read in one voice wherever you keep your wine.'),
 ('My venue has my name wrong.', 'Open your profile and change the name you go by; that is what your app shows. Your venue keeps its own record for its ledger.'),
 ('Can I request a bottle?', 'Yes. From your venue’s list in Browse, tap <b>Request</b>. Your venue confirms it and settles it as usual, or in the app if it has turned on payments.'),
 ('How do I delete my account?', 'In the app, open <b>Profile settings</b> and choose <b>Close account</b>. Or see <a href="/delete-account">Delete your account</a> for other ways.'),
]
STAFF_FAQ = [
 ('A tag’s code is refused when I add a bottle.', 'Every code is checked before it saves. <i>Already on a bottle</i> means that tag is assigned; <i>failed its check digit</i> means a typo; <i>not a registered tag</i> means that code was never issued to your venue. Use a tag from a batch shipped to your venue.'),
 ('We are running low on tags.', 'Write to us and another batch ships. Codes are registered before they leave and only enter circulation once scanned onto a bottle, so a batch that goes missing is simply voided.'),
 ('A bottle was pulled and its tag came back. Can we reuse it?', 'Yes. A pulled bottle’s tag is <i>pending return</i>. Anyone with reclaim permission can reclaim it, and it becomes available again.'),
 ('I logged a pull but cannot approve it.', 'Servers and bartenders submit pulls; managers, directors and admins approve them. A bottle stays in its locker until approved. Your manager can grant approval rights per account.'),
 ('Where do I set up bar coolers and a walk-in?', 'Storage spots live under <b>Locations</b> in your management console. Add a spot for each place a bottle can physically sit; choose it when adding a bottle, or move a bottle from its locker view.'),
 ('A member never received their invitation.', 'Check the email on their record, then tap <b>Resend invite</b>. They can also open the app and tap <b>Set up your account</b> with their email on file. An invitation itself is not required.'),
]

PAGES['support'] = dict(path='/support', title='Horreum support', dock=False,
    desc='Help for Horreum members and venue staff: signing in, getting the app, tags, pulls and invitations. Write to gabriel@horreum.cloud.',
    body=f'''
<section class="head">
  <div class="wrap">
    <h1>Support</h1>
    <p class="lede">Fastest: tap <b>Report a bug</b> in your profile menu. Your report arrives with the details we need. Answers to common questions are below, then a form.</p>
    <div class="cta">
      <a class="btn" href="#write">Write to support</a>
      <a class="link" href="mailto:{MAIL}">{MAIL}</a>
    </div>
    <div class="prose">
      <h2>For members</h2>
      {faq(MEMBER_FAQ)}
      <h2>For venue staff</h2>
      {faq(STAFF_FAQ)}
      <h2 id="write">Write to support</h2>
      <form class="form" data-lead="support" novalidate>
        <div class="row2">
          <label class="field"><span>Your name</span><input name="name" autocomplete="name" required></label>
          <label class="field"><span>Email</span><input name="email" type="email" autocomplete="email" inputmode="email" required></label>
        </div>
        <div class="row2">
          <label class="field"><span>Venue</span><input name="venue" placeholder="Which venue’s program"></label>
          <label class="field"><span>You are</span><select name="role"><option>Member</option><option>Venue staff</option><option>Venue owner or manager</option></select></label>
        </div>
        <label class="field"><span>What is happening</span><textarea name="message" placeholder="What you tapped, what you expected, what happened instead"></textarea></label>
        <label class="hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>
        <div class="form-msg" role="alert"></div>
        <button class="btn" type="submit">Send to support</button>
      </form>
    </div>
  </div>
</section>
''')

# ── Legal and reference pages: wording comes from _build/legal, untouched ────
def legal(name):
    src = open(os.path.join(ROOT, '_build', 'legal', name + '.html'), encoding='utf-8').read()
    h1 = re.search(r'<h1>(.*?)</h1>', src, re.S)
    title = re.sub(r'</?em>', '', h1.group(1))
    rest = src[h1.end():]
    meta = ''
    m = re.match(r'\s*<p class="meta">(.*?)</p>', rest, re.S)
    if m:
        meta = '<p class="meta">' + ''.join('<span>%s</span>' % s for s in m.group(1).split(' · ')) + '</p>'
        rest = rest[m.end():]
    lead = ''
    m = re.match(r'\s*<p class="lead">(.*?)</p>', rest, re.S)
    if m:
        lead = '<p class="lede" style="max-width:32em">%s</p>' % m.group(1)
        rest = rest[m.end():]
    cta = ''
    m = re.match(r'\s*<div class="cta-row">(.*?)</div>', rest, re.S)
    if m:
        links = re.findall(r'<a class="[^"]*" href="([^"]*)">(.*?)</a>', m.group(1))
        cta = '<div class="cta">' + ''.join('<a class="%s" href="%s">%s</a>' % ('btn' if i == 0 else 'link', h, t) for i, (h, t) in enumerate(links)) + '</div>'
        rest = rest[m.end():]
    return f'''
<section class="head">
  <div class="wrap">
    <h1>{title}</h1>
    {meta}
    {lead}
    {cta}
    <div class="prose">
{rest.strip()}
    </div>
  </div>
</section>
'''

PAGES['security'] = dict(path='/security', title='Security at Horreum', dock=False,
    desc='How Horreum keeps venue and member records: hosting, tenant isolation, permissions, sign-in, payments, and how to report a concern.', body=legal('security'))
PAGES['privacy'] = dict(path='/privacy', title='Privacy policy, Horreum', dock=False,
    desc='What Horreum keeps to run a member’s locker, why, who can see it, and how to remove it.', body=legal('privacy'))
PAGES['terms'] = dict(path='/terms', title='Terms of service, Horreum', dock=False,
    desc='Terms governing use of Horreum by venues and their members.', body=legal('terms'))
PAGES['delete-account'] = dict(path='/delete-account', title='Delete your Horreum account', dock=False,
    desc='Two ways to close your Horreum account and remove the information attached to it: in the app, or by email.', body=legal('delete-account'))

PAGES['404'] = dict(path='/404', title='Page not found, Horreum', index=False, dock=False,
    desc='That page is not here.',
    body=f'''
<section class="head center">
  <div class="wrap">
    <h1>Not in the storehouse.</h1>
    <p class="lede">That page isn’t on our shelves. Home is this way.</p>
    <div class="cta">
      <a class="btn" href="/">Home</a>
      <a class="link" href="{APP}">Sign in to the app</a>
    </div>
  </div>
</section>
''')

def main():
    for name, p in PAGES.items():
        out = shell(p['path'], p['title'], p['desc'], p['body'], dock=p.get('dock', True), index=p.get('index', True), scripts=p.get('scripts', ''), head=p.get('head', ''), dock_cta=p.get('dock_cta'))
        with open(os.path.join(ROOT, name + '.html'), 'w', encoding='utf-8') as f:
            f.write(out)
        print('wrote', name + '.html', len(out))

if __name__ == '__main__':
    main()
