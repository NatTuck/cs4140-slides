# -*- coding: utf-8 -*-
"""Draw every figure for the Byzantine deck from the values in model.py.

    python3 figs/makefigs.py

The decks beside this one draw boxes; this one has to draw an army. `svg.py`
carries the glyphs (a tent, a camp, a horse, a rider, a helmet, a sealed
order), and everything here is laid out on an explicit grid so that the layout
checks have something to check.

Two habits worth keeping:

  * Every glyph stands on a baseline, and the baseline is a road, so a camp
    sits on the road rather than floating above it.
  * Arrows are explicit polygons, not SVG markers. The preview renderer on
    this machine drops markers silently, so a marker arrow would be invisible
    in every check.
"""

import math
import os

import svg
from svg import (Fig, PLUM, PLUM_W, TEAL, TEAL_W, TEAL_PALE, AMBER, AMBER_W,
                 RED, RED_W, GREEN, GREEN_W, BLUE, BLUE_W, INK, GRAY, RULE,
                 PALE, WHITE, MID, caption, msg, head, tent, banner, camp,
                 persian, horse, rider, envelope, helmet, crossed, arc,
                 on_ring, legend, grid_table)
import model as M

OUT = os.path.dirname(os.path.abspath(__file__))


def save(f):
    f.save(os.path.join(OUT, f.name))


def boxed(f, x, y, w, h, title, sub=None, fill=WHITE, stroke=TEAL, size=12,
          sub_size=10, color=INK, sub_color=None):
    f.rect(x, y, w, h, fill, stroke, 1.5, rx=5)
    if sub is None:
        f.txt(x + w / 2, y + h / 2 + size * 0.36, title, size, "middle",
              color, bold=True)
    else:
        f.txt(x + w / 2, y + h / 2 - 2, title, size, "middle", color,
              bold=True)
        f.txt(x + w / 2, y + h / 2 + 15, sub, sub_size, "middle",
              sub_color or GRAY)
    return f


def num(f, x, y, n, color=PLUM, r=12):
    f.circle(x, y, r, WHITE, color, 1.8)
    f.txt(x, y + 4.5, str(n), 12, "middle", color, bold=True)


# ==================================================== the siege, one map

# Four camps in a rectangle, the enemy in the middle, and the roads between
# the camps. The rectangle's top and bottom edges lie on the camps' base
# lines, so every camp stands on the road instead of hovering over it.
CX, CY = 480, 300
CAMPS = {1: (160, 150), 2: (800, 150), 3: (160, 470), 4: (800, 470)}
ROAD = {"top": (160, 150, 800, 150), "left": (160, 150, 160, 470),
        "right": (800, 150, 800, 470), "bottom": (160, 470, 800, 470)}
MEN_LABEL = "{:,}".format(M.MEN)
ROAD_C = "#94a3b8"


def siege_roads(f):
    for x1, y1, x2, y2 in ROAD.values():
        f.line(x1, y1, x2, y2, ROAD_C, 2, dash="8 7")
    # the line of circumvallation: the enemy is inside it, the camps outside
    f.circle(CX, CY, 122, "none", ROAD_C, 1.4)
    for a in range(0, 360, 30):
        x0, y0 = on_ring(CX, CY, 116, a)
        x1, y1 = on_ring(CX, CY, 128, a)
        f.line(x0, y0, x1, y1, ROAD_C, 1.2)


def siege_camps(f):
    for i, (cx, base) in CAMPS.items():
        camp(f, cx, base, 1.0, PLUM, PLUM_W, str(i), 13)
        f.txt(cx, base + 22, MEN_LABEL + " men", 12, "middle", MID)
    persian(f, CX, CY + 30, 1.0, AMBER, "#fff7ed")
    f.txt(CX, CY + 70, "Persia — " + "{:,}".format(M.PERSIANS), 12, "middle",
          AMBER, bold=True)


def fig_siege():
    f = Fig(960, 640, "fig-siege.svg")
    siege_roads(f)
    siege_camps(f)
    caption(f, 40, 548, 880,
            "Four armies of ten thousand surround thirty thousand, and each "
            "general is alone with what he has been told.")
    save(f)


# ============================================ the dawn, in three frames

def ride(f, x, y, flip=False, s=1.0):
    """A messenger on the road, facing left if `flip`."""
    if flip:
        svg.mirrored(f, x)
    rider(f, x, y, s, INK, PLUM)
    if flip:
        svg.endgroup(f)
    return f


def dawn_frame(name, riders, killed=None, note=None):
    f = Fig(960, 640, name)
    siege_roads(f)
    siege_camps(f)
    for x, y, flip in riders:
        ride(f, x, y, flip)
    if killed:
        x, y = killed
        crossed(f, x + 2, y - 22, 14)
        envelope(f, x - 16, y - 5, 11, PLUM, 0.8)
    if note:
        f.txt(CX, 46, note, 12, "middle", GRAY, italic=True)
    return f


def fig_dawn_1():
    f = dawn_frame("fig-dawn-01.svg", [], note="dusk: the plan is agreed")
    caption(f, 40, 548, 880,
            "The ranking general's camp is one of four, and the plan is one "
            "message per general. At dusk, nobody has heard anything yet.")
    save(f)


def fig_dawn_2():
    f = dawn_frame("fig-dawn-02.svg",
                   [(520, 150, False), (640, 470, False), (300, 470, True)],
                   note="the messengers ride")
    caption(f, 40, 548, 880,
            "Three messengers leave with the same order: attack at dawn. The "
            "order is a message, not a fact — the general who sent it knows "
            "only that he sent it.")
    save(f)


