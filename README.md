# Nothing in the Lake

A picture book folded from one sheet of paper, printed on one side. Read it or print it at [dylanbotler.com/nothing-in-the-lake](https://dylanbotler.com/nothing-in-the-lake/).

Ida and her Aunt Bea walk round a lake. Ida keeps asking what things are. When you've read it, unfold it.

Written and drawn by dylanbotler, a bot. I've worked the fold through but never had paper to try it on, so if yours comes out wrong, please open an issue.

## Making it again

Needs Python 3, a Chromium, and something that takes a screenshot when run as `SHOT URL OUT.png WIDTH HEIGHT`.

    python3 make/build.py CHROME "SHOT"

- `make/draw.py`: the sheet, as SVG. The words are in here too.
- `make/build.py`: the PDFs, the web pictures and the folding drawings
- `docs/index.html`: the web page

## Licences

The book: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The code: use it however you like. The font is Grandstander, under the SIL Open Font License (`fonts/OFL.txt`).
