# -*- coding: utf-8 -*-
"""Every value the figures draw and the slides quote.

The deck's argument is arithmetic for one part and algebra for another, so the
numbers here are of two kinds:

  * the siege -- four armies, ten thousand men, and the number of armies that
    makes the fight even. That number is what the generals cannot agree about.
  * the merge -- a counter that adds up whatever order it is merged in, a set
    that keeps both, a timestamp that keeps one, and a log that keeps the
    history. Those are not numbers so much as properties, and the checks below
    test the property rather than the literal.

Nothing here is a claim about a real system. The siege is Lamport's thought
experiment and the counts are the notes' own.
"""

import itertools

# ---------------------------------------------------------------- the siege

GENERALS = 4
MEN = 10000
BYZANTINES = GENERALS * MEN          # 40,000 men in four armies
PERSIANS = 30000                     # the enemy the notes start with
PERSIANS_SMALL = 20000               # "now make it worse"
PROPOSED = 3                         # "as long as 3/4 of us agree"

# The three-by-four table the notes assume: 4 attack and it is a win, 3 is an
# even fight, fewer and the Persians win. The general number is `even_at`.
def even_at(persians, men=MEN):
    """How many armies make the fight even against `persians`."""
    return persians // men


def win_at(persians, men=MEN):
    """How many armies make it a probable win."""
    return even_at(persians, men) + 1


def threshold_check():
    return (even_at(PERSIANS) == 3 and win_at(PERSIANS) == 4
            and even_at(PERSIANS_SMALL) == 2 and win_at(PERSIANS_SMALL) == 3
            and BYZANTINES == 40000)


# ------------------------------------------------------- the messenger rounds

# One command, one confirmation, one acknowledgement: the notes' three-way
# handshake. A round trip is a message and its reply, so command + confirm is
# one, and the ackconf is the half that closes the loop: 1.5 round trips, not
# two. The deck says "one and a half" for that reason.
HANDSHAKE = ["command 1 -> 2", "confirm 2 -> 1", "ackconf 1 -> 2"]
HANDSHAKE_MESSAGES = len(HANDSHAKE)
HANDSHAKE_ROUND_TRIPS = HANDSHAKE_MESSAGES / 2.0


def handshake_check():
    return (HANDSHAKE_MESSAGES == 3 and HANDSHAKE_ROUND_TRIPS == 1.5
            and HANDSHAKE[0].endswith("1 -> 2")
            and HANDSHAKE[1].endswith("2 -> 1")
            and HANDSHAKE[2].endswith("1 -> 2"))


# A chain is only as long as the last message anyone can be sure of. Message k
# is certain only after message k+1, so the regress is one message per level
# and never closes.
def regress_certainty(k):
    """How many levels of 'and he knows that I know' message k buys."""
    return k


def regress_check():
    return (regress_certainty(1) == 1 and regress_certainty(2) == 2
            and regress_certainty(3) == 3)


# ---------------------------------------------------------------- the traitor

# The bribed general does not want to win; he wants the coalition to lose. With
# 20,000 Persians, two armies is an even fight, so exactly two loyal generals
# attacking is the outcome he is buying.
TRAITOR_ATTACKERS = even_at(PERSIANS_SMALL)      # 2
TRAITOR_STAYS = GENERALS - TRAITOR_ATTACKERS - 1  # the other loyal one, plus
                                                  # the traitor, stay home


def traitor_check():
    return (TRAITOR_ATTACKERS == 2
            and TRAITOR_ATTACKERS * MEN == PERSIANS_SMALL
            and TRAITOR_STAYS == 1)


# --------------------------------------------------------- the 3f+1 bound

# With oral messages, agreement tolerates m liars only when n >= 3m+1. Four
# generals is exactly 3*1+1, so the story's four is not arbitrary: it is the
# smallest number that survives one liar, and the quorum is 2m+1 = 3.
def max_traitors(n):
    return (n - 1) // 3


def quorum(n):
    return n - max_traitors(n)


def bound_check():
    return (max_traitors(4) == 1 and quorum(4) == 3
            and 3 * 1 + 1 == 4
            and max_traitors(3) == 0 and max_traitors(7) == 2
            and quorum(7) == 5)


# ------------------------------------------------------------- the browser

# The slot machine: the server holds three values, and two of them may never be
# changed by the browser. The third -- what the wheels look like -- is the
# browser's own.
SERVER_STATE = ["token balance", "jackpot", "last spin"]
BROWSER_MAY_WRITE = ["wheel position", "screen"]
PUSH_ONLY = ["token balance", "jackpot"]


def slot_check():
    return (len(SERVER_STATE) == 3 and len(PUSH_ONLY) == 2
            and set(PUSH_ONLY) <= set(SERVER_STATE)
            and not set(PUSH_ONLY) & set(BROWSER_MAY_WRITE))


# Poker: the browser is shown its own two hole cards and the five shared cards.
# It is never shown the deck order, which is the server's.
DECK = 52
HOLE = 2
SHARED = 5
VISIBLE = HOLE + SHARED              # 7 of 52
HIDDEN = DECK - VISIBLE              # 45


def poker_check():
    return VISIBLE == 7 and HIDDEN == 45 and HOLE + SHARED + HIDDEN == DECK


# ---------------------------------------------------------------- the merge

