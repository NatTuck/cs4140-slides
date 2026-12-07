# -*- coding: utf-8 -*-
"""Recompute the arithmetic, and check what the figures actually drew.

`make check-figs` runs this. Four kinds of assertion:

1.  The arithmetic in model.py is self-consistent: four armies of ten
    thousand, the threshold moving with the size of the enemy, the handshake's
    three messages, the 3f+1 bound, the counter's every merge order.

2.  Every number printed in a figure still equals what model.py computes. The
    deck's numbers live in the pictures, so this is what keeps a slide honest
    when the model changes.

3.  Every SVG on disk has no two *text* labels overlapping. `svg.Fig._check`
    catches a string running past its box and two registered regions
    colliding, but it does not look at the text it emitted, and two labels in
    different boxes can still collide on the canvas.

4.  Every figure the deck references exists, and every figure on disk is
    referenced. An orphan figure is a file nobody checked.
"""

import glob
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import model as M
from svg import tw

DECK = os.path.dirname(HERE)
QMD = os.path.join(DECK, "index.qmd")

SVG_NS = "{http://www.w3.org/2000/svg}"

failures = []


def check(label, cond, detail=""):
    print("[%s] %s %s" % ("ok  " if cond else "FAIL", label, detail))
    if not cond:
        failures.append(label)


# ------------------------------------------------------------ the arithmetic

def model_checks():
    for name, ok in M.all_checks().items():
        check(name, ok)

    check("the siege: four armies, forty thousand men",
          M.BYZANTINES == 4 * M.MEN, "{:,}".format(M.BYZANTINES))
    check("the threshold moves: 3 of 4, then 2 of 4",
          M.win_at(M.PERSIANS) == 4 and M.win_at(M.PERSIANS_SMALL) == 3)
    check("the traitor needs exactly two attackers",
          M.TRAITOR_ATTACKERS * M.MEN == M.PERSIANS_SMALL)


# ------------------------------------------- numbers the figures actually draw

def figure_numbers():
    return [
        ("fig-siege.svg", "10,000 men", "%s men" % "{:,}".format(M.MEN)),
        ("fig-siege.svg", "Persia — 30,000",
         "Persia — %s" % "{:,}".format(M.PERSIANS)),
        ("fig-threshold.svg", "3 x 10,000 = 30,000",
         "3 x 10,000 = %s" % "{:,}".format(3 * M.MEN)),
        ("fig-threshold.svg", "4 x 10,000 = 40,000",
         "4 x 10,000 = %s" % "{:,}".format(4 * M.MEN)),
        ("fig-threshold.svg", "2 x 10,000 = 20,000",
         "2 x 10,000 = %s" % "{:,}".format(2 * M.MEN)),
        ("fig-traitor.svg", "20,000 Byzantines attack",
         "%s Byzantines attack" % "{:,}".format(
             M.TRAITOR_ATTACKERS * M.MEN)),
        ("fig-traitor.svg", "against 20,000 Persians",
         "against %s Persians" % "{:,}".format(M.PERSIANS_SMALL)),
        ("fig-bft.svg", "4 = 3 x 1 + 1",
         "%d = 3 x %d + 1" % (M.GENERALS, M.max_traitors(M.GENERALS))),
        ("fig-bft.svg", "the quorum is 2f + 1 = 3",
         "the quorum is 2f + 1 = %d" % M.quorum(M.GENERALS)),
        ("fig-counter.svg", "%d + %d = %d" % (M.GATE_A, M.GATE_B, M.TOTAL),
         "%d + %d = %d" % (M.GATE_A, M.GATE_B, M.TOTAL)),
        ("fig-counter.svg", "%d + %d = %d" % (M.GATE_B, M.GATE_A, M.TOTAL),
         "%d + %d = %d" % (M.GATE_B, M.GATE_A, M.TOTAL)),
        ("fig-poker.svg", "2 hole cards + 5 shared",
         "%d hole cards + %d shared" % (M.HOLE, M.SHARED)),
        ("fig-poker.svg", "visible to this browser",
         "visible to this browser"),
        ("fig-merge.svg", "the total", M.MERGES[0][1]),
        ("fig-merge.svg", "both additions", M.MERGES[1][1]),
        ("fig-merge.svg", "the latest edit", M.MERGES[2][1]),
        ("fig-merge.svg", "every edit", M.MERGES[3][1]),
        ("fig-book.svg", "555-0142", "555-0142"),
        ("fig-book.svg", "555-0177", "555-0177"),
        ("fig-raft-election.svg", "%d of %d is a majority"
         % (M.RAFT_MAJORITY, M.RAFT_NODES),
         "%d of %d is a majority" % (M.RAFT_MAJORITY, M.RAFT_NODES)),
        ("fig-raft-election.svg", "leader \u00b7 term %d" % M.RAFT_OLD_TERM,
         "leader \u00b7 term %d" % M.RAFT_OLD_TERM),
        ("fig-raft-election.svg", "leader \u00b7 term %d" % M.RAFT_NEW_TERM,
         "leader \u00b7 term %d" % M.RAFT_NEW_TERM),
        ("fig-raft-log.svg", "commitIndex = %d" % M.RAFT_WRITE,
         "commitIndex = %d" % M.RAFT_WRITE),
        ("fig-raft-log.svg", "%d of %d nodes have index %d"
         % (M.RAFT_NODES - 1, M.RAFT_NODES, M.RAFT_WRITE),
         "%d of %d nodes have index %d"
         % (M.RAFT_NODES - 1, M.RAFT_NODES, M.RAFT_WRITE)),
        ("fig-raft-quorum.svg", "%d + %d - %d = %d"
         % (M.RAFT_MAJORITY, M.RAFT_MAJORITY, M.RAFT_NODES,
            M.raft_overlap()),
         "%d + %d - %d = %d" % (M.RAFT_MAJORITY, M.RAFT_MAJORITY,
                                M.RAFT_NODES, M.raft_overlap())),
    ]


