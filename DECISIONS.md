# Decisions

Numbered and append-only. Each says what was decided, why, and what was rejected. Read before
changing anything these touch. Decisions about the book pipeline are in `../akshara_new/DECISIONS.md`.

## D1: Keep Hugo; rebuild the templates for design mock 14 (2026-11-21)

**Decided.** The site stays on Hugo, moved from 0.139.3 to 0.170.0, with every template rewritten from
scratch to the approved design mock 14. Same repository, same Cloudflare Worker, same domain.

**Why.** The pipeline already writes Hugo pages for every edition (`render_hugo.py`, pipeline D45), so a
different site builder would mean rebuilding the pipeline's output too. Hugo is a single program with no
package tree, and builds the 1,300 pages in seconds where the old templates took over eight minutes on the
new Hugo. The mock is plain HTML and CSS, which Hugo templates express directly.

**Rejected.** Astro (the usual default for new sites): a rewrite of the pipeline's output for no gain to
readers. A new Worker on a new address: it would split the site's history and search standing.

## D2: Every address the site has served keeps working (2026-11-21)

**Decided.** `tests/known-urls.txt` lists every address akshara.ink has served (the live sitemap of
2026-11-21 and the March 2026 site). `scripts/check_urls.py`, run by `./verify`, fails the build if any of
them neither opens a page nor redirects to one through `static/_redirects`. Lines are never removed.

**Why.** The 2026-11-20 sync moved four books' chapters under `/chapters/` and dropped three books,
breaking 169 addresses that other sites and readers linked to. Links to a public library must last.

**Rejected.** Hugo `aliases` in each chapter's front matter: the pipeline rewrites those files on every
sync, so the aliases would be lost. They also make meta-refresh pages rather than real redirects.

## D3: Static assets only on Cloudflare; no Worker script (2026-11-21)

**Decided.** `wrangler.toml` has no `main`. Cloudflare serves `public/` directly, applies `_headers` and
`_redirects`, and answers unknown addresses with `404.html` and a real 404 status.

**Why.** The old Worker script (`src/index.js`) passed on the 404 page with a 200 status, so search
engines saw every broken link as a real page. Its headers were also only applied to pages that missed the
static files. Less code, fewer places to be wrong.

**Rejected.** Fixing the script: nothing it did needs code.

## D4: Strict content security policy, no third-party scripts (2026-11-21)

**Decided.** Scripts run only from akshara.ink (`script-src 'self' 'wasm-unsafe-eval'`, the latter for the
search index's WebAssembly). Inline styles are allowed, because each book's cloth colour is set in a
`style` attribute. Images may load from archive.org, for the scan beside each page. Cloudflare Web
Analytics was removed from the policy (since restored for visit counts, D32).

**Why.** No inline scripts remain, so `'unsafe-inline'` for scripts is no longer needed. A public library
should not send its readers to third parties.

**Rejected.** Moving every colour into classes to drop inline styles: hundreds of generated classes for a
small gain, since inline styles cannot run code.

## D5: Series numbers are frozen in data (2026-11-21)

**Decided.** Each book's "Akshara No." is stored in `data/series.toml` and never changes or is reused.
Numbers 1 and 18 belonged to books withdrawn for copyright and stay retired. A new book takes the next
number; the build stops if a book has none.

**Why.** The mock worked the numbers out from the catalogue's order, so withdrawing or adding a book
would have renumbered others. A series number printed on a cover must be permanent.

## D6: Book pages are made from each edition's own record (2026-11-21)

**Decided.** A book page shows only what the edition already records: its front matter, its chapters,
its first sentence, its tables, its own edition note. Nothing about a book is written by the site except
the hand-set cover titles in `data/bookdetails.toml` and the curated quotations in `data/home.toml`.
Stage One books say plainly that they have not been checked page by page.

**Why.** At hundreds of books, hand-written pages cannot keep up, and an invented description is worse
than none. Every claim on a book page can be traced to the pipeline's record.

## D7: Search reads the whole text, through Pagefind (2026-11-21)

**Decided.** Pagefind indexes every chapter and book page after the build. Results are built as text
nodes and `<mark>` elements, never inserted as HTML. The library page's own filter (title, author, year,
description) needs no index and works instantly.

**Why.** Pagefind was already used by the live site, runs with no server, and keeps the index on
akshara.ink. Inserting result excerpts as HTML would put stored text into the page unescaped.

## D8: Book text is checked before it is published (2026-11-21)

**Decided.** `scripts/check_content.py` reads every built page and fails the build on script, style,
frame or form elements inside book text, event-handler attributes, `javascript:` links, images from
anywhere but this site and archive.org, and images whose files are missing.

**Why.** Chapter text comes from the pipeline, where a model reads each page, and goes onto the site as
HTML. The security policy would block most harm, but nothing should rely on one layer. The first run found
five broken images in three Stage One chapters, left over from the old OCR; each is now a plain note that
a figure is printed there and not yet reproduced.

## D9: Warn at 90% of Cloudflare's limits (2026-11-21)

