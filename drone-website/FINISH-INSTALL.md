# One step left (blocked by an OS-level fault, not by the site)

`index.html` and `README.md` could not be replaced during the build. A `rm` process on
`index.html` entered uninterruptible kernel wait (`ps` state `U`) and pinned that file's vnode,
which then blocked every later unlink/rename in this directory. It is not an iCloud problem
(the path is outside CloudDocs) and not a sandbox problem — it reproduces unsandboxed.

**Nothing was lost.** The current files are the originals; the new versions sit beside them:

| Live now | Replacement waiting |
|---|---|
| `index.html` (old single-page site) | `index.html.new` |
| `README.md` (old) | `README.md.new` |

Every other file — `services.html`, `licensing.html`, `portfolio.html`, `privacy.html`,
`css/`, `js/`, `images/`, `favicon.svg`, `robots.txt`, `sitemap.xml`, `site.webmanifest`,
`SETUP.md` — is fully installed and verified.

## To finish

A stuck `U`-state process cannot be killed; the vnode clears on reboot. After restarting:

```bash
cd drone-website
mv -f index.html.new index.html
mv -f README.md.new  README.md
rm FINISH-INSTALL.md
```

Then confirm the homepage is the new one — it should be ~42 KB and start with
`<!DOCTYPE html>` followed by `<html lang="en-IE">`:

```bash
head -2 index.html && wc -c index.html
```

If `mv` still hangs after a reboot, the files are plain text — open `index.html.new`, select all,
and paste over `index.html` in any editor.

Once done, read `SETUP.md`: contact details, domain, form endpoint and two compliance fields are
deliberately left as placeholders so nothing fabricated ships.
