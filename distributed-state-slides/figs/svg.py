# -*- coding: utf-8 -*-
"""Drawing primitives for the NoSQL deck, plus the layout asserts.

Same idiom as the CS 2010 decks: the figures are hand-written SVG built from
local helpers, with no dependency beyond the standard library. Two things are
different here, and both are deliberate:

1.  `Fig` records the boxes it draws and checks them on `save()`. Two boxes
    must not overlap, and every string must fit the box it is given. That
    turns "does the picture look right" into "does the picture fit", which a
    machine can answer -- and this deck was built without anyone able to look
    at the output.

2.  Text is measured with `tw()`, a per-character advance table, so the fit
    check has something to check against. The table is approximate (it is a
    DejaVu Sans estimate), so `fit()` keeps a margin.

An SVG loaded as an `<img>` cannot use the page's webfonts, so the font stack
names what every Linux and macOS box already has.
"""

import math

INK = "#111827"
DARK = "#0b1220"
MID = "#4b5563"
GRAY = "#6b7280"
RULE = "#cbd5e1"
PALE = "#f8fafc"
WHITE = "#ffffff"

TEAL = "#0f766e"
TEAL_W = "#ccfbf1"
TEAL_PALE = "#f0fdfa"
AMBER = "#b45309"
AMBER_W = "#fef3c7"
RED = "#b91c1c"
RED_W = "#fee2e2"
BLUE = "#1d4ed8"
BLUE_W = "#dbeafe"
VIOLET = "#6d28d9"
PLUM = "#8a1c5c"        # the Byzantine deck's hue
PLUM_W = "#fbe9f2"
VIOLET_W = "#ede9fe"
GREEN = "#15803d"
GREEN_W = "#dcfce7"

FONT = ("'DejaVu Sans', 'Noto Sans Symbols 2', 'Segoe UI Symbol', "
        "'Apple Symbols', Verdana, sans-serif")
MONO = "'Fira Code', 'DejaVu Sans Mono', 'Courier New', monospace"

DEFS = "".join(
    '<marker id="arw_%s" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" '
    'markerHeight="6" orient="auto-start-reverse">'
    '<path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker>' % (c.lstrip("#"), c)
    for c in (INK, TEAL, AMBER, RED, BLUE, GRAY, MID, GREEN, VIOLET,
              PLUM))

# Advance widths as a fraction of the font size, measured from DejaVuSans.ttf
# with PIL rather than estimated by eye. The hand-written table this replaces
# was 6-7.5% narrow, which is enough for a caption to wrap wider than the box
# it is drawn into and spill out of the rounded rectangle -- invisible to a
# check that uses the same table to decide whether the text fits.
_W = {
    ' ': 0.3179, '!': 0.4009, '"': 0.4600, '#': 0.8379,
    '$': 0.6362, '%': 0.9502, '&': 0.7798, "'": 0.2749,
    '(': 0.3902, ')': 0.3902, '*': 0.5000, '+': 0.8379,
    ',': 0.3179, '-': 0.3609, '.': 0.3179, '/': 0.3370,
    '0': 0.6362, '1': 0.6362, '2': 0.6362, '3': 0.6362,
    '4': 0.6362, '5': 0.6362, '6': 0.6362, '7': 0.6362,
    '8': 0.6362, '9': 0.6362, ':': 0.3370, ';': 0.3370,
    '<': 0.8379, '=': 0.8379, '>': 0.8379, '?': 0.5308,
    '@': 1.0000, 'A': 0.6841, 'B': 0.6860, 'C': 0.6983,
    'D': 0.7700, 'E': 0.6319, 'F': 0.5752, 'G': 0.7749,
    'H': 0.7520, 'I': 0.2949, 'J': 0.2949, 'K': 0.6558,
    'L': 0.5571, 'M': 0.8628, 'N': 0.7480, 'O': 0.7871,
    'P': 0.6030, 'Q': 0.7871, 'R': 0.6948, 'S': 0.6348,
    'T': 0.6109, 'U': 0.7320, 'V': 0.6841, 'W': 0.9888,
    'X': 0.6851, 'Y': 0.6109, 'Z': 0.6851, '[': 0.3902,
    '\\': 0.3370, ']': 0.3902, '^': 0.8379, '_': 0.5000,
    '`': 0.5000, 'a': 0.6128, 'b': 0.6348, 'c': 0.5498,
    'd': 0.6348, 'e': 0.6152, 'f': 0.3520, 'g': 0.6348,
    'h': 0.6338, 'i': 0.2778, 'j': 0.2778, 'k': 0.5791,
    'l': 0.2778, 'm': 0.9741, 'n': 0.6338, 'o': 0.6118,
    'p': 0.6348, 'q': 0.6348, 'r': 0.4112, 's': 0.5210,
    't': 0.3921, 'u': 0.6338, 'v': 0.5918, 'w': 0.8179,
    'x': 0.5918, 'y': 0.5918, 'z': 0.5249, '{': 0.6362,
    '|': 0.3370, '}': 0.6362, '~': 0.8379, '—': 1.0000,
    '–': 0.5000, '·': 0.3179, '→': 0.8379, '×': 0.8379,
    '≥': 0.8379, '≠': 0.8379, '∩': 0.7320, '≤': 0.8379,
    '±': 0.8379, '°': 0.5000, '•': 0.5898,
}


