# -*- coding: utf-8 -*-
"""Draw every figure for the redundancy deck from the values in model.py.

    python3 figs/makefigs.py

Each figure is a standalone SVG with no external fonts, so the deck needs no
network. `svg.py` is the NoSQL deck's file, unchanged: it records the boxes a
figure draws and fails on `save()` if a string runs past the box it was given.
That is the substitute for a person looking at the output, and it is why every
figure here is laid out on an explicit grid rather than by eye.
"""

import math
import os

import svg
from svg import (Fig, TEAL, TEAL_W, TEAL_PALE, AMBER, AMBER_W, RED, RED_W,
                 GREEN, GREEN_W, INK, GRAY, RULE, PALE, WHITE, MID,
                 caption, arrow)
import model as M

OUT = os.path.dirname(os.path.abspath(__file__))


def save(f):
    f.save(os.path.join(OUT, f.name))


def at(t0, t1, x0, w):
    """Map a time in [t0, t1] onto the pixel span [x0, x0 + w]."""
    def at_(t):
        return x0 + (t - t0) / float(t1 - t0) * w
    return at_


def num(f, x, y, n, color=TEAL, r=13):
    f.circle(x, y, r, WHITE, color, 2)
    f.txt(x, y + 5, str(n), 13, "middle", color, bold=True)


def boxed(f, x, y, w, h, title, sub=None, fill=WHITE, stroke=TEAL,
          size=12, sub_size=10, color=INK, sub_color=None):
    f.rect(x, y, w, h, fill, stroke, 1.5, rx=5)
    if sub is None:
        f.txt(x + w / 2, y + h / 2 + size * 0.36, title, size, "middle",
              color, bold=True)
    else:
        f.txt(x + w / 2, y + h / 2 - 2, title, size, "middle", color, bold=True)
        f.txt(x + w / 2, y + h / 2 + 15, sub, sub_size, "middle",
              sub_color or GRAY)
    return f


# ================================================ 1. the load balancer

def fig_lb():
    f = Fig(900, 420, "fig-lb.svg")
    f.circle(450, 60, 26, WHITE, INK, 1.6)
    f.txt(450, 65, "client", 11, "middle", INK, bold=True)

    f.line(450, 86, 450, 128, TEAL, 1.8, arrow=True)
    boxed(f, 370, 132, 160, 50, "load balancer", "one address", TEAL_PALE,
          TEAL)

    f.line(400, 182, 330, 244, TEAL, 1.8, arrow=True)
    f.line(500, 182, 570, 244, TEAL, 1.8, arrow=True)

    boxed(f, 240, 248, 170, 62, "server A", "the same app", WHITE, TEAL)
    boxed(f, 490, 248, 170, 62, "server B", "the same app", WHITE, TEAL)

    f.txt(450, 342, "either one can answer; neither one is special", 12,
          "middle", MID)
    caption(f, 50, 358, 800,
            "Two identical servers behind one address. It is the cheapest "
            "redundancy there is, and it is the only level where the fix is "
            "this small.")
    save(f)


# ==================================================== 2. the ladder

def fig_ladder():
    f = Fig(1000, 474, "fig-ladder.svg")
    widths = [120, 190, 260, 330, 400]

    f.txt(80, 46, "what you added", 10, "start", GRAY, bold=True)
    f.txt(690, 46, "and what is now the weak point", 11, "start", GRAY,
          bold=True)

    for i, ((name, spof), bw) in enumerate(zip(M.LADDER, widths)):
        y = 66 + i * 68
        x0 = 280
        f.txt(250, y + 24, name, 13, "end", INK, bold=True)
        num(f, 56, y + 19, i + 1)
        f.rect(x0, y, bw, 38, TEAL_PALE if i < 4 else AMBER_W, TEAL_W, 1.2,
               rx=5)
        f.rect(x0 + bw - 7, y + 2, 7, 34, AMBER, AMBER, 0, rx=2)
        f.txt(x0 + bw + 14, y + 24, spof, 13, "start", AMBER, bold=True)

    caption(f, 50, 404, 900,
            "Every rung is bought by making something new the thing that can "
            "fail. The ladder has no top rung: the last one is a decision you "
            "have not had to make yet, not a place where you are safe.")
    save(f)


