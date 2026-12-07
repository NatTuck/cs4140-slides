# Four Generals

One lecture on distributed state, from a siege to a browser. Not a tour of
CRDTs — an argument with pictures.

The thesis, in one sentence: **agreement is not something a node can compute
from what it knows, so you stop asking the nodes to agree and give one of them
the truth.**

The lecture takes the notes' three moves in order. The Byzantine Generals
thought experiment establishes that four generals cannot agree, and shows
exactly why: each one knows only what a messenger brought him. The browser is
then one of those generals — the node you do not control — so the server holds
the truth and the browser holds a copy. And when there is no server, the
question becomes a merge, whose answer depends on the shape of the data rather
than on the cleverness of the code.

## Layout

- `index.qmd` — the deck (Quarto revealjs, 30 slides, **no speaker notes**: it
  is written to be read cold). The document sets `pagetitle` and opens on an
  `#` heading rather than a `title:`, so Quarto generates no title slide: the
  deck opens on the map itself.
- `custom.scss` — Tyrian purple, so this deck is distinguishable at a glance
  from the teal "One Commit Point" and the indigo "The Second Copy" beside it.
  Same `.beat`, `.claim`, `.ledger` and `.cap` rules as the other two, plus the
  `.steps` rule for the three-frame siege.
- `assets/fonts/` + `assets/fonts.css` — the bundled fonts, copied from the
  other decks, so this deck needs no network.
- `figs/svg.py` — the drawing primitives from the redundancy deck, plus **the
  Byzantine vocabulary**: `tent`, `camp`, `persian`, `horse`, `rider`,
  `helmet`, `envelope`, `crossed`, `banner`, and `msg`, a message line with an
  explicit arrowhead polygon.
- `figs/model.py` — every value the figures draw and the deck quotes.
- `figs/makefigs.py` — all 23 SVGs.
- `figs/check.py` — `make check-figs`: recomputes the arithmetic, checks every
  number a figure draws against the model, and fails if two text labels collide
  on the canvas.
- `figs/lint.py` — `make check`: balanced divs, no orphans, one beat
  vocabulary, short headlines, and **no speaker notes**.
- `REGISTER.patch` — the two edits that add this deck to the site. Applied;
  kept as a record of what registration means.

## The argument in five parts

0. **The opening.** The map is the first slide: four armies of ten thousand,
   one enemy of thirty thousand, and each general alone with what he has been
   told. No framing slide in front of it.
1. **The siege.** A message can die. A confirmation can die too, and it only
   moves the doubt to the other general. The three-way handshake makes two
   generals converge; an acknowledgement needs an acknowledgement, so four
   never do. A bribed general shows that silence and lies are different
   failures, and that two worlds can hand one general the same inbox. The
   bound is `n ≥ 3f + 1`: four generals tolerate exactly one liar, and that is
   the story's three-of-four.
2. **The browser.** Every web application has at least one node you do not
   control. The slot machine's server owns the balance, the jackpot and the
   result; the browser owns the wheels. The poker client is shown seven of
   fifty-two cards. A single source of truth is a decision, and the price is
   that no server means no app.
3. **The merge.** Offline edits are a merge problem with no general solution.
   Counters merge because addition commutes; sets because union is a join;
   paragraphs because somebody decides. Last-write-wins loses an edit quietly;
   a log keeps both and moves the decision to later.
4. **Raft.** The other case: every node honest, messages still lost. Three
   roles and a term; an election started by a randomised timeout and settled by
   a majority; a log that commits when a majority has stored it; and the
   overlap of two majorities, which is why a stale candidate cannot win. It
   ends by saying what Raft does not do — a liar still breaks it, and every
   write still costs a round trip.

## Numbers on the slides

The prose carries few numbers; the figures carry the rest, and `make check-figs`
compares every one of them against `figs/model.py`.

| part | the number |
|---|---|
| the siege | 4 armies × 10,000 = **40,000**; Persia 30,000 |
| the threshold | 3 of 4 is even, 4 wins; with 20,000, **2** is even, 3 wins |
| the traitor | exactly **2** loyal armies attacking is even |
| the handshake | **3** messages, **1.5** round trips |
| the regress | message *k* buys *k* levels of "he knows that I know" |
| the bound | `n ≥ 3f + 1`, so **4 = 3 × 1 + 1**, quorum `2f + 1 = 3` |
| the slot | 3 server values, **2** of them push-only |
| poker | **7** of 52 cards visible, 45 held by the server |
| the counter | `37 + 45 = 45 + 37 = 82` |
| the address book | 2 concurrent edits; last-write-wins keeps **1** |
| the document | 2 branches, 1 conflict, no rule that picks |
| raft | 5 nodes, majority **3**, **2** failures tolerated |
| raft election | term 3 crashes, term 4 elected with **3** votes |
| raft log | index **8** commits with **4 of 5** stored; one follower lags |
| raft quorums | any two majorities of 5 share `3 + 3 - 5 = 1` node |

