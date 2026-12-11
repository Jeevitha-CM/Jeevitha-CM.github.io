# Daily AI × biology brief

A standalone, static section of the site. Served at
<https://jeevitha-cm.github.io/briefs/>.

## Why it is built this way

The site's own `index.html` at the repository root is a single bundled file
exported from Claude Design. It is edited **once** to add this section to the
Writing page, and automation never touches it again. Everything below is plain
static files, so a bad day here cannot break the rest of the site.

The one-time edit to the root `index.html` added two things to the app source:

- a group in `WG`: `['w-daily', 'Daily AI × biology brief', ['Daily brief']]`
- an entry appended after `WRITING`, with `type: 'Daily brief'` and
  `url: 'briefs/'`

If the site is ever re-exported from Claude Design, those two lines must be
re-applied, or the Writing page will stop linking here. The briefs themselves
are unaffected.

## Files

| File | What it is |
| --- | --- |
| `YYYY-MM-DD.html` | One day's brief, a self-contained page |
| `YYYY-MM-DD-linkedin.txt` | That day's ready-to-paste LinkedIn post |
| `briefs.json` | The manifest the archive page is built from |
| `index.html` | The archive page, generated — do not edit by hand |
| `build_index.py` | Regenerates `index.html` from `briefs.json` |

## Adding a brief

1. Write the page as `briefs/YYYY-MM-DD.html`, reusing the previous day's file
   as the template.
2. Add an entry at the top of `briefs.json`:

   ```json
   {
     "date": "2026-12-12",
     "display_date": "12 December 2026",
     "file": "2026-12-12.html",
     "title": "…",
     "summary": "One or two sentences.",
     "items": 6
   }
   ```

3. Write `briefs/YYYY-MM-DD-linkedin.txt`: the same items in short form,
   ending with a link to that day's page and a question. Jeevitha posts it by
   hand.
4. Run `python3 briefs/build_index.py`.
5. Commit all four changed paths.

## House rules for the content

- Written for a non-specialist: plain words, short sentences, a "why it matters"
  line on every item.
- Nothing about the author's own research, thesis or projects. This section is
  about the field.
- Never invent a paper, link, number or date. Every figure comes from a source
  that was actually opened.
- Label every item: peer-reviewed, preprint (not peer reviewed), dataset/code,
  or company release. Preprints are labelled wherever they appear.
- Illustrations are conceptual and say so in the caption.
- Sources go **inline, next to the claim**, not only in the table at the end:
  each department's meta line carries a clickable journal or preprint-server
  name with the date and DOI, and the first mention of each paper, model or
  tool in the body links to it. The sources table at the end stays as well.
- Every brief carries the byline “By Jeevitha C M” in the cover band.
