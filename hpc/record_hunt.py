#!/usr/bin/env python3
"""
record_hunt.py -- look for a faster community TAS where the window proofs leave room:
at the seams between rooms.

    python3 hpc/record_hunt.py sweep ROOM --out DIR [--beam 100000] [--from-tas]
    python3 hpc/record_hunt.py candidate ROOM K W --out DIR [--beam 200000] [--timeout 10800]
                               [--rejoin 16] [--rejoin-timeout 14400] [--ending ROUTE.tas] [--graft 100000]

Run tests/chain_tas.py (or tests/chain_tas.py --no-map) first: both modes start
from the states and per-room inputs it leaves in build/chain_tas/.

sweep: the beam search (tools/solve.py --polish --no-sat) on ROOM from the state
the TAS enters it with. How close it comes to the TAS's own frames says how far
to trust it in `candidate`, where it has to route a room from a new entry.

candidate: one of the faster room endings the windows found (ROOM, window K of
width W). The window proofs say no stretch of 16 frames can be shortened and
reach the TAS's state, and the transition proofs that no ending reaches the
TAS's state 8 frames into the next room sooner; a faster ending leaves in a
different state, so it can only pay off if the next room is routed anew from
where it leaves. This finds the ending again (tools/windows.py), enters the next
room from it (celeste_sat/transition.py), tries the TAS's own inputs there, and
asks two things of the next room. Rejoin (the strong test): can she reach the
TAS's exact state M frames into the next room within M + s - 1 frames (one CBMC
query, harness/window.c with the TAS's state as the target, W = M + s - 1 =
--rejoin free frames)? A yes means the rest of the TAS works unchanged and the
chapter is at least a frame faster; a no rules out every way to rejoin the TAS by
frame M (and so by any earlier frame). Beam (weak, a different route through the
whole room): tools/solve.py from that entry, if --beam is not 0. TAS-guided
(--graft WIDTH): from that entry, play the next room's TAS inputs (as they
are, shifted or delayed by a few frames) for f frames and let the beam finish
the room, for f = 5, 10, ..., then polish the best route; every restart
starts near the TAS's progress through the room. The ending saves s frames,
so the next room may take at most (the TAS's frames there) + s - 1 for the two
rooms together to be faster. If a route does, both rooms are spliced into the
community TAS (tools/splice_tas.py chapter) and the whole chapter is replayed
(tests/chain_tas.py --no-map --tas): every later room must still leave on its
last frame, or it needs routing anew too.

Writes DIR/result.json and the routes (inputs only: the room builds, which hold
the game's level data, stay in build/).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from celeste_sat.build import build, replay, sh  # noqa: E402
from celeste_sat.community import CH1_ORDER  # noqa: E402
from celeste_sat.paths import BUILD, VANILLA, exe  # noqa: E402
from celeste_sat.tas import NOTHING, read_tas, write_tas  # noqa: E402
from celeste_sat.transition import next_entry  # noqa: E402


def run(cmd, log):
    """run cmd, append its output to log, return (exit code, output)"""
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    with open(log, "a") as f:
        f.write("$ " + " ".join(cmd) + "\n" + p.stdout + p.stderr + "\n")
    return p.returncode, p.stdout + p.stderr


def room_file(room):
    return os.path.join(VANILLA, f"1a_{room}.txt")


def tas_route(room):
    return os.path.join(BUILD, "chain_tas", room, "route.tas")


def entry_of(room):
    e = os.path.join(BUILD, "chain_tas", f"entry_{room}.h")
    return e if os.path.exists(e) else None


def solve(room_txt, start, beam, work, log, tas=None):
    """tools/solve.py --polish --no-sat from `start`; -> (frames or None, best.tas or None).
    With `tas`, the polish starts from that route instead of the beam's own: the beam is
    restarted after frame K of it for K = its length - 15, - 25, ..., so every tail of 15
    frames or more is searched again from the route's own state."""
    cmd = ["python3", "tools/solve.py", room_txt, "--beam-width", str(beam), "--polish", "--no-sat", "--out", work]
    if start:
        cmd += ["--start", start]
    if tas:
        cmd += ["--tas", tas]
    run(cmd, log)
    res = os.path.join(work, "result.json")
    if not os.path.exists(res):
        return None, None
    return json.load(open(res))["frames"], os.path.join(work, "best.tas")


