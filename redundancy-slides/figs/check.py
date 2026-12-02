# -*- coding: utf-8 -*-
"""Recompute the arithmetic, and check what the figures actually drew.

`make check-figs` runs this. Three kinds of assertion:

1.  The arithmetic in model.py is self-consistent -- series is worse than one
    component, parallel is better, the nines table is right, VRRP's timer is
    what RFC 5798 says, the mesh count is n(n-1)/2.

2.  Every number printed on a slide still equals what model.py computes. If a
    value changes and the deck does not, this fails.

2b. Every SVG on disk has no two *text* labels overlapping. `svg.Fig._check`
    catches a string running past its box and two registered regions
    colliding, but it does not look at the text it emitted, and two labels in
    different boxes can still collide on the canvas. This parses the saved
    SVG and checks the text bounding boxes against each other. It is the
    substitute for eyes, and it is not a substitute for a human looking at the
    result -- it can prove two labels do not collide, not that the picture
    makes sense.

3.  Every figure the deck references exists, and every figure on disk is
    referenced (an orphan figure is a file nobody checked).
"""

import glob
import math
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

failures = []


def check(label, cond, detail=""):
    print("[%s] %s %s" % ("ok  " if cond else "FAIL", label, detail))
    if not cond:
        failures.append(label)


# ------------------------------------------------------------ the arithmetic

def model_checks():
    check("ladder: five rungs, five different weak points", M.ladder_check())

    check("series is worse than one component", M.series_pair() < 0.999,
          "%.6f" % M.series_pair())
    check("parallel is better than one component", M.parallel_pair() > 0.999,
          "%.6f" % M.parallel_pair())
    check("availability: the four numbers hold together", M.availability_check())

    rows = M.availability_table()
    check("nines: four rows", len(rows) == 4, str(len(rows)))
    check("nines: 99.9% is 8h45m a year", rows[1][2] == "8h 45m", rows[1][2])
    check("nines: 99.99% is 52m a year", rows[2][2] == "0h 52m", rows[2][2])

    check("detection dominates: same MTBF, faster detector wins",
          M.mttr_check())

    check("lost request: three checks at two seconds is six", M.lost_check())

    check("VRRP: 3s + skew, between three and four seconds", M.vrrp_check(),
          "%.4fs" % M.master_down_interval())
    check("VRRP: skew at the backup's priority 100 is 0.609375s",
          abs(M.skew_time(1.0, M.BACKUP_PRIORITY) - 0.609375) < 1e-9,
          "%.6fs" % M.skew_time(1.0, M.BACKUP_PRIORITY))
    check("VRRP: a higher priority waits less",
          M.skew_time(1.0, 200) < M.skew_time(1.0, 100),
          "%.6fs vs %.6fs" % (M.skew_time(1.0, 200), M.skew_time(1.0, 100)))

    check("mesh: 4 nodes is 6 links", M.mesh_edges(4) == 6)
    check("mesh: 7 is 21, 10 is 45", M.mesh_check())

    check("ticks: a tick every 15s, four of them, a minute", M.tick_check(),
          "%ds" % M.tick_interval())

    check("affinity: 75% moves modulo, 25% on a ring", M.affinity_check())

    check("sync: ANY k of 3 tolerates 3-k down", M.sync_check())

    check("promotion: five steps, waiting on a lock expiry",
          M.promotion_check())
    check("patroni: loop_wait + 2*retry_timeout <= ttl", M.patroni_check())

    check("mistake: the write reaches every replica inside a second",
          M.mistake_check())

    check("HA and DR differ by more than 2000x", M.ha_dr_check(),
          "%.0fx" % M.ha_dr_ratio())

    check("domains: six nested rings", M.domains_check())
    check("postures: four, ordered by RTO", M.posture_check())

    check("cost curves cross, and the crossing is where they are equal",
          M.cost_check(), "t = %.2f" % M.crossing())

    check("events: seven, four survived by a copy", M.events_by_backup() and
          len(M.events_by_copy()) == 4)
    check("decisions: four questions, five levels, no gaps",
          M.decisions_check())