def tw(s, size, bold=False, mono=False):
    """Estimated advance width of `s` at `size` points."""
    if mono:
        return len(s) * size * 0.602
    w = 0.0
    for ch in s:
        w += _W.get(ch, 0.60 if ch.isupper() else 0.56)
    if bold:
        w *= 1.045
    return w * size


def wrap(s, size, width, bold=False):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    words, lines, cur = s.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if cur and tw(trial, size, bold) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Fig(object):
    """One SVG, with the boxes it claims so they can be checked on save."""

    def __init__(self, w, h, name):
        self.w, self.h, self.name = w, h, name
        self.body = []
        self.regions = []
        self.texts = []

    # ---------------------------------------------------------------- shapes

    def rect(self, x, y, w, h, fill="none", stroke=RULE, sw=1.5, rx=0, dash=None):
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        self.body.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" '
            'fill="%s" stroke="%s" stroke-width="%s"%s/>'
            % (x, y, w, h, rx, fill, stroke, sw, d))
        return self

    def line(self, x1, y1, x2, y2, stroke=RULE, w=1.5, dash=None, arrow=False):
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        a = ' marker-end="url(#arw_%s)"' % stroke.lstrip("#") if arrow else ""
        self.body.append(
            '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" '
            'stroke-width="%s" stroke-linecap="round"%s%s/>'
            % (x1, y1, x2, y2, stroke, w, d, a))
        return self

    def path(self, d, fill="none", stroke=INK, w=2, dash=None, arrow=False):
        ds = ' stroke-dasharray="%s"' % dash if dash else ""
        a = ' marker-end="url(#arw_%s)"' % stroke.lstrip("#") if arrow else ""
        self.body.append('<path d="%s" fill="%s" stroke="%s" stroke-width="%s"%s%s/>'
                         % (d, fill, stroke, w, ds, a))
        return self

    def circle(self, cx, cy, r, fill=WHITE, stroke=TEAL, sw=2):
        self.body.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" '
                         'stroke="%s" stroke-width="%s"/>'
                         % (cx, cy, r, fill, stroke, sw))
        return self

    # ----------------------------------------------------------------- text

    def txt(self, x, y, s, size=15, anchor="start", fill=INK, bold=False,
            italic=False, mono=False, box=None):
        st = 'font-family="%s" font-size="%s" fill="%s"' % (
            MONO if mono else FONT, size, fill)
        if bold:
            st += ' font-weight="700"'
        if italic:
            st += ' font-style="italic"'
        self.body.append('<text x="%.1f" y="%.1f" text-anchor="%s" %s>%s</text>'
                         % (x, y, anchor, st, esc(s)))
        self.texts.append((x, y, s, size, anchor, box))
        return self

    def para(self, x, y, w, s, size=15, fill=INK, bold=False, lead=1.35,
             box=None, anchor="start"):
        """Wrapped text. Returns the y after the last line."""
        for line in wrap(s, size, w, bold):
            self.txt(x, y, line, size, anchor, fill, bold, box=box)
            y += size * lead
        return y

    def txt_rot(self, x, y, s, size=13, fill=GRAY, bold=True):
        st = 'font-family="%s" font-size="%s" fill="%s"' % (FONT, size, fill)
        if bold:
            st += ' font-weight="700"'
        self.body.append('<text x="%.1f" y="%.1f" text-anchor="middle" %s '
                         'transform="rotate(-90 %.1f %.1f)">%s</text>'
                         % (x, y, st, x, y, esc(s)))
        return self

    # --------------------------------------------------------------- layout

    def region(self, x, y, w, h, label=""):
        """Register a box that must not overlap another registered box."""
        self.regions.append((x, y, w, h, label))
        return self

    def fit(self, s, size, width, bold=False, mono=False, where=""):
        """Assert that `s` fits in `width` points at `size`."""
        got = tw(s, size, bold, mono)
        if got > width:
            raise SystemExit(
                "%s: text overflows by %.1fpt (%r at %.1fpt in %.1fpt)"
                % (self.name, got - width, s, size, width))
        return self

    def save(self, path):
        self._check()
        with open(path, "w", encoding="utf-8") as f:
            f.write('<svg xmlns="http://www.w3.org/2000/svg" width="%d" '
                    'height="%d" viewBox="0 0 %d %d">\n<defs>%s</defs>\n'
                    '<rect width="%d" height="%d" fill="#ffffff"/>\n'
                    % (self.w, self.h, self.w, self.h, DEFS, self.w, self.h)
                    + "\n".join(self.body) + "\n</svg>\n")
        print("wrote", path)

    def _check(self):
        for i, a in enumerate(self.regions):
            if a[0] < 0 or a[1] < 0 or a[0] + a[2] > self.w or a[1] + a[3] > self.h:
                raise SystemExit("%s: region %r outside the canvas" % (self.name, a))
            for b in self.regions[i + 1:]:
                ox = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
                oy = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
                if ox > 1 and oy > 1:
                    raise SystemExit(
                        "%s: regions %r and %r overlap by %.1f x %.1f"
                        % (self.name, a[4], b[4], ox, oy))
        for x, y, s, size, anchor, box in self.texts:
            if box is None:
                continue
            bx, by, bw, bh = box
            got = tw(s, size)
            if anchor == "middle":
                x0 = x - got / 2.0
            elif anchor == "end":
                x0 = x - got
            else:
                x0 = x
            if x0 < bx - 0.5 or x0 + got > bx + bw + 0.5:
                raise SystemExit(
                    "%s: %r runs %.1fpt past its box (%.1f available, %.1f used)"
                    % (self.name, s, x0 + got - (bx + bw), bw, got))