# ================================== 3. series, parallel, and the nines

def fig_independence():
    f = Fig(940, 470, "fig-independence.svg")

    f.txt(50, 52, "in series: one is enough to fail", 12, "start", AMBER,
          bold=True)
    f.rect(40, 66, 420, 186, WHITE, RULE, 1.2, rx=6)
    f.rect(60, 86, 140, 56, TEAL_PALE, TEAL, 1.5, rx=5)
    f.txt(130, 110, "99.9%", 16, "middle", TEAL, bold=True)
    f.txt(130, 128, "one server", 10, "middle", GRAY)
    f.line(200, 114, 250, 114, INK, 1.6, arrow=True)
    f.txt(225, 106, "then", 9, "middle", MID)
    f.rect(250, 86, 140, 56, TEAL_PALE, TEAL, 1.5, rx=5)
    f.txt(320, 110, "99.9%", 16, "middle", TEAL, bold=True)
    f.txt(320, 128, "the next hop", 10, "middle", GRAY)
    f.txt(60, 176, "both must work", 12, "start", INK, bold=True)
    f.txt(60, 200, "0.999 x 0.999 = 99.8001%", 14, "start", AMBER, bold=True)
    f.txt(60, 222, "worse than one server on its own", 11, "start", AMBER)

    f.txt(490, 52, "in parallel: both must fail", 12, "start", TEAL, bold=True)
    f.rect(480, 66, 410, 186, WHITE, RULE, 1.2, rx=6)
    f.rect(500, 92, 130, 40, TEAL_PALE, TEAL, 1.5, rx=5)
    f.txt(565, 117, "99.9%", 14, "middle", TEAL, bold=True)
    f.rect(500, 146, 130, 40, TEAL_PALE, TEAL, 1.5, rx=5)
    f.txt(565, 171, "99.9%", 14, "middle", TEAL, bold=True)
    f.txt(654, 110, "either one answers", 11, "start", MID)
    f.txt(654, 130, "the other waits", 11, "start", MID)
    f.txt(654, 168, "both must fail together", 11, "start", MID)
    f.txt(500, 212, "1 - 0.001 x 0.001 = 99.9999%", 13, "start", TEAL,
          bold=True)

    f.line(40, 268, 890, 268, RULE, 1.2)
    f.txt(50, 292, "and what the nines mean, over a year", 12, "start", INK,
          bold=True)
    for i, (k, secs, s) in enumerate(M.availability_table()):
        x = 50 + i * 210
        f.rect(x, 306, 196, 54, PALE, RULE, 1.2, rx=5)
        f.txt(x + 14, 328, "%d nines" % k, 12, "start", INK, bold=True)
        f.txt(x + 14, 348, "down for %s" % s, 11, "start", MID)

    caption(f, 50, 376, 860,
            "Two copies only help if they fail independently, and only if you "
            "need one of them rather than both. Put a shared dependency in "
            "front of two copies and the multiplication runs the other way.")
    save(f)


# ============================================== 4. the lost request

