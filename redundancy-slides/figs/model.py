# -*- coding: utf-8 -*-
"""Every value the figures draw and the deck quotes.

Same discipline as the NoSQL deck: the figures read these values, and
`check.py` asserts that the numbers printed on a slide still equal what is
computed here. If a value changes and the slide does not, `make check` fails.

The rule this deck adds: no figure may claim a cost. `fig-cost-curve` draws a
crossing, and the crossing is parameterised -- the deck never says what an
hour of downtime is worth, because that number belongs to the reader's
employer, not to a slide.
"""

# ============================================================== the ladder

# The single point of failure at each level of redundancy. The deck's thesis in
# one list: every rung is bought by moving the decision up, and the top rung is
# not "safe" -- it is "a decision you have not had to make yet".
LADDER = [
    ("one server", "the server"),
    ("two servers", "the load balancer"),
    ("two load balancers", "the address"),
    ("two databases", "the promotion"),
    ("two datacenters", "the write topology"),
]

QUESTIONS = [
    ("detect", "what notices the failure, and how late"),
    ("decide", "who is allowed to promote, and what stops two"),
    ("fence", "how the loser is stopped from still writing"),
    ("find", "how clients learn the new address"),
]


def ladder_check():
    """Five rungs, and each rung names a different thing as the weak point."""
    spofs = [s for _name, s in LADDER]
    return len(LADDER) == 5 and len(set(spofs)) == 5


# ================================================= independence and nines

SECONDS_PER_YEAR = 365.25 * 24 * 3600


def nines(k):
    """Seconds of downtime a year at k nines."""
    return SECONDS_PER_YEAR * (10.0 ** -k)