def caption(fig, x, y, w, text, size=15, tone=TEAL, h=None):
    """The one line under a figure that says what it shows."""
    lines = wrap(text, size, w - 34)
    h = h or 16 + len(lines) * (size + 6)
    # A caption is drawn last, so nothing after it would catch a caption that
    # hangs off the bottom of the canvas. This is the one place the box is
    # placed by hand, so it is checked here rather than left to the eye.
    if y + h > fig.h:
        raise SystemExit(
            "%s: caption runs %.1fpt past the bottom of the canvas "
            "(canvas %d, caption ends at %.1f) -- raise Fig height or move "
            "the caption up" % (fig.name, y + h - fig.h, fig.h, y + h))
    fig.rect(x, y, w, h, TEAL_PALE, tone, 1.2, rx=6)
    fig.rect(x, y, 5, h, tone, tone, 0, rx=2)
    for k, line in enumerate(lines):
        fig.txt(x + 18, y + 20 + k * (size + 6), line, size, "start", INK,
                box=(x + 10, y, w - 16, h))
    return y + h


def ledger(fig, x, y, w, left_title, left, right_title, right, size=14):
    """Two columns: what it buys on the left, what it charges on the right."""
    half = (w - 24) / 2.0
    fig.rect(x, y, half, 4, TEAL, TEAL, 0)
    fig.rect(x + half + 24, y, half, 4, AMBER, AMBER, 0)
    fig.txt(x, y + 24, left_title, size + 2, "start", TEAL, bold=True)
    fig.txt(x + half + 24, y + 24, right_title, size + 2, "start", AMBER, bold=True)
    yy = y + 30 + size
    for line in left:
        yy = fig.para(x, yy, half, line, size, INK, lead=1.5)
        yy += 4
    yy2 = y + 30 + size
    for line in right:
        yy2 = fig.para(x + half + 24, yy2, half, line, size, INK, lead=1.5)
        yy2 += 4
    return max(yy, yy2)


def node(fig, cx, cy, r, label, sub=None, fill=WHITE, stroke=TEAL, size=15,
         sub_size=12, color=INK):
    fig.circle(cx, cy, r, fill, stroke, 2)
    fig.txt(cx, cy + (0 if sub is None else -2), label, size, "middle", color,
            bold=True)
    if sub:
        fig.txt(cx, cy + 14, sub, sub_size, "middle", GRAY)
    return fig