**Decided.** `scripts/check_limits.py` fails the build above 18,000 files or 1,800 redirects (90% of
the Free plan's 20,000 and 2,000).

**Why.** 63 books already make 6,648 files, most of them downloads. At a few hundred books the deploy
would be refused without warning. When the warning comes, move `static/downloads` to GitHub Releases or
R2 rather than raising the margin.

## D10: The design is "The Plate" (2026-11-21)

**Decided.** The site is rebuilt to direction A, "The Plate", as refined over seventeen rounds into the
mock at `../design_directions/2026-11-redesign/plate.html` (judged against `BRIEF.md` there). Every shelf
has a pale paper and a deeper ink, washed and deepened from its cloth: the classes `.su .ma .le .co .cl
.vi .ec .cu` in `assets/css/plate.css` set `--g` (paper) and `--k` (ink), and `data/shelves.toml` names
each shelf's class as `code`. The engravings print as masks in the shelf's ink, so one cleaned file
prints in any colour. All styles are in one file, `assets/css/plate.css`; the old `akshara.css` and the
unused stylesheets beside it were removed.

**Why.** Bhuvanesh chose A of three directions and rejected a combined version: the engravings are the
most beautiful thing the project owns, and printing them in each shelf's ink makes the whole library
read as one series.

**Rejected.** B, The Title Page (typography alone), and C, The Register (a timeline); a mix of the three.

## D11: White paper (2026-11-21)

**Decided.** The page is pure white, `#FFFFFF`. Colour comes only from the shelves' pale papers and inks.

**Why.** Compared side by side in the mock, white let the shelf colours and the engravings carry the page;
the warm off-white made everything look aged on purpose.

**Rejected.** `#F9F8F5`, the warm white the mock also offered; the cream paper banned by the brief.

## D12: Newsreader for all text, Noto Serif Kannada for the mark, self-hosted (2026-11-21)

**Decided.** One family, Newsreader (variable, weights 200–800, optical sizes 6–72), sets every word.
Noto Serif Kannada sets only ಅಕ್ಷರ; it is instanced at weight 500 and cut to the Kannada block
(`static/fonts/noto-serif-kannada-500-subset.woff2`, 35 KB, made with fonttools from the Google Fonts
repository's variable file; since D23 cut to the five letters of the mark, `noto-serif-kannada-500-mark.woff2`, 3 KB). Both are served from akshara.ink; the policy allows no font host (D4).
The fonts that nothing used any more (Crimson, Inter, JetBrains Mono, Source Serif) were removed.

**Why.** The mock was approved in these faces. Newsreader's optical sizes let one family serve the large
light headlines and the 19px reading text.

**Known limit.** Newsreader has no old-style figures and no true small capitals (checked in both the
site's files and the full family). The reading text asks for old-style figures, so they appear if the
font ever gains them; small capitals at a chapter's opening are drawn by the browser from capitals,
exactly as they were in the approved mock.

## D13: A centred masthead (2026-11-21)

**Decided.** On a wide screen the header is a masthead: Library, Plates and Authors on the left, the mark
in the middle, Journal, About and Search on the right. On a phone it folds to the mark on the left and
Library and Search on the right. One hairline beneath, no colour band; Search is a plain word with a
small glass. Every link is at least 44px tall.

## D14: The footer is a colophon (2026-11-21)

**Decided.** The footer ends the site as a book ends: the printer's device from the First Letter Book (a
ship before the sun), the house name and its gloss, one sentence on what Akshara is, the ways back in on
one line of words, and a last line with Bhuvan's Twitter, LinkedIn and GitHub (from `hugo.toml`).

**Rejected.** The three columns of grouped links: a directory, not an ending.

## D15: The opening page (2026-11-21)

**Decided.** In this order: the headline beside a turning plate (six engravings crossfading every 6.5
seconds, each on its own shelf's paper, still for readers who ask for reduced motion), one sentence on
what the library holds, a compact "Begin reading →" and one sentence beneath it; New on the shelves; the
featured edition; Small things from the books; How a book is made (the photographed table beside the set
one, then the four steps); the eight shelves with their epigraphs. Everything hand-chosen on the page
(the turning plates and their captions, the featured edition's words, the small things, the book
"Begin reading" opens) is in `data/home.toml`. "New on the shelves" is worked out: the books added most
recently, at most one per shelf, those with a picture of their own first.

**Why.** The first screen on a phone says what Akshara is and offers the next step, with an engraving
on it, which is what the project has that nobody else has.

**Rejected.** The open-book comparison and the strip of engravings from the earlier opening: two
signatures where the Plate has one. The commons section and the closing quotation: their facts are on
the book pages and the About page.

## D16: The visual grammar is the source of truth for design (2026-11-21)

**Decided.** `docs/VISUAL_GRAMMAR.md` is the rulebook for how Akshara looks: principles, colour, type,
space, the plate, covers, components, motion, writing, and how to extend it. Every value it relies on is a
CSS custom property in `assets/css/plate.css` (type sizes as `--fs-…` role tokens, section rhythm as
`--sec`, the measure as `--measure`, colours as named tokens and shelf classes); the document names the
tokens and never repeats their values. A design change updates the grammar in the same change.

**Why.** Future sessions and the sister projects (living books, a review) must be able to follow the
design without reverse-engineering the stylesheet, and a document that repeats raw values drifts from
what ships.

**Rejected.** A design-token build step (Style Dictionary or similar): a dependency and a generator for
what custom properties already do.

## D17: Five kinds of cover, each picture from its own book (2026-11-21)

**Decided.** Every book's cover is drawn from `data/covers.toml`: its kind (engraving, map, device,
portrait or photograph, type only), the key of its plate in `static/plates/`, and where needed a crop
(`inset`). A cover's picture always comes from that same book, never another book, volume or edition.
Each plate's book is recorded where it was made (`data/plates.toml`, `data/plate_sources.toml`), and
`scripts/check_covers.py`, run first by `./verify`, fails if a cover uses a plate recorded for another
book, if a book has no cover, or if a type-only cover does not say why. 37 books carry a picture; 26 are
type only, three of them (Toru Dutt, Sarojini Naidu, the Comprehensive History Vol. II) until better scans
are found. New plates are made by `scripts/make_plates.py` from the sources and crops recorded in
`data/plate_sources.toml` (grayscale, level, negate to an alpha mask on black; photographs first get an
ordered-dither halftone). Book titles on covers never break inside a word: a title with a word of eleven
letters or more steps its type down.

**Why.** A series must be recognisable from across a room, so one system holds every cover; and a
library of rare books cannot dress one book in another's picture.

**Dependency.** `make_plates.py` uses Pillow 13.0.0 (pinned in the script's own `uv` header, never a site
dependency): image decoding, cropping and levels, which the standard library cannot do. Pillow is the
standard Python imaging library, maintained since 2010 and among the most-used packages on PyPI. It runs
only when plates are remade, not in the build or CI.

**Rejected.** Covers taking the first figure the pipeline extracted (too often a table or a blot);
borrowing another volume's engraving for a book without one.

## D18: The library: search, three arrangements, shelves face out (2026-11-21)

**Decided.** The library page has a real search field: as the reader types it narrows the covers by
title, author, year, place and shelf at once, and lists where the words occur in the text of the books
(Pagefind; up to five books with two places in each, then a link to the search page). Without JavaScript the field is a plain form that
opens the search page. Three arrangements, switched by plain words on a hairline: by shelf, by date (by
decade) and by author (by surname). On a phone each group is a row of covers to swipe, snapping to the
gutter; on a wide screen a grid of six. The text catalogue with its tier marks is gone: a book's tier is
on its own page. The shelf, author and collection pages show the same covers, and `/books/` is titled
The Library.

## D19: The book page is one band, then the book's own material (2026-11-21)

**Decided.** A book's page opens on one full-width band in its shelf's paper holding the cover and the
text: the series line (Akshara No., volume, shelf), the short title, the rest of the title in italic, the
author, place and year, then Begin reading (naming the first chapter), the downloads as one sentence, and
the book's measure as figures on one hairline (pages, chapters, tables, hours). On a phone Begin reading
comes before the description so it is always on the first screen. Below: how the book begins (its own
first sentence), contents, its plates, one of its tables set as printed, this edition (how far it is
checked, the record, every form), the editor's note, and the imprint. A prose description is shown as
written; the pipeline's catalogue line ("Archival scope: …") is not shown raw: its record's own period,
places and subjects are shown as two plain lines instead (D6: nothing invented).

## D20: The reading page (2026-11-21)

**Decided.** A chapter has a reading bar in place of the masthead: the way back to the book, Contents, Aa
and Focus, with a hairline beneath that fills in the book's ink as the chapter is read. The chapter opens
with a headpiece: one of the book's own engravings (a different one per chapter when it has several), or,
for a book with no engraving, the house mark; a photograph is never used as a headpiece. Text at 19px on a
phone and 20px from 760px, measure about 33em, indented paragraphs, old-style figures asked for (D12),
small capitals only on the chapter's first line. The author's marginal notes sit in the left margin on a
wide screen and above their paragraph on a phone; the printed page numbers sit in the right margin and open
the scan. The chapter ends with a short rule, then next and before. Every earlier feature stays: the panel
(size, paper, spacing, width, paragraphs, edges, notes, page numbers), the scan leaf, focus, find in this
book, the keys and the progress line. Marginal notes are now shown by default (the reader can hide them),
and paragraphs are indented by default, as the books were printed.

## D21: Favicon, social previews and /library/ (2026-11-21)

**Decided.** The favicon is ಅ, traced from Noto Serif Kannada (weight 500) into an outline, in the Surveys
shelf's ink on its pale paper, with a dark version for devices in dark mode (`static/favicon.svg`); a
180px touch icon and a 32/16px `favicon.ico` are made from the same outline. Every book has a social
preview, 1200×630, made by Hugo itself at build time (`layouts/_partials/book/social.html`): the shelf's
paper, the book's own plate printed in its ink (cut from a block of ink with the plate as a mask), the series
line, the title, the author and year. Type-only books set the title larger under a rule. The rest of the site
uses one card for Akshara (`page/social-home.html`). The plates are mounted as assets for this
(`hugo.toml`, `[module]`). The text is drawn with three small static instances of Newsreader in
`assets/fonts/og-*.ttf` (Latin only, made with fonttools; licence beside them), used only at build time and
never sent to readers. `/library/` and `/library` redirect to `/books/`.

**Why.** Hugo's own image filters (Padding, Mask, Overlay, Text) do this with no new dependency and no
step outside the build, so the cards can never fall out of date with the covers.

**Rejected.** Screenshots of a card page with a headless browser (a browser in CI, or 64 committed images
that drift); an image library in a script (a dependency for what the build can do).

## D22: Dark mode follows the device; the reading room's Paper can override it (2026-11-21)

**Decided.** The whole site has a dark version: a deep neutral paper (`#17181A`), light inks, and for each
shelf a dark ground and an ink lifted toward the light so the plates still read (every shelf ink at least
5.5:1 on its ground). It follows the device's light or dark setting and changes with it. The reading room's
Paper setting (Day, Cotton, Night, and Auto, which follows the device) is kept on the device and applies to
every page. A small script in the page's head (`assets/js/paper.js`, self-hosted, so D4 holds) sets
`<html data-theme>` before the page is drawn, so a chosen paper never flashes white. Only tokens change in
dark mode; on dark paper the solid Begin reading block becomes a deep tint of the ink. Photographs of pages
are dimmed a little; the books' own figures in the text are printed light on dark.

**Rejected.** A `prefers-color-scheme` media query alone: it cannot honour a reader's chosen paper on every
page. A toggle in the masthead: one more control for something the device already decides.

## D23: Speed: send only what the reader will see (2026-11-21)

**Decided.**
- **Plates at the size they are shown.** `layouts/_partials/plate/url.html` asks the build for a copy no wider
  than needed (covers 440px, a book's own cover 800px, tiles 600–640px, headpieces 700px, the turning plate
  960px, the footer device 200px), and keeps the hand-made file instead whenever the copy would be heavier.
  Nothing extra is committed; Hugo makes and caches the copies.
- **Nothing below the first screen is laid out or fetched until the reader comes near it** (`content-visibility:
  auto` on shelf rows, bookcases, bands, plate groups, result rows and figures in chapters). The library loads
  one row of covers, not sixty-three.
- **The turning plate fetches only the next engraving,** a little before it turns, instead of all six at once.
- **Fonts cut to what is used.** The Kannada mark is cut to the five letters of ಅಕ್ಷರ (35 KB to 3 KB). The
  accented letters the books actually use (74, chiefly transliteration) are in a small file of their own
  (about 30 KB in each style), so the 90 KB Latin Extended file loads only for a page that needs a rarer
  letter. Both upright and italic Latin are preloaded; the unused Vietnamese files were removed.
- Measured on a first visit with nothing cached, before compression: the opening page went from about 1.36 MB
  to about 0.87 MB (of which 0.4 MB is the two text fonts), the library to about 0.4 MB, a chapter to about
  0.6 MB. HTML and CSS are compressed further by Cloudflare.

**Rejected.** Lossy re-encoding of every plate in a script (the masks' fine lines blur, and the gain was
small beside not loading them at all); a font-loading script (the browser's own `unicode-range` does it).

## D24: The third ink is darkened for legibility (2026-11-21)

**Decided.** `--ink-3`, the faintest text colour (captions, notes on notes, placeholders), is `#76726A`,
4.8:1 on white, instead of the mock's `#8A867E` (3.6:1, below the 4.5:1 that WCAG asks of small text). In
dark mode it is `#8E897F` (5.1:1). Every other ink already passed: `--ink-2` 7.5:1, each shelf's ink at least
7:1 on white and 5.9:1 on its own ground.

## D25: Review 0002 answered (2026-11-21)

**Decided.** Every finding of the fresh-eyes review `reviews/0002-plate-redesign.md` is fixed or answered
there, each bug fix with its test. Shelf colours moved to `data/shelves.toml`, from which the build writes the
shelf classes (`assets/css/shelves.css`) and the social cards read their colours. The cover check now checks
each plate's record against its source. The security policy keeps `'unsafe-inline'` in `style-src` for
browsers that do not know `style-src-elem`/`style-src-attr` (inline style attributes carry plate addresses
and crops; without them older Safari would show blank covers) and narrows `<style>` elements to this site in
the browsers that do.

**Noted for later.** The library page draws every cover three times (by shelf, date and author): about 140 KB
of HTML for 63 books, so about 1 MB at 500. When that matters, render the shelf view and build the other two
in the script from the same cards.

## D26: Every edition is CC BY 4.0, and says so (2026-11-21)

**Decided (by Bhuvanesh).** Every Akshara edition is released under Creative Commons Attribution 4.0
International. The site says so in the footer of every page, in each book page's edition record (with the
note that the book itself is in the public domain), and in a `<link rel="license">` in every page's head. The
licence's name and address are in `hugo.toml` (`license_name`, `license_title`, `license_url`).

**Why.** It had been stated nowhere: a reader or another library could not tell what they may do with an
edition, and a public library's terms should be plain on every page.

## D27: Plates are never cut by their frame (2026-11-21)

**Decision.** An engraving on a cover and the turning plate on the opening page sit wholly inside their frame,
nearly edge to edge, instead of running off the right edge as the mock had them.

**Why.** Bhuvanesh, 2026-11-21: on a phone the bleed read as plates being chopped. The picture is the book's own
evidence; showing all of it matters more than the printed-large effect. Rejected: keeping the bleed on wide
screens only, since a cover looks the same at every size.

## D28: Every book says how its text was read, and shows its checks' score (2026-11-21)

**Decision.** Each book page has a section, "How this text was read": that the text was read by a
vision-language model from photographs of the page; the kinds of error such a reading leaves (misread words and
hyphens, dropped diacritics and punctuation, other languages and scripts, old romanisations turned into IAST,
paragraphs broken at page turns, running heads and page numbers left in, headings at the wrong level, column
order, front-matter noise, footnotes parted from their marks, table errors, missing illustration markers, and
the occasional invented word); the automatic checks' score (`rubric_score`) with its four parts and their
findings put into plain words (`layouts/_partials/book/check-note.html`); and the invitation to proofread. The
score also stands among the book's facts, a one-line note sits under them, and every chapter opener links to
the account. Stage One books, which have no score, get the account without it.

**Why.** Bhuvanesh asked for the score to be prominent and for readers to understand what a machine reading
gets wrong, as a notice and not a warning, and for the page to say that Akshara exists to grow a community that
puts these books right. The score is shown with its limit stated beside it (a score of 100 is not a proofread
text), because a bare number would claim more than the checks measure. Rejected: a coloured alert banner, which
would treat every book as faulty and speak in the wrong voice for a library.

## D29: Italic means someone else's words, or the title of a book (2026-11-21)

**Decision.** Across the library, italic is kept for quotations (epigraphs, a book's opening sentence, the
shelves' epigraphs, the featured quotation), titles of books (including the second line of a title and a
volume), scientific names as printed, and a word cited as a word (the footer's *akṣara*, as a dictionary
sets its headword; added after review 0003). Everything else that was italic, which was most of the interface's
quiet voice (section asides, counts, captions, authors under covers, dates, headings in the edition section,
chapter numbers, shoulder notes and side-headings, folios, buttons, the search field), is now upright, made
quiet by size and the lighter inks. The headline's "readable again." keeps its colour and is upright. Inside a
chapter the book's own italics are untouched.

**Why.** Bhuvanesh approved this rule for the living books and chose to apply it to the library too, so the
house and its sister imprints read as one family, and so italic carries meaning instead of mood. Rejected:
keeping italic as the library's second voice, which made every small label look like a quotation.

## D30: What "How this text was read" may say about each book (2026-11-21)

**Decision.** The account says only what is true of every book (read by a vision-language model, then run
through automatic checks that flag passages to be re-read), and lets the book's record say the rest. "What errors
remain should be few and small" appears only when the checks' score is 95 or more; below 90 the page says the
checks flagged more than usual. Stage One books get their own account: OCR or an earlier AI reading, cleaned up
with AI, not read page by page. What an edition leaves out of the printed book is said on its page, from
`data/edition_notes.toml`. Each printed page in a chapter has a link target, `#p-<folio>`, so a living book can
open an edition at the page it quotes.

**Why.** Review 0003 found the first wording told every book it had been checked against the scans and had few,
small errors, beside records saying no page was re-read and dozens of items were open. The thresholds (95, 90)
are mine, set from the spread of scores (26 books at 100, the lowest at 75); Bhuvanesh may move them.
Rejected: one sentence for every book, which is either too modest for the clean ones or untrue of the rest.

## D31: The living book is served by its own Worker, on a path of akshara.ink (2026-11-22)

**Decision.** The living-book imprint (its own repository, `akshara_living_books`) is deployed as a second
Cloudflare Worker with static assets, routed at `akshara.ink/<path>/*` and `www.akshara.ink/<path>/*`. The
more specific route wins over the library's `akshara.ink/*`, so everything under the path is answered by the
imprint and everything else by the library. The path is still Bhuvanesh's to name (`/living/` is proposed). When
it goes live, the library adds one line to `static/_redirects`, `/<path> /<path>/ 301`, because an address
without the final slash does not match the route and would otherwise reach the library's 404.

**Why.** The two are built by different code, in different repositories, at different times; separate Workers
keep their deploys apart, so a library deploy cannot remove the living book or the other way round. Each keeps
its own `_headers`: the imprint's policy is stricter than the library's (no `unsafe-inline`), and if both files
were merged Cloudflare would send both policies on the imprint's pages. Each answers its own unknown addresses
with its own 404 page (`/<path>/404.html` is the nearest one), with a real 404 status. Neither build has to
know the other's file counts for Cloudflare's limits (D9).

**Rejected.** Copying the imprint's `public/<path>/` into the library's `public/` at build: it ties the
library's build to a second repository, and the headers and redirects would have to be merged by hand. A
subdomain: Bhuvanesh chose a path.

## D32: Cloudflare Web Analytics counts visits (2026-11-22)

**Decided.** The security policy lets Cloudflare Web Analytics run: its beacon may load from
`static.cloudflareinsights.com` (`script-src`) and report to `cloudflareinsights.com` (`connect-src`). This reverses
D4, which had removed Cloudflare Web Analytics from the policy. Cloudflare adds the beacon to every page itself (the
setting is on the akshara.ink zone), so the site's own templates do not change.

**Why.** Bhuvanesh wants to know how many people read the library. After launch the policy blocked the beacon on every
page and nothing was counted. Cloudflare already serves every request, so the beacon sends no reader to a new party; it
sets no cookies and keeps no record that identifies a reader, which keeps within the DPDP Act.

**Rejected.** A separate analytics service (Plausible, Google Analytics): a new third party for a count Cloudflare
already offers. Reading Cloudflare's server-side traffic numbers only: they count bots and crawlers as readers.

## D33: A journal essay is set with a little more voice than a plain page (2026-11-22)

**Decision.** A journal essay keeps the plain page's reading column but gains: a byline under the standfirst (the
akṣara, "By Bhuvan", the date, the reading time); a first letter three lines tall in the shelf's ink; the essay's
own sentences from `data/journal.toml` (`pull`) set large under a large opening quotation mark between paragraphs, at a third and two thirds of the way,
only at a top-level paragraph break and hidden from screen readers so they meet each sentence once; a section
break written `***` drawn as the akṣara ಅ in the shelf's ink; links and quotations in the shelf's ink (a link's
underline fills to a soft band on hover, a quotation sits on a faint ground of the ink); and at the foot, under the signature, "In the
library": the covers of the books the essay talks about, named by id in `data/journal.toml` (`books`). A named
book that is not in the library stops the build. The foot's links were labelled the wrong way round (the older
essay was called "Later"); they now read Earlier and Later.

