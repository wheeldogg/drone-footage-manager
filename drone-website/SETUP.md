# Setup checklist — before this site goes live

The site is complete and works as-is, but a handful of values are deliberately left as
**placeholders** so that no invented contact details or unverified credentials are ever published.

While you view the site on `localhost`, an orange **"Setup incomplete"** banner lists every
placeholder still present on the page you're looking at. The banner never appears on a real domain —
it is a build-time safety net, not a visitor-facing message. When the banner stops appearing on every
page, you're done.

---

## 1. Required before launch

| What | Placeholder to replace | Where |
|---|---|---|
| Email address | `hello@example.com` | all 5 pages + `js/site.js` is not involved — plain text in HTML |
| Phone number | `+353 (0)00 000 0000` and `+353000000000` | all 5 pages |
| Site domain | `https://example.com` | `<link rel="canonical">`, all `og:`/`twitter:` tags, `robots.txt`, `sitemap.xml` |
| Form endpoint | `REPLACE_WITH_FORM_ENDPOINT` | `index.html`, the `action` on `#enquiry-form` |
| Social links | `href="#"` on the two footer icons | footer of all 5 pages |
| IAA operator ID | "IAA operator ID — add yours before launch" | `index.html`, Compliance card |
| Insurance details | "Insurer & cover limit — add yours before launch" | `index.html`, Compliance card |
| Privacy review date | "add the date you publish this" | `privacy.html` |
| Form provider name | "name your provider once configured" | `privacy.html` |

The fastest way to do the first three, from inside `drone-website/`:

```bash
# Replace every placeholder across all pages at once.
# On macOS, sed needs the empty '' after -i; on Linux, drop it.
sed -i '' 's|hello@example\.com|YOUR@EMAIL.ie|g'            *.html
sed -i '' 's|+353 (0)00 000 0000|+353 87 123 4567|g'        *.html
sed -i '' 's|+353000000000|+353871234567|g'                 *.html
sed -i '' 's|https://example\.com|https://yourdomain.ie|g'  *.html robots.txt sitemap.xml
```

Then remove the `data-setup="..."` attributes from the elements you've filled in, so the banner
stops flagging them. (Leaving them costs nothing in production — the banner is localhost-only —
but clearing them keeps the checklist honest.)

## 2. Connecting the enquiry form

The form is plain HTML and posts normally without JavaScript. With JS enabled it submits over
`fetch` so the visitor stays on the page and gets an inline confirmation. Until an endpoint is set,
submitting shows an explanatory message rather than silently failing.

Pick any one of these:

- **Formspree** — sign up, create a form, set `action="https://formspree.io/f/YOUR_ID"`.
- **Web3Forms** — free, no account; add a hidden `access_key` input and post to
  `https://api.web3forms.com/submit`.
- **Netlify Forms** — if hosting on Netlify, add `netlify` and `name="enquiry"` to the `<form>` tag
  and Netlify captures submissions with no endpoint at all.

The honeypot field (`name="_gotcha"`, visually hidden) is already in place and is the convention
Formspree and Web3Forms both understand for silent spam rejection.

## 3. Pricing — confirm before publishing

Service prices (€120–€250) come from your own `BUSINESS_ANALYSIS.md` and match the Kerry market
positioning documented there. **The licensing rate card and the package prices on
`licensing.html` are drafts** — they are internally consistent and sensibly scaled, but they were
not taken from a document you had written. Read them and set your real numbers before launch.

## 4. Claims that must stay true

The site deliberately avoids asserting credentials you may not yet hold. Two things to keep honest:

- **"Edited gallery in 48 hours"** and **"reply within one working day"** appear in several places.
  They're commitments, not facts — if you can't hold them, change them.
- **The compliance card** says registration and insurance details go out with every quote. Make that
  true (get registered and insured) before taking commercial work, then fill in the two placeholders.

## 5. Deploying

The site is static — no build step, no dependencies. Upload the whole `drone-website/` folder.

```bash
# Local preview (from inside drone-website/)
python3 -m http.server 8000   # then open http://localhost:8000
```

- **Netlify** — drag the folder onto app.netlify.com, or connect the repo with publish directory
  `drone-website`.
- **Cloudflare Pages / Vercel** — same; no build command, output directory `drone-website`.
- **GitHub Pages** — push and point Pages at the folder.

After deploying, submit `https://yourdomain.ie/sitemap.xml` in Google Search Console, and create a
Google Business Profile for the Killorglin base — for local search that profile does more work than
anything on the page.

## 6. Adding more portfolio images

Images live in `images/` as four widths (`480`, `800`, `1200`, `1600`) in both `.jpg` and `.webp`.
To add a frame, generate the same eight files and copy an existing `<button class="shot">` block,
changing the slug, `data-title`, `data-meta`, `data-tags` and `alt`.

The generator used to build the current set (requires ImageMagick):

```bash
for w in 480 800 1200 1600; do
  magick source.jpg -auto-orient -strip -resize "${w}x" -quality 82 "images/my-slug-${w}.jpg"
  magick source.jpg -auto-orient -strip -resize "${w}x" -quality 78 "images/my-slug-${w}.webp"
done
```

`-strip` matters: it removes EXIF, including the GPS coordinates a drone writes into every file.
Do not skip it.
