# Results

Everything here was measured with the model as it is in this repository
unless a section says otherwise, and every route was replayed in the
simulator before it counted. "Proven" always means *within the model*, and
usually *given the frames before the window*: see
[methods.md](methods.md#what-proven-means).

## The record, and how to count it

The community TAS of Chapter 1 (VampireFlower/CelesteTAS, `1A.tas` at the
pinned commit, unchanged at the latest one as of 2026-10-12) records
**ChapterTime 0:49.079 (2887)**: the in-game timer, 2,887 frames counted at
17 ms each, from the level start to the chapter's end, intro and transitions
included. Of those, **2,275 are frames of control** inside the 19 rooms
(the tables below); the rest are the intro (88 frames), the 40-frame room
transitions and the ending. A saving of N frames of control, with every room
still entered and left as before, is N frames off the chapter time.

Two numbers that are easy to mix up: 2,275 / 60 = 37.9 s is *not* a chapter
time, and 0:49.079 *is* the community TAS's -- a route that plays the
community inputs (or this project's chaining of them) in the game shows
exactly that time.


## Chapter 1 in the model

Chapter 1's first three rooms need nothing beyond the model (spikes,
jump-throughs, one spring); `lvl_4` adds a zip mover. For a while the
community TAS's `lvl_4` inputs did not get out of `lvl_4` in the model. A
recording of it in the game (`tools/celestetas.py community lvl_4 lvl_3b`,
with the zip mover's position) showed where: on frame 55 she lands on a
ledge holding Down (ducked), walks off it, and jumps in coyote time on
frame 58; in the game she is still ducked on frame 66 and slips under a wall
that the model, which had stood her up as she started to fall (the published
"falling unducking"), ran into. The game waits for coyote time to end
before standing her up. With that, all 91 frames of `lvl_4` and the 98 of
`lvl_3b` match the recording, and the zip mover is never touched there.

The same recording settled the upward transition's stop point: 9 px above
the bottom edge in `lvl_4` and `lvl_3b` as in `lvl_2`, but 5 px in `lvl_5`,
the first room of Chapter 1 that is taller than a screen plus 4 px. Seven
probe recordings leaving `lvl_1` in different ways (y = 0 to 5, dashing,
ducking or neither) all stop at 9 px in `lvl_2`, so it depends on the room,
not on how she arrives. In `lvl_5` the TAS lands on the zip mover, jumps
off it as it rises (−176 px/s), crouch-dashes into a hyper on it, jumps with
the lift boost capped at −130 (−235 px/s), and climb-jumps up the wall with
the lift still applying; the model plays all 139 frames and leaves on the
last one. Nothing in the zip mover was fitted to this route (the version
before it, and this one without the 0.16 s lift grace, do not get out), so
this checks its timing, carrying, lift boost, caps and grace.

**The whole chapter** (`tests/chain_tas.py`): each room's community inputs
from the state the previous one left her in, rooms exported from the map as
the TAS goes, from the spawn in `lvl_1`:

| room | inputs | model leaves on frame | entities it uses (besides spikes and jump-throughs) |
|---|---|---|---|
| `lvl_1` | 92 | 92 | |
| `lvl_2` | 118 | 118 | |
| `lvl_3` | 107 | 107 | |
| `lvl_4` | 91 | 91 | (zip mover not touched) |
| `lvl_3b` | 98 | 98 | (crumble blocks not touched) |
| `lvl_5` | 139 | 139 | zip mover (rides it up), spring |
| `lvl_6` | 117 | 117 | (refill, dash block not touched) |
| `lvl_6a` | 161 | 161 | refill |
| `lvl_6b` | 110 | 110 | (zip movers not touched) |
| `lvl_6c` | 110 | 110 | spring (dash block not touched) |
| `lvl_7` | 103 | 103 | both falling blocks (they fall during the route) |
| `lvl_8` | 107 | 107 | (falling block, crumble blocks not touched) |
| `lvl_8b` | 99 | 99 | two zip movers, one followed after a climb hop onto it |
| `lvl_9` | 97 | 97 | zip mover with spikes on it, started by a climb jump off it |
| `lvl_9b` | 73 | 73 | (zip mover, crumble block not touched) |
| `lvl_10a` | 204 | 204 | refill |
| `lvl_11` | 161 | 161 | crumble block (crumbles under her), spring |
| `lvl_12` | 147 | 147 | (falling blocks not touched) |
| `lvl_12a` | 141 | 141 | (zip movers not touched) |

**The whole of Chapter 1, 2,275 frames of control in 19 rooms, plays
exactly**: every room's inputs leave it on their last frame, through six
sideways and thirteen upward transitions, into `lvl_end` (the chapter's last
room, whose ending is a cutscene). Every entity in these rooms is in the model
(zip movers, falling, crumble and dash blocks, refills, springs; fake walls
are not solid), so the rooms can also be searched with the entities the TAS
does not touch.

`lvl_9` needed one rule that is not in the published `Player.cs`: a climb
jump off a zip mover starts it (for that frame the climb jump counts as
riding the solid she jumped off, like climbing it; the 1.4 code seems to call
this `climbTriggerDir`). There the TAS climb-jumps off the zip mover's side
on frame 44 and rides it much later; its inputs work only if the zip mover
starts on exactly that frame (tried by starting it by hand on every frame
from 1 to 67). "Grabbing next to a wall starts it even when she cannot
climb" would fit the TAS equally well; the model uses the climb jump.

`python3 tools/celestetas.py community lvl_1 lvl_end --entities ZipMover FallingBlock
CrumblePlatform DashBlock --dump celeste-sat-community-1a.txt -o community-1a.tas`
writes the whole community `1A.tas` recording every frame of the chapter;
`tests/recordings.py` checks such a recording room by room and shows the
first frame that differs. It would check the rooms from `lvl_5` on frame by
frame (not recorded yet); it cannot tell the two climb-trigger rules apart,
since in the TAS both start the zip mover on the same frame (the model has
the other one as `-DCLIMB_TRIGGER_GRAB` for a probe that does).

**Can the TAS leave a room sooner?** (`experiments/tas_endings.py`) For every
room of the chained TAS: keep its inputs up to 10 frames before it leaves,
and ask CBMC whether any inputs get out one frame sooner (one query per
room, 20 s to 14 min).

| room | TAS leaves on | one frame sooner, last 10 frames free | the next room's TAS inputs after that ending |
|---|---|---|---|
| `lvl_1` | 92 | no | |
| `lvl_2` | 118 | **117** | fail (`lvl_3`) |
| `lvl_3` | 107 | **106** | fail (`lvl_4`: in the game too, see below) |
| `lvl_4` | 91 | **90** | fail (`lvl_3b`) |
| `lvl_3b` | 98 | **97** | fail (`lvl_5`) |
| `lvl_5` | 139 | no | |
| `lvl_6` | 117 | no | |
| `lvl_6a` | 161 | no | |
| `lvl_6b` | 110 | no | |
| `lvl_6c` | 110 | no | |
| `lvl_7` | 103 | no | |
| `lvl_8` | 107 | **106** | fail (`lvl_8b`) |
| `lvl_8b` | 99 | no | |
| `lvl_9` | 97 | no | |
| `lvl_9b` | 73 | no | |
| `lvl_10a` | 204 | no | |
| `lvl_11` | 161 | no | |
| `lvl_12` | 147 | **146** | fail (`lvl_12a`) |
| `lvl_12a` | 141 | no | |

Where a room can be left sooner, the TAS leaves it later on purpose: in a
state the next room's route is built on (`lvl_8` leaves with a jump at
−105 px/s rather than falling; `lvl_12` dashes up-right rather than
right; `lvl_2` keeps its wall speed retention). The faster endings are
worth something only if the next room can make up for the state it gets,
which `experiments/tas_crossings.py` (`tools/cross.py` at each room change) asks
next: can she be in the TAS's exact state a few frames into the next room,
one frame sooner? With the room's last 6 frames and the next room's first 3
free (one query per frame she could leave on, 15–40 min per room change),
so far: `lvl_1` → `lvl_2`, `lvl_2` → `lvl_3` and `lvl_3` → `lvl_4`: no
(proven). The Leonardo campaign ran all 18 room changes
(`hpc/crossings.sbatch`, `results/leonardo/cross/`), with the last 6 frames
of the first room and 3 of the next free, and again with 10 and 8: **all 36
proven**. No change around any room transition of the TAS gets into the
next room's TAS state sooner.

Frames of control per room, each room entered the way the community TAS
enters it (room 1 from the spawn):

| room | community TAS (real game) | SAT on the TAS's ending | this project's own search (beam + polish) |
|---|---|---|---|
| `lvl_1` | 92 | nothing faster once frames 1–80 are fixed (2 min) | 99 |
| `lvl_2` | 118 | **117** once frames 1–106 are fixed (6 min); 116 impossible (3 min) | 125 |
| `lvl_3` | 107 | **106** once frames 1–95 are fixed (3 min); 105 impossible (3 min) | 133 |

The project's own search is well behind the TAS: the beam search's rollouts
steer towards the exit and do not discover lines like the climb jump out of a
dash in room 1, or the speed the TAS carries into room 3. Its 99-frame room 1
route (`results/routes/1a_lvl_1.tas`) relies on a 5 px ceiling correction while
dashing straight up (frame 96), a rule that was inferred and that the
recording of the route in the game confirms. What the SAT solver adds is on
the TAS's own routes:

- `lvl_3`, 106, **confirmed in the game**: the TAS dashes up through the
  exit gap and leaves after the dash ends (−120 px/s). A jump on the dash's
  last frame, 4–5 px from the gap's left edge, is a wallbounce (−160 px/s):
  out one frame sooner. The community `1A.tas` with the last line of
  `#lvl_3` (`16,U,X`) replaced by `4,U,X` / `1,U` / `9` / `1,J`, recorded in
  Celeste 1.4, leaves `lvl_3` on frame 106, every frame as the model says. It
  relies on the wallbounce reaching 5 px (v1.2.3.0); at 3 px it would not
  exist. But it is probably not a frame for the chapter: the community TAS
  opens `lvl_4` with a wallbounce off the left wall on its first frame, which
  needs the `lvl_3` up-dash still dash-attacking and Madeline 4 px from that
  wall. The 106-frame ending spends the dash on its own wallbounce and enters
  `lvl_4` 3 px further right with no dash attack left, and the TAS's `lvl_4`
  inputs then die on spikes on frame 60, in the game as in the model (a
  recording). Like `lvl_2` below, the TAS gives up a frame in one room to set
  up the next.
- `lvl_2`, 117 (model only so far): wallbounce one frame later and go
  straight up. But the TAS's slower-looking ending is deliberate: it ends
  with a wall jump that leaves 211 px/s of wall speed retention pending,
  which carries through the transition, so `lvl_3` starts with two climb
  jumps at full speed. The 117-frame ending loses that, and the TAS's
  `lvl_3` inputs no longer work. Likewise the beam search found a 114-frame
  `lvl_2` (dash up the shaft 20 frames earlier), after which our best
  `lvl_3` is 127 frames.

So rooms have to be optimised together; see [methods.md](methods.md#across-room-boundaries).

From the rooms' spawn points (standing, in control), the beam search and
polish find 99, 115 and 126 frames (`results/routes/1a_lvl_*.tas`). Before the model
had two keys per button and the changes since the published `Player.cs`,
they were 102, 144 and 126, and the first room's "proof" was about a weaker
game.

## The Leonardo campaign (October 2026)

About 2,300 core-hours on CINECA's Leonardo Booster (`hpc/`). The output is
in `results/leonardo/` (provenance: commit 9e3dd4f, CBMC 5.80.0; since then
Chapter 1's model has changed only by the tiles outside the rooms, see
[below](#the-w--12-certificate-against-the-tiles-outside-the-rooms-2026-10-19)).
`python3 hpc/summary.py` tallies it:

| window proofs over the chained community TAS | windows with a result | of | proven ("no") | timeouts | "faster" |
|---|---|---|---|---|---|
| W = 12, all 19 rooms | 2,028 | 2,028 | 2,022 | 2 | 4 |
| W = 16, all 19 rooms | 1,819 | 1,952 | 1,804 | 4 | 11 |
| W = 18, `lvl_1` | 73 | 73 | 73 | 0 | 0 |

"Of" is the number of windows in the route (`hpc/make_tasks.py`: frames − W − 1
per room). W = 16 is incomplete: 133 windows have no result because their
Slurm tasks hit the time limit (`CANCELLED ... DUE TO TIME LIMIT` in 12 of the
`results/leonardo/logs/win_*.out` logs). They are `lvl_4` K = 41-42,
`lvl_6b` (40 windows), `lvl_8` (29), `lvl_8b` K = 64-73, `lvl_9` (40) and
`lvl_12` (12). They are neither proven nor timeouts; they were run on the
current model in November ([below](#w--16-and-the-18-room-transitions-on-the-current-model-2026-11-28-to-11-29)).

**What the proofs say.** For 3,899 windows: no input sequence gets from the
TAS's state at frame K to its state at frame K + W + 1 (on the compared
fields) in W frames or fewer, within the model. That is the local-optimality
certificate (Tier B).

**What the "faster" windows are not.** All 15 sit at the end of a room
(`lvl_6a` K = 139-143, `lvl_12` K = 126-133, `lvl_3b` K = 80/84, `lvl_9b`
K = 53). The window harness counts leaving the room as success, so each one
is a faster *ending*: the room is left 2-5 frames sooner **in a different
state**. They are the same kind of result as the TAS endings above. None
of them is a chapter saving. `tools/splice_tas.py combine` finds none that
keeps the exit state, and with every one of them the next room's TAS inputs
fail (`experiments/next_room.py`):

| faster ending | leaves on | next room with the TAS's inputs |
|---|---|---|
| `lvl_6a` (5 windows) | 156-159 instead of 161 | `lvl_6b` dies (frame 35-97) or never leaves |
| `lvl_12` (W = 12, 3 windows) | 143-145 instead of 147 | `lvl_12a` dies (frame 60-61) |
| `lvl_3b` (2 windows) | 96 instead of 98 | `lvl_5` never leaves |
| `lvl_9b` (1 window) | 70 instead of 73 | `lvl_10a` never leaves |

Each could still pay off if the next room can be re-routed from the new
entry to make the frames back. That is the seam problem ([ROADMAP.md](../ROADMAP.md), step 6),
not a result yet (2026-11-30: none of them gets back onto the TAS early in the
next room, see [the record hunt](#looking-for-a-faster-tas-the-record-hunt-2026-11-30)).
`tools/windows.py` now marks each YES as "same exit state"
or "different exit state".

**The `lvl_6a` lead in 118 frames does not work in the game (2026-10-13).**
The beam-search sweep, polishing the TAS's own route from the TAS's entry
into the room, found a 118-frame `lvl_6a` (the TAS takes 161). It climbs the
narrow shaft at the left and runs along *above* the room's top edge (y ≈ −2
to −6) before dropping into the open area. The model treated the space
outside the room as empty, and the game does not. Played from the chapter
start (`results/celestetas/1a_6a118_check.tas`, recorded in
`data/recordings/celeste-sat-1a-6a118.txt`), the game followed the model
through `lvl_1` to `lvl_6` and 29 frames of `lvl_6a`. Then, above the
room, the wall she climbs went on in the game and ended in the model.
Celeste's level loader (read with ILSpy) copies a room's solid top-row
tiles 3 tiles upwards. Above `lvl_6a`, columns 4 to 14 of the top row are
solid, so there is wall from y = −24 to 0, exactly as high as the game lets
her go (24 px above the room). There is no way over the top of that block.
With the tiles in the model, the recording matches it on every frame, to
her death on frame 136 of `lvl_6a`. The 118, and the 137-frame `lvl_6b`
from its exit, are void.

### The W = 12 certificate against the tiles outside the rooms (2026-10-19)

The Leonardo proofs were made when everything outside a room's grid was air.
Since then the model has the map's tiles around each room (`; outside`); for
Chapter 1 that is the only model change (the others compile out). So a "no"
can only be affected where some input sequence in the window makes a tile
check answer differently.

1. `experiments/edge_windows.py --exact 4` bounds that: the model with and
   without the outside tiles run side by side on every input for the first
   4 frames of each window, then a flood of the free space over the other 8
   (speed bounds of `harness/input_rules.h`, the model's move order, pushes
   near moving solids only). It clears **1,408** of the 2,028 windows
   (**1,407** of them proven, one a Leonardo timeout); **620** could not be
   ruled out. Its flood was checked against the exact model on 22 windows
   in 8 rooms (no position outside it); it is an over-approximation by
   construction, not a proof of the bounds themselves.
2. The 620 were proven again with CBMC 5.95.1 on the current model (GitHub
   Actions, `.github/workflows/edge-windows.yml`, run 39244071132; per-window
   results in `results/edge_rerun/`; 180 core-hours, median 14.5 min per
   window, at most 7.2 GB per query, no timeouts at 5,400 s):
   **616 no, 4 yes.** The four are Leonardo's "faster endings"
   (`lvl_3b` K = 84, `lvl_12` K = 131-133: leaves on frame 143-144 of 147,
   a different exit state), now confirmed on the current model. One window
   that timed out on Leonardo (`lvl_12a` K = 121) is now proven.

| W = 12, 2,028 windows | Leonardo (model of 9e3dd4f) | current model |
|---|---|---|
| proven ("no") | 2,022 | **2,023** |
| faster ending ("yes") | 4 | 4 |
| timeout | 2 | 1 |

So the local-optimality certificate at W = 12 holds for the current model,
bar one window that timed out. W = 16 and the transitions are below; **W = 18
over `lvl_1` has not been re-checked** and stands for the model of 9e3dd4f.

### W = 16 and the 18 room transitions on the current model (2026-11-28 to 11-29)

The same two steps, all on GitHub Actions, plus the 133 W = 16 windows that
never got an answer on Leonardo:

1. `experiments/edge_windows.py --width 16 --exact 4`, one job per room
   (`.github/workflows/edge-filter.yml`, run 46161991230, about 5 minutes and
   at most 0.44 GB per room): **1,103** of the 1,952 windows can reach a tile
   check the outside tiles decide. The other **849** are cleared; 33 of them
   are among the 133 never finished, which go back in anyway
   (`hpc/missing_windows.py --merge`), so **816** keep their Leonardo answer
   (815 proven, 1 timeout) and **1,136** are proven again
   (`hpc/edge_flagged_w16.json`; the filter's own list in `results/edge_filter/`).
2. The 1,136 with CBMC 5.95.1 on the current model, one window per job, at
   most 19,000 s per query (`.github/workflows/edge-windows.yml`, 5 runs of at
   most 250 jobs plus one re-run of 6 jobs an apt mirror failed; per-window
   results in `results/edge_rerun/w16/`, summary in
   `results/edge_rerun/summary_w16.md`; 1,064 CPU-hours of CBMC, median 38
   min, slowest tenth over 2 hours, at most 9.8 GB per query):
   **1,123 no, 11 yes, 2 timeouts.** The 11 are exactly Leonardo's 11 faster
   endings (`lvl_3b` K = 80, `lvl_6a` K = 139-143, `lvl_9b` K = 53, `lvl_12`
   K = 126-129), each leaving its room early in a different state. Of the
   133 never finished, 131 are proven and 2 timed out again (`lvl_6b` K = 37,
   `lvl_9` K = 71; K = 37 has since been proven, see the solver bench below). Three of Leonardo's four timeouts (`lvl_12a` K = 119-121)
   are now proven; the fourth (`lvl_5` K = 52) is one the filter cleared.

| W = 16, 1,952 windows | Leonardo (model of 9e3dd4f) | current model |
|---|---|---|
| proven ("no") | 1,804 | **1,938** (1,939 since the solver bench below) |
| faster ending ("yes") | 11 | 11 |
| timeout | 4 | 3 (2 since the solver bench) |
| no answer (task hit the time limit) | 133 | 0 |

The **18 room transitions** were run again in full rather than filtered:
`tools/cross.py` on each room change at 6 + 3 and 10 + 8 free frames, the
same calls as `hpc/crossings.sbatch` (`.github/workflows/crossings.yml`,
runs 46161992895 and 46205580484; `results/crossings/`). **All 36 are proven
on the current model.** Two 10 + 8 queries at once ran a 16 GB runner out of
memory (one query took up to 10.4 GB), and three 10 + 8 transitions took
longer than a job's 5 h 50 min one query at a time, so those three
(`lvl_3b` -> `lvl_5`, `lvl_5` -> `lvl_6`, `lvl_12` -> `lvl_12a`) were split by
the frame she leaves the first room on into three jobs each
(`tools/cross.py --exit-from/--exit-to`).

So on the current model no stretch of 12 or 16 frames of the community TAS
can be done a frame faster and reach the same state, and no room change can
be made sooner, bar 4 windows that timed out (W = 12: 1; W = 16: 3); the
exceptions are the 4 + 11 faster endings, which leave their room in a
different state.

### A faster SAT solver? CaDiCaL against MiniSat (2026-12-01)

CBMC solves with its built-in MiniSat. `celeste_sat/cbmc.py` can now hand
the formula to any DIMACS solver on the PATH instead (`CBMC_SAT_SOLVER=cadical`
adds `--external-sat-solver cadical`), and `.github/workflows/solver-bench.yml`
ran 12 of the W = 16 windows above, picked across the spread of their
MiniSat times, once with each: Ubuntu's CaDiCaL 1.7.4 and MiniSat again, same
runners, same masks (`hpc/solver_bench.json`; run 46609821150, results in
`results/solver_bench/`). Building a newer CaDiCaL or Kissat from source was
not possible in this session.

| window | MiniSat before | MiniSat now | CaDiCaL | CaDiCaL / MiniSat now |
|---|---|---|---|---|
| `lvl_6c` K = 65 | no, 1,101 s | no, 1,188 s, 5.6 GB | no, 1,786 s, 8.0 GB | 1.50 |
| `lvl_7` K = 0 | no, 2,264 s | no, 1,726 s, 5.7 GB | no, 3,209 s, 8.1 GB | 1.86 |
| `lvl_6a` K = 140 | yes, 2,313 s | yes, 2,153 s, 4.3 GB | yes, 3,454 s, 6.1 GB | 1.60 |
| `lvl_4` K = 59 | no, 3,188 s | no, 3,405 s, 7.1 GB | no, 8,793 s, 9.9 GB | 2.58 |
| `lvl_8b` K = 52 | no, 4,802 s | no, 3,319 s, 7.6 GB | no, 6,629 s, 10.7 GB | 2.00 |
| `lvl_4` K = 40 | no, 6,275 s | no, 5,872 s, 6.9 GB | no, 6,517 s, 9.7 GB | 1.11 |
| `lvl_5` K = 114 | no, 7,510 s | no, 5,452 s, 9.7 GB | out of memory | - |
| `lvl_8b` K = 68 | no, 9,562 s | no, 7,357 s, 7.7 GB | no, 8,635 s, 10.8 GB | 1.17 |
| `lvl_6b` K = 68 | no, 11,203 s | no, 12,759 s, 8.8 GB | out of memory | - |
| `lvl_8b` K = 71 | no, 14,057 s | runner lost | no, 10,358 s, 10.8 GB | (0.74 of before) |
| `lvl_6b` K = 37 | timeout, 19,000 s | **no, 17,291 s, 9.3 GB** | **no, 13,183 s, 12.4 GB** | 0.76 |
| `lvl_9` K = 71 | timeout, 19,000 s | timeout, 19,000 s | timeout, 19,000 s | - |

CaDiCaL is not the faster solver here: on the easy and middling windows it
takes 1.1 to 2.6 times as long, and it needs about 1.4 times the memory
(CBMC keeps its formula while the external solver loads the written copy),
which put 2 of the 12 out of the 16 GB runners within minutes. Only on the
two hardest it was ahead. MiniSat itself varies by about 30 % from runner to
runner. One window is closed: **`lvl_6b` K = 37 is proven ("no") by both
solvers**, so W = 16 now stands at 1,939 proven, 11 faster endings and 2
timeouts, and the two widths together at 3,962 of 3,980 proven. `lvl_9`
K = 71 timed out again with both.

The record hunt's two timeouts were run with CaDiCaL too. The `lvl_12`
K = 126 one ran out of memory after 70 minutes. The `lvl_9b` K = 53 one
answered no in 53 minutes, but finding the ending again with CaDiCaL gave a
different one (leaving on frame 70, 3 frames early, so M = 18), not the
69-frame ending MiniSat timed out on, so that query stays open.

## Looking for a faster TAS: the record hunt (2026-11-30)

The window and transition proofs above say that no stretch of the TAS can be
done faster *and reach the same state*. The faster endings are the gap: each
leaves its room 2-5 frames early in a different state, and with every one
the next room's TAS inputs fail. An ending that saves s frames pays off only
if the next room, entered from where it leaves, can be finished within the
TAS's frames there + s - 1. `hpc/record_hunt.py` checks that on GitHub
Actions (`.github/workflows/record-hunt.yml`, config in
`hpc/record_hunt.json`; results in `results/record_hunt/`).

**The beam search is too weak to answer it.** Run on every room from the
TAS's own entry (`tools/solve.py --polish --no-sat`, beam width 100,000; run
46441672177, `results/record_hunt/full/`), it is behind the TAS in 17 rooms:

| room | TAS | beam | | room | TAS | beam |
|---|---|---|---|---|---|---|
| `lvl_1` | 92 | 100 | | `lvl_7` | 103 | 117 |
| `lvl_2` | 118 | 124 | | `lvl_8` | 107 | 121 |
| `lvl_3` | 107 | 128 | | `lvl_8b` | 99 | 126 |
| `lvl_4` | 91 | 99 | | `lvl_9` | 97 | none |
| `lvl_3b` | 98 | 102 | | `lvl_9b` | 73 | **71** |
| `lvl_5` | 139 | 146 | | `lvl_10a` | 204 | 220 |
| `lvl_6` | 117 | 141 | | `lvl_11` | 161 | 174 |
| `lvl_6a` | 161 | 165 | | `lvl_12` | 147 | 166 |
| `lvl_6b` | 110 | 159 | | `lvl_12a` | 141 | 232 |
| `lvl_6c` | 110 | 134 | | | | |

The one room it wins, `lvl_9b` in 71 frames, is another faster ending: it
leaves in a different state, and `lvl_10a`'s TAS inputs fail from there.
From the faster endings' own entries the beam (width 150,000) finished the
next room 8-11 frames over the limit, or not at all; the two `lvl_12` runs
hit the 5 h 50 min job limit. Since it is far behind the TAS even from the
TAS's own entries, those negatives say nothing.

**The rejoin query does.** From the entry a faster ending leaves her at, can
she be in the TAS's exact state M frames into the next room within
M + s - 1 frames? That is one CBMC query on `harness/window.c` (START = the
new entry, TARGET = the TAS's state after M frames, W = M + s - 1 free
frames, the comparison leaving out the fields `sim/live.c` finds dead there,
as in the window proofs). A yes would be a faster chapter: the rest of the
TAS plays unchanged (the script then splices it into the community TAS and
replays the whole chapter). A no rules out rejoining the TAS by frame M,
and so by any earlier frame. None of this is covered by the transition
proofs, which free only the last 10 frames of the first room, while the
faster endings change frames from K + 1 on. Runs 46461503567,
46512172981 and 46526380507 (`results/record_hunt/{rejoin,9b,rest}/`); each
ending is found again with `tools/windows.py` first, and the room entry is
`celeste_sat/transition.py`'s:

| faster ending | leaves on (TAS) | saves | next room | W = 16 | W = 20 |
|---|---|---|---|---|---|
| `lvl_3b` K = 80, W = 16 | 96 (98) | 2 | `lvl_5` | no by frame 15 (11 min) | no by frame 19 (26 min) |
| `lvl_3b` K = 84, W = 12 | 96 (98) | 2 | `lvl_5` | no by frame 15 (13 min) | no by frame 19 (26 min) |
| `lvl_6a` K = 139, W = 16 | 159 (161) | 2 | `lvl_6b` | no by frame 15 (2 min) | |
| `lvl_6a` K = 140, W = 16 | 156 (161) | 5 | `lvl_6b` | no by frame 12 (93 min) | no by frame 16 (2.6 h) |
| `lvl_6a` K = 141, W = 16 | 157 (161) | 4 | `lvl_6b` | no by frame 13 (39 min) | no by frame 17 (80 min) |
| `lvl_6a` K = 142, W = 16 | 158 (161) | 3 | `lvl_6b` | no by frame 14 (58 min) | |
| `lvl_6a` K = 143, W = 16 | 158 (161) | 3 | `lvl_6b` | no by frame 14 (58 min) | |
| `lvl_9b` K = 53, W = 16 | 69 (73) | 4 | `lvl_10a` | no by frame 13 (14 min) | timeout (4 h) |
| `lvl_9b`, the beam's route | 71 (73) | 2 | `lvl_10a` | no by frame 15 (43 min) | no by frame 19 (1.7 h) |
| `lvl_12` K = 126, W = 16 | 142 (147) | 5 | `lvl_12a` | no by frame 12 (80 min) | timeout (4 h) |
| `lvl_12` K = 127, W = 16 | 143 (147) | 4 | `lvl_12a` | no by frame 13 (75 min) | |
| `lvl_12` K = 128, W = 16 | 144 (147) | 3 | `lvl_12a` | no by frame 14 (100 min) | |
| `lvl_12` K = 129, W = 16 | 145 (147) | 2 | `lvl_12a` | no by frame 15 (72 min) | |
| `lvl_12` K = 131, W = 12 | 143 (147) | 4 | `lvl_12a` | no by frame 13 (53 min) | no by frame 17 (3.3 h) |
| `lvl_12` K = 132, W = 12 | 144 (147) | 3 | `lvl_12a` | no by frame 14 (59 min) | |
| `lvl_12` K = 133, W = 12 | 144 (147) | 3 | `lvl_12a` | no by frame 14 (70 min) | |

**No rejoin exists.** All 15 faster endings the window proofs found
(W = 16: 11, W = 12: 4), and the beam's `lvl_9b`, were checked. In 24
queries there were 22 no, 2 timeouts and no yes. With 16 free frames none of the
16 can be back on the TAS in the next room in time. With 20 free frames, 6 of
the 8 asked are also no, and 2 timed out after 4 hours: `lvl_12` K = 126
into `lvl_12a` by frame 16, and `lvl_9b` K = 53 into `lvl_10a` by frame
17. So none of these endings beats the TAS by getting back onto its route
in the first 12-19 frames of the next room.

That leaves four ways to a faster chapter, none of them ruled out:

- **A later rejoin.** The next room could be routed anew so that it meets
  the TAS later, or never. That needs a room search as good as the TAS's
  routing, and the beam is 4-91 frames behind.
- **The 2 timeouts.**
- **Stretches longer than 16 frames.** The windows are proven up to
  W = 16 only.
- **A different route altogether.**

### The beam restarted from the TAS's own states (2026-12-01)

From scratch the beam is far behind the TAS. Restarted from the TAS's
own states, it is not: `hpc/record_hunt.py sweep --from-tas` (run 46610358066,
`results/record_hunt/taspolish/`) has `tools/solve.py --tas --polish` restart
the beam (width 100,000) after frame K of the community TAS for K = n - 15,
n - 25, ... down to 5, so every tail of 15 frames or more of every room is
searched again from the TAS's exact state, for a way out on any frame and
in any state. That reaches well past the 16-frame windows. It matches the TAS in
10 rooms and leaves 9 sooner:

| room | TAS | polished | | room | TAS | polished |
|---|---|---|---|---|---|---|
| `lvl_1` | 92 | 92 | | `lvl_7` | 103 | 103 |
| `lvl_2` | 118 | **114** | | `lvl_8` | 107 | **106** |
| `lvl_3` | 107 | **105** | | `lvl_8b` | 99 | 99 |
| `lvl_4` | 91 | **89** | | `lvl_9` | 97 | 97 |
| `lvl_3b` | 98 | **96** | | `lvl_9b` | 73 | **69** |
| `lvl_5` | 139 | **132** | | `lvl_10a` | 204 | 204 |
| `lvl_6` | 117 | 117 | | `lvl_11` | 161 | 161 |
| `lvl_6a` | 161 | **151** | | `lvl_12` | 147 | **140** |
| `lvl_6b` | 110 | 110 | | `lvl_12a` | 141 | 141 |
| `lvl_6c` | 110 | 110 | | | | |

All 9 are faster *exits* in a different state, like the endings above.
Each was run as a given ending (`hpc/record_hunt_endings/*_taspolish.tas`,
run 46623291055, `results/record_hunt/taspolish_next/`). From where it leaves, the next room's
TAS inputs fail every time, and the rejoin query says:

| faster exit | leaves on (TAS) | saves | next room | W = 16 | W = 20 |
|---|---|---|---|---|---|
| `lvl_2` | 114 (118) | 4 | `lvl_3` | no by frame 13 (5 min) | no by frame 17 (13 min) |
| `lvl_3` | 105 (107) | 2 | `lvl_4` | no by frame 15 (12 min) | no by frame 19 (20 min) |
| `lvl_4` | 89 (91) | 2 | `lvl_3b` | no by frame 15 (10 min) | no by frame 19 (19 min) |
| `lvl_3b` | 96 (98) | 2 | `lvl_5` | no by frame 15 (13 min) | no by frame 19 (36 min) |
| `lvl_5` | 132 (139) | 7 | `lvl_6` | no by frame 10 (13 min) | no by frame 14 (84 min) |
| `lvl_6a` | 151 (161) | 10 | `lvl_6b` | no by frame 7 (88 min) | no by frame 11 (3.3 h) |
| `lvl_8` | 106 (107) | 1 | `lvl_8b` | no by frame 16 (61 min) | no by frame 20 (2.3 h) |
| `lvl_9b` | 69 (73) | 4 | `lvl_10a` | no by frame 13 (23 min) | no by frame 17 (2.1 h) |
| `lvl_12` | 140 (147) | 7 | `lvl_12a` | no by frame 10 (2.0 h) | timeout (4 h) |

17 of 18 queries are no and 1 timed out. With the record hunt's 24, that makes
42 queries on 25 faster exits: 39 no, 3 timeouts, no rejoin. The bigger
savings leave less room to rejoin (M = W - s + 1, so `lvl_6a`'s 10 frames
allow M = 7 at W = 16). A 10-frame saving also gives the next room 9 frames
of slack, so these exits are where a re-route of the next room has the
most to work with.

### Re-routing the next room: a TAS-guided search (2026-12-01)

A faster exit that cannot rejoin the TAS could still pay off if the next
room is routed anew from where it enters, within the TAS's frames there
plus s - 1. From that entry, `hpc/record_hunt.py candidate --graft`
plays the next room's TAS inputs (as they are, without their first d
frames, or after waiting 1 or 2 frames) for f frames, lets the beam (width
100,000) finish the room, for f every 5 frames or so (about 25 restarts per
shift), and polishes the best route found. Every restart starts about as far
through the room as the TAS would be, where the beam does well from the TAS's
own states. Run 46679252077 on the 9 faster exits above
(`results/record_hunt/guided/`):

| faster exit | saves | next room | TAS there | guided search | over the two rooms |
|---|---|---|---|---|---|
| `lvl_3b` | 2 | `lvl_5` | 139 | 145 | 4 frames slower |
| `lvl_3` | 2 | `lvl_4` | 91 | 102 | 9 frames slower |
| `lvl_8` | 1 | `lvl_8b` | 99 | 110 | 10 frames slower |
| `lvl_9b` | 4 | `lvl_10a` | 204 | 220 (polish unfinished) | 12 frames slower |
| `lvl_4` | 2 | `lvl_3b` | 98 | 115 | 15 frames slower |
| `lvl_6a` | 10 | `lvl_6b` | 110 | 141 | 21 frames slower |
| `lvl_2` | 4 | `lvl_3` | 107 | 138 | 27 frames slower |
| `lvl_5` | 7 | `lvl_6` | 117 | 160 | 36 frames slower |
| `lvl_12` | 7 | `lvl_12a` | 141 | 232 (4 of 7 shifts) | 84 frames slower |

The `lvl_9b` and `lvl_12` jobs hit the 5 h 50 min limit. Their best is
from the shifts that finished (all 6 for `lvl_9b`, 4 of 7 for `lvl_12`).
None comes within the limit. From a changed entry the TAS's inputs stop
helping within a few frames, and the beam is left to route most of the room
itself, which it does 6 to 91 frames slower than the TAS. So the
seams stay open only to a much stronger room search than this one, or to
human routing.

## Chapter 2: the Badeline chase

The chase (rooms 3 to 12 of 2A) is in the model: dream blocks, Badeline
chasers, switch gates, touch switches and invisible barriers. It is in the
differential fuzzer too. Each room starts from the state the previous one
leaves her in (`tools/chain_chapter2.py`), the chasers' history included.

**Everything in this section predates the dream-block fix of 2026-10-13**
([history.md](history.md#2026-10-13-the-first-chapter-2-recording-and-ilspy)).
The first recording of the chase found that the model moved her on the
frame a dash enters a dream block and saw her leave a frame late. The routes
below were found with that timing, and in the fixed model
`results/routes/2a_chase.tas` dies in `2a_lvl_4`. They are kept as the
record of what was found and are being solved again.

| room | `results/routes/2a_chase.tas` | community TAS |
|---|---|---|
| `2a_lvl_3` | 102 | (cutscene skip) |
| `2a_lvl_4` | 117 | 110 |
| `2a_lvl_5` | 146 | 116 |
| `2a_lvl_6` | 222 | 198 |
| `2a_lvl_7` | 252 | 221 |
| `2a_lvl_8` | 213 | 188 |
| `2a_lvl_9` | 267 | 234 |
| `2a_lvl_10` | 628 | 633 |
| `2a_lvl_2` | 158 | 152 |
| `2a_lvl_11` | 130 | 110 |
| `2a_lvl_12b` | 169 | 134 |
| `2a_lvl_12` | 127 | 125 |
| rooms 4-12 | 2,429 | 2,221 |

- `results/routes/2a_chase.tas` (and `results/celestetas/2a_chase.tas` to
  play it): 12 rooms, 2,531 frames of control, found on 2026-10-01. It
  replayed exactly in the model until the dream-block fix. Its recording in
  the game (2026-10-13) is what found the bug.
- `results/celestetas/2a_chase_rooms_3_to_7.tas`: rooms 3-7 in 833 frames
  (`2a_lvl_5` 141, `2a_lvl_7` 251), with the old timing too. Its `2a_lvl_7` exit
  doesn't lead into the 12-room route's `2a_lvl_8` (the chasers are
  elsewhere).
- The Leonardo chase run (beam width 500,000; rooms 3-9 in 105, 117, 141,
  222, 245, 207 and 102 frames, then a failure in `2a_lvl_10` that led to
  the exit fix of 588c008) used commit 1d3e148's touch-switch box, which
  turned out to be the game's
  ([verification.md](verification.md#chapter-2-one-recording-so-far)), but
  it also had the dream-block bugs. Its routes need re-solving like all the
  others. They are not in the repository.

## Chapter 1, room 1 (`lvl_1`) in the community TAS

How the community TAS crosses the first room in 92 frames, frame by frame in
the model (`build/chain_tas/lvl_1/sim -v build/chain_tas/lvl_1/route.tas`
after running `tests/chain_tas.py`):

- **1–6**: dash right from the spawn; the dash moves on frame 5; jump on
  frame 6 while the dash is still on the ground = super, 260 px/s.
- **17–20**: jump presses in the air are kept 5 frames; she lands on the first
  pillar at the end of frame 19 and jumps off it on frame 20.
- **27–40**: up-right dash. A dash never lowers a faster horizontal speed, so
  she keeps 211 px/s and reaches the side of the big block on frame 40.
- **41**: jump + grab while the dash is still running, facing the block: a
  climb jump out of the dash (v1.2.2.4). With the old model this was a wall
  jump away from the block, and the route fell apart here.
- **49–53**: on top of the block, dash with Down held, so she ducks; the dash
  takes its direction on frame 53 (right), and the jump on that same frame is
  a super while ducked = hyper, 325 px/s.
- **60**: jump off the block's edge at 332 px/s.
- **73–76**: at the wall, jump pressed again with the second key while held,
  plus grab: a climb jump with no direction held. Pressing left on frame 75
  is a wall boost: the stamina comes back and she is thrown left at 130 px/s,
  lined up with the gap in the ceiling.
- **77–92**: dash up; a corner correction moves her 2 px into the gap on
  frame 88; on frame 92 a jump off the gap's edge, still dash-attacking, is a
  wallbounce (−160 px/s), and she is out.


## Demo rooms

| room | beam route | SAT: "can she leave one frame sooner?" | answer | time |
|---|---|---|---|---|
| `ledge` (7×6 tiles) | 18 frames, 2 s | frames 1–12 fixed (5 free) | no | 19 s |
| | | frames 1–8 fixed (9 free) | no | 86 s |
| | | frames 1–4 fixed, i.e. only "dash on frame 1" (13 free) | no | 17 min |
| | | nothing fixed, leave within 10 frames | no | 4 min |
| `hop` (10×8 tiles) | 21 frames, 3 s | frames 1–12 fixed (8 free) | no | 61 s |
| | | frames 1–8 fixed (12 free) | no | 4 min |

(Times from the first model, without climbing or the second keys. With
everything modelled the answers so far are the same and the queries take
longer: `ledge` 33 s (5 free) and 204 s (9 free), `hop` 144 s (8 free) and 435 s (12 free).)

So in `ledge`, once dash is pressed on frame 1, **18 frames is optimal** in the
first model: no dash direction, super, hyper or later input does better. With
the full model (second keys, crouch dash, v1.4 rules) it is proven only once
frames 1–8 of the saved route are fixed -- and the full model has a
**17-frame route** that also dashes on frame 1 and leaves the saved route at
frame 5 (`results/routes/ledge_17.tas`, found by the beam search at rollout
10, identical in both builds). Whether 16 is possible is open; it is the
cheapest full-room proof in the project (see the roadmap).

The `ledge` route (`results/routes/ledge.tas`):

```
   1,L,X      dash (direction is read later, so L does nothing)
   3          freeze frames
  14,R,J      frame 5: jump while grounded in the dash = super (260 px/s);
              frame 10: hits the ledge face, speed stored for 4 frames;
              frame 14: clears the ledge top, 234 px/s restored; exits on frame 18
```
