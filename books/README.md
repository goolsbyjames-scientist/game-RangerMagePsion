# Rulebook text library

Plain-text conversions of the PDFs in `../Rulebooks/`, for Claude to search and
cite. One `.md` per book (or per booklet). Not meant for human reading.

- **`INDEX.md`** — topics, monsters, spells and psionic powers, each pointing at
  a marker. Start here, then grep the named file.
- **`MANIFEST.csv`** — one row per output file: source, page count, printed page
  range, offset rule, OCR action, dictionary score, notes.

## How to cite

Every page is preceded by a marker. Quote the printed page, never the PDF page.

```
[[DMG p.59]]
Charging an Opponent
A character can also charge a foe. A charge increases the character's
movement rate by 50% ...
```

→ cite as **DMG p.59**.

### Marker forms

| Marker | Meaning |
|---|---|
| `[[DMG p.59]]` | printed page 59 — safe to cite |
| `[[DMG front-2]]` | front matter, before printed page 1 |
| `[[MM p.12 — full-page art, no text]]` | art, map, deck plan or counter sheet |
| `[[SJ-MC6 sheet: Beholder-Kin]]` | loose-leaf page with no printed number — cite by creature |
| `[[PHB §Chapter 3: Player Character Classes]]` | **section anchor, NOT a page number** |

**Never cite a `§` anchor as a page number.** Six sources are reflowed digital
text editions whose file pages do not correspond to the printed book:
`CGR1`, `PHBR3`, `PHBR4`, `PHBR5`, `PHBR11`, `PO-SP`. Their headers say so too. The
`PHB` is not one of them any more: it is a scanned edition with real printed
page markers (`[[PHB p.129]]`), so cite it by page.

### Tables

Where a page carries a table, the row structure is recovered separately:

```
TABLE (columns preserved):
Charm person | 1,000 gp
Clairvoyance | 50 gp per level of caster
```

The body text above it is the same page read in correct column order. Values
are never invented; an unreadable cell is left as it scanned.

## Edition warnings

Four sources are **not** AD&D 2nd Edition and are flagged in their headers.
Treat them as setting lore, never as rules:

- `GA` — Greyhawk Adventures (1988), AD&D **1e**
- `WOG1` / `WOG2` / `WOG3` — World of Greyhawk (1983), AD&D **1e**
- `LG-ONNWAL` — Living Greyhawk Guide to Onnwal (2001), **d20/3e-era RPGA**
- `OA` — Oriental Adventures (1985), AD&D **1e**. Kara-Tur lore and 1e classes;
  2e kits for samurai / wu jen / ninja are in PHBR1 / PHBR4 / PHBR15

## Adding a book

Drop the PDF into `../Rulebooks/` and run, from the project root (never `cd`
anywhere — every script works from the root, and a `cd` combined with another
command forces a permission prompt):

```powershell
. .\tools\env.ps1                         # bash: source tools/env.sh
& $VPY tools/classify.py                  # picks up only new or changed files
# add one line for the new book to META in tools/make_books_json.py
& $VPY tools/make_books_json.py
& $VPY tools/ocr_all.py --only CODE       # 400 dpi; skips books already OCR'd
& $VPY tools/convert.py --only CODE       # one --only per book; skips converted ones
& $VPY tools/verify.py --only CODE
& $VPY tools/make_index.py
```

A boxed set holding several booklets goes in `SPLITS` (one entry per booklet,
with its own `pdf_range` and offset). For a scanned box, OCR it once and copy
`tools/ocr-cache/<CODE>_ocr.pdf` to each booklet's code rather than OCR'ing it
once per booklet.

Every stage is incremental, so re-running costs only the new book. OCR output
is cached in `tools/ocr-cache/`; delete a book's `_ocr.pdf` to force a redo.

If `convert.py` reports `!! offset undetermined`, run
`"$VPY" tools/footer_sheet.py` to render that book's page margins and read the
printed folio directly, then record it in `CODE_OVERRIDES` in
`tools/make_books_json.py`.