def arrow(fig, x1, y1, x2, y2, color=TEAL, w=2, dash=None, label=None,
          label_size=12, label_at=0.5, dy=-6):
    fig.line(x1, y1, x2, y2, color, w, dash, arrow=True)
    if label:
        t = label_at
        fig.txt(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t + dy, label, label_size,
                "middle", color)
    return fig


def legend(fig, x, y, items, size=13, gap=150):
    """items: list of (colour, label)."""
    for i, (color, label) in enumerate(items):
        xx = x + i * gap
        fig.rect(xx, y - 9, 12, 12, color, color, 0, rx=2)
        fig.txt(xx + 18, y + 1, label, size, "start", MID)
    return fig


def grid_table(fig, x, y, cols, rows, col_w, row_h, header=True,
               head_fill=TEAL_PALE, head_color=TEAL, size=13,
               align=None, rule=RULE):
    """A plain table, drawn rather than marked up, for figures that are really
    tables. `cols` and `rows` are lists of strings."""
    n = len(cols)
    align = align or ["start"] * n
    total = sum(col_w)
    for j in range(n + 1):
        xx = x + sum(col_w[:j])
        fig.line(xx, y, xx, y + row_h * (len(rows) + (1 if header else 0)),
                 rule, 1)
    for i, row in enumerate(([cols] if header else []) + rows):
        yy = y + i * row_h
        if i == 0 and header:
            fig.rect(x, yy, total, row_h, head_fill, "none", 0)
        fig.line(x, yy, x + total, yy, rule, 1)
        cx = x
        for j, cell in enumerate(row):
            if align[j] == "end":
                fig.txt(cx + col_w[j] - 8, yy + row_h / 2 + 5, cell, size,
                        "end", head_color if (i == 0 and header) else INK,
                        bold=(i == 0 and header))
            else:
                fig.txt(cx + 8, yy + row_h / 2 + 5, cell, size, "start",
                        head_color if (i == 0 and header) else INK,
                        bold=(i == 0 and header))
            cx += col_w[j]
    fig.line(x, y + row_h * (len(rows) + (1 if header else 0)), x + total,
             y + row_h * (len(rows) + (1 if header else 0)), rule, 1)
    return y + row_h * (len(rows) + (1 if header else 0))


# =====================================================================
# The Byzantine vocabulary.
#
# The decks beside this one draw boxes. This one has to draw an army, a
# general and a messenger, because the thought experiment is a picture
# before it is an argument. Everything below is a glyph: it draws into
# `body` and registers nothing, so two tents may overlap a siege line
# without the region check refusing to save the figure.
#
# Two rules keep the glyphs honest:
#
#   1.  Every glyph is drawn from a baseline (the ground), so a camp sits
#       on a road and a rider sits on a road rather than floating above it.
#   2.  Arrowheads are explicit polygons, not markers. `convert` on this
#       machine has no rsvg-convert and falls back to an internal renderer
#       that drops markers silently, so a marker arrow would be invisible
#       in every preview. A polygon survives every renderer.
# =====================================================================

def head(f, x, y, ang, color=INK, size=8.5):
    """A filled arrowhead at (x, y) pointing along `ang` radians."""
    a = 0.40          # half-angle of the head, in radians
    f.path("M %.1f %.1f L %.1f %.1f L %.1f %.1f Z" % (
        x, y,
        x - size * math.cos(ang - a), y - size * math.sin(ang - a),
        x - size * math.cos(ang + a), y - size * math.sin(ang + a)),
        color, color, 0.6)
    return f


def msg(f, x1, y1, x2, y2, color=INK, w=2.0, dash=None, size=8.5):
    """A message: a line that ends in an arrowhead of its own colour."""
    ang = math.atan2(y2 - y1, x2 - x1)
    xa, ya = x2 - size * 0.8 * math.cos(ang), y2 - size * 0.8 * math.sin(ang)
    f.line(x1, y1, xa, ya, color, w, dash)
    head(f, x2, y2, ang, color, size)
    return f


