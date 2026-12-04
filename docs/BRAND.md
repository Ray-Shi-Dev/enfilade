# The enfilade logo

<p><img src="../brand/png/enfilade-lockup-by-ray-shi-on-dark.png" alt="enfilade, by Ray Shi" height="110"></p>

## What it is

A lowercase **e** whose crossbar passes out through the opening and ends in a gold square. Nothing else.

- **The line that passes through.** An enfilade is a row of rooms whose doors line up, so that from the
  first you can see through to the last. The crossbar is that line of sight: it starts inside the letter and
  leaves through the one opening the letter has.
- **The gold square is where it arrives.** In the tool that is the submitted number, traced back through
  the outputs and inputs to the clause. It is also the gold square of ray-shi-dev.github.io, which is how
  the product says whose it is. It is the only colour accent the brand has.
- **e is the first and the last letter of the name.**

The name is always set in lowercase, in Instrument Sans Medium.

## The files

Everything is in [brand/](../brand/) and is written by `python tools/brand/build.py`.

| Use | File |
|---|---|
| Mark | `svg/enfilade-mark-on-dark.svg`, `-on-light`, `-black`, `-white` |
| Name alone | `svg/enfilade-wordmark-…svg` |
| Mark and name | `svg/enfilade-lockup-…svg` |
| With the author | `svg/enfilade-lockup-by-ray-shi-…svg`, for the README and About pages |
| Icons | `icons/` (favicon, Windows .ico, Mac .icns, web-app icons), `png/enfilade-icon-16…1024.png` |
| Sharing | `social/github-social-preview-1280x640.png`, `social/open-graph-1200x630.png` |
| Backup logo | `backup/enfilade-tittle-…svg`: the name alone, with the dot of the i a gold square. Kept as drawn; not in use |

## How it is drawn

On a grid 16 units high:

- The bowl is a ring 13 across with a stroke of 3. Its lower end is cut on a radius, 40 degrees below the bar.
- The bar is 3 thick, the same as the stroke, and runs **1.5** past the bowl.
- The square is **3.6** on a side, a fifth larger than the bar is thick, centred on the bar.
- In one colour the square takes the colour of the letter; the step from bar to square keeps it readable.

**Icons at 16, 24 and 32 pixels are separate drawings**, fitted so that every edge lies on a whole pixel
(strokes of 2, 3 and 4 pixels; the square the same size as the bar; one to three pixels of margin). Scaling
the main drawing down blurs it. From 48 pixels up, the main drawing is used on a rounded dark tile.

**Beside the name**, measured in ems of the wordmark: the bowl stands from just under the baseline to 0.59 em
above it (1.14 x-heights), and the name starts 0.26 em (half an x-height) after the square.

## Where the mark goes and where it does not

The mark is itself a letter e, so set large in front of the name it can be read as "e- enfilade".

- **On a page that already shows the mark** (the website, where it is in the browser tab and the navigation):
  the large heading is the **name alone**.
- **On anything that travels by itself** (share image, README, reports, the workbook): **mark and name**
  together, because the name alone in a common typeface does not say whose it is.
- **Small** (navigation, the program's header): mark and name. **No room for the name** (browser tab, app
  icon, shortcut): the mark alone.

## Rules

- **Colour.** Letter in off-white `#F4F4F0` on near-black `#070709`, or near-black `#0B0B0D` on off-white.
  The square is gold `#E5A93C` on both. In one colour everything is black or white.