def fig_dawn_3():
    f = dawn_frame("fig-dawn-03.svg",
                   [(690, 150, False), (640, 470, False), (300, 470, True)],
                   killed=(300, 470), note="dawn: one messenger did not arrive")
    caption(f, 40, 548, 880,
            "Two riders arrive and one does not. The general at the silent "
            "camp has no order, so he does not attack — and the three who do "
            "attack get an even fight, not a win.")
    save(f)


def main():
    fig_siege()
    fig_dawn_1()
    fig_dawn_2()
    fig_dawn_3()
    fig_knows()
    fig_confirm()
    fig_handshake()
    fig_regress()
    fig_threshold()
    fig_traitor()
    fig_twoworlds()
    fig_bft()
    fig_untrusted()
    fig_slot()
    fig_poker()
    fig_counter()
    fig_merge()
    fig_doc()
    fig_book()
    fig_raft_roles()
    fig_raft_election()
    fig_raft_log()
    fig_raft_quorum()



# ======================================== what one general can possibly know

def tick(f, cx, cy, r=11, color=GREEN):
    f.circle(cx, cy, r, color, color, 0)
    f.path("M %.1f %.1f L %.1f %.1f L %.1f %.1f" % (
        cx - r * 0.45, cy + r * 0.02, cx - r * 0.12, cy + r * 0.38,
        cx + r * 0.48, cy - r * 0.38), "none", WHITE, 2.4)
    return f


def no(f, cx, cy, r=11, color=RED):
    f.circle(cx, cy, r, WHITE, color, 1.6)
    f.line(cx - r * 0.42, cy - r * 0.42, cx + r * 0.42, cy + r * 0.42,
           color, 2.0)
    f.line(cx - r * 0.42, cy + r * 0.42, cx + r * 0.42, cy - r * 0.42,
           color, 2.0)
    return f


def fig_knows():
    f = Fig(960, 470, "fig-knows.svg")
    cols = ["has the order", "knows who else has it", "knows who will attack"]
    xs = [420, 620, 820]
    for x, c in zip(xs, cols):
        f.txt(x, 60, c, 11, "middle", GRAY, bold=True)

    rows = [("1", [True, False, False], "sent it"),
            ("2", [True, False, False], "got it"),
            ("3", [False, False, False], "no order"),
            ("4", [True, False, False], "got it")]
    for i, (who, marks, sub) in enumerate(rows):
        y = 110 + i * 78
        f.rect(30, y - 34, 900, 68,
               RED_W if who == "3" else (PALE if i % 2 == 0 else WHITE),
               "none", 0, rx=6)
        helmet(f, 66, y - 2, 1.15, PLUM)
        f.txt(94, y - 2, "general " + who, 13, "start", INK, bold=True)
        f.txt(94, y + 15, sub, 10, "start", GRAY)
        for x, m in zip(xs, marks):
            (tick if m else no)(f, x, y)
    f.line(30, 392, 930, 392, RULE, 1)
    caption(f, 30, 406, 900,
            "Nothing in the picture is hidden from us. Everything in it is "
            "hidden from them: the order that general 3 never received is the "
            "only difference between his world and the others', and he cannot "
            "see the difference.")
    save(f)


# ============================== the two-party ladder, and what it buys

def ladder(f, x1, x2, y0, y1, msgs, size=11, dead=None):
    """Two lifelines with messages; `msgs` is (y, label, direction, colour)."""
    f.line(x1, y0, x1, y1, INK, 1.4)
    f.line(x2, y0, x2, y1, INK, 1.4)
    for y, label, d, c in msgs:
        if dead is not None and abs(y - dead) < 1:
            xa = x1 + (x2 - x1) * 0.55
            msg(f, x2 if d < 0 else x1, y, xa, y, c, 1.8)
            crossed(f, xa + 8, y, 9, RED, 2.2)
        elif d > 0:
            msg(f, x1, y, x2, y, c, 1.8)
        else:
            msg(f, x2, y, x1, y, c, 1.8)
        f.txt((x1 + x2) / 2.0, y - 7, label, size, "middle", c)
    return f


def fig_confirm():
    f = Fig(960, 500, "fig-confirm.svg")
    panels = [
        ("one message", [(150, "command", 1, PLUM)],
         ("I sent it", "I have it"), None),
        ("and a confirmation", [(150, "command", 1, PLUM),
                                (225, "confirm", -1, PLUM)],
         ("2 has it", "does he know I got it?"), None),
        ("and an acknowledgement", [(150, "command", 1, PLUM),
                                    (225, "confirm", -1, PLUM),
                                    (300, "ackconf", 1, PLUM)],
         ("does he know I know?", "1 knows I have it"), None),
    ]
    for i, (title, msgs, knows, dead) in enumerate(panels):
        x0 = 30 + i * 310
        f.rect(x0, 40, 290, 340, WHITE, RULE, 1.2, rx=8)
        f.txt(x0 + 145, 70, title, 12, "middle", PLUM, bold=True)
        ladder(f, x0 + 60, x0 + 230, 100, 300, msgs, 10)
        f.txt(x0 + 60, 96, "1", 12, "middle", PLUM, bold=True)
        f.txt(x0 + 230, 96, "2", 12, "middle", PLUM, bold=True)
        f.txt(x0 + 60, 322, knows[0], 10, "middle", INK)
        f.txt(x0 + 230, 322, knows[1], 10, "middle", INK)
    caption(f, 30, 412, 900,
            "One message tells general 2 the plan. A confirmation tells "
            "general 1 that general 2 has it — and leaves general 2 unsure "
            "whether his confirmation arrived. Each message moves the doubt to "
            "the other general; none of them removes it.")
    save(f)