# ------------------------------------------------- numbers printed on slides

# Every literal the deck says out loud, and where it comes from. The figures
# carry most of the numbers -- the prose deliberately carries few -- so this
# list is short on purpose. Each entry is a claim, not a decoration.
# The deck's numbers live in the figures, not the prose: a figure slide is
# allowed a line of text and no more, so a number that matters is drawn. Each
# entry is (figure, the string the picture must contain, the value model.py
# computes). If the model changes and the picture does not, this fails.
def figure_numbers():
    return [
        ("fig-vrrp.svg", "3.6s", "%.1fs" % M.master_down_interval()),
        ("fig-vrrp.svg", "priority %d" % M.MASTER_PRIORITY,
         "priority %d" % M.MASTER_PRIORITY),
        ("fig-affinity.svg", "25% of the keys move",
         "%.0f%% of the keys move" % (M.ring_moved() * 100)),
        ("fig-affinity.svg", "not 75%",
         "not %.0f%%" % (M.modulo_moved() * 100)),
        ("fig-lost.svg", "keeps sending for 6s",
         "keeps sending for %gs" % M.DETECT_WINDOW),
        ("fig-lost.svg", "a check every 2s",
         "a check every %gs" % M.DETECT_INTERVAL),
        ("fig-mesh.svg", "4 nodes: 6 links",
         "4 nodes: %d links" % M.mesh_edges(4)),
        ("fig-mesh.svg", "7 nodes: 21 links",
         "7 nodes: %d links" % M.mesh_edges(7)),
        ("fig-mesh.svg", "10 nodes: 45 links",
         "10 nodes: %d links" % M.mesh_edges(10)),
        ("fig-independence.svg", "0.999 x 0.999 = 99.8001%",
         "0.999 x 0.999 = %.4f%%" % (M.series_pair() * 100)),
        ("fig-independence.svg", "1 - 0.001 x 0.001 = 99.9999%",
         "1 - 0.001 x 0.001 = %.4f%%" % (M.parallel_pair() * 100)),
        ("fig-independence.svg", "down for %s" % M.availability_table()[1][2],
         "down for %s" % M.availability_table()[1][2]),
        ("fig-sync.svg", "survives 2 down",
         "survives %d down" % M.sync_tolerates(1)),
        ("fig-sync.svg", "survives 1 down",
         "survives %d down" % M.sync_tolerates(2)),
        ("fig-sync.svg", "survives 0 down",
         "survives %d down" % M.sync_tolerates(3)),
        ("fig-promotion.svg", "ttl = %ds" % M.PATRONI_TTL,
         "ttl = %ds" % M.PATRONI_TTL),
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

SVG_NS = "{http://www.w3.org/2000/svg}"


def collisions(path):
    """Text labels in this SVG that overlap each other.

    Deliberately conservative: a small overlap in both axes is reported, so a
    label that grazes another fails rather than passes. Rotated text is
    skipped, and so is a box whose anchor cannot be parsed.
    """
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
            # ignore a hairline touch, catch anything a reader would see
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

    # every figure must be referenced by the deck, or it is an orphan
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
    ("VRRP Master_Down_Interval is 3 adverts + Skew_Time", "RFC 5798, 6.1",
     True),
    ("net_ticktime defaults to 60s, intensity 4", "Erlang kernel docs", True),
    ("prevent_overlapping_partitions defaults on (OTP 25+)",
     "Erlang global docs", True),
    ("synchronous_standby_names takes ANY k (a, b, c)", "Postgres docs", True),
    ("remote_apply waits for replay, not just write",
     "Postgres warm-standby docs", True),
    ("Patroni: loop_wait + 2*retry_timeout <= ttl",
     "Patroni dynamic configuration", True),
    ("Patroni ttl default is 30s", "Patroni docs", True),
    ("mnesia terminates rather than guessing on a netsplit",
     "mnesia docs", True),
    ("packets of one transaction can reach two anycast nodes",
     "RFC 4786 section 4.4.3", True),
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