- **Clear space.** Keep an empty margin of one bar-thickness-and-a-half (a quarter of the bowl's height) on
  every side of the mark or lockup.
- **Smallest size.** Mark: 16 px high as an icon (use the icon files), 20 px otherwise. Lockup: name at 14 px.
- **Do not** add anything to it, recolour the letter or the square, use a second accent colour, move or
  resize the square, lengthen or shorten the bar, close the gap between bowl and square, set the name in
  capitals or another typeface, put the mark in place of the name's first letter, tilt, stretch, outline,
  add a shadow or a gradient, or place it on a photograph.
- **Who may use it** is in [TRADEMARKS.md](../TRADEMARKS.md). The files are not under the AGPL.

## How it was chosen

**Idea.** Twenty-odd directions were drawn over four passes: door frames in perspective, floor plans,
solid blocks with one cut, converging squares, a wedge of sight, nested circles, and versions built into
the wordmark. Each was mocked up on the website, the program's header, a browser tab and an app icon. Two
survived: this one, and the wordmark with a gold dot on its i (kept as the backup). Attempts to develop
either further by adding to it made it worse every time, so the idea was frozen and only the drawing was
refined.

**Drawing.** The first drawing was the control. Each trial changed one thing, was set beside the control
under shuffled letters, and was scored by a reviewer that was not told which was which or what had
changed. A change was kept only if it clearly beat the control. Three rounds, then stop.

| Round | What was varied | Blind result (weighted score out of 10) | Kept |
|---|---|---|---|
| 1 | Bar length past the bowl: 0 (first drawing), 1.5, 3 | 5.8, **7.5**, 7.3. With no run of bar the square reads as a plug on the letter | 1.5 |
| 1 | Bar thinner than the stroke (2.6) | 4.9 against 5.8: the step looks like a mistake | No |
| 1 | Lower terminal cut flat, not on a radius | 4.7 against 5.8: closes the letter | No |
| 1 | Square larger (3.8) with no run of bar | 4.9 against 5.8: a blob at small sizes | No |
| 2 | Bar length 1.5 against 2.25 | 6.4–6.6 against 6.5–6.9, not separable; 1.5 is calmer large, 2.25 clearer small | 1.5, with separate small icons |
| 2 | Icons at 16/24/32 fitted to the pixel grid | **7.5** against 5.2: only version with a clean square, but touching the tile edges and closing the counters at 16 | Yes, then refined |
| 3 | Square size with the 1.5 bar: 3.0, 3.6, 4.2 | 5.9, **7.0**, **7.5**. 4.2 is best small and in one colour, 3.6 best large | 3.6 (small sizes have their own icons) |
| 3 | Pixel icons with margins and thinner strokes | **8.6** against 6.8 (round 2 icons) and 4.6 (first drawing) | Yes |
| 3 | Mark's size beside the name: x-height, 1.14 x-heights (first), ascender height | 4.7, 7.0, 7.5. The reviewer would not call the largest a decisive winner | First setting kept |
| 3 | Gap to the name: 0.30, 0.50 (first), 0.70 x-heights | 4.5, **7.0**, 5.8 | First setting kept |
| 4 | At large sizes, bar length 1.5 (in use) against 0.75 and 0 | 6.5, 6.9, 6.0. 0.75 and 1.5 not separable; with no run of bar the square is a plug again | 1.5 kept |
| 4 | Large headings: mark and name against the name alone | 6.4 against 7.0, and the reviewer called it marginal. The name alone reads cleanly (9.5 against 5.5) but is anonymous on pieces seen by themselves (4.5 against 7.0) | Split by place; see "Where the mark goes" |

What changed from the first drawing, in the end: the bar runs 1.5 units past the bowl before the square,
the square is a fifth larger than the bar, and icons at 16, 24 and 32 pixels are drawn for those sizes.
What stayed: the bowl, the stroke, the terminal, the bar's thickness, and the setting beside the name.
The first drawing is kept as `svg/enfilade-mark-original-drawing.svg`, and
`python tools/brand/preview.py out.html` sets the two side by side.

Known weak points, from the same reviews: the mark is centred on its outline, so the bowl sits a little
left of centre in a square tile; and in one colour the square survives only as a step, not as a separate shape.

## Compared with other marks

From what is publicly known of each, for shape, colour and idea. This is a comparison by eye, not a
registered-design search.

| Mark | What it is | Resemblance |
|---|---|---|
| EnergyPlus, OpenStudio, Ladybug Tools, Honeybee, IES VE, DesignBuilder | A plus with lightning; a letter form with a sun; insects; letters; letters with a cube | None |
| Arup, USGBC / LEED, ASHRAE | A wordmark; a leaf in a circle; letters in a hexagonal figure | None |
| Linear, Vercel, Figma, Notion, GitHub | A cut sphere; a triangle; five rounded shapes; an N on a cube; a cat | None |
| Internet Explorer, Microsoft Edge | A lowercase e with an orbit ring or a wave, in blue | Same letter. No bar leaving the letter, no square, different colour |
| eBay, Etsy, Expedia, ESPN, Epson and other names beginning with E | Wordmarks, or a capital E | Same initial only |
| Marks built on a lowercase e in general | Common: the letter alone is not distinctive | What is particular here is the bar passing out of the letter and the gold square it ends in |

A lowercase e is one of the most used letters in logos, so this mark's distinctiveness rests on the bar and
the square, not on the letter. That is the thing to check first in any formal search.

## The name as a trademark

Searched on 4 December 2026, on the web, not in the offices' own databases:

- **United States.** One application for ENFILADE was found, filed in 2007 for class 28 (games and toys),
  recorded as dead. No live registration for software was found.
- **Taiwan.** Not searched: the Intellectual Property Office's database could not be queried from where
  this was done.
- **In use, unregistered.** "Enfilade" is an ordinary architectural and military word, the name of a data
  structure from Project Xanadu, and the name of a few small software projects on GitHub. None is a
  building-energy product.

The risk is low for a free tool and is not zero. Before any commercial licence is sold, search the USPTO
and TIPO databases directly (classes 9 and 42) and consider filing.