def windows_module():
    """tools/windows.py's dump / query / ignored, for the rejoin query"""
    import importlib.util
    spec = importlib.util.spec_from_file_location("windows", os.path.join(ROOT, "tools", "windows.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def splice_rejoin(qb, got, tas_b, M, w, limit):
    """the shortest prefix of the counterexample that, followed by the TAS from frame M, leaves
    the room within `limit` frames -> (exit frame, route) or None"""
    for j in range(1, w + 1):
        p = os.path.join(qb, f"rejoin_{j}.tas")
        write_tas(p, got[:j] + tas_b[M:], [f"rejoins the TAS after {M} frames in {j}"])
        e = replay(qb, p)
        if e and e <= limit:
            return e, p
    return None


def rejoin(nxt, entry, s, w, timeout, work, log):
    """From `entry` (where the ending leaves), can she be in the TAS's state after M = w - s + 1
    frames of room `nxt` within w frames? -> dict with the answer and, for a yes, a route
    through `nxt` (the counterexample's frames, then the TAS's from frame M on) and its exit."""
    win = windows_module()
    tas_b = read_tas(tas_route(nxt))
    M = w - s + 1
    # the TAS's own run through the room: the target state and which fields can still matter
    tb = os.path.join(work, "rejoin_tas")
    build(room_file(nxt), tb, entry_of(nxt))
    route = os.path.join(tb, "route.tas")
    write_tas(route, tas_b, ["the TAS"])
    n_b = replay(tb, route)
    if not n_b or M < 1 or M >= n_b:
        return dict(M=M, width=w, found=None, note=f"no M fits (the TAS leaves on {n_b})")
    limit = n_b + s - 1
    flags = ['-DSTART_STATE_FILE="entry.h"'] if entry_of(nxt) else []
    r = sh(["gcc", "-O2", *flags, "-I", tb, "-I", f"{ROOT}/model", "-o", exe(tb, "live"), f"{ROOT}/sim/live.c"])
    mask = int(sh([exe(tb, "live"), str(M), route]).stdout.strip()) if not r.returncode else 0
    # the query runs in a build of the room entered from the ending
    qb = os.path.join(work, "rejoin")
    build(room_file(nxt), qb, entry)
    win.dump(qb, route, 0, f"{qb}/win_0_start.h", "START_STATE")
    win.dump(tb, route, M, f"{qb}/win_0_target.h", "TARGET_STATE")
    found, got, dt = win.query(qb, 0, w, timeout, mask)
    if found and mask and not splice_rejoin(qb, got, tas_b, M, w, limit):
        found, got, dt2 = win.query(qb, 0, w, timeout, 0)      # a left-out field mattered: ask exactly
        dt += dt2
        mask = 0
    out = dict(M=M, width=w, found=found, seconds=round(dt), ignored=win.ignored(mask))
    if found:
        res = splice_rejoin(qb, got, tas_b, M, w, limit)
        if res:
            out.update(exit=res[0], route=res[1])
        else:
            out["note"] = "the spliced route does not leave within the limit (check by hand)"
    with open(log, "a") as f:
        f.write(f"rejoin {nxt}: the TAS's state after {M} frames, within {w}: {out}\n")
    return out


def graft(nxt, entry, s, beam, work, log, step=5):
    """TAS-guided search through room `nxt` from `entry`: play the TAS's own inputs for the
    room (as they are, without their first d frames, or after waiting -d frames) for f frames,
    then let the beam (width `beam`) find the rest, for f = step, 2 step, ...; the best route
    found is then polished. Unlike the beam from the entry alone, every restart starts near
    the TAS's progress through the room. -> (summary dict, best route or None)"""
    gb = os.path.join(work, "graft")
    build(room_file(nxt), gb, entry)
    tas_b = read_tas(tas_route(nxt))
    u = len(tas_b)
    shifts = sorted({-2, -1, 0, 1, 2, s // 2, s})
    best, best_route, per_shift, restarts = None, None, {}, 0
    out = os.path.join(gb, "graft_out.tas")
    for d in shifts:
        seed = tas_b[d:] if d >= 0 else [NOTHING] * (-d) + tas_b
        sp = os.path.join(gb, f"seed_{d}.tas")
        write_tas(sp, seed, [f"the TAS's inputs for {nxt}, shifted by {d}"])
        for f in range(step, min(len(seed), u + s) - 4, step):
            if os.path.exists(out):
                os.remove(out)
            sh([exe(gb, "beam"), "-k", str(beam), "-m", "4", "-r", "8", "-x", "-1", "-p", sp, "-n", str(f), out])
            e = replay(gb, out) if os.path.exists(out) else None
            restarts += 1
            if e is not None and (per_shift.get(d) is None or e < per_shift[d]):
                per_shift[d] = e
            if e is not None and (best is None or e < best):
                best, best_route = e, os.path.join(gb, "graft_best.tas")
                shutil.copy(out, best_route)
        with open(log, "a") as fh:
            fh.write(f"graft {nxt}: TAS inputs shifted by {d}: best {per_shift.get(d)}\n")
    polished = None
    if best_route:
        polished, pol = solve(room_file(nxt), entry, beam, os.path.join(work, "graft_polish"), log, tas=best_route)
        if polished is not None and polished < best:
            best, best_route = polished, pol
    return dict(best=best, polished=polished, restarts=restarts, per_shift=per_shift, beam=beam), best_route


def sweep(a):
    log = os.path.join(a.out, "run.log")
    work = os.path.join(BUILD, "record_hunt", f"sweep_{a.room}")
    frames, best = solve(room_file(a.room), entry_of(a.room), a.beam, work, log,
                         tas=tas_route(a.room) if a.from_tas else None)
    tas = len(read_tas(tas_route(a.room)))
    r = dict(mode="sweep", room=a.room, beam=a.beam, from_tas=a.from_tas, tas_frames=tas, beam_frames=frames,
             behind=None if frames is None else frames - tas)
    if best:
        shutil.copy(best, os.path.join(a.out, f"{a.room}_beam.tas"))
    what = "the TAS polished by the beam" if a.from_tas else "beam"
    return r, (f"{a.room}: {what} {frames} vs TAS {tas}" + ("" if frames is None else f" ({frames - tas:+d})")
               + (" -> FASTER ROOM: check it with candidate --ending" if frames is not None and frames < tas else ""))


def candidate(a):
    log = os.path.join(a.out, "run.log")
    room, nxt = a.room, CH1_ORDER[CH1_ORDER.index(a.room) + 1]
    work = os.path.join(BUILD, "record_hunt", f"{room}_k{a.k}_w{a.width}")
    r = dict(mode="candidate", room=room, k=a.k, width=a.width, next=nxt, beam=a.beam)

    # 1. the faster ending, found again (or given)
    if a.ending:
        os.makedirs(work, exist_ok=True)
        ending = os.path.join(a.out, f"{room}_given_ending.tas")
        shutil.copy(a.ending, ending)
        return candidate_from(a, r, room, nxt, work, ending, log)
    cmd = ["python3", "tools/windows.py", room_file(room), tas_route(room), "--width", str(a.width),
           "--from", str(a.k), "--to", str(a.k), "--jobs", "1", "--timeout", str(a.timeout), "--out", work + "/win"]
    if entry_of(room):
        cmd += ["--start", entry_of(room)]
    run(cmd, log)
    wj = os.path.join(work, "win", "windows.json")
    better = [b for b in (json.load(open(wj)).get("better", []) if os.path.exists(wj) else []) if b["k"] == a.k]
    if not better:
        r["result"] = "the faster ending was not found again"
        return r, f"{room} K={a.k} W={a.width}: {r['result']}"
    ending = os.path.join(a.out, f"{room}_k{a.k}_w{a.width}_ending.tas")
    shutil.copy(better[0]["route"], ending)
    return candidate_from(a, r, room, nxt, work, ending, log)


def candidate_from(a, r, room, nxt, work, ending, log):
    n_tas = len(read_tas(tas_route(room)))
    bdir = os.path.join(BUILD, "chain_tas", room)
    n_new = replay(bdir, ending)
    s = n_tas - n_new
    r.update(tas_exit=n_tas, new_exit=n_new, saved=s)

    # 2. the next room, entered from where the ending leaves
    entry = os.path.join(work, f"entry_{nxt}.h")
    e, st, _ = next_entry(bdir, ending, n_new, room_file(room), room_file(nxt), entry,
                          f"entering {nxt} after {room} K={a.k} W={a.width}", exit_h=os.path.join(work, "exit.h"))
    u = len(read_tas(tas_route(nxt)))
    limit = u + s - 1
    nb = os.path.join(work, "next_tas")
    build(room_file(nxt), nb, entry)
    m = replay(nb, tas_route(nxt))
    r.update(next_tas_frames=u, limit=limit, tas_inputs_next=m,
             entry=dict(x=e["x"], y=e["y"]), exit_speed=[round(st["spdX"], 2), round(st["spdY"], 2)])

    routes = {}
    if m and m <= limit:
        routes["tas"] = tas_route(nxt)

    # 3. rejoin the TAS in the next room (one CBMC query)
    if a.rejoin:
        rj = rejoin(nxt, entry, s, a.rejoin, a.rejoin_timeout, work, log)
        r["rejoin"] = {k: v for k, v in rj.items() if k != "route"}
        if rj.get("exit") and rj["exit"] <= limit:
            routes["rejoin"] = rj["route"]
            shutil.copy(rj["route"], os.path.join(a.out, f"{nxt}_rejoin_after_{room}_k{a.k}.tas"))

    # 4. the beam, from that entry
    frames = None
    if a.beam:
        frames, best = solve(room_file(nxt), entry, a.beam, os.path.join(work, "next"), log)
        if frames is not None and frames <= limit:
            routes["beam"] = best
            shutil.copy(best, os.path.join(a.out, f"{nxt}_after_{room}_k{a.k}.tas"))
    r["beam_next"] = frames

    # 4b. the TAS-guided search, from that entry
    if a.graft:
        g, groute = graft(nxt, entry, s, a.graft, work, log, step=max(5, u // 25))  # about 25 restarts per shift
        r["graft"] = g
        if groute:
            shutil.copy(groute, os.path.join(a.out, f"{nxt}_guided_after_{room}_k{a.k}.tas"))
            if g["best"] <= limit:
                routes["guided"] = groute
    r["beats"] = bool(routes)

    # 5. the whole chapter, for any next-room route within the limit
    r["chapter"] = {}
    for kind, route in routes.items():
        try_tas = os.path.join(a.out, f"1A_{room}_k{a.k}_{kind}.tas")
        rooms = ["--room", f"{room}={ending}"] + (["--room", f"{nxt}={route}"] if kind != "tas" else [])
        code, out = run(["python3", "tools/splice_tas.py", "chapter", *rooms, "-o", try_tas], log)
        code, out = run(["python3", "tests/chain_tas.py", "--no-map", "--tas", try_tas], log)
        r["chapter"][kind] = out.strip().splitlines()[-1] if out.strip() else f"exit {code}"
    rj = r.get("rejoin")
    rj_text = ("" if not rj else f", rejoin by frame {rj['M']} in {rj['width']}: "
               + {True: f"YES (leaves on {rj.get('exit')})" if rj.get("exit") else "yes, " + rj.get("note", ""),
                  False: "no", None: "timeout"}[rj["found"]]
               + f" ({rj.get('seconds', 0)}s)")
    g = r.get("graft")
    g_text = ("" if not g else f", TAS-guided search {g['best']}"
              + ("" if g["best"] is None else f" (two rooms {s + u - g['best']:+d} frames saved)"))
    line = (f"{room} K={a.k} W={a.width}: leaves on {n_new} (TAS {n_tas}, -{s}); {nxt}: TAS inputs "
            + (f"leave on {m}" if m else "fail") + rj_text + g_text + f", beam {frames}, limit {limit}"
            + (" -> CANDIDATE, chapter: " + "; ".join(f"{k}: {v}" for k, v in r["chapter"].items())
               if r["beats"] else " -> no"))
    return r, line


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="mode", required=True)
    s = sub.add_parser("sweep")
    s.add_argument("room")
    s.add_argument("--beam", type=int, default=100000)
    s.add_argument("--from-tas", action="store_true",
                   help="polish the TAS's own route (restart the beam after its frame K) instead of the beam's")
    s.add_argument("--out", required=True)
    c = sub.add_parser("candidate")
    c.add_argument("room")
    c.add_argument("k", type=int)
    c.add_argument("width", type=int)
    c.add_argument("--beam", type=int, default=200000)
    c.add_argument("--timeout", type=int, default=10800, help="seconds for the window query")
    c.add_argument("--rejoin", type=int, default=16, help="free frames for the rejoin query (0: skip it)")
    c.add_argument("--rejoin-timeout", type=int, default=14400, help="seconds for the rejoin query")
    c.add_argument("--graft", type=int, default=0,
                   help="beam width for the TAS-guided search of the next room (0: skip it)")
    c.add_argument("--ending", help="use this route through ROOM as the ending instead of finding window K again")
    c.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    r, line = sweep(a) if a.mode == "sweep" else candidate(a)
    json.dump(r, open(os.path.join(a.out, "result.json"), "w"), indent=1)
    print(line)


if __name__ == "__main__":
    main()
