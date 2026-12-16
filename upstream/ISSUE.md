# Proposal: optional extended test page with print-quality diagnostics

## Summary

I'd like to propose an optional second test page template, `extended-testpage.ps`,
together with a banner file `testprint-extended`. It would sit next to the current
`default-testpage.ps` and would not replace it. The goal is a page that helps
users diagnose inkjet print-quality problems (clogged nozzles, banding, color
registration, resolution) without vendor tools.

The current default page (gray steps, color ramps, solid colors, line widths,
text sizes and the new rulers) is a good general check. The extended page adds
patterns that the default page does not have:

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

A short "what to check" note is printed at the bottom of the page.

## Layout and compatibility

- Same conventions as `default-testpage.ps`: Apache 2.0 license header, plain
  PostScript source, the PDF is built with `ps2pdf12` (see `data/makePDFfromPS.sh`),
  vector only, A4 page that bannertopdf scales to the actual paper.
- Size: 6.4 KB PostScript, 20 KB PDF. The default page is 3 KB and 11 KB.
- Reserved areas follow what bannertopdf draws:
  - y = 190 to 372 pt stays empty for the job and printer information
    (Courier 14 pt from x = 83.662, y = 335, at most 9 lines in the current code);
  - x < 55 pt and y < 55 pt stay empty for the cm and inch rulers.
- Patterns start at x = 60 pt, so they never touch the left ruler.

## Proposed files

- `data/extended-testpage.ps` (source) and `data/extended-testpage.pdf` (built)
- `data/testprint-extended`:

  ```
  #PDF-BANNER
  Template extended-testpage.pdf
  Show printer-name printer-info printer-location printer-make-and-model printer-driver-name printer-driver-version paper-size imageable-area job-id options time-at-creation time-at-processing rulers
  ```

- `Makefile.am`: add both files next to `default-testpage.*` and `testprint`.

Print dialogs (KDE print-manager, system-config-printer, GNOME) could offer it as
"Print extended test page", or users can run
`lp -d PRINTER /usr/share/cups/data/testprint-extended`.

## Testing so far

- Rendered through `bannertopdf` from libcupsfilters 2.2.1 (git r57) on Arch-based
  CachyOS, run directly with an Epson ESC/P-R PPD and `PageSize=A4` or
  `PageSize=Letter`. On both sizes the job information lands inside the reserved
  area and does not overlap any pattern. Previews are attached.
- That libcupsfilters build does not support `Show rulers` yet, so the attached
  previews have no rulers. I placed the patterns using the coordinates in the
  current `draw_rulers()`.
- I have not printed this generic template yet. A similar page made for an Epson
  L4150 made light horizontal bands, with a period of about 8 mm, visible in its
  solid black areas.

## Questions

1. Would you accept an additional template like this, or would you prefer to
   extend `default-testpage.ps` itself?
2. Is 20 KB of PDF acceptable, given the reports about slow processing on low-end
   devices?

If the direction is fine, I can open a pull request with the files above.