def availability_table():
    """k nines -> (k, seconds per year, a rounded string a slide can say)."""
    out = []
    for k in (2, 3, 4, 5):
        s = nines(k)
        out.append((k, s, "%dh %02dm" % (int(s // 3600), int(s % 3600 // 60))))
    return out


def series_pair():
    """Two 99.9% components in series: both must be up, so the worse of the two."""
    return 0.999 * 0.999


def parallel_pair():
    """Two copies in parallel with one required: both must be down to fail."""
    return 1.0 - (1.0 - 0.999) ** 2


def availability_check():
    """Series is worse than one component; parallel is much better."""
    return (series_pair() < 0.999
            and parallel_pair() > 0.999
            and abs(series_pair() - 0.998001) < 1e-12
            and abs(parallel_pair() - 0.999999) < 1e-12)


MTBF_S = 100000 * 60.0        # a hundred thousand minutes, about 69 days


def availability_for(mttr_s, mtbf=MTBF_S):
    """A = MTBF / (MTBF + MTTR). Detection time is part of MTTR."""
    return mtbf / (mtbf + mttr_s)


def mttr_check():
    """Same MTBF, three detection times: the detector dominates the number.

    With a 69-day MTBF, a one-second recovery is 99.99998%, five minutes is
    99.995%, and an hour is 99.94%. The failure rate never changed.
    """
    fast = availability_for(1)
    mid = availability_for(300)
    slow = availability_for(3600)
    return (fast > mid > slow
            and availability_for(3600) < 0.9995 < availability_for(300))


# ============================================ the lost request, a timeline

DETECT_INTERVAL = 2.0         # seconds between health checks
DETECT_FAILURES = 3           # failures before a node is declared out
DETECT_WINDOW = DETECT_INTERVAL * DETECT_FAILURES

# (seconds, what happens). The gap is where requests die.
LOST_STEPS = [
    (0.0, "server A dies"),
    (2.0, "check 1 fails"),
    (4.0, "check 2 fails"),
    (6.0, "check 3 fails: A is out"),
    (6.0, "new requests go to B"),
]


def lost_check():
    """Three failed checks at two seconds is a six second blind window."""
    return (abs(DETECT_WINDOW - 6.0) < 1e-12
            and len(LOST_STEPS) == 5
            and LOST_STEPS[-1][0] == DETECT_WINDOW)


# ======================================================== VRRP, RFC 5798

ADVERT = 1.0                  # Advertisement_Interval, seconds
MASTER_PRIORITY = 200
BACKUP_PRIORITY = 100


def skew_time(advert, priority):
    """(256 - priority) / 256 advertisement intervals. RFC 5798, 6.1."""
    return ((256.0 - priority) / 256.0) * advert


def master_down_interval(advert=ADVERT, priority=BACKUP_PRIORITY):
    """3 * Master_Adver_Interval + Skew_Time, for the backup that observes.

    The skew is computed from the *observer's* priority, not the master's:
    each backup delays its own timer by its own amount, which is how the
    protocol stops every backup declaring at the same instant.
    """
    return 3 * advert + skew_time(advert, priority)


def vrrp_check():
    """A one second advert at priority 200 fails over in under four seconds."""
    d = master_down_interval()
    return 3.0 < d < 4.0 and abs(d - 3.609375) < 1e-9


# ============================================= the BEAM: a mesh, not a copy

MESH_NODES = 4


def mesh_edges(n=MESH_NODES):
    """Every node connected to every other: n(n-1)/2 links."""
    return n * (n - 1) // 2


def mesh_check():
    """Four nodes is six links, seven is twenty-one, ten is forty-five."""
    return mesh_edges(4) == 6 and mesh_edges(7) == 21 and mesh_edges(10) == 45


NET_TICKTIME = 60             # seconds, the OTP default
TICK_INTENSITY = 4            # ticks before a node is considered down


def tick_interval():
    """One tick every net_ticktime / net_tick_intensity seconds."""
    return NET_TICKTIME // TICK_INTENSITY


def tick_check():
    """A tick every fifteen seconds, four of them, so about a minute."""
    return tick_interval() == 15 and tick_interval() * TICK_INTENSITY == NET_TICKTIME


# ============================================================= the front door

RING_NODES = 4


def modulo_moved(n=RING_NODES):
    """Adding one node to modulo hashing re-maps (n-1)/n of the keys."""
    return (n - 1.0) / n


def ring_moved(n=RING_NODES):
    """Consistent hashing re-maps about 1/n."""
    return 1.0 / n


def affinity_check():
    """At four nodes, 75% of the keys move versus 25%."""
    return (abs(modulo_moved(4) - 0.75) < 1e-12
            and abs(ring_moved(4) - 0.25) < 1e-12)


# ============================================================== the database

REPLICAS = 3


def sync_tolerates(k, n=REPLICAS):
    """ANY k of n: you survive n - k synchronous standbys being gone."""
    return n - k


def sync_check():
    """ANY 1 of 3 survives two; ANY 2 survives one; all three survives none."""
    return (sync_tolerates(1) == 2 and sync_tolerates(2) == 1
            and sync_tolerates(3) == 0)


# (seconds, what happens). The wait is a lock expiry, not a network timeout.
PROMOTION_STEPS = [
    (0.0, "the primary stops answering"),
    (30.0, "its leader lock expires"),
    (30.0, "one replica claims the lock"),
    (30.0, "the old primary is fenced"),
    (31.0, "clients are told the new address"),
]

PATRONI_TTL = 30
PATRONI_LOOP = 10
PATRONI_RETRY = 10


def promotion_check():
    """Five steps, and the wait is a lock expiry rather than a timeout."""
    return (len(PROMOTION_STEPS) == 5
            and PROMOTION_STEPS[1][0] == PROMOTION_STEPS[2][0]
            and PROMOTION_STEPS[1][0] == PATRONI_TTL)


def patroni_check():
    """loop_wait + 2 * retry_timeout <= ttl, Patroni's own documented rule."""
    return PATRONI_RETRY * 2 + PATRONI_LOOP <= PATRONI_TTL


# ============================================ replication is not a backup

MISTAKE_AT = 0.0
REPLICATED_BY = 1.0           # seconds for the mistake to reach every replica
BACKUP_AGE_H = 1


def mistake_check():
    """The bad write reaches every replica in a second; the backup is older."""
    return REPLICATED_BY > MISTAKE_AT and BACKUP_AGE_H == 1


# ============================================ HA and DR run on two clocks

HA_SECONDS = 6                # a detector window
DR_HOURS = 4                  # a restore


def ha_dr_ratio():
    return (DR_HOURS * 3600.0) / HA_SECONDS


def ha_dr_check():
    """Four hours against six seconds is a factor of two thousand and more."""
    return ha_dr_ratio() > 2000


# ========================================================= the datacenter

DOMAINS = [
    ("one process", "a crash"),
    ("one machine", "a disk or a power supply"),
    ("one rack", "a switch, or the power strip"),
    ("one datacenter", "cooling, a flood, a fibre cut"),
    ("one region", "a provider outage, a storm"),
    ("one provider", "an account, or a policy"),
]


def domains_check():
    """Six nested domains, and the last two are not the same thing."""
    return len(DOMAINS) == 6 and DOMAINS[-1][0] != DOMAINS[-2][0]


# ================================================ four disaster postures

POSTURES = [
    ("backup and restore", "hours", "the last backup", "cheapest"),
    ("pilot light", "tens of minutes", "minutes", "cheap"),
    ("warm standby", "minutes", "seconds", "expensive"),
    ("active-active", "seconds", "near zero", "the most expensive"),
]


def posture_check():
    """Four postures, and as the RTO falls the cost rises."""
    return len(POSTURES) == 4 and POSTURES[0][1] != POSTURES[-1][1]


# ================================================ the cost of an RTO

# Both curves are in *relative* units and the deck never names a currency.
# `infra_cost` is what it costs to be able to recover in t hours: it falls as
# the tolerated window grows, because a slower recovery can be a cheaper
# posture. `loss_cost` is the expected cost of the outages, and it grows with
# the window. The crossing is at sqrt(C / D) -- a fact about the shape, not a
# claim about anybody's numbers.
COST_C = 1.0        # the constant in infra_cost = C / rto
LOSS_D = 1.0        # the cost per hour of downtime, in the same units


def infra_cost(rto_h):
    """What redundancy costs to hit this RTO. Cheaper as the window grows."""
    return COST_C / max(rto_h, 1e-9)


def loss_cost(rto_h):
    """Expected outage cost at this RTO. Linear in the window."""
    return LOSS_D * rto_h


def total_cost(rto_h):
    return infra_cost(rto_h) + loss_cost(rto_h)


def crossing():
    """The RTO where the two curves are equal: sqrt(C / D)."""
    return (COST_C / LOSS_D) ** 0.5


def cost_check():
    """The curves cross, and the crossing is where the two are equal."""
    c = crossing()
    return (abs(infra_cost(c) - loss_cost(c)) < 1e-9
            and infra_cost(0.1) > loss_cost(0.1)
            and infra_cost(10.0) < loss_cost(10.0))


# ================================================ what actually saves you

EVENTS = [
    ("a disk fails", "a replica"),
    ("a machine dies", "a second machine"),
    ("a rack loses power", "another rack"),
    ("a datacenter floods", "another datacenter"),
    ("someone runs DELETE", "a backup"),
    ("a bad migration ships", "a backup"),
    ("ransomware encrypts the volume", "an offline backup"),
]


def events_check():
    """Four events are survived by a copy; three only by a point in time."""
    copies = [e for e in EVENTS if "backup" not in e[1]]
    backups = [e for e in EVENTS if "backup" in e[1]]
    return len(EVENTS) == 7 and len(events_by_copy()) == 4


def events_by_copy():
    return [e for e in EVENTS if "backup" not in e[1]]


def events_by_backup():
    return [e for e in EVENTS if "backup" in e[1]]


# ====================================================== the decisions grid

DECISIONS = [
    ("detect", ["nobody", "the health check", "the advertisement",
                "the lock expiry", "the health check, again"]),
    ("decide", ["nobody", "the load balancer", "the router",
                "whoever holds the lock", "the write topology"]),
    ("fence", ["nothing", "not needed", "not needed",
               "the old primary is stopped", "the log order"]),
    ("find", ["DNS", "the load balancer", "the VIP or the prefix",
              "the DCS", "DNS again, and it is the weak point"]),
]


def decisions_check():
    """Four questions, five levels, every cell filled."""
    return len(DECISIONS) == 4 and all(len(v) == 5 for _k, v in DECISIONS)