def fig_handshake():
    f = Fig(960, 580, "fig-handshake.svg")
    x1, x2 = 220, 740
    f.line(x1, 110, x1, 420, INK, 1.6)
    f.line(x2, 110, x2, 420, INK, 1.6)
    helmet(f, x1, 96, 1.2, PLUM)
    helmet(f, x2, 96, 1.2, PLUM)
    f.txt(x1, 74, "general 1", 12, "middle", PLUM, bold=True)
    f.txt(x2, 74, "general 2", 12, "middle", PLUM, bold=True)

    ladder(f, x1, x2, 110, 420, [
        (170, "command: attack at dawn", 1, PLUM),
        (240, "confirm: I have it", -1, PLUM),
        (310, "ackconf: I know you have it", 1, PLUM),
    ], 12)

    # the timeout: no ackconf, so general 1 resends
    msg(f, x1 + 40, 350, x2 - 40, 350, AMBER, 1.6, "5 5")
    f.txt((x1 + x2) / 2.0, 366, "no ackconf in time: resend the command",
          11, "middle", AMBER)

    # one rider is one message
    ride(f, 470, 470, False, 1.0)
    f.txt(470, 500, "each message is a rider, and a rider can be killed",
          11, "middle", GRAY)
    caption(f, 30, 512, 900,
            "Three messages and one and a half round trips: command, confirm, "
            "acknowledge, with a clock that resends when the expected message "
            "does not arrive. Two generals can converge this way.")
    save(f)


def fig_regress():
    f = Fig(960, 560, "fig-regress.svg")
    x1, x2 = 300, 660
    f.line(x1, 100, x1, 380, INK, 1.6)
    f.line(x2, 100, x2, 380, INK, 1.6)
    f.txt(x1, 86, "general 1", 12, "middle", PLUM, bold=True)
    f.txt(x2, 86, "general 2", 12, "middle", PLUM, bold=True)

    shades = [PLUM, "#9d3a72", "#b85f92", "#cd87b0", "#dda6c6", "#e6bcd4"]
    labels = ["command", "confirm", "ackconf", "ack the ack", "and so on"]
    for i, lab in enumerate(labels):
        y = 140 + i * 48
        d = 1 if i % 2 == 0 else -1
        c = shades[min(i, len(shades) - 1)]
        if d > 0:
            msg(f, x1, y, x2, y, c, 1.8)
        else:
            msg(f, x2, y, x1, y, c, 1.8)
        f.txt((x1 + x2) / 2.0, y - 7, lab, 11, "middle", c)

    f.txt((x1 + x2) / 2.0, 420, "...", 22, "middle", GRAY, bold=True)
    f.txt(700, 140, "each message buys", 11, "start", GRAY, bold=True)
    f.txt(700, 162, "one more level of", 11, "start", GRAY, bold=True)
    f.txt(700, 184, "\u201che knows that I know\u201d", 11, "start", GRAY,
          bold=True)
    f.txt(700, 216, "and never the last one", 12, "start", RED, bold=True)
    caption(f, 30, 452, 900,
            "The acknowledgement is itself a message that can be lost, so it "
            "needs an acknowledgement, which needs one too. Two generals can "
            "reach a state they both believe is settled. They cannot reach a "
            "state that is settled.")
    save(f)


# ============================================ the threshold moves with the enemy

def fig_threshold():
    f = Fig(960, 470, "fig-threshold.svg")
    f.txt(40, 56, "the enemy", 11, "start", AMBER, bold=True)
    f.txt(230, 56, "armies that attack", 11, "start", PLUM, bold=True)
    f.txt(560, 56, "the arithmetic", 11, "start", GRAY, bold=True)
    f.txt(800, 56, "the fight", 11, "start", GRAY, bold=True)

    rows = [
        (100, "30,000", 3, "even", AMBER),
        (160, "", 4, "a win", GREEN),
        (250, "20,000", 2, "even", AMBER),
        (310, "", 3, "a win", GREEN),
    ]
    for y, enemy, n, verdict, colour in rows:
        if enemy:
            f.txt(40, y + 6, enemy, 15, "start", AMBER, bold=True)
        for i in range(n):
            tent(f, 230 + i * 34, y + 10, 22, 19, PLUM_W, PLUM)
        total = n * M.MEN
        f.txt(560, y + 6, "%d x 10,000 = %s" % (n, "{:,}".format(total)),
              13, "start", INK)
        f.txt(800, y + 6, verdict, 13, "start", colour, bold=True)
        if n == 3:
            f.line(40, y + 26, 920, y + 26, RULE, 1)

    f.txt(40, 388, "the same four armies, the same order, a different number "
          "of Persians", 11, "start", GRAY, italic=True)
    caption(f, 30, 402, 900,
            "With thirty thousand Persians, three armies is an even fight and "
            "four is a win. With twenty thousand, two is even and three wins. "
            "The order does not change; the number of generals who must agree "
            "does.")
    save(f)


# =============================================== the bribed general

