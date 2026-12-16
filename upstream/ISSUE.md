# Proposal: optional extended test page with print-quality diagnostics

## Summary

The new vector test page from #460 (for #72), with the rulers from #409, is a good
general check. I'd like to propose an optional second template next to it, not a
replacement: `data/extended-testpage.ps` plus a banner file `data/testprint-extended`.
It adds patterns that help users diagnose inkjet print-quality problems (clogged
nozzles, banding, color registration, sharpness) without vendor tools.

Preview, A4, rendered with the current `bannertopdf` (job information filled in):

<img width="600" alt="extended test page, A4" src="https://raw.githubusercontent.com/digilabtec/epson-l4150-toolkit/63fbb1c/upstream/preview-a4.png" />

Source: [`extended-testpage.ps`](https://github.com/digilabtec/epson-l4150-toolkit/blob/63fbb1c/upstream/extended-testpage.ps),
built PDF: [`extended-testpage.pdf`](https://github.com/digilabtec/epson-l4150-toolkit/blob/63fbb1c/upstream/extended-testpage.pdf),
banner: [`testprint-extended`](https://github.com/digilabtec/epson-l4150-toolkit/blob/63fbb1c/upstream/testprint-extended).

## What it adds to the default page

| Pattern | What it shows |
|---|---|
| Siemens star (36 spokes) | Resolution and sharpness. A blurred center means low effective resolution or misalignment. |
| Concentric rings in K, C, M, Y (0.3 / 0.7 / 1.1 pt) | Color registration and bidirectional alignment. |
| Hue wheel with a black star | Hue continuity and black over color. |
| 2.5 pt checkerboard and 0.4 pt magenta hatching | Fine detail. Missing or faint lines usually mean clogged nozzles. |
| C, M, Y, K, R, G, B ramps | Smoothness of each channel, including K and RGB. |
| CMYK patch grid (all 0/50/100% CMY mixes, plus K 10–100%) | Color mixing and channel swaps. |
| Line widths 0.1–3 pt and 10% gray steps | Thin-line reproduction and tone steps. |
| Text from 4 to 12 pt, plus Times, Courier and Helvetica-Oblique | Small-text legibility in several font families. |
| Large solid areas: 100% K, C+M+Y composite, 50% K | Horizontal banding from clogged nozzles or paper-feed problems. |

A short "what to check" note is printed at the bottom.

## Layout and compatibility

- Same conventions as `default-testpage.ps` from #460: Apache 2.0 header, plain
  PostScript source, PDF built with `ps2pdf12` (`data/makePDFfromPS.sh`), vector only,
  A4 page that bannertopdf scales to the actual paper.
- Fonts are only the standard 14 (Helvetica, Helvetica-Bold, Helvetica-Oblique,
  Times-Roman, Times-Bold, Courier), none embedded.
- Size: 6.4 KB PostScript, 20 KB PDF (the default page is 3 KB and 11 KB).
- Reserved areas follow what bannertopdf draws:
  - y = 190 to 372 pt stays empty for the job and printer information (Courier 14 pt
    from x = 83.662, y = 335, at most 9 lines in the current code);
  - x < 55 pt and y < 55 pt stay empty for the rulers from #409. Patterns start at x = 60 pt.

## Proposed files

- `data/extended-testpage.ps` and `data/extended-testpage.pdf`
- `data/testprint-extended`:

  ```
  #PDF-BANNER
  Template extended-testpage.pdf
  Show printer-name printer-info printer-location printer-make-and-model printer-driver-name printer-driver-version paper-size imageable-area job-id options time-at-creation time-at-processing rulers
  ```

- `Makefile.am`: both files next to `default-testpage.*` and `testprint`.

Print dialogs could offer it as "Print extended test page", or users can run
`lp -d PRINTER /usr/share/cups/data/testprint-extended`.

## Testing so far

- Rendered with `bannertopdf` from libcupsfilters 2.2.1 (git r57) on CachyOS (Arch),
  run directly with an Epson ESC/P-R PPD, `PageSize=A4` and `PageSize=Letter`. On both
  sizes the job information lands inside the reserved area without touching any pattern.
- That build is older than #409, so the previews have no rulers. I placed the
  patterns using the coordinates in the current `draw_rulers()`.
- On Letter the page comes out 595 pt wide, the same as the default page. I think that
  is the bug fixed in #459.
- I have not run `make check` (`test-bannertopdf-unicode`) with this template, and I
  have not printed this generic template yet. A similar page made for an Epson L4150
  made light horizontal bands, about 8 mm apart, visible in its solid black areas.

## Questions

1. Would you accept an additional template like this, or would you rather extend
   `default-testpage.ps` itself?
2. Is 20 KB of PDF acceptable?

If the direction is fine, I can open a pull request with the files above.