def fig_lost():
    f = Fig(960, 420, "fig-lost.svg")
    at_ = at(-0.5, 8.5, 90, 800)

    f.txt(50, 48, "one server becomes two, and one of them dies", 13, "start",
          INK, bold=True)
    f.txt(50, 70, "the load balancer is not wrong; it is slow", 11, "start",
          MID)

    f.rect(at_(0), 116, at_(6) - at_(0), 60, RED_W, RED_W, 0, rx=4)
    f.txt((at_(0) + at_(6)) / 2, 108, "every request here is lost", 12,
          "middle", RED, bold=True)

    f.line(80, 192, 900, 192, INK, 1.6)
    for t in (0, 2, 4, 6, 8):
        x = at_(t)
        f.line(x, 192, x, 199, RULE, 1.4)
        f.txt(x, 214, "%gs" % t, 11, "middle", MID)

    for t in (0, 2, 4, 6):
        f.line(at_(t), 176, at_(t), 192, AMBER, 1.4, "3,3")

    f.txt(at_(0), 236, "A dies", 12, "middle", AMBER, bold=True)
    f.txt(at_(2), 236, "check 1", 11, "middle", MID)
    f.txt(at_(4), 236, "check 2", 11, "middle", MID)
    f.txt(at_(6), 214 + 22, "check 3", 11, "middle", MID)
    f.txt(at_(6), 274, "A leaves the pool", 11, "middle", RED, bold=True)

    f.rect(60, 292, 520, 52, PALE, RULE, 1.2, rx=5)
    f.txt(76, 314, "the load balancer keeps sending for %gs"
          % M.DETECT_WINDOW, 11, "start", INK, bold=True)
    f.txt(76, 332, "a check every %gs, three failures to decide"
          % M.DETECT_INTERVAL, 10, "start", MID)

    caption(f, 50, 356, 860,
            "A failover is not graceful. There is a gap between the failure and "
            "the detection, and the requests in it die -- unless the client "
            "retries, which means the request has to be safe to retry.")
    save(f)


# ================================================== 5. VRRP, three panels

def fig_vrrp():
    f = Fig(1000, 430, "fig-vrrp.svg")
    pw = 290
    xs = [20, 350, 680]
    titles = ["one holds the address", "the adverts stop",
              "both take the address"]
    subs = ["and says so every %gs" % M.ADVERT,
            "the backup counts to %.1fs" % M.master_down_interval(),
            "and both are healthy"]

    for x, title, sub in zip(xs, titles, subs):
        f.txt(x + pw / 2, 38, title, 12, "middle", INK, bold=True)
        f.txt(x + pw / 2, 58, sub, 10, "middle", AMBER)

    for i, x in enumerate(xs):
        f.rect(x, 72, pw, 246, WHITE, RULE, 1.2, rx=6)
        hot = i == 2
        boxed(f, x + 70, 88, 150, 36, "one address", None, RED_W if hot else
              TEAL_PALE, RED if hot else TEAL, 11)
        boxed(f, x + 20, 196, 125, 52, "master", "priority %d" % M.MASTER_PRIORITY,
              WHITE, RED if hot else TEAL)
        boxed(f, x + 145, 196, 125, 52, "backup",
              "priority %d" % M.BACKUP_PRIORITY, WHITE, RED if hot else MID)

    # panel 1: the master claims it, adverts flow to the backup
    arrow(f, 105, 196, 130, 124, TEAL, 1.6)
    for k in range(3):
        f.circle(240 + k * 16, 172, 3, TEAL, TEAL, 0)
    f.txt(160 + 20, 282, "an advert each second", 9, "middle", MID)

    # panel 2: silence
    for k in range(3):
        f.circle(560 + k * 16, 172, 4, RED, RED, 0)
    f.txt(495, 172, "silence", 10, "middle", RED, bold=True)
    f.txt(495, 190, "for 3.6s", 10, "middle", RED)

    # panel 3: two claimants
    f.line(755, 196, 785, 124, RED, 1.6, arrow=True)
    f.line(880, 196, 850, 124, RED, 1.6, arrow=True)
    f.txt(820, 286, "two boxes, one address", 10, "middle", RED, bold=True)

    caption(f, 50, 336, 900,
            "VRRP is an advert and a shared address, nothing more. Lose the "
            "adverts and the backup promotes itself; both machines are "
            "healthy, and the network now has two owners of one address.")
    save(f)


# ============================================================ 6. anycast