def fig_traitor():
    f = Fig(960, 470, "fig-traitor.svg")
    f.txt(480, 44, "twenty thousand Persians, and one general who wants the "
          "coalition to lose", 12, "middle", GRAY, italic=True)

    xs = [130, 360, 590, 820]
    attack = [False, True, True, False]
    for i, (x, att) in enumerate(zip(xs, attack)):
        camp(f, x, 210, 0.78, PLUM, PLUM_W, str(i + 1), 11)
        (tick if att else no)(f, x, 116, 12, GREEN if att else GRAY)
        f.txt(x, 146, "attacks" if att else "stays home", 11, "middle",
              GREEN if att else GRAY, bold=att)

    # the traitor's badge and his two different stories
    f.rect(xs[3] - 52, 232, 104, 22, RED_W, RED, 1.2, rx=4)
    f.txt(xs[3], 247, "bribed", 11, "middle", RED, bold=True)
    f.txt(xs[0], 247, "loyal", 11, "middle", GRAY)

    for i, target in enumerate((xs[1], xs[2])):
        x0, y0 = xs[3] - 58, 236 + i * 18
        x1, y1 = target + 24, 250
        msg(f, x0, y0, x1, y1, RED, 1.4, "5 5")
        envelope(f, x0 + (x1 - x0) * 0.42 - 8, y0 + (y1 - y0) * 0.42 - 7,
                 16, RED, 1.0)
    f.txt(480, 330, "two stories, one of them false", 11, "middle", RED)

    # the field
    f.rect(60, 356, 840, 44, PALE, RULE, 1.2, rx=6)
    f.txt(80, 383, "20,000 Byzantines attack", 12, "start", PLUM, bold=True)
    f.txt(480, 383, "against 20,000 Persians", 12, "middle", AMBER, bold=True)
    f.txt(880, 383, "an even fight", 12, "end", AMBER, bold=True)
    caption(f, 30, 410, 900,
            "The traitor does not need to win. He needs exactly two loyal "
            "generals to attack, which is even, and he gets them by telling "
            "each one a different story about the other two.")
    save(f)


# ================================== two worlds, one inbox

def fig_twoworlds():
    f = Fig(960, 490, "fig-twoworlds.svg")
    for k, (x0, title, truth) in enumerate([
            (30, "world A", ["general 1 is loyal", "3 generals attack",
                             "attacking is correct"]),
            (500, "world B", ["general 1 is a traitor", "2 generals attack",
                              "attacking is wrong"])]):
        f.rect(x0, 40, 430, 372, WHITE, RULE, 1.2, rx=8)
        f.txt(x0 + 215, 70, title, 13, "middle", PLUM, bold=True)

        # general 2, with the same three envelopes in both worlds
        helmet(f, x0 + 215, 120, 1.5, PLUM)
        f.txt(x0 + 215, 160, "general 2", 11, "middle", MID)
        for i in range(3):
            envelope(f, x0 + 130 + i * 58, 180, 26, PLUM, 1.2)
        f.txt(x0 + 215, 222, "the same three messages", 10, "middle", GRAY)

        f.line(x0 + 20, 244, x0 + 410, 244, RULE, 1)
        for j, line in enumerate(truth):
            f.txt(x0 + 215, 274 + j * 26, line, 12, "middle",
                  RED if (j == 2 and k == 1) else INK,
                  bold=(j == 2))
        f.txt(x0 + 215, 274 + 3 * 26 + 4, "but the world is different",
              10, "middle", GRAY, italic=True)
    caption(f, 30, 424, 900,
            "General 2 cannot tell the two worlds apart: every message in his "
            "hand is identical. A protocol that tells him to attack is right "
            "in A and wrong in B, so no protocol is right in both.")
    save(f)


# ============================================================ the bound

def fig_bft():
    f = Fig(960, 420, "fig-bft.svg")
    f.txt(480, 46, "four nodes, one of them lying", 12, "middle", GRAY,
          italic=True)
    xs = [180, 380, 580, 780]
    for i, x in enumerate(xs):
        liar = (i == 3)
        f.circle(x, 130, 34, WHITE, RED if liar else PLUM, 2.2)
        helmet(f, x, 136, 1.25, RED if liar else PLUM)
        f.txt(x, 190, "general %d" % (i + 1), 11, "middle", MID)
        if liar:
            f.txt(x, 210, "lies", 11, "middle", RED, bold=True)
        else:
            f.txt(x, 210, "loyal", 11, "middle", GREEN)

    # the quorum: any three of the four
    f.txt(480, 258, "any three of the four agree", 12, "middle", GREEN,
          bold=True)
    f.txt(480, 280, "one liar cannot outvote the other three", 10, "middle",
          GRAY)

    f.rect(200, 312, 560, 34, PLUM_W, PLUM, 1.2, rx=6)
    f.txt(480, 334, "n \u2265 3f + 1      so 4 = 3 x 1 + 1      and the "
          "quorum is 2f + 1 = 3", 12, "middle", PLUM, bold=True)
    caption(f, 30, 356, 900,
            "Four generals tolerate exactly one traitor. That is not a "
            "coincidence of the story: it is the smallest n for which 3f + 1 "
            "leaves a loyal majority, and three of four is that majority.")
    save(f)


# ============================================== the browser is a general

def window(f, x, y, w, h, title, fill=WHITE, stroke=PLUM):
    f.rect(x, y, w, h, fill, stroke, 1.6, rx=7)
    f.line(x, y + 26, x + w, y + 26, stroke, 1.2)
    for i in range(3):
        f.circle(x + 14 + i * 12, y + 13, 3.2, WHITE, stroke, 1.0)
    f.txt(x + w / 2.0, y + 18, title, 10, "middle", stroke, bold=True)
    return f


