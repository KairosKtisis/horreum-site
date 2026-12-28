# horreum.cloud — the Horreum business site

A static site: plain HTML, one stylesheet, one script, self-hosted fonts. No framework, no build
step required to serve it. It is designed to sit on a CDN (GitHub Pages, Cloudflare Pages, Netlify)
and take any amount of traffic; the only dynamic piece is the contact/demo/support form, which posts
to a guarded function on the Horreum platform (`submit_site_lead`) and shows up in the operator
console under **Requests → Website leads**.

## Layout

```
index.html        Home (Atlas globe hero)   support.html         Help and FAQ (App Store support URL)
venues.html       For venues                security.html        How data is handled
members.html      For members               privacy.html         Privacy policy (App Store privacy URL)
about.html        Founder and company       terms.html           Terms of service
contact.html      Demo / contact form       delete-account.html  Account deletion (store listings)
pricing.html      "Contact for pricing"     404.html             Not found
assets/site.css   assets/site.js   assets/globe.js   assets/fonts/   assets/img/   assets/shots/
sitemap.xml  robots.txt  site.webmanifest  CNAME  .nojekyll  favicon.png  apple-touch-icon.png
.well-known/apple-app-site-association   iOS universal links (copied from horreum-platform/store/well-known)
_build/           page generator, legal text, share-card source
```

Links are extensionless (`/venues`); GitHub Pages serves `venues.html` for that path.

One dark theme, top to bottom; there is no light theme. Type: Schibsted Grotesk (everything) and
Cormorant Garamond italic (place names on the globe only), both self-hosted.

## Editing

Pages are generated: edit `_build/build.py` (page bodies, header, footer, store links, the `SHOTS`
table of product screenshots) and run `python3 _build/build.py` from this folder. If you hand-edit a
generated page, don't run the generator afterwards.

- **Legal pages** (privacy, terms, security, delete-account) take their wording from `_build/legal/*.html`.
  That wording backs the store listings; restyle freely, reword only on purpose.
- **Product shots** live in `assets/shots/`. To swap one, replace the file and update its row in `SHOTS`
  (file, width, height, device, alt).
- **Share card**: `_build/og.html` opened at 1200x630 (served from the repo root) is the source of
  `assets/img/og.jpg` (the page meta points at the JPEG; `og.png` stays only for links cached from before); `_build/og.html?still` at 720x720 is the source of `assets/img/globe-still.webp`.
- **Store badges** are built in HTML/CSS (`.store`). Swap in Apple's and Google's official badge artwork
  when it is on hand.
- Pricing is by inquiry ("Contact for pricing"); no figure appears anywhere on the site.
- The one address the site quotes is `gabriel@horreum.cloud` (`MAIL` in `_build/build.py`, `HZ.email` in `assets/site.js`).

## Deploy — GitHub Pages at the apex (recommended)

1. This folder (`C:\dev\horreum-site`) is its own repository, tracking
   `github.com/KairosKtisis/horreum-site` on branch `main`. Commit and push from here (never from
   inside horreum-platform); the `CNAME` file containing `horreum.cloud` and the empty `.nojekyll`
   are part of the tree and must stay.
2. Repository → Settings → Pages → Source: *Deploy from a branch*, branch `main`, folder `/ (root)`.
   Under *Custom domain* enter `horreum.cloud` and tick *Enforce HTTPS* once the certificate issues.
3. DNS — horreum.cloud is served by Cloudflare (henrik/mallory.ns.cloudflare.com). In the zone's DNS
   records add the rows below with **Proxy status: DNS only** (grey cloud) so GitHub can verify the
   domain and issue the certificate. The apex has no records today:

   | Type  | Name | Value                          |
   |-------|------|--------------------------------|
   | A     | @    | 185.199.108.153                |
   | A     | @    | 185.199.109.153                |
   | A     | @    | 185.199.110.153                |
   | A     | @    | 185.199.111.153                |
   | AAAA  | @    | 2606:50c0:8000::153            |
   | AAAA  | @    | 2606:50c0:8001::153            |
   | AAAA  | @    | 2606:50c0:8002::153            |
   | AAAA  | @    | 2606:50c0:8003::153            |
   | CNAME | www  | kairosktisis.github.io          |

   `app` is already a DNS-only CNAME to `kairosktisis.github.io` for the app repo and is untouched.
   With the `www` CNAME in place, GitHub redirects `www.horreum.cloud` to the apex automatically.
4. Wait for DNS (minutes to an hour), then check https://horreum.cloud/ and https://horreum.cloud/privacy.

Cloudflare Pages / Netlify: point the project at the same repo, root directory `/`, no build
command, publish directory `/`. Add the custom domain in their dashboard and follow their DNS
prompt instead of the table above.

## App Store links

- Privacy policy URL: `https://horreum.cloud/privacy`
- Support URL: `https://horreum.cloud/support`
- Marketing URL: `https://horreum.cloud`

## Forms

`assets/site.js` posts to `submit_site_lead` with the public anon key. The function validates,
rejects bots via a hidden field, and rate-limits (5 per address per hour, 300 site-wide per hour).
Submissions appear in the operator console; there is no email notification yet (that needs an email
provider key — Resend or similar — wired to a database webhook).