def fig_anycast():
    f = Fig(900, 440, "fig-anycast.svg")
    boxed(f, 300, 40, 300, 46, "the same prefix, announced twice", None,
          TEAL_PALE, TEAL, 12)

    f.line(145, 190, 330, 88, TEAL, 1.6, arrow=True)
    f.line(755, 190, 570, 88, TEAL, 1.6, arrow=True)
    f.txt(200, 128, "BGP", 10, "middle", TEAL)
    f.txt(690, 128, "BGP", 10, "middle", TEAL)

    boxed(f, 60, 194, 170, 60, "site A", "a full copy", WHITE, MID)
    boxed(f, 670, 190, 170, 60, "site B", "a full copy", WHITE, MID)

    f.circle(450, 330, 26, WHITE, INK, 1.6)
    f.txt(450, 335, "client", 11, "middle", INK, bold=True)
    f.line(424, 318, 232, 258, AMBER, 1.8, arrow=True)
    f.line(476, 318, 668, 254, RULE, 1.6, "6,4", arrow=True)

    f.txt(300, 268, "routed to the nearest", 11, "middle", AMBER, bold=True)

    caption(f, 50, 368, 800,
            "Anycast makes the routing table the decision. Withdraw the "
            "announcement and traffic leaves, with nobody to tell -- and a "
            "conversation in flight can change which machine it is talking to.")
    save(f)


# ========================================================= 6. affinity

def fig_affinity():
    f = Fig(940, 420, "fig-affinity.svg")
    keys = ["k1", "k2", "k3", "k4", "k5", "k6", "k5", "k7"]
    keys = ["k1", "k2", "k3", "k4", "k5", "k6", "k7", "k8"]

    f.txt(40, 44, "modulo: server = hash(key) % n", 12, "start", AMBER,
          bold=True)
    f.txt(560, 44, "a ring: hash the key and the server", 12, "start", TEAL,
          bold=True)

    for row, n in enumerate((3, 4)):
        y = 76 + row * 92
        f.txt(40, y - 10, "%d servers" % n, 10, "start", MID)
        for i, k in enumerate(keys):
            x = 40 + i * 52
            owner = (i * 5) % n
            moved = row == 1 and owner != (i * 5) % 3
            f.rect(x, y, 44, 40, RED_W if moved else TEAL_PALE,
                   RED if moved else TEAL, 1.3, rx=4)
            f.txt(x + 22, y + 17, k, 11, "middle", INK, bold=True)
            f.txt(x + 22, y + 32, "s%d" % (owner + 1), 10, "middle",
                  RED if moved else TEAL)
        f.txt(470, y + 26, "6 of 8 move" if row else "the starting point",
              11, "start", RED if row else MID, bold=bool(row))

    cx, cy, r = 720, 190, 96
    f.circle(cx, cy, r, WHITE, RULE, 1.3)
    for ang, name in ((90, "s1"), (210, "s2"), (330, "s3")):
        a = math.radians(ang)
        f.circle(cx + 62 * math.cos(a), cy - 62 * math.sin(a), 17, TEAL_W,
                 TEAL, 1.3)
        f.txt(cx + 62 * math.cos(a), cy - 62 * math.sin(a) + 4, name, 10,
              "middle", TEAL, bold=True)
    # The caption text sits above the ring's centre line: at the centre it
    # ran into the s2 node, which is a shape and so invisible to the
    # text-against-text collision check.
    f.txt(cx, cy - 24, "add a node", 10, "middle", MID)
    f.txt(cx, cy - 6, "and one arc moves", 10, "middle", TEAL, bold=True)
    f.txt(cx, cy + r + 34, "%.0f%% of the keys move" % (M.ring_moved() * 100),
          11, "middle", TEAL, bold=True)
    f.txt(cx, cy + r + 54, "not %.0f%%" % (M.modulo_moved() * 100), 11,
          "middle", AMBER, bold=True)

    caption(f, 40, 344, 860,
            "Stickiness is a promise about the past. The only real choice is "
            "how much of the mapping breaks when a machine is added or lost, "
            "which is also the question of how much session state you keep.")
    save(f)


# ============================================================ 7. the mesh

