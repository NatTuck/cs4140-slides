# The Second Copy

One lecture on redundancy, from a second web server to a second datacenter.

The thesis, in one sentence: **redundancy does not remove the single point of
failure; it moves the decision up one level.** Add a second server and the load
balancer is the weak point. Make the load balancer two and the address is.
Replicate the database and the promotion is. Two datacenters and the write
topology is. The ladder has no top rung, and that is the ending rather than a
disappointment.

## Layout

- `index.qmd` — the deck (Quarto revealjs, 38 slides, **no speaker notes**: it
  is written to be read cold).
- `custom.scss` — indigo, so this deck is distinguishable at a glance from the
  teal "One Commit Point" lecture beside it. Same `.beat`, `.claim`, `.ledger`
  and `.steps` rules otherwise.
- `assets/fonts/` + `assets/fonts.css` — the bundled fonts, copied from the
  NoSQL deck, so the deck needs no network.
- `figs/svg.py` — drawing primitives, a text-width estimator, and the layout
  asserts (`fit()`, `region()`) that refuse to save a figure whose text
  overflows or whose boxes overlap. **This is the one file that has diverged
  from the NoSQL deck's copy**, for two reasons found by looking at the
  output: the hand-written advance-width table was 6–7.5% narrow, so captions
  wrapped wider than the box drawn round them, and `caption()` now refuses to
  place a box that runs off the bottom of the canvas. Both fixes are worth
  porting back.
- `figs/model.py` — every value the figures draw and the deck quotes.
- `figs/makefigs.py` — all 17 SVGs.
- `figs/check.py` — `make check-figs`: recomputes the arithmetic, checks every
  literal on a slide against the model, and parses the saved SVGs to find two
  text labels that collide on the canvas.
- `figs/lint.py` — `make check`: balanced divs, no orphans, one beat
  vocabulary, short headlines, and the rule this deck adds — **no speaker
  notes**, because a note is where a sentence the deck needed would hide.
- `REGISTER.patch` — the edits that add this deck to the site.

## The argument in seven moves

0. **The promise.** One server is one point of failure, and so is the fix. Two
   copies help only if they fail independently — and "independent" is about the
   failure, not the count.
1. **One becomes two.** Two servers behind one address is the cheapest
   redundancy there is, and the only level where the fix is small. But
   "stateless" means the state has somewhere else to be, and a failover is not
   graceful: the detector window loses requests.
2. **The thing in front.** An address is state. VRRP is a heartbeat two
   machines agree to trust, and it cannot tell "dead" from "partitioned".
   Anycast moves the decision into the routing table, which fixes the two-master
   problem and creates a different one.
3. **The app tier.** A supervisor tree is *recovery*, not replication. The
   cluster is a mesh — a failure detector — and a mesh cannot be cut in half
   and still be a mesh. State that must not fork goes where a commit point is.
4. **The database.** Copy the log, not the tables. Synchronous replication is a
   dial with an availability price; asynchronous is an RPO you have to write
   down. Promotion needs an authority, and a lease is the shape of every one of
   them.
5. **The precision beat.** "Replicated" and "backed up" are not degrees of the
   same thing. Replication copies the mistake. HA is seconds and DR is hours,
   and an untested backup is not a backup.
6. **The whole datacenter.** A datacenter is a failure domain, not a backup.
   There are four postures and they are a price list. The cost curves cross,
   and where they cross depends on a number this lecture does not have. The
   most likely disaster is your own deploy.

## Numbers on the slides

The prose deliberately carries few numbers; the figures carry the rest. The
ones the prose asserts, all checked by `make check-figs`:

| part | the number |
|---|---|
| series vs parallel | `0.999 × 0.999 = 99.8001%` versus `1 - 0.001² = 99.9999%` |
| the nines | 8h45m, 0h52m, 0h05m of downtime a year |
| the lost request | a 2s interval, three failures, **6s** of dead requests |
| VRRP | `3 × 1s + skew`, so **3.6s** to take the address |
| the mesh | 4 nodes is 6 links, 7 is 21, 10 is 45 |
| affinity | modulo re-maps **75%** at four nodes; a ring **25%** |
| sync | `ANY k` of three tolerates `3 − k` replicas down |
| promotion | a **30s** lock TTL, not a network timeout |
| HA vs DR | 6 seconds against 4 hours, a factor of 2,400 |
| the cost curves | crossing at `sqrt(C/D)`, shape only, never a currency |

## Verify before presenting

The claims that came from documentation rather than from arithmetic. All were
checked against the cited source while the deck was built, and none are open.

