# Open Loops

_Updated: 2026-09-06_

## Blocking website launch

1. **Placeholder values** — email, phone, domain, form endpoint, social links, IAA operator ID,
   insurance details, privacy review date, form provider name. Full table in `SETUP.md` §1.
   Run the site on localhost and the banner lists what is still outstanding per page.
2. **Form endpoint not connected.** The form validates and posts, but has nowhere to post to.
   Formspree / Web3Forms / Netlify Forms — `SETUP.md` §2.
3. **Licensing prices are drafts.** The rate card on `licensing.html` and the package prices were
   written to be internally consistent, not taken from a source document. Owner must confirm.
4. **Registration and insurance.** `GETTING_STARTED.md` lists both as setup tasks. The site
   promises they go out with every quote — that has to become true before commercial work.

## Worth doing, not blocking

- **No testimonials.** Deliberately omitted rather than invented. Add real ones after the first
  few paying jobs; the trust section on `index.html` is where they belong.
- **Portfolio is 10 frames from 2 shoots.** The catalogue holds 168. Widening the range —
  especially an actual property or commercial job — would strengthen the property and inspection
  services, which currently illustrate themselves with landscape frames.
- **No video on the site**, though 4K video is sold on every page. `db.sqlite3` records
  `video_count = 0` for all 8 sessions. Either shoot some and embed a reel, or soften the claim.
- **Shared header/footer are duplicated across five files.** Fine at this size; if the site grows
  past ~8 pages, revisit. The generator that produced them is not committed by design.
- **`docs/ai/` core docs are unedited templates** — `system_patterns.md`, `tech_context.md`,
  `testing.md`, `formatting.md`, `conventions.md`. They contain no project content.
- **No tests anywhere in the repo**, and no runner configured.

## Decisions taken, for the record

- **Business name kept as "Kerry Drone Photography."** The old README called it "SkyView"; the old
  page called it "Kerry Drone Photography". Renaming is the owner's call, so the existing name was
  kept rather than a new brand invented.
- **Google Fonts left as a remote dependency.** Disclosed in `privacy.html`. Self-host if that
  disclosure becomes unwelcome.
- **No analytics.** Nothing to disclose and nothing to consent to, which keeps the cookie position
  simple. `privacy.html` flags where to document it if that changes.

## Environment fault, 2026-09-06 (blocks two files only)

`drone-website/index.html` and `README.md` are still the **old** versions. A `rm` on
`index.html` entered uninterruptible kernel wait (`ps` state `U`) and pinned the vnode, blocking
every subsequent unlink/rename in that directory. Not iCloud (path is outside CloudDocs), not the
sandbox (reproduces unsandboxed). A `U`-state process cannot be killed — it clears on reboot.

The replacements are staged in place as `index.html.new` and `README.md.new`. Recovery steps are
in `drone-website/FINISH-INSTALL.md`. Everything else in the site is installed and verified.