def svg_text(path):
    """All the text an SVG draws, as one whitespace-collapsed string."""
    root = ET.parse(path).getroot()
    parts = ["".join(e.itertext()) for e in root.iter(SVG_NS + "text")]
    return " ".join(" ".join(parts).split())


def deck_checks():
    if not os.path.exists(QMD):
        check("deck exists", False, QMD)
        return
    with open(QMD, encoding="utf-8") as f:
        text = f.read()

    for name, want, computed in figure_numbers():
        path = os.path.join(HERE, name)
        if not os.path.exists(path):
            check("figure %s exists" % name, False, path)
            continue
        drawn = svg_text(path)
        check("%s draws %r" % (name.replace("fig-", "").replace(".svg", ""),
                               want),
              want in drawn and want == computed,
              "" if want in drawn else "not found in the picture")

    refs = sorted(set(re.findall(r"!\[\]\((figs/[^)]+)\)", text)))
    check("deck references figures", bool(refs), "%d references" % len(refs))
    for ref in refs:
        path = os.path.join(DECK, ref)
        check("figure exists: %s" % os.path.basename(ref),
              os.path.exists(path))


# --------------------------------------------------- what the SVGs actually did

def collisions(path):
    """Text labels in this SVG that overlap each other."""
    out = []
    root = ET.parse(path).getroot()
    items = []
    for el in root.iter(SVG_NS + "text"):
        if el.get("transform"):
            continue
        s = "".join(el.itertext())
        if not s.strip():
            continue
        try:
            x = float(el.get("x"))
            y = float(el.get("y"))
            size = float(el.get("font-size", "14"))
        except (TypeError, ValueError):
            continue
        anchor = el.get("text-anchor", "start")
        mono = "Fira Code" in (el.get("font-family") or "")
        bold = el.get("font-weight") == "700"
        w = tw(s, size, bold=bold, mono=mono)
        x0 = x - w / 2.0 if anchor == "middle" else (x - w if anchor == "end"
                                                     else x)
        items.append((x, y - 0.80 * size, x + w, y + 0.20 * size, s))

    for i in range(len(items)):
        ax0, ay0, ax1, ay1, a = items[i]
        for j in range(i + 1, len(items)):
            bx0, by0, bx1, by1, b = items[j]
            ox = min(ax1, bx1) - max(ax0, bx0)
            oy = min(ay1, by1) - max(ay0, by0)
            if ox > 2.0 and oy > 2.0:
                out.append((a, b, ox, oy))
    return out


def svg_checks():
    paths = sorted(glob.glob(os.path.join(HERE, "fig-*.svg")))
    check("figures exist", bool(paths), "%d SVGs" % len(paths))
    bad = []
    for p in paths:
        try:
            cols = collisions(p)
        except ET.ParseError as e:
            bad.append("%s: unparseable (%s)" % (os.path.basename(p), e))
            continue
        if cols:
            a, b, ox, oy = cols[0]
            bad.append("%s: %r overlaps %r (%.1fx%.1f)"
                       % (os.path.basename(p), a, b, ox, oy))
    check("no two text labels collide", not bad,
          "" if not bad else "%d figures: %s" % (len(bad), "; ".join(bad[:4])))

    with open(QMD, encoding="utf-8") as f:
        text = f.read()
    shown = {os.path.basename(p) for p in
             re.findall(r"figs/(fig-[a-z0-9\-]+\.svg)", text)}
    on_disk = {os.path.basename(p) for p in paths}
    orphans = sorted(on_disk - shown)
    missing = sorted(shown - on_disk)
    check("every figure on disk is used", not orphans, str(orphans))
    check("every figure the deck shows exists", not missing, str(missing))


# --------------------------------------------------------- verify before class

VERIFY = [
    ("with oral messages, agreement needs n >= 3m+1", "Lamport, Shostak & "
     "Pease 1982 (the notes' byz.pdf)", True),
    ("four nodes tolerate one traitor: 3*1+1 = 4", "the same paper, m = 1",
     True),
    ("the three-way handshake is TCP's connection setup", "RFC 9293 section "
     "3.4", True),
    ("a resent command can arrive twice, so a receiver must deduplicate",
     "RFC 9293, the handshake's sequence numbers", True),
    ("Git writes conflict markers and asks a human to resolve them",
     "git-merge docs", True),
    ("a CRDT merge is commutative, associative and idempotent",
     "Shapiro et al., A comprehensive study of CRDTs", True),
    ("the notes' p2p poker reference is mental poker", "Golle, Stanford "
     "(the notes' link)", True),
    ("Raft elects on a majority and requires a candidate's log to be at least "
     "as up to date as a voter's", "Ongaro & Ousterhout 2014, 5.2 and 5.4.1",
     True),
    ("Raft's timing guidance: a 100ms heartbeat and a randomised 150-300ms "
     "election timeout", "the Raft paper, 5.6", True),
]


def verify_list():
    print("\nverify before presenting (README.md carries this table):")
    for claim, where, done in VERIFY:
        print("  [%s] %-56s %s" % ("ok  " if done else "TODO", claim, where))
    open_items = [c for c, _, d in VERIFY if not d]
    print("  %d open" % len(open_items))
    return open_items


def main():
    model_checks()
    deck_checks()
    svg_checks()
    open_items = verify_list()

    print()
    if failures:
        print("%d FAILED: %s" % (len(failures), ", ".join(failures)))
        return 1
    print("all checks pass")
    if open_items:
        print("%d claims still marked TODO above" % len(open_items))
    return 0


if __name__ == "__main__":
    sys.exit(main())