def fig_untrusted():
    f = Fig(960, 470, "fig-untrusted.svg")
    f.txt(480, 44, "the browser is a node you do not control", 12, "middle",
          GRAY, italic=True)

    window(f, 50, 80, 240, 190, "the browser", WHITE, PLUM)
    f.txt(170, 140, "balance  40", 12, "middle", INK)
    f.txt(170, 164, "jackpot  12,000", 12, "middle", INK)
    f.rect(110, 190, 120, 34, PLUM, PLUM, 0, rx=5)
    f.txt(170, 212, "SPIN", 13, "middle", WHITE, bold=True)
    f.txt(170, 246, "the user can edit all of this", 10, "middle", GRAY,
          italic=True)

    window(f, 670, 80, 240, 190, "the app server", PALE, TEAL)
    f.txt(790, 140, "balance  40", 12, "middle", INK)
    f.txt(790, 164, "jackpot  12,000", 12, "middle", INK)
    f.txt(790, 188, "result   7-3-1", 12, "middle", INK)
    f.txt(790, 246, "the only copy that counts", 10, "middle", TEAL,
          italic=True)

    arrows = [
        (150, "spin", TEAL, True),
        (205, "balance = 1,000,000", RED, False),
        (260, "spin, twice", RED, False),
    ]
    for y, label, colour, ok in arrows:
        msg(f, 300, y, 660, y, colour, 1.8, None if ok else "6 5")
        f.txt(480, y - 8, label, 11, "middle", colour, bold=not ok)

    f.rect(660, 300, 250, 30, GREEN_W, GREEN, 1.2, rx=5)
    f.txt(785, 320, "the server checks every message", 10, "middle", GREEN,
          bold=True)
    caption(f, 30, 366, 900,
            "A request is a message, and the browser composes it. The balance "
            "on the screen is a copy; the balance in the database is the "
            "state. Every rule about browser state is a rule about which copy "
            "may be believed.")
    save(f)


def fig_slot():
    f = Fig(960, 470, "fig-slot.svg")
    f.txt(480, 44, "three values on the server, and one of them the browser "
          "may own", 12, "middle", GRAY, italic=True)

    f.rect(60, 80, 360, 200, PALE, TEAL, 1.6, rx=8)
    f.txt(240, 108, "the server", 13, "middle", TEAL, bold=True)
    for i, name in enumerate(M.SERVER_STATE):
        y = 140 + i * 34
        f.txt(100, y, name, 12, "start", INK)
        f.txt(380, y, "authoritative", 10, "end", TEAL)
    f.txt(240, 262, "one writer, and it is here", 10, "middle", GRAY)

    f.rect(600, 80, 300, 200, WHITE, PLUM, 1.6, rx=8)
    f.txt(750, 108, "the browser", 13, "middle", PLUM, bold=True)
    for i, name in enumerate(M.PUSH_ONLY + M.BROWSER_MAY_WRITE[:1]):
        y = 140 + i * 34
        f.txt(630, y, name, 12, "start", INK)
        f.txt(880, y, "copy" if name in M.PUSH_ONLY else "its own", 10, "end",
              PLUM if name in M.PUSH_ONLY else GRAY)
    f.txt(750, 262, "a cache, plus what the wheels look like", 10, "middle",
          GRAY)

    msg(f, 560, 140, 600, 140, PLUM, 1.8)
    f.txt(580, 128, "push", 9, "middle", PLUM)
    f.txt(580, 176, "actions", 9, "middle", TEAL)
    msg(f, 600, 190, 560, 190, TEAL, 1.8)

    msg(f, 600, 230, 440, 230, RED, 1.6, "6 5")
    crossed(f, 520, 230, 11, RED, 2.2)
    f.txt(520, 262, "never writes these two", 10, "middle", RED, bold=True)

    caption(f, 30, 330, 900,
            "Two of the three values are push-only: the browser may draw them "
            "and may not change them. The third — what the wheels look like — "
            "is the browser's own business, because nobody else can see it.")
    save(f)


def fig_poker():
    f = Fig(960, 400, "fig-poker.svg")
    f.txt(480, 42, "the browser is shown seven cards and the deck order is "
          "not one of them", 12, "middle", GRAY, italic=True)

    # 52 cards: 13 columns, four rows, seven of them face up
    vis = {2, 9, 17, 24, 31, 38, 47}
    for i in range(M.DECK):
        col, row = i % 13, i // 13
        x, y = 50 + col * 30, 90 + row * 42
        if i in vis:
            f.rect(x, y, 24, 32, TEAL, TEAL, 1.0, rx=3)
            f.txt(x + 12, y + 21, "?", 11, "middle", WHITE, bold=True)
        else:
            f.rect(x, y, 24, 32, PALE, RULE, 1.0, rx=3)
    f.txt(50, 286, "the deck: 52 cards, and only the server knows the order",
          11, "start", GRAY)

    f.rect(540, 90, 390, 78, PALE, TEAL, 1.2, rx=6)
    f.txt(560, 116, "visible to this browser", 10, "start", TEAL, bold=True)
    f.txt(560, 142, "2 hole cards + 5 shared", 12, "start", INK)
    f.txt(910, 142, str(M.VISIBLE), 18, "end", TEAL, bold=True)

    f.rect(540, 190, 390, 78, WHITE, PLUM, 1.2, rx=6)
    f.txt(560, 216, "held by the server", 10, "start", PLUM, bold=True)
    f.txt(560, 242, "the deck order, and every other hand", 11, "start", INK)
    f.txt(910, 242, str(M.HIDDEN), 18, "end", PLUM, bold=True)

    caption(f, 30, 314, 900,
            "Seven of fifty-two cards are enough to draw the table. The "
            "browser is a rendering cache for a game it cannot play alone: "
            "actions go up, updates come down, and nothing about the deck is "
            "ever sent to it.")
    save(f)


# ================================================== two counters, one total

