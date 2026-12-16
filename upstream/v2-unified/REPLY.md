Thanks for the quick feedback. I went the merged way and have a draft ready.

**Universal page (`data/default-testpage.ps`)** keeps everything from #460 (gray steps and ramp, the 7 solid colors, hue/C/M/Y ramps, line widths, text sizes) and adds a black ramp, a CMYK mix grid, 0.1 and 3 pt lines, 5 and 4 pt text, Times and Courier samples, a Siemens star, CMYK registration rings, a hue wheel, a checkerboard and hatching, and, below the job information, large solid areas for banding. The patterns stay clear of the rulers from #409 (x, y >= 80 pt) and of the job information (y = 188 to 352 pt). PDF: 22 KB (was 11 KB).

**Monochrome page (`data/mono-testpage.ps` + `data/testprint-mono`)**, DeviceGray only (inkcov: 0% C/M/Y): gray steps including 1–7% and 93–99%, lines and 1–4 lp/mm gratings in both directions, white-on-black text, a geometry square/circle for aspect ratio and skew, and solid areas for streaks. PDF: 13 KB.

Both are plain PostScript under Apache 2.0, built with `ps2pdf12`, only standard-14 fonts, no images. Every element is drawn by the PostScript code itself.

Full disclosure, since you mentioned LLMs: the PostScript sources and the bannertopdf change were written with the help of an AI coding assistant. The pages are drawn entirely by that PostScript code, with no AI-generated images and nothing copied from other sources, and I checked the results on my printer. If this is a problem for the project, please let me know.

**bannertopdf fix.** With a real PPD the "Make and Model" line ran off the right edge: Courier 14 pt is 8.4 pt per character, and "EPSON L4150 Series , Epson Inkjet Printer Driver (ESC/P-R) for Linux" is 84 characters. I now measure each info line and, if it would pass the imageable area, squeeze it horizontally with `Tz` (min. 40%), so the number of lines does not change.

Previews, rendered with master's `bannertopdf` (rulers included), with that long driver name:

| Current (#460) | Universal | Monochrome |
|---|---|---|
| <img width="260" src="https://raw.githubusercontent.com/digilabtec/epson-l4150-toolkit/aa1667f/upstream/v2-unified/before-a4.png"> | <img width="260" src="https://raw.githubusercontent.com/digilabtec/epson-l4150-toolkit/aa1667f/upstream/v2-unified/color-a4.png"> | <img width="260" src="https://raw.githubusercontent.com/digilabtec/epson-l4150-toolkit/aa1667f/upstream/v2-unified/mono-a4.png"> |

Letter: [universal](https://raw.githubusercontent.com/digilabtec/epson-l4150-toolkit/aa1667f/upstream/v2-unified/color-letter.png), [monochrome](https://raw.githubusercontent.com/digilabtec/epson-l4150-toolkit/aa1667f/upstream/v2-unified/mono-letter.png). Patch against `92ebb09`: [libcupsfilters-testpages.patch](https://github.com/digilabtec/epson-l4150-toolkit/blob/aa1667f/upstream/v2-unified/libcupsfilters-testpages.patch).

Tested: `make check` 60 pass / 1 skip, same as before the change (`test-bannertopdf-unicode` reads the new `data/default-testpage.pdf`); `make install` puts the new files in `$(CUPS_DATADIR)/data`; printed both pages on an Epson L4150. Not tested: large margins (0.5 in or more) and a laser printer. There is no test for the monochrome template yet.

Two questions before I open the PR:

1. How should the monochrome page be chosen? Options: `bannertopdf` picks it by the printer's color capability, print dialogs offer both, or `./configure` options.
2. One PR for both pages and the `bannertopdf` fix, or the fix as a separate PR?
