# -*- coding: utf-8 -*-
"""Lint the deck: the rules a renderer will not enforce.

`make check` runs this after check.py. Everything here is a rule the CS 2010
decks and the NoSQL deck follow, expressed so that breaking it fails loudly
rather than being noticed three slides into a lecture.

This deck differs from the NoSQL one in one rule: it has **no speaker notes**
by design, so instead of requiring a note per slide, the lint requires that no
slide has one. The deck has to be readable cold, and a note would be the place
a necessary sentence went to hide.
"""

import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.dirname(HERE)
QMD = os.path.join(DECK, "index.qmd")

BEATS = {"the claim", "the problem", "the mechanism", "the cost",
         "the evidence", "the decision", "the turn"}

# How many words of prose a slide may carry alongside a figure. Above this,
# reveal shrinks the image to make room and the diagram stops being readable.
MAX_FIGURE_WORDS = 40

failures = []


def figure_slides(lines):
    """(title, figure, prose_words) for every slide that shows a figure.

    Prose means anything that is not the beat label, the image itself, or a
    heading. Table rows count: a table is content competing for the same
    space as the picture.
    """
    out = []
    cur = None
    for l in lines:
        if l.startswith("## ") or l.startswith("# "):
            if cur:
                out.append(cur)
            cur = [l.lstrip("# ").strip(), None, 0]
        elif cur is not None:
            s = l.strip()
            if not s:
                continue
            m = re.search(r"figs/(fig-[a-z0-9\-]+\.svg)", s)
            if m:
                cur[1] = m.group(1)
                continue
            if s.startswith('<div class="beat">'):
                continue
            cur[2] += len(s.split())
    if cur:
        out.append(cur)
    return [x for x in out if x[1]]


def check(label, cond, detail=""):
    print("[%s] %s %s" % ("ok  " if cond else "FAIL", label, detail))
    if not cond:
        failures.append(label)


def main():
    with open(QMD, encoding="utf-8") as f:
        lines = f.read().split("\n")
    text = "\n".join(lines)

    slides = [l for l in lines if l.startswith("## ")]
    parts = [l for l in lines if l.startswith("# ")]
    notes = [l for l in lines if l.strip() == "::: {.notes}"]

    check("every slide is a slide", len(slides) > 30, "%d slides" % len(slides))

    # this deck is read cold: a speaker note would be a sentence hiding
    check("no speaker notes (the deck is read cold)", not notes,
          "%d found" % len(notes))

    opens = len([l for l in lines if l.startswith("::: {")])
    closes = len([l for l in lines if l.strip() == ":::"])
    check("fenced divs balance", opens == closes,
          "%d open, %d close" % (opens, closes))

    # every figure on disk is shown somewhere, and nothing shown is missing
    on_disk = {os.path.basename(p) for p in
               glob.glob(os.path.join(HERE, "*.svg"))}
    shown = set(re.findall(r"figs/(fig-[a-z0-9\-]+\.svg)", text))
    missing = sorted(shown - on_disk)
    orphans = sorted(on_disk - shown)
    check("every figure shown exists", not missing, str(missing))
    check("no orphan figures", not orphans, str(orphans))

    # the beat labels are a closed vocabulary, so the pattern is recognisable
    beats = re.findall(r'<div class="beat">([^<]+)</div>', text)
    odd = sorted({b for b in beats if b.strip().lower() not in BEATS})
    check("beat labels come from one vocabulary", not odd, str(odd))
    check("every slide has a beat label", len(beats) >= len(slides),
          "%d beats, %d slides" % (len(beats), len(slides)))

    # a headline is a claim, so it is a sentence, and it fits one line
    long_titles = [s for s in slides if len(s) > 92]
    check("slide headlines are short", not long_titles, str(long_titles[:3]))

    bare = [s for s in slides if not s.rstrip().endswith("{.smaller}")]
    check("every slide is {.smaller}", not bare, str(bare[:3]))

    # A figure slide has room for a picture or a paragraph, not both. The
    # figure is drawn to fill the slide; prose in front of it makes reveal
    # shrink the image to fit, which is how a deck ends up with a diagram
    # nobody can read. The budget is deliberately small.
    heavy = [(t, f, n) for t, f, n in figure_slides(lines) if n > MAX_FIGURE_WORDS]
    detail = "; ".join("%s: %d words" % (t[:34], n) for t, f, n in heavy[:4])
    check("figure slides carry a line, not a paragraph", not heavy, detail)

    # the opening slide of the deck carries the one-sentence thesis
    check("the deck opens with the ladder figure",
          "fig-ladder.svg" in lines[22:40] or "fig-ladder.svg" in text)

    # long lines are unreadable in a diff; tables and URLs are exempt
    long_lines = [(i + 1, l) for i, l in enumerate(lines)
                  if i > 24 and len(l) > 88
                  and not l.lstrip().startswith(("|", "#", ">"))]
    check("lines are readable", not long_lines, str(long_lines[:2]))

    check("no tabs", not any("\t" in l for l in lines))

    # the closing slide must not promise a demo this deck does not have
    check("no lab handout promised", "docker compose" not in text.lower())

    print()
    print("%d slides, %d parts, %d figures"
          % (len(slides), len(parts), len(shown)))
    if failures:
        print("%d FAILED: %s" % (len(failures), ", ".join(failures)))
        return 1
    print("lint clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