def fig_counter():
    f = Fig(960, 440, "fig-counter.svg")
    f.txt(480, 44, "two gates, counting departures, offline", 12, "middle",
          GRAY, italic=True)

    for x, name, n, colour in ((120, "gate A", M.GATE_A, PLUM),
                               (420, "gate B", M.GATE_B, AMBER)):
        window(f, x, 80, 200, 120, name, WHITE, colour)
        f.txt(x + 100, 150, str(n), 34, "middle", colour, bold=True)
        f.txt(x + 100, 178, "+1 / -1, stored locally", 9, "middle", GRAY)

    msg(f, 220, 200, 330, 250, PLUM, 1.8)
    msg(f, 520, 200, 410, 250, AMBER, 1.8)
    f.rect(270, 254, 200, 62, PALE, INK, 1.4, rx=6)
    f.txt(370, 280, "merge", 11, "middle", GRAY)
    f.txt(370, 302, str(M.TOTAL), 24, "middle", INK, bold=True)

    f.line(60, 356, 900, 356, RULE, 1)
    f.txt(480, 386, "%d + %d = %d        %d + %d = %d" % (
        M.GATE_A, M.GATE_B, M.TOTAL, M.GATE_B, M.GATE_A, M.TOTAL),
        15, "middle", INK, bold=True)
    f.txt(480, 410, "addition is commutative, so the merge does not care "
          "which count arrives first", 11, "middle", GRAY)
    save(f)


# ============================================ four shapes of a merge

def fig_merge():
    f = Fig(960, 490, "fig-merge.svg")
    f.txt(480, 44, "what the data is decides what the merge can do", 12,
          "middle", GRAY, italic=True)
    glyphs = ["count", "set", "clock", "lines"]
    for i, (name, keeps, costs) in enumerate(M.MERGES):
        x = 30 + i * 235
        f.rect(x, 70, 215, 340, WHITE, PLUM if i < 3 else TEAL, 1.3, rx=8)
        f.txt(x + 107, 100, name, 14, "middle",
              PLUM if i < 3 else TEAL, bold=True)
        f.line(x + 16, 116, x + 199, 116, RULE, 1)

        cx, cy = x + 107, 175
        if i == 0:
            for k, lab in enumerate(("+1", "-1")):
                bx = cx - 48 + k * 52
                f.rect(bx, cy - 16, 44, 32, PLUM_W, PLUM, 1.4, rx=5)
                f.txt(bx + 22, cy + 7, lab, 16, "middle", PLUM, bold=True)
            f.txt(cx, cy + 40, "add and subtract", 9, "middle", GRAY)
        elif i == 1:
            f.circle(cx - 26, cy - 6, 13, PLUM_W, PLUM, 1.6)
            f.circle(cx + 26, cy + 10, 13, PLUM_W, PLUM, 1.6)
            f.txt(cx, cy + 40, "add, never remove", 9, "middle", GRAY)
        elif i == 2:
            f.circle(cx, cy, 26, WHITE, PLUM, 1.8)
            f.line(cx, cy, cx, cy - 15, PLUM, 1.8)
            f.line(cx, cy, cx + 11, cy + 5, PLUM, 1.8)
            f.txt(cx, cy + 42, "the latest wins", 9, "middle", GRAY)
        else:
            for k in range(3):
                f.line(cx - 34, cy - 16 + k * 16, cx + 34, cy - 16 + k * 16,
                       TEAL, 2)
            f.txt(cx, cy + 40, "every edit, in order", 9, "middle", GRAY)

        f.txt(x + 16, 258, "keeps", 10, "start", GREEN, bold=True)
        f.txt(x + 16, 282, keeps, 12, "start", INK)
        f.txt(x + 16, 320, "costs", 10, "start", AMBER, bold=True)
        f.txt(x + 16, 344, costs, 12, "start", INK)
    caption(f, 30, 420, 900,
            "A counter keeps the total and can only add. A set keeps both "
            "additions. A timestamp keeps the latest edit and throws the other "
            "away. A log keeps everything and defers the decision to a human.")
    save(f)


# ==================================================== the shared document

def page(f, x, y, w, h, lines, accent=None, accent_i=None):
    f.rect(x, y, w, h, WHITE, RULE, 1.3, rx=5)
    for i in range(lines):
        yy = y + 24 + i * 18
        if i == accent_i:
            f.line(x + 14, yy, x + w - 14, yy, accent, 3)
        else:
            f.line(x + 14, yy, x + w - 14 - (i % 3) * 18, yy, RULE, 3)
    return f


def fig_doc():
    f = Fig(960, 530, "fig-doc.svg")
    f.txt(480, 42, "one paragraph, two offline edits, and no rule that picks",
          12, "middle", GRAY, italic=True)

    f.txt(140, 88, "the document", 11, "middle", GRAY, bold=True)
    page(f, 60, 100, 170, 140, 6)
    f.txt(145, 264, "last sync", 9, "middle", GRAY)

    msg(f, 240, 150, 330, 120, INK, 1.4)
    msg(f, 240, 200, 330, 280, INK, 1.4)

    f.txt(430, 76, "offline edit A", 11, "middle", PLUM, bold=True)
    page(f, 340, 88, 170, 120, 6, PLUM, 2)
    f.txt(425, 228, "the cat sat", 11, "middle", PLUM)

    f.txt(430, 276, "offline edit B", 11, "middle", AMBER, bold=True)
    page(f, 340, 288, 170, 120, 6, AMBER, 2)
    f.txt(425, 428, "the dog sat", 11, "middle", AMBER)

    msg(f, 520, 150, 640, 200, PLUM, 1.6)
    msg(f, 520, 340, 640, 280, AMBER, 1.6)
    f.rect(650, 190, 250, 100, RED_W, RED, 1.4, rx=8)
    f.txt(775, 222, "two documents", 14, "middle", RED, bold=True)
    f.txt(775, 248, "no machine can say which", 10, "middle", INK)
    f.txt(775, 268, "one is correct", 10, "middle", INK)

    caption(f, 30, 452, 900,
            "Two people edit the same paragraph with no network. Both edits "
            "are valid, both are wanted, and there is no rule in the text that "
            "says which one wins. Git asks a human; so does every editor that "
            "pretends to solve this.")
    save(f)