| claim on the slide | checked against | state |
|---|---|---|
| VRRP `Master_Down_Interval` is `3 × advert + Skew_Time`, skew from the observer's priority | RFC 5798 §6.1 | ok |
| `net_ticktime` defaults to 60s, intensity 4, so a tick every 15s | Erlang kernel docs | ok |
| `prevent_overlapping_partitions` defaults on (OTP 25+), so a partition disconnects rather than overlapping | Erlang `global` docs | ok |
| `synchronous_standby_names` accepts `ANY k (a, b, c)` | Postgres docs | ok |
| `synchronous_commit = remote_apply` waits for replay, not just write | Postgres warm-standby docs | ok |
| Patroni enforces `loop_wait + 2 × retry_timeout ≤ ttl`; `ttl` defaults to 30 | Patroni dynamic configuration | ok |
| Mnesia terminates rather than guessing when a transaction's outcome is unclear after a partition | Mnesia docs | ok |
| packets of one anycast transaction can reach two nodes; hash-based ECMP is the mitigation | RFC 4786 §4.4.3 | ok |

`make check` prints this list and counts the open items.

## What was deliberately dropped

The lecture is meant to be light, so the cuts are deliberate rather than
oversights.

| dropped | why |
|---|---|
| A CAP or consensus derivation | the NoSQL lecture has it; this one borrows two words and moves on |
| A licence slide | the other deck spent a whole part on it, and repeating it reads as a rerun |
| Kubernetes, service meshes, cloud provider internals | each needs a paragraph of history to earn a slide |
| A demo or a lab handout | this is concepts; the honest cost is that nobody sees a failover |
| Cloud-specific HA products | naming them dates the deck and teaches a console |
| Any claim about what downtime costs | it is the audience's number, not the deck's |
| Speaker notes | the deck is written to be read cold |

## Build

```
make           # live-reload preview in a browser (blocks until Ctrl-C)
make render    # build the deck into the site
make figs      # regenerate all 17 SVGs
make check     # the arithmetic, the SVGs, and the lint
make all       # figs, then check, then render
```

`preview` is the first target, so a bare `make` starts the server — the same as
the NoSQL deck. It blocks; that is what a preview server does.

`quarto preview` prints the URL it is serving (something like
`http://localhost:7641/redundancy-slides/index.html`) and then asks the desktop
to open a browser. If no window appears, open that URL yourself: the server is
running and live-reloads either way. A browser can fail to start for reasons
that have nothing to do with the deck — a read-only `~/.config` will stop
Chromium-based browsers from creating their profile lock, for instance.

If `quarto render` fails with `unable to open database file`, Quarto cannot
write its sass cache, which lives under `XDG_CACHE_HOME` and defaults to
`~/.cache`. That happens when the home directory is read-only. The Makefile
already works around it by setting `XDG_CACHE_HOME` to `./.cache` (gitignored)
when you have not set it yourself. Note that `QUARTO_CACHE_DIR` is *not* the
variable that controls this; it has no effect on the sass cache.

## How the figures were checked

They have now been looked at, and looking found things the checks could not.

Mechanical checks, which run on every `make check`:

- `svg.Fig._check` refuses to save a figure whose text overruns its box or
  whose registered regions overlap.
- `caption()` refuses a caption box that runs off the bottom of the canvas.
  This caught three figures hanging 2–14pt past the edge.
- `check.py` parses each saved SVG, recomputes every label's box from the
  advance-width table, and fails if two labels overlap by more than 2pt in
  both axes.
- Every number a figure draws is compared against `model.py`, so a picture and
  the model cannot disagree. The deck's numbers live in the figures now, so
  these assertions are what keeps a slide honest.
- `lint.py` fails any figure slide carrying more than 40 words of prose.

A visual pass (rasterise each SVG with `convert`, then read it) found what
none of the above can:

| found | fixed |
|---|---|
| every caption overran its rounded box | the advance-width table was 6–7.5% narrow; replaced with values measured from `DejaVuSans.ttf` |
| three captions hung past the canvas bottom | canvas heights raised, and `caption()` now asserts it |
| the decisions grid's headers were centred over left-aligned cells, so each header labelled the column before it | headers left-aligned on the cell edge |
| that grid showed four levels while claiming "every level" | all five shown |
| its row backgrounds were too narrow, so the last column ran onto white | rows span the full grid |
| the cost chart's curve labels were drawn **on** the curves | labels moved to the curve ends, outside the plot |
| the affinity ring's centre text sat on the `s2` node | moved above the ring's centre line |

The lesson worth keeping: the mechanical checks only ever compare text against
text. A label on top of a *line*, a *circle*, or a *table row* is invisible to
them, and three of the seven defects above were exactly that.