## Verify before presenting

The claims that came from a paper or a specification rather than from
arithmetic. All were checked against the cited source while the deck was built,
and none are open.

| claim on the slide | checked against | state |
|---|---|---|
| oral messages need `n ≥ 3m+1` | Lamport, Shostak & Pease 1982 (the notes' `byz.pdf`) | ok |
| four nodes tolerate one traitor, `3×1+1 = 4` | the same paper, m = 1 | ok |
| the three-way handshake is TCP's connection setup | RFC 9293 §3.4 | ok |
| a resent command can arrive twice, so the receiver must deduplicate | RFC 9293, the handshake's sequence numbers | ok |
| Git writes conflict markers and asks a human | `git-merge` docs | ok |
| a CRDT merge is commutative, associative and idempotent | Shapiro et al., *A comprehensive study of CRDTs* | ok |
| the notes' p2p poker reference is mental poker | Golle, Stanford (the notes' link) | ok |
| Raft elects on a majority, and a candidate's log must be at least as up to date as a voter's | Ongaro & Ousterhout 2014, §5.2 and §5.4.1 | ok |
| Raft's timing guidance: 100ms heartbeat, randomised 150–300ms election timeout | the Raft paper, §5.6 | ok |

`make check` prints this list and counts the open items.

## What was deliberately dropped

| dropped | why |
|---|---|
| PBFT, Raft, Paxos | each needs a lecture; the deck names consensus and moves on |
| The full Lamport induction | the two-worlds picture is the argument a lecture can carry; the paper is cited instead |
| Bitcoin and blockchains | the note's traitors are not miners, and the analogy costs more than it buys |
| Mental poker's cryptography | one line of reference, not a slide of number theory |
| A demo or a lab handout | concepts; the honest cost is that nobody sees a conflict merge |
| A "React vs Redux vs X" comparison | the rules are the lesson, the libraries date |
| Speaker notes | the deck is written to be read cold |

## Build

```
make           # live-reload preview in a browser (blocks until Ctrl-C)
make render    # build the deck into the site
make figs      # regenerate all 19 SVGs
make check     # the arithmetic, the SVGs, and the lint
make all       # figs, then check, then render
```

The Makefile points `XDG_CACHE_HOME` at `./.cache` when it is not already set,
because `quarto render` fails with `unable to open database file` when `~/.cache`
is read-only. `QUARTO_CACHE_DIR` is not the variable that controls this.

## How the figures were checked

Mechanical checks, run by `make check`:

- `svg.Fig._check` refuses to save a figure whose text overruns its box or
  whose registered regions overlap. The pictorial figures register only their
  label boxes, because tents and siege lines are *meant* to overlap.
- `caption()` refuses a caption box that runs off the bottom of the canvas.
  It caught four figures doing exactly that while this deck was built.
- `check.py` parses every saved SVG, recomputes each label's box from the
  measured advance-width table, and fails if two labels overlap.
- Every number a figure draws is compared against `model.py`, so a picture and
  the model cannot disagree.
- `lint.py` fails any figure slide carrying more than 40 words of prose, and
  fails the deck if any figure on disk is not shown.

Two things looking at the output found, and the checks could not:

- **Arrowheads were inverted.** The first `head()` put its base in front of the
  apex, so every message pointed backwards — and `convert` on this machine has
  no `rsvg-convert`, so it falls back to an internal renderer that *drops
  markers entirely*. That is why the arrowheads here are explicit polygons
  rather than SVG markers: a marker arrow would have been invisible in every
  preview. The lesson is the redundancy deck's, again: the mechanical checks
  only compare text against text.
- **A dead messenger was drawn without a rider.** The third frame crossed out
  a rider who had never been added to the frame, so the X floated over an empty
  road. Nothing in `check.py` looks at a polygon.

A visual pass over the rest is still owed. The figures here were rasterised and
read one at a time, but not by a human on a projector, and the pictorial
figures are the first in this course that a person will read as a picture
rather than as a diagram.