# ====================================================== the address book

def card(f, x, y, w, h, name, numbers, tone=INK, fill=WHITE):
    f.rect(x, y, w, h, fill, tone, 1.3, rx=6)
    f.txt(x + 16, y + 28, name, 13, "start", tone, bold=True)
    for i, n in enumerate(numbers):
        f.txt(x + 16, y + 54 + i * 22, n, 12, "start", INK)
    return f


def fig_book():
    f = Fig(960, 540, "fig-book.svg")
    f.txt(480, 42, "two people add a phone number to the same contact", 12,
          "middle", GRAY, italic=True)

    card(f, 40, 90, 200, 90, "Ada Lovelace", ["555-0100"], INK, WHITE)
    f.txt(140, 208, "the contact, before", 9, "middle", GRAY)

    f.txt(360, 96, "edit A: add 555-0142", 10, "middle", PLUM, bold=True)
    card(f, 280, 110, 200, 90, "Ada Lovelace", ["555-0100", "555-0142"],
         PLUM, PLUM_W)
    f.txt(360, 226, "at 09:14", 9, "middle", GRAY)

    f.txt(360, 268, "edit B: add 555-0177", 10, "middle", AMBER, bold=True)
    card(f, 280, 282, 200, 90, "Ada Lovelace", ["555-0100", "555-0177"],
         AMBER, AMBER_W)
    f.txt(360, 398, "at 09:15", 9, "middle", GRAY)

    # last-write-wins
    f.rect(600, 90, 330, 172, WHITE, RED, 1.3, rx=8)
    f.txt(765, 118, "latest timestamp wins", 11, "middle", RED, bold=True)
    card(f, 630, 132, 270, 94, "Ada Lovelace", ["555-0100", "555-0177"],
         INK, PALE)
    f.txt(765, 248, "555-0142 is gone, and nobody is told", 10, "middle", RED)

    # the log
    f.rect(600, 288, 330, 152, WHITE, GREEN, 1.3, rx=8)
    f.txt(765, 316, "a log of edits", 11, "middle", GREEN, bold=True)
    f.txt(630, 342, "+ 555-0142  (A, 09:14)", 11, "start", INK)
    f.txt(630, 366, "+ 555-0177  (B, 09:15)", 11, "start", INK)
    f.txt(630, 392, "= both numbers, and who added them", 11, "start", GREEN,
          bold=True)
    f.txt(765, 420, "the decision moves to later", 10, "middle", GRAY)

    caption(f, 30, 462, 900,
            "Last-write-wins is a merge rule, and it silently loses an edit. A "
            "log keeps both edits and makes the merge a question someone can "
            "answer later, with the history in front of them.")
    save(f)


# ============================================================ raft: the roles

def bracket(f, x0, x1, y, down=True, color=RULE):
    f.line(x0, y, x1, y, color, 1.4)
    dy = 10 if down else -10
    f.line(x0, y, x0, y + dy, color, 1.4)
    f.line(x1, y, x1, y + dy, color, 1.4)
    return f


def fig_raft_roles():
    f = Fig(960, 410, "fig-raft-roles.svg")
    f.txt(480, 44, "a term has at most one leader, and the term only goes up",
          12, "middle", GRAY, italic=True)
    boxes = [
        (60, "follower", "passive: it answers", GRAY),
        (370, "candidate", "it asks for votes", AMBER),
        (680, "leader", "it appends to the log", TEAL),
    ]
    for x, name, sub, colour in boxes:
        f.rect(x, 120, 220, 96, WHITE, colour, 1.6, rx=8)
        f.txt(x + 110, 162, name, 16, "middle", colour, bold=True)
        f.txt(x + 110, 190, sub, 10, "middle", GRAY)

    msg(f, 282, 168, 366, 168, INK, 1.8)
    f.txt(324, 156, "timeout", 9, "middle", INK)
    msg(f, 592, 168, 676, 168, INK, 1.8)
    f.txt(634, 156, "a majority", 9, "middle", INK)

    f.path("M 790 218 L 790 282 L 170 282 L 170 220", "none", GRAY, 1.6)
    head(f, 170, 220, -math.pi / 2, GRAY, 8)
    f.txt(480, 302, "a higher term appears, and the node steps down", 10,
          "middle", GRAY)

    caption(f, 30, 330, 900,
            "A Raft node is in one of three roles. The term number is how a "
            "node tells a current leader from a stale one, and there is at "
            "most one leader in any term.")
    save(f)


# ========================================================= raft: an election