**Why.** Bhuvanesh found the first long essay lifeless: 1,800 words of unbroken grey in a layout made for
quiet reading of old books. The essays are one person talking; the page should show a person and give the eye
somewhere to land, using only the site's own means (its ink, its type, its covers).

**Rejected.** Matching the essay's italic titles against the library automatically: a near-miss title would
pick the wrong book or none, silently. Pull quotes written into the essay's text: they would be read twice by a
screen reader and the essay's words would live in two places.


## D34: Verse is set line by line, with stanza numbers as labels (2026-11-23)

**Decision.** The pipeline's reading layer (`akshara_new` D50) now sends verse as one `<span class="line">` per
printed line and the printed stanza number as `<span class="stanza-no">` inside the stanza, no longer as a heading;
a stanza the printed page cut in two arrives whole, with its page mark inside it. The chapter stylesheet sets each
line on its own, hangs a wrapped line by 1.5em so it reads as the same line, shows the stanza number small in the
third ink, and hides the `<br>` that keeps lines apart for readers without a stylesheet.

**Why.** On a phone, long lines of verse wrapped back to the margin and looked like new lines; stanza numbers were
headings, so a screen reader's outline of a poem was forty headings called "1.", "2.", "3.".

**Rejected.** Keeping `<br>` alone (no way to hang a wrapped line); drawing stanza numbers in the margin (they
collide with the page numbers that already live there on narrow screens).