def fig_mesh():
    f = Fig(940, 440, "fig-mesh.svg")
    pts = [(300, 116), (620, 116), (300, 300), (620, 300)]

    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            f.line(pts[i][0], pts[i][1], pts[j][0], pts[j][1], TEAL_W, 2.4)
    for i, (x, y) in enumerate(pts):
        f.circle(x, y, 26, WHITE, TEAL, 1.8)
        f.txt(x, y + 5, "n%d" % (i + 1), 11, "middle", TEAL, bold=True)

    f.txt(40, 44, "%d nodes, %d links" % (M.MESH_NODES, M.mesh_edges()), 13,
          "start", INK, bold=True)
    f.txt(40, 66, "every node talks to every other", 11, "start", MID)

    for i, n in enumerate((4, 7, 10)):
        f.txt(710, 220 + i * 24, "%d nodes: %d links" % (n, M.mesh_edges(n)),
              11, "start", MID)

    caption(f, 40, 348, 860,
            "A full mesh is a failure detector, not a copy of your data. It "
            "tells every node which others are alive. It does not put the same "
            "value in two places.")
    save(f)


# ======================================================= 8. two cliques

def fig_cliques():
    f = Fig(880, 430, "fig-cliques.svg")
    left = [(140, 120), (140, 250), (50, 185)]
    right = [(680, 120), (140 + 540, 250), (770, 185)]
    right = [(680, 120), (680, 250), (770, 185)]

    for group, color, fill, tag in ((left, TEAL, TEAL_PALE, "a"),
                                    (right, RED, RED_W, "b")):
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                f.line(group[i][0], group[i][1], group[j][0], group[j][1],
                       color, 2)
        for i, (x, y) in enumerate(group):
            f.circle(x, y, 23, fill, color, 1.8)
            f.txt(x, y + 4, "%s%d" % (tag, i + 1), 10, "middle", color,
                  bold=True)

    f.line(163, 185, 400, 185, RED, 2, "7,4")
    f.line(478, 185, 657, 185, RED, 2, "4,4")
    f.line(428, 170, 452, 200, RED, 2.4)
    f.line(452, 170, 428, 200, RED, 2.4)
    f.txt(439, 152, "the link drops", 11, "middle", RED, bold=True)

    f.txt(120, 84, "this half is serving", 11, "middle", TEAL, bold=True)
    f.txt(700, 84, "and so is this one", 11, "middle", RED, bold=True)
    f.txt(140, 292, "it sees a healthy cluster", 10, "middle", MID)
    f.txt(680, 284, "and so does this one", 10, "middle", MID)

    caption(f, 40, 348, 800,
            "A mesh cannot be cut in half and still be a mesh. Both halves see "
            "a healthy cluster of three, neither can see the other, and the "
            "global names each side holds are not the same names.")
    save(f)


# =========================================================== 9. the log