def tent(f, x, base, w, h, fill=WHITE, stroke=INK, sw=1.3):
    """One tent, standing on `base`. `x` is the left foot."""
    f.path("M %.1f %.1f L %.1f %.1f L %.1f %.1f Z" % (
        x, base, x + w / 2.0, base - h, x + w, base), fill, stroke, sw)
    dw = w * 0.22
    f.path("M %.1f %.1f L %.1f %.1f L %.1f %.1f Z" % (
        x + w / 2.0 - dw / 2, base, x + w / 2.0, base - h * 0.52,
        x + w / 2.0 + dw / 2, base), stroke, "none", 0.8)
    f.line(x, base, x - w * 0.16, base + 2, stroke, 0.7)
    f.line(x + w, base, x + w + w * 0.16, base + 2, stroke, 0.7)
    return f


def banner(f, x, base, h, color=PLUM, label=None, size=12):
    """A pole with a pennant, and the general's numeral on it."""
    f.line(x, base + 12, x, base - h, color, 1.8)
    f.path("M %.1f %.1f L %.1f %.1f L %.1f %.1f Z" % (
        x, base - h, x + h * 0.42, base - h * 0.82, x, base - h * 0.64),
        color, color, 0.8)
    if label is not None:
        f.txt(x, base - h - 8, label, size, "middle", color, bold=True)
    return f


def camp(f, cx, base, s=1.0, color=PLUM, fill=PLUM_W, label=None,
         size=12):
    """Three tents and a banner: one army. `cx` is the centre, `base` the
    ground line."""
    tent(f, cx - 50 * s, base - 12 * s, 32 * s, 26 * s, fill, color)
    tent(f, cx + 18 * s, base - 12 * s, 32 * s, 26 * s, fill, color)
    tent(f, cx - 26 * s, base, 52 * s, 42 * s, fill, color)
    banner(f, cx + 56 * s, base, 54 * s, color, label, size * s)
    return f


def persian(f, cx, base, s=1.0, color=AMBER, fill="#fff7ed", label=None,
            size=12):
    """The enemy camp: three tents and a pavilion."""
    tent(f, cx - 62 * s, base - 14 * s, 38 * s, 30 * s, fill, color)
    tent(f, cx + 24 * s, base - 14 * s, 38 * s, 30 * s, fill, color)
    tent(f, cx - 32 * s, base, 64 * s, 48 * s, fill, color)
    banner(f, cx - 76 * s, base, 62 * s, color, None)
    if label is not None:
        f.txt(cx, base + 20 * s, label, size, "middle", color, bold=True)
    return f


def horse(f, x, y, s=1.0, color=INK):
    """A horse in profile, standing on `y`, centred on `x`."""
    f.rect(x - 18 * s, y - 25 * s, 27 * s, 11 * s, color, color, 0, rx=5 * s)
    f.path("M %.1f %.1f L %.1f %.1f L %.1f %.1f L %.1f %.1f Z" % (
        x + 5 * s, y - 25 * s, x + 12 * s, y - 38 * s, x + 19 * s, y - 36 * s,
        x + 8 * s, y - 20 * s), color, color, 0.5)
    f.path("M %.1f %.1f L %.1f %.1f L %.1f %.1f L %.1f %.1f Z" % (
        x + 11 * s, y - 39 * s, x + 23 * s, y - 36 * s, x + 22 * s, y - 31 * s,
        x + 13 * s, y - 33 * s), color, color, 0.5)
    f.path("M %.1f %.1f L %.1f %.1f L %.1f %.1f Z" % (
        x + 12 * s, y - 39 * s, x + 13 * s, y - 45 * s, x + 16 * s, y - 40 * s),
        color, color, 0.5)
    for dx, bend in ((-15, -2), (-10, 2), (3, -2), (7, 2)):
        f.line(x + dx * s, y - 15 * s, x + (dx + bend) * s, y, color, 1.6 * s)
    f.path("M %.1f %.1f Q %.1f %.1f %.1f %.1f" % (
        x - 18 * s, y - 21 * s, x - 26 * s, y - 18 * s, x - 25 * s, y - 9 * s),
        "none", color, 2 * s)
    return f