## D35: A book's text is set in EB Garamond; Newsreader keeps the site's own voice (2026-11-23)

**Decision.** On a chapter page and the whole-book page (D37), the reading column, the chapter's title and its notes
(marginal notes and footnotes) are set in EB Garamond at weight 400, a step larger than Newsreader was (`--fsz` 1.075
on `--fs-read` and `--fs-read-wide`). Everything else (home, library, menus, the reading bar and panel, a book page's
chrome, the chapter's end) stays in Newsreader. The text asks for old-style figures (`oldstyle-nums`) and real small
capitals: the book's own `.sc` in `small-caps`, and a `.sc` run given in capitals ("A.D.", "INDEX") marked `sc-caps` by
`layouts/_partials/reading/text.html` and set in `all-small-caps`; headings printed in capitals use `all-small-caps`
too, no longer lower-casing the text. The faces are cut by `scripts/cut_reading_fonts.py` (fonttools 4.60.1 and brotli
1.1.0, run once with `uv run`; not a site dependency) from EB Garamond's variable files (OFL, no reserved name),
instanced to weights 400–700, into three WOFF2 files per style by Newsreader's three ranges, each widened: the
combining accents U+0300–036F join the small file of accented letters, and the larger file gains the modifier letters,
U+1EA0–1EF1, super- and subscripts, letterlike symbols and fractions. Every OpenType feature is kept. Upright Latin is
108 KB, the accented letters 24 KB; the licence is `static/fonts/OFL-EBGaramond.txt`.

**Why.** Bhuvanesh chose it. Newsreader lacks the dotted transliteration letters' proper forms, small capitals and
old-style figures (D12's known limit); EB Garamond has all three, and every transliteration letter the books use
(ṛ ṣ ṭ ḍ ṇ ḥ ṃ ṁ and the rest, checked against every chapter). Its short lower case reads small, hence the larger size.
The combining accents must come from the same face as their letter or a dot below lands in the wrong place. A few rare
signs the books use are missing from it (℔, ℯ, the fifths and sixths fractions, three combining marks, ꝛ ꝭ, and in
italic the superscript figures); those fall back to the device's font, as they did with Newsreader.

**Rejected.** Keeping Newsreader for the text (no small capitals or old-style figures). A static weight-400 instance:
the books' 2,800 bold passages would be drawn as fake bold. Google Fonts' hosted files: no third-party font host (D4).

## D36: The reader may choose the type: Book, Clear or Plain (2026-11-23)

**Decision.** The reading panel (Aa) has a Type row with three words: Book (EB Garamond, the default), Clear (Noto
Serif) and Plain (Source Sans 3), with one quiet line saying what each is. Each face is sized to read alike (`--fsz`:
Book 1.075, Clear .92, Plain 1). The choice is kept like the other settings (`ak-type` in this device's storage) and
put on `<html data-type>` by `assets/js/paper.js` before the page is drawn; the faces are named in CSS only under
`html[data-type=…]`, so a browser fetches only the face the reader reads in (checked: a Clear reader fetches no EB
Garamond, a Book reader no Noto Serif or Source Sans). The buttons are named in words, never shown in their own type,
so the panel itself downloads nothing. Noto Serif and Source Sans 3 come from github.com/google/fonts (`ofl/`), cut by
the same script (Noto Serif fixed at normal width). Source Sans 3's licence reserves the name "Source", and a cut is a
modified font, so its cuts are named "Akshara Plain" inside the files. Licences: `static/fonts/OFL-NotoSerif.txt`,
`static/fonts/OFL-SourceSans3.txt`.

**Why.** EB Garamond is a book face; on a small or dim screen some readers need a sturdier serif, and some read
sans-serif more easily (VISUAL_GRAMMAR's "no sans-serif" now has this one exception, chosen by the reader). Setting the
choice before the first paint means a Clear reader never downloads Garamond first. All three have every letter the
books use; Noto Serif lacks only ↑, Source Sans 3 a handful of rare signs (‥ ₨ ℔ ℯ ꝑ ꝓ ꝫ ꝭ), which fall back.

**Rejected.** Atkinson Hyperlegible and Public Sans (tested; both lack transliteration letters). Showing each choice
in its own face (every visitor who opens the panel would download all three).

## D37: Every book can be read whole, on one page (2026-11-23)

**Decision.** Every book with chapters has `/books/<id>/whole/`, offered on its page as "Read it whole" under Begin
reading and in the reading panel's contents. `content/books/_content.gotmpl` (a Hugo content adapter) adds the page for
each book folder with chapters; `layouts/whole/page.html` draws it from the book's chapter pages, in weight order, each
set by the same partial as its own chapter page (`reading/text.html`), in the same reading room (`reading/room.html`:
bar, panel with type, size, spacing, width, paper; `reading/leaf.html`: the scan). Chapter n is the section `#cn`,
under a small opener of its own with a link to its own page; every id inside it is prefixed `cn-` (and the `href="#…"`
and `data-fn-target` that point at them), so notes and page marks from different chapters cannot collide, and links
to the book's other chapters become links within the page. A contents list at the top links to each section. Sections
use `content-visibility: auto`, with a height guessed from their length. The page reads fully without the script. It
has no `data-pagefind-body`, so Pagefind (which then skips it) does not index the book a second time; it is kept out of
every page list (`build.list = "never"`), so it is not a chapter anywhere and is not in the sitemap. It is not added to
`tests/known-urls.txt`: that file grows only from the live sitemap (D2), and `check_urls.py` checks only listed addresses.

The downloadable one-page file is now described as such: "a single web page to save and read offline" in the book's
first sentence of forms, and "the whole book as a single web page you can save and read offline" under To read
elsewhere, with the `download` attribute so it is saved rather than opened. It is still `download_html` from the record.

**Why.** Bhuvanesh asked for it and named it. Some readers want the whole book to scroll, search with the browser's own
find, or print; built from the chapter pages, it can never disagree with them. Prefixing by reading order rather than
by weight keeps ids short and needs nothing of the pipeline.

**Rejected.** Pointing "Read it whole" at the pipeline's one-page file (a different design, without the reading room or
the scans). Assembling the chapters in the browser (nothing without the script; slower). Indexing it for search (every
passage would be found twice).

## D38: The original copy, in the Internet Archive's reader, loaded only when asked (2026-11-23)

**Decision.** A book page whose record has an Internet Archive identifier (`archive_id`, or the identifier in
`archive_url` for the two Stage One books) gains "The original", before This edition: a panel "Turn the pages of the
{year} copy" that, when clicked, puts in `<iframe src="https://archive.org/embed/<id>">` (with a title, `loading="lazy"`,
fullscreen allowed; 3:4 on a phone, 16:10 from 760px). Without the script it is a plain link to
`https://archive.org/details/<id>`. Beside it, only what the record holds: the identifier (linked), the SHA-256 of the
scan file (linked to the scan PDF when there is one), the leaves photographed and how many carry text (`pages`,
`extracted_pages`), what it was read from (the record's `Source:` line) and, for Stage One, `digitized_from`. One line
thanks the Internet Archive, linked. The security policy gains exactly `frame-src https://archive.org` (archive.org's
embed address redirects within archive.org); a test holds it to that.

**Why.** Version 1 of the site embedded the reader and readers liked turning the real pages. Loading it only on a click
keeps a visit private: the frame would otherwise send every visitor's address to archive.org and let it set its own
cookies before the reader has chosen to look (DPDP Act; D4's "no third parties"). The facts let anyone check that this
edition was read from that exact file.

**Rejected.** The frame on page load (privacy, and a heavy reader on every book page). `frame-src https://*.archive.org`
or `https:` (broader than needed). Contributing library, scan date or resolution: not in the records, so not shown.

## D39: The EPUB and PDF covers are the site's own covers, exported (2026-11-23)

**Decision.** `scripts/export_covers.py` builds the site in Hugo's `covers` environment, where
`content/books/_content.gotmpl` adds a cover sheet for each book (`/books/<id>/cover-sheet/`, drawn by
`layouts/cover-sheet/page.html` from the same `book/cover.html` partial every shelf uses), photographs each at
1600 × 2400 with headless Chromium from a private local server, reduces it to a 96-colour palette, writes
`covers-export/<id>.png` (not committed) and, with `--pipeline`, copies it to `akshara_new/books/<id>/cover.png`,
which the pipeline uses as the EPUB cover and the PDF's first page (pipeline D51). The cover sheets never exist in
the site's normal build.

**Why.** The files carried a second, older cover design (dark slabs with invented bar charts); Bhuvanesh wanted
"absolutely beautiful covers in line with the site design". One design, drawn once, cannot drift.

**Rejected.** Redrawing the cover in the pipeline (a second copy of the design); shipping the cover sheets on the
site (no reader needs them).

**Open.** Picture covers show no author's name, as on the site; e-book covers usually do. The italic year line
touches the picture on two *English Factories* volumes (1637–1641, 1651–1654), on the site as well.

## D40: Per-book GitHub folders on every book page, and EPUBs served from GitHub Releases (2026-11-29)

**Decision.** Every v6 book page links to its open folder in `bebhuvan/akshara-library` (`github_folder_url`, which now
also carries `audit/` with `book.toml`, `dossier.md`, `scan_record.json`, `proof_ledger.json`, `corrections/` and
`scan_checks/`), both in "How this text was read" beside the proofreading-desk invitation and under "This edition → For
study". EPUB binaries (`<id>.epub`) move off `static/downloads/` onto GitHub Releases (`edition-<id>`, alongside the
Print PDF and original scan PDF), with `301` redirects from `/downloads/<id>/<id>.epub` in `static/_redirects`.
`scripts/check_limits.py` enforces 90% of Cloudflare's 25 MiB per-file static-asset limit.

**Why.** `github_folder_url` was already written into every book's front matter by `sync_from_pipeline.py` without being
shown to readers or proofreaders. Meanwhile `static/downloads/` carried 139 MB of duplicate EPUBs, one of them at
24.5 MiB—within 500 KB of Cloudflare Workers Static Assets' hard 25 MiB per-file ceiling—while GitHub Releases already
serves binary downloads up to 2 GB at zero cost.

**Rejected.** Compressing scan or print PDFs under 25 MB to fit inside Git or Cloudflare (lossy compression degrades
300-DPI fine print needed for proofreading). Duplicating binary e-books on Cloudflare when GitHub Releases already
serves them with `Content-Disposition: attachment`.

## D41: Prominent GitHub links across the masthead, home page, book heads, and every chapter (2026-11-29)

**Decision.** Every page of the site offers a clear way to the open code, raw files and audit trails in the house's own
styles: `Code` (`/github/`) in the wide masthead beside `Journal` and `About`; a `.more` link at the foot of "How a book
is made" on the opening page; on a book's page, in the first-screen `.dl` line, as a `.more` link in the shelf's ink
beside "Proofread a page of this book →" under "How this text was read", and in "For study"; and on every chapter and
whole-book page, in the opener's `.op-read` line, inside the Contents drawer (`.rpanel`), and in `.chap-ways` at the
chapter's end.

**Why.** Putting the link only inside a paragraph and at the foot of a book's page meant readers inside a chapter—where
misreadings are actually spotted—or on non-book pages never saw that the raw files, corrections and audit trail are open
for inspection on GitHub.

**Rejected.** Badges, GitHub logos, floating banners or pill buttons (banned by `docs/VISUAL_GRAMMAR.md` §1). Adding a
fourth word to the phone masthead, which would crowd 360px screens.

## D42: A hairlined two-row register (`.bk-ways`) in place of the run-on downloads sentence (2026-11-29)

**Decision.** Under `Begin reading` and `Read it whole` in `.bk-head`, the prose paragraph `.dl` ("Or take it away as
EPUB, PDF or a single web page…") becomes a two-row definition list `.bk-ways` held to the same 420px width as the two
action blocks above and `.facts` below: `Take away` (`EPUB · PDF · One page · All forms`) over a faint shelf-ink
hairline, then `The record` (`Proofread · GitHub files & audit`), with 44px tap targets and unbroken links. On phones,
`.read-note` gets `order: 3` so it stays beneath `.facts` instead of jumping above `.about`.

**Why.** Once five links of uneven length shared one prose sentence without a `max-width`, the line spilled 350px past
the 420px button column on desktop and wrapped mid-link across three dense underlined lines on phones. Two quiet
ledger rows in the exact 420px column match the book's contents and study lists without adding boxes, pills or icons.

**Rejected.** Keeping a run-on prose sentence with five underlines; adding more boxed buttons under `Read it whole`
(which competes with `Begin reading`).

## D43: Self-hosted `unicode-range` Indic reading faces (`Akshara Indic`) for multi-script editions (2026-12-06)

**Decision.** Add five self-hosted SIL OFL 1.1 Noto Serif WOFF2 files in `static/fonts/` (`noto-serif-devanagari.woff2`,
`noto-serif-bengali.woff2`, `noto-serif-tamil.woff2`, `noto-serif-telugu.woff2`, `noto-serif-kannada.woff2`, covered by
`OFL-NotoSerif.txt`) under `font-family: "Akshara Indic"` with script-specific `unicode-range` descriptors, placed right
after the Latin reading face in `--serif`, `--book`, `--clear` and `--plain`.

**Why.** Multi-script Indological editions (such as S. Krishnaswami Aiyangar's *Sources of Vijayanagar History*, carrying
Devanagari, Telugu incl. archaic `ఴ` U+0C34, Kannada and Tamil, and *South India and Her Muhammadan Invaders*, carrying
epigraphic Tamil incl. `௳` U+0BF3) otherwise fell through to OS system UI fonts or missing-glyph boxes on phones and
desktops. `unicode-range` gating keeps Latin and IAST pages at zero extra bytes while rendering Indic verse and
inscriptions in matching book-serif type without third-party font hosts (D4).

**Rejected.** Google Fonts CDN (`D4` privacy/no third parties); bundling Indic glyphs into `ebgaramond-*.woff2` (bloats
every English chapter).

## D44: House style for Journal cover illustrations ("Journal Etchings") and lead scans (2026-12-06)

**Decision.** Every illustrated Journal dispatch opens with a **Journal Etching** (`static/img/<slug>.webp`, `1000 × 700`
`10:7` WebP): a centred architectural pen-and-ink / copperplate line vignette in cool slate-charcoal monochrome ink on
pure `#FFFFFF`, shaded solely with fine parallel hatching and cross-hatching, surrounded by ~20% open white margin with
outer architectural lines tapering into the page (never a boxed border, colour wash, gradient, human figure, or text
label), depicting a quiet Indian architectural threshold or study space tied to the dispatch's archive. `.essay .prose >
p:has(> img:only-child) img` prints through `mix-blend-mode: multiply` on Light and Cotton paper and inverts via
`mix-blend-mode: screen` in dark mode so the etching sits directly on every paper without a white box. On `/blog/`,
`data/journal.toml` gains an optional `scan` table (`src`, `width`, `height`, `caption`) so the leading essay shows a
real photographed page from one of the books it discusses.

**Why.** Establishing a repeatable copperplate architectural grammar (building directly on `akshara-take-two.webp`) keeps
Journal dispatches visually unified with Akshara's print-series restraint rather than drifting into generic AI blog art,
while pairing `/blog/`'s index lead with an authentic camera leaf grounds each dispatch in the physical books.

**Rejected.** Colour editorial illustrations, portraits of historical figures drawn by AI (banned by Principle 1 & 5), or
hard-coding R. C. Dutt's scan on `/blog/` when another author leads.