def fig_log():
    f = Fig(940, 430, "fig-log.svg")
    boxed(f, 60, 60, 190, 46, "primary", "accepts the writes", TEAL_PALE, TEAL)

    f.rect(60, 130, 190, 200, WHITE, RULE, 1.2, rx=5)
    f.txt(155, 150, "the log", 11, "middle", INK, bold=True)
    for i in range(6):
        y = 160 + i * 28
        f.rect(74, y, 162, 22, PALE, RULE, 1.0, rx=3)
        f.txt(84, y + 15, "record %d" % (i + 1), 10, "start", MID)

    f.txt(310, 84, "copy the decisions,", 12, "start", TEAL, bold=True)
    f.txt(310, 106, "not the data", 12, "start", TEAL, bold=True)
    f.txt(310, 132, "replay is a total order,", 11, "start", MID)
    f.txt(310, 150, "so the standby is a prefix", 11, "start", MID)

    for y in (120, 200, 280):
        boxed(f, 640, y, 180, 52, "standby %d" % (y // 80), "replays the log",
              WHITE, MID)
        f.line(252, 230, 634, y + 26, TEAL_W, 2.2, arrow=True)

    caption(f, 40, 344, 860,
            "A standby that replays the log has the same writes in the same "
            "order, which is the only reason a standby can become the primary "
            "at all.")
    save(f)


# ======================================================== 10. the dial

def fig_sync():
    f = Fig(940, 468, "fig-sync.svg")
    f.txt(40, 44, "synchronous_standby_names = 'ANY k (s1, s2, s3)'", 12,
          "start", INK, bold=True)

    rows = [("ANY 1", 1, "one replica confirms", GREEN),
            ("ANY 2", 2, "two replicas confirm", AMBER),
            ("all 3", 3, "all three confirm", RED)]

    for r, (name, k, desc, color) in enumerate(rows):
        y = 80 + r * 88
        f.txt(40, y + 26, name, 12, "start", INK, bold=True)
        for i in range(M.REPLICAS):
            x = 180 + i * 64
            need = i < k
            f.rect(x, y, 52, 40, TEAL_PALE if need else WHITE,
                   TEAL if need else RULE, 1.3, rx=4)
            f.txt(x + 26, y + 25, "s%d" % (i + 1), 11, "middle",
                  TEAL if need else GRAY, bold=need)
        f.txt(400, y + 25, desc, 11, "start", MID)
        f.txt(700, y + 25, "survives %d down" % M.sync_tolerates(k), 11,
              "start", color, bold=True)

    f.line(40, 344, 890, 344, RULE, 1.2)
    f.txt(40, 368, "every commit waits for that many, every time", 11, "start",
          INK, bold=True)
    f.txt(40, 390, "and a replica that goes away takes the commits with it",
          11, "start", AMBER)

    caption(f, 40, 406, 860,
            "Synchronous replication is a dial between losing nothing and "
            "staying available, and it is set per commit. Turn it up and a "
            "dead replica stops writes; turn it down and a failover loses the "
            "tail of the log.")
    save(f)


# ==================================================== 11. the promotion

def fig_promotion():
    f = Fig(960, 440, "fig-promotion.svg")
    at_ = at(-2, 36, 100, 780)

    f.txt(40, 46, "a failover is a lock expiry, not a network timeout", 13,
          "start", INK, bold=True)

    f.rect(at_(0), 104, at_(M.PATRONI_TTL) - at_(0), 66, AMBER_W, AMBER_W, 0,
           rx=4)
    f.txt((at_(0) + at_(M.PATRONI_TTL)) / 2, 132, "nobody is accepting writes",
          12, "middle", AMBER, bold=True)
    f.txt((at_(0) + at_(M.PATRONI_TTL)) / 2, 152, "the lock is still held",
          10, "middle", AMBER)

    f.line(80, 192, 900, 192, INK, 1.6)
    for t in (0, 10, 20, 30):
        f.line(at_(t), 192, at_(t), 199, RULE, 1.4)
        f.txt(at_(t), 214, "%gs" % t, 11, "middle", MID)

    for t in (0, M.PATRONI_TTL):
        f.line(at_(t), 170, at_(t), 192, AMBER, 1.4, "3,3")

    f.txt(at_(0) + 8, 236, "the primary stops answering", 11, "start", AMBER,
          bold=True)
    f.txt(at_(M.PATRONI_TTL) - 8, 236, "the lock expires", 11, "end", RED,
          bold=True)
    f.txt(at_(M.PATRONI_TTL) - 8, 258, "a replica claims it", 11, "end", TEAL)
    f.txt(at_(M.PATRONI_TTL) - 8, 280, "the old primary is fenced", 11, "end",
          TEAL)
    f.txt(880, 302, "and clients are told", 11, "end", TEAL)

    f.rect(60, 322, 560, 44, PALE, RULE, 1.2, rx=5)
    f.txt(74, 348, "ttl = %ds   loop_wait = %ds   retry_timeout = %ds"
          % (M.PATRONI_TTL, M.PATRONI_LOOP, M.PATRONI_RETRY), 11, "start", INK,
          bold=True)

    caption(f, 40, 374, 860,
            "The wait is deliberate: long enough that a slow network is not "
            "mistaken for a dead database, short enough that the outage is "
            "still an incident. An agent hands the decision to a lock.")
    save(f)


# ===================================================== 12. the mistake

def fig_mistake():
    f = Fig(960, 440, "fig-mistake.svg")

    f.txt(40, 44, "a DELETE is a write like any other, and it replicates", 13,
          "start", INK, bold=True)

    f.txt(40, 76, "an hour ago", 10, "start", MID, bold=True)
    boxed(f, 40, 88, 210, 62, "the backup", "still has the row", GREEN_W,
          GREEN)
    for i in range(3):
        boxed(f, 360 + i * 180, 88, 160, 62, "replica %d" % (i + 1),
              "still has the row", WHITE, TEAL)

    f.line(150, 214, 890, 214, RED, 1.8, arrow=True)
    f.txt(150, 240, "the same write, in %gs, on every copy" % M.REPLICATED_BY,
          11, "start", RED, bold=True)
    f.txt(150, 202, "now", 10, "start", MID, bold=True)

    boxed(f, 40, 258, 210, 62, "the backup", "and it still has it", GREEN_W,
          GREEN)
    for i in range(3):
        boxed(f, 360 + i * 180, 254, 160, 62, "replica %d" % (i + 1),
              "row deleted", WHITE, RED)

    f.txt(360, 342, "the redundancy was working perfectly", 11, "start", RED,
          bold=True)

    caption(f, 40, 362, 860,
            "Replication copies the mistake as faithfully as it copies the "
            "truth. The only thing still holding the row is a copy taken "
            "before it happened, which is a different mechanism.")
    save(f)


# ===================================================== 13. the domains

def fig_domains():
    f = Fig(820, 530, "fig-domains.svg")
    rings = [
        (30, 50, 760, 380, "one provider"),
        (80, 92, 660, 300, "one region"),
        (130, 134, 560, 220, "one datacenter"),
        (180, 176, 360 + 100, 140, "one rack"),
        (230, 218, 360, 60, "one machine"),
    ]
    for i, (x, y, w, h, label) in enumerate(rings):
        f.rect(x, y, w, h, PALE if i % 2 == 0 else WHITE, RULE, 1.2, rx=8)
        f.txt(x + 14, y + 20, label, 11, "start", MID, bold=True)

    boxed(f, 340, 228, 180, 36, "one process", None, TEAL_PALE, TEAL, 11)

    f.txt(410, 34, "a failure takes out everything inside its ring", 11,
          "middle", AMBER, bold=True)

    caption(f, 40, 450, 740,
            "The rings nest, so a copy across a boundary survives that "
            "boundary's failure, and a copy inside it does not. Redundancy is "
            "only redundancy across a boundary you actually crossed.")
    save(f)


# ====================================================== 14. the postures

def fig_postures():
    f = Fig(940, 452, "fig-postures.svg")
    f.txt(40, 44, "four postures, and they are a price list", 13, "start",
          INK, bold=True)
    f.txt(40, 66, "RTO: how long until it serves again.   RPO: how much data "
                  "you accept losing.", 10, "start", MID)

    for x, label in ((40, "posture"), (300, "RTO"), (470, "RPO"),
                     (700, "what it costs")):
        f.txt(x, 96, label, 10, "start", MID, bold=True)

    for i, (name, rto, rpo, cost) in enumerate(M.POSTURES):
        y = 106 + i * 66
        f.rect(34, y, 876, 58, PALE if i % 2 == 0 else WHITE, RULE, 1.1, rx=5)
        f.txt(44, y + 26, name, 12, "start", INK, bold=True)
        f.txt(300, y + 26, rto, 11, "start", TEAL, bold=True)
        f.txt(300, y + 44, "to serve again", 9, "start", GRAY)
        f.txt(470, y + 26, rpo, 11, "start", AMBER, bold=True)
        f.txt(470, y + 44, "of data lost", 9, "start", GRAY)
        f.txt(700, y + 26, cost, 11, "start", MID)

    caption(f, 40, 386, 860,
            "Active-active is not the mature choice. It is the expensive one, "
            "and it buys an RTO you may not need for an event that may never "
            "happen.")
    save(f)


# ==================================================== 15. the cost curve

def fig_cost_curve():
    f = Fig(900, 450, "fig-cost-curve.svg")
    # The plot stops short of the right edge so each curve can be labelled at
    # its own end, outside the data area. Labelling inside the plot put text
    # on top of a curve, which the text-collision check cannot see.
    x0, y0, x1, y1 = 120, 96, 690, 330

    f.line(x0, y1, x1, y1, INK, 1.6)
    f.line(x0, y0, x0, y1, INK, 1.6)
    f.txt(56, 214, "cost", 11, "middle", MID)
    f.txt(405, 366, "RTO: how long the recovery takes", 11, "middle", MID)
    f.txt(x0 - 8, y1 + 16, "fast", 9, "end", GRAY)
    f.txt(x1, y1 + 16, "slow", 9, "end", GRAY)
    f.txt(40, 80, "both axes logarithmic", 9, "start", GRAY)

    t_lo, t_hi = 0.05, 12.0

    def px(t):
        return x0 + (math.log(t) - math.log(t_lo)) / \
            (math.log(t_hi) - math.log(t_lo)) * (x1 - x0)

    def py(v):
        lo, hi = math.log(0.06), math.log(16.0)
        return y1 - (math.log(v) - lo) / (hi - lo) * (y1 - y0)

    for fn, color, w in ((M.infra_cost, TEAL, 2.4), (M.loss_cost, AMBER, 2.4)):
        pts = []
        for k in range(61):
            t = t_lo * (t_hi / t_lo) ** (k / 60.0)
            pts.append((px(t), py(fn(t))))
        f.path("M " + " L ".join("%.1f %.1f" % p for p in pts), "none", color, w)

    # Each label sits just past its own curve's end, where nothing else is
    # drawn.
    f.txt(x1 + 12, py(M.infra_cost(t_hi)) + 4, "what redundancy", 11, "start",
          TEAL, bold=True)
    f.txt(x1 + 12, py(M.infra_cost(t_hi)) + 20, "costs", 11, "start", TEAL,
          bold=True)
    f.txt(x1 + 12, py(M.loss_cost(t_hi)) - 4, "what an outage", 11, "start",
          AMBER, bold=True)
    f.txt(x1 + 12, py(M.loss_cost(t_hi)) + 12, "costs", 11, "start", AMBER,
          bold=True)

    c = M.crossing()
    f.line(px(c), y1, px(c), py(M.infra_cost(c)), RULE, 1.2, "4,4")
    f.circle(px(c), py(M.infra_cost(c)), 6, WHITE, INK, 2)

    caption(f, 40, 388, 820,
            "The curves cross, and the shape of that is the argument. Where it "
            "falls depends on what an hour of downtime costs you, which is a "
            "number this deck does not have and your employer does.")
    save(f)


# ===================================================== 16. the decisions

def fig_decisions():
    f = Fig(1060, 404, "fig-decisions.svg")
    x0, cw = 168, 172
    heads = ["one server", "two servers", "the thing in front",
             "two databases", "two datacenters"]

    f.txt(40, 52, "the same four questions, at every level", 12, "start", INK,
          bold=True)

    # Headers are left-aligned on the same x as the cell text. Centring them
    # over the column makes each header look like it belongs to the column on
    # its left, because the cells below start at the left edge.
    for j, h in enumerate(heads):
        f.txt(x0 + j * cw + 10, 80, h, 10, "start", TEAL, bold=True)

    for i, (q, cells) in enumerate(M.DECISIONS):
        y = 92 + i * 70
        # The row spans the full grid, headers included, so the last column's
        # text stays on the tinted background instead of running onto white.
        f.rect(34, y, x0 + cw * 5 + 6 - 34, 58,
               PALE if i % 2 == 0 else WHITE, RULE, 1.1, rx=5)
        f.txt(48, y + 24, q, 13, "start", INK, bold=True)
        for j, cell in enumerate(cells):
            cx = x0 + j * cw
            f.para(cx + 10, y + 22, cw - 22, cell, 10, MID, lead=1.2,
                   box=(cx + 6, y + 5, cw - 14, 50))

    f.txt(40, 380, "every level answers all four, and no level answers them "
                   "for good", 11, "start", MID)
    save(f)


# =============================================================== main

def main():
    fig_ladder()
    fig_independence()
    fig_lb()
    fig_lost()
    fig_vrrp()
    fig_anycast()
    fig_affinity()
    fig_mesh()
    fig_cliques()
    fig_log()
    fig_sync()
    fig_promotion()
    fig_mistake()
    fig_domains()
    fig_postures()
    fig_cost_curve()
    fig_decisions()


if __name__ == "__main__":
    main()