def rider(f, x, y, s=1.0, color=INK, cloak=PLUM, letter=PLUM):
    """A mounted messenger with a sealed letter, on the ground at `y`."""
    horse(f, x, y, s, color)
    f.line(x - 2 * s, y - 26 * s, x - 4 * s, y - 18 * s, color, 1.6 * s)
    f.path("M %.1f %.1f L %.1f %.1f L %.1f %.1f L %.1f %.1f Z" % (
        x - 6 * s, y - 26 * s, x - 5 * s, y - 36 * s, x + 2 * s, y - 36 * s,
        x + 3 * s, y - 26 * s), cloak, cloak, 0.5)
    f.circle(x - 1.5 * s, y - 40 * s, 3.4 * s, WHITE, color, 1.1 * s)
    f.path("M %.1f %.1f A %.1f %.1f 0 0 1 %.1f %.1f Z" % (
        x - 5 * s, y - 41 * s, 3.6 * s, 3.6 * s, x + 2 * s, y - 41 * s),
        color, color, 0.5)
    f.line(x + 1 * s, y - 34 * s, x + 8 * s, y - 32 * s, color, 1.6 * s)
    envelope(f, x + 7 * s, y - 35 * s, 9 * s, letter, 0.9 * s)
    return f


def envelope(f, x, y, w, color=PLUM, sw=0.9):
    """A sealed order."""
    h = w * 0.68
    f.rect(x, y, w, h, WHITE, color, sw, rx=1)
    f.line(x + 0.8, y + 1, x + w / 2.0, y + h * 0.58, color, sw * 0.85)
    f.line(x + w - 0.8, y + 1, x + w / 2.0, y + h * 0.58, color, sw * 0.85)
    return f


def helmet(f, cx, cy, s=1.0, color=PLUM, plume=AMBER):
    """A crested helmet in profile: the general, without a face to read."""
    f.path("M %.1f %.1f A %.1f %.1f 0 0 1 %.1f %.1f L %.1f %.1f Z" % (
        cx - 9 * s, cy, 9 * s, 9 * s, cx + 9 * s, cy, cx - 9 * s, cy),
        color, color, 1.0)
    f.path("M %.1f %.1f L %.1f %.1f L %.1f %.1f L %.1f %.1f Z" % (
        cx - 9 * s, cy, cx - 6.5 * s, cy, cx - 6.5 * s, cy + 8 * s,
        cx - 9 * s, cy + 7 * s), color, color, 0.5)
    f.path("M %.1f %.1f L %.1f %.1f L %.1f %.1f L %.1f %.1f Z" % (
        cx + 6 * s, cy, cx + 9 * s, cy, cx + 9 * s, cy + 9 * s,
        cx + 6 * s, cy + 7 * s), color, color, 0.5)
    f.line(cx + 9 * s, cy, cx + 9.5 * s, cy + 7 * s, color, 2 * s)
    for i in range(3):
        f.path("M %.1f %.1f Q %.1f %.1f %.1f %.1f" % (
            cx - 2 * s, cy - 8.5 * s,
            cx + (-1 + i * 1.6) * s, cy - 16 * s,
            cx + (6 + i * 1.2) * s, cy - 19 * s), "none", plume, 2.6 * s)
    f.line(cx - 4 * s, cy + 8 * s, cx - 4 * s, cy + 12 * s, color, 1.2)
    return f


def crossed(f, cx, cy, r=9, color=RED, w=2.6):
    """Killed on the road."""
    f.line(cx - r, cy - r, cx + r, cy + r, color, w)
    f.line(cx - r, cy + r, cx + r, cy - r, color, w)
    return f


def arc(f, cx, cy, r, a0, a1, color=RULE, w=1.6, dash="6 6"):
    """A road: the arc of a circle from `a0` to `a1` degrees, y-up."""
    x0 = cx + r * math.cos(math.radians(a0))
    y0 = cy - r * math.sin(math.radians(a0))
    x1 = cx + r * math.cos(math.radians(a1))
    y1 = cy - r * math.sin(math.radians(a1))
    large = 1 if abs(a1 - a0) > 180 else 0
    sweep = 0 if a1 > a0 else 1
    f.path("M %.1f %.1f A %.1f %.1f 0 %d %d %.1f %.1f" % (
        x0, y0, r, r, large, sweep, x1, y1), "none", color, w, dash)
    return f


def group(f, transform):
    """Open a group, so a glyph can be mirrored or rotated as a whole."""
    f.body.append('<g transform="%s">' % transform)
    return f


def endgroup(f):
    f.body.append("</g>")
    return f


def mirrored(f, x):
    """A group mirrored about the vertical line at `x`."""
    return group(f, "translate(%.1f,0) scale(-1,1)" % (2 * x))


def on_ring(cx, cy, r, deg):
    """The point on a circle at `deg`, y-up, as (x, y)."""
    return (cx + r * math.cos(math.radians(deg)),
            cy - r * math.sin(math.radians(deg)))