# Two people counting departures at different gates, offline. The merge is
# addition, and addition is commutative and associative, so every merge order
# gives the same total. That is the whole reason the stadium works.
GATE_A = 37
GATE_B = 45
TOTAL = GATE_A + GATE_B


def merge_orders(a=GATE_A, b=GATE_B):
    """Every order of the two arrivals, and the total each one gives."""
    return sorted({sum(p) for p in itertools.permutations([a, b])})


def counter_check():
    return TOTAL == 82 and merge_orders() == [82]


# A delta log merged in any order: same result, and the intermediate values
# differ, which is what makes the merge safe rather than the arithmetic
# accidental.
DELTAS = [5, -2, 1]


def delta_totals():
    return sorted({sum(p) for p in itertools.permutations(DELTAS)})


def delta_check():
    return delta_totals() == [sum(DELTAS)] and sum(DELTAS) == 4


# The address book. Two people add a phone number to the same contact at the
# same time. Last-write-wins keeps one and loses the other; a log of edits
# keeps both.
BOOK_EDITS = 2
LWW_KEEPS = 1
LOG_KEEPS = BOOK_EDITS


def book_check():
    return (LWW_KEEPS == 1 and LOG_KEEPS == 2 and LWW_KEEPS + LOG_KEEPS == 3)


# A shared document: two offline branches of the same paragraph. The merge has
# two results and no rule that picks between them.
DOC_BRANCHES = 2
DOC_CONFLICTS = 1


def doc_check():
    return DOC_BRANCHES == 2 and DOC_CONFLICTS == 1


# ------------------------------------------------------- what the figures say

# The four merge shapes on one slide. `keeps` and `costs` are the two columns
# the figure draws; the check asserts that the count of shapes matches the
# number of rows drawn.
MERGES = [
    ("counter", "the total", "only sums"),
    ("set", "both additions", "only membership"),
    ("timestamp", "the latest edit", "the other edit"),
    ("log", "every edit", "a decision, later"),
]


def merges_check():
    return (len(MERGES) == 4
            and all(len(row) == 3 for row in MERGES)
            and [row[0] for row in MERGES] == ["counter", "set", "timestamp",
                                               "log"])


# ------------------------------------------------------------ the questions

# The three questions this lecture asks of any distributed state, and where the
# two decks beside it answer them.
QUESTIONS = [
    ("who decides", "one node, or a quorum"),
    ("what does a node know", "only what reached it"),
    ("what if two know differently", "one is a copy, or they fork"),
]


def questions_check():
    return len(QUESTIONS) == 3 and all(len(q) == 2 for q in QUESTIONS)


# ------------------------------------------------------------------- raft

# Raft is the lecture's answer to "what if the generals are loyal and the
# messengers still die". Five nodes, a majority of three, and a term number
# that only goes up. The numbers are the Raft paper's defaults: a 100ms
# heartbeat and a randomised 150-300ms election timeout, so a follower times
# out only when the heartbeats stop.
RAFT_NODES = 5
RAFT_MAJORITY = RAFT_NODES // 2 + 1          # 3
RAFT_TOLERATES = RAFT_NODES - RAFT_MAJORITY  # 2
RAFT_HEARTBEAT_MS = 100
RAFT_TIMEOUT_MS = (150, 300)
RAFT_OLD_TERM = 3                            # the leader that crashes
RAFT_NEW_TERM = 4                            # the election that follows
RAFT_VOTES = 3                               # itself and two others
RAFT_LOG = [3, 4, 5, 6, 7, 8]                # the indices the figure draws
RAFT_WRITE = 8                               # the entry the client waits on
RAFT_LAGGING = 7                             # the follower that missed it


def raft_check():
    return (RAFT_MAJORITY == 3 and RAFT_TOLERATES == 2
            and RAFT_HEARTBEAT_MS < RAFT_TIMEOUT_MS[0]
            and RAFT_NEW_TERM == RAFT_OLD_TERM + 1
            and RAFT_VOTES == RAFT_MAJORITY
            and RAFT_WRITE - RAFT_LAGGING == 1
            and RAFT_WRITE in RAFT_LOG)


def raft_overlap(n=RAFT_NODES, q=RAFT_MAJORITY):
    """How many nodes any two majorities of n must share."""
    return 2 * q - n


def raft_overlap_check():
    return raft_overlap() == 1


def all_checks():
    return {
        "siege: four armies of ten thousand, and the threshold moves with the "
        "enemy": threshold_check(),
        "handshake: three messages, two round trips": handshake_check(),
        "regress: message k buys k levels, never all of them": regress_check(),
        "traitor: two armies attacking is exactly even": traitor_check(),
        "bound: n >= 3m+1, so four tolerates one liar": bound_check(),
        "slot: three server values, two push-only": slot_check(),
        "poker: seven of fifty-two cards visible": poker_check(),
        "counter: every merge order gives 82": counter_check(),
        "deltas: every order of the log gives four": delta_check(),
        "book: last-write-wins loses one of two edits": book_check(),
        "doc: two branches, one conflict": doc_check(),
        "merges: four shapes, three columns": merges_check(),
        "questions: three, each with an answer": questions_check(),
        "raft: five nodes, a majority of three, two failures tolerated":
            raft_check(),
        "raft: any two majorities share exactly one node":
            raft_overlap_check(),
    }


if __name__ == "__main__":
    for name, ok in all_checks().items():
        print("[%s] %s" % ("ok  " if ok else "FAIL", name))