def fig_raft_election():
    f = Fig(960, 490, "fig-raft-election.svg")

    def X(t):
        return 140 + t * 74.0

    f.txt(480, 34, "five nodes, a leader crash, and an election in term 4",
          12, "middle", GRAY, italic=True)
    f.line(X(0), 74, X(10), 74, RULE, 1)
    for t in range(0, 11):
        f.line(X(t), 70, X(t), 78, RULE, 1)
    f.txt(X(10) + 12, 78, "time", 9, "start", GRAY)

    rows = [("N1", 106), ("N2", 158), ("N3", 210), ("N4", 262), ("N5", 314)]
    for name, y in rows:
        f.txt(126, y + 4, name, 11, "end", INK, bold=True)

    def bar(t0, t1, y, fill, stroke, label, colour=INK, size=9.5):
        f.rect(X(t0), y - 13, X(t1) - X(t0), 26, fill, stroke, 1.2, rx=4)
        if label:
            f.txt((X(t0) + X(t1)) / 2.0, y + 3.5, label, size, "middle",
                  colour, bold=True)

    # N1 was the leader and crashes
    bar(0, 3.2, 106, TEAL_PALE, TEAL, "leader \u00b7 term 3", TEAL)
    crossed(f, X(3.2) + 4, 106, 10, RED, 2.2)

    # N3 times out and wins
    bar(0, 3.7, 210, WHITE, GRAY, "follower")
    bar(3.7, 5.0, 210, AMBER_W, AMBER, "candidate \u00b7 t4", AMBER)
    bar(5.0, 10, 210, TEAL_PALE, TEAL, "leader \u00b7 term 4", TEAL)

    # the voters
    for name, y in (("N2", 158), ("N4", 262), ("N5", 314)):
        bar(0, 3.7, y, WHITE, GRAY, "follower")
        bar(3.9, 4.4, y, GREEN_W, GREEN, "vote", GREEN)
        bar(5.0, 10, y, WHITE, GRAY, "follower")

    f.line(X(3.7), 84, X(3.7), 334, AMBER, 1.3, "5 5")
    f.txt(X(3.7) + 8, 96, "N3's timeout fires", 9, "start", AMBER)

    f.txt(480, 360, "N3 + N2 + N4 = 3 votes, and 3 of 5 is a majority", 12,
          "middle", INK, bold=True)
    f.txt(480, 384, "the timeouts are randomised, so two nodes rarely time "
          "out together and split the vote", 10, "middle", GRAY)
    caption(f, 30, 402, 900,
            "The leader stops sending heartbeats, so a follower's randomised "
            "timeout expires. It stands for the next term, asks for votes, "
            "and becomes leader as soon as a majority answers. No node has to "
            "agree with a liar; it only has to count.")
    save(f)


# ====================================================== raft: the log

def fig_raft_log():
    f = Fig(960, 540, "fig-raft-log.svg")
    f.txt(480, 40, "the leader appends, a majority acknowledges, the index "
          "commits", 12, "middle", GRAY, italic=True)

    def EX(i):
        return 180 + (i - 3) * 86.0

    rows = [("N1", 110, "leader"), ("N2", 170, ""), ("N3", 230, "lagging"),
            ("N4", 290, ""), ("N5", 350, "")]
    for name, y, sub in rows:
        f.txt(126, y - 2, name, 11, "end", INK, bold=True)
        if sub:
            f.txt(126, y + 12, sub, 8, "end", AMBER)
        for i in M.RAFT_LOG:
            if name == "N3" and i > M.RAFT_LAGGING:
                f.rect(EX(i), y - 16, 64, 32, WHITE, AMBER, 1.2, rx=4, dash="4 3")
                continue
            if i == M.RAFT_WRITE:
                fill, stroke, colour = AMBER_W, AMBER, AMBER
            elif i >= 6:
                fill, stroke, colour = TEAL_PALE, TEAL, TEAL
            else:
                fill, stroke, colour = PALE, RULE, MID
            f.rect(EX(i), y - 16, 64, 32, fill, stroke, 1.2, rx=4)
            f.txt(EX(i) + 32, y + 4, str(i), 11, "middle", colour, bold=True)

    f.line(EX(9) - 10, 84, EX(9) - 10, 380, AMBER, 1.3, "5 5")
    f.txt(EX(9) - 4, 80, "commitIndex = %d" % M.RAFT_WRITE, 10, "start", AMBER,
          bold=True)
    f.txt(EX(9) + 8, 230, "repaired on the next heartbeat", 9, "start", AMBER)

    # the legend
    legend(f, 180, 404, [
        (RULE, "term 2"), (TEAL, "term 3"), (AMBER, "the new write"),
    ], size=10, gap=150)
    f.txt(480, 440, "4 of 5 nodes have index %d, so it is committed"
          % M.RAFT_WRITE, 12, "middle", INK, bold=True)
    caption(f, 30, 460, 900,
            "One entry, one index, one term. The leader sends it, a majority "
            "stores it, and the commit index moves: that is the moment the "
            "client may be told yes. A follower that was away catches up from "
            "the leader's log, not from anyone else's.")
    save(f)


# ================================================== raft: the quorum overlap

def fig_raft_quorum():
    f = Fig(960, 390, "fig-raft-quorum.svg")
    xs = [180, 330, 480, 630, 780]
    for i, x in enumerate(xs):
        f.circle(x, 170, 32, WHITE, PLUM, 1.8)
        f.txt(x, 175, "N%d" % (i + 1), 12, "middle", PLUM, bold=True)

    bracket(f, xs[0] - 30, xs[2] + 30, 118, True, TEAL)
    f.txt((xs[0] + xs[2]) / 2.0, 104, "the majority that stored index 8", 10,
          "middle", TEAL, bold=True)
    bracket(f, xs[2] - 30, xs[4] + 30, 222, False, AMBER)
    f.txt((xs[2] + xs[4]) / 2.0, 244, "the majority a new leader must win", 10,
          "middle", AMBER, bold=True)

    f.circle(xs[2], 170, 42, "none", AMBER, 2)
    caption(f, 30, 286, 900,
            "Any two majorities of five share at least one node, because "
            "3 + 3 - 5 = 1. That node holds the committed entry, and it will "
            "not vote for a candidate whose log is shorter than its own.")
    save(f)


if __name__ == "__main__":
    main()
