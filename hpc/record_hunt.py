#!/usr/bin/env python3
"""
record_hunt.py -- look for a faster community TAS where the window proofs leave room:
at the seams between rooms.

    python3 hpc/record_hunt.py sweep ROOM --out DIR [--beam 100000]
    python3 hpc/record_hunt.py candidate ROOM K W --out DIR [--beam 200000] [--timeout 10800]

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
searches the next room with the beam (tools/solve.py). The ending saves s frames,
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
from celeste_sat.build import build, replay  # noqa: E402
from celeste_sat.community import CH1_ORDER  # noqa: E402
from celeste_sat.paths import BUILD, VANILLA  # noqa: E402
from celeste_sat.tas import read_tas  # noqa: E402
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


def solve(room_txt, start, beam, work, log):
    """tools/solve.py --polish --no-sat from `start`; -> (frames or None, best.tas or None)"""
    cmd = ["python3", "tools/solve.py", room_txt, "--beam-width", str(beam), "--polish", "--no-sat", "--out", work]
    if start:
        cmd += ["--start", start]
    run(cmd, log)
    res = os.path.join(work, "result.json")
    if not os.path.exists(res):
        return None, None
    return json.load(open(res))["frames"], os.path.join(work, "best.tas")


def sweep(a):
    log = os.path.join(a.out, "run.log")
    work = os.path.join(BUILD, "record_hunt", f"sweep_{a.room}")
    frames, best = solve(room_file(a.room), entry_of(a.room), a.beam, work, log)
    tas = len(read_tas(tas_route(a.room)))
    r = dict(mode="sweep", room=a.room, beam=a.beam, tas_frames=tas, beam_frames=frames,
             behind=None if frames is None else frames - tas)
    if best:
        shutil.copy(best, os.path.join(a.out, f"{a.room}_beam.tas"))
    return r, (f"{a.room}: beam {frames} vs TAS {tas}" + ("" if frames is None else f" ({frames - tas:+d})"))


def candidate(a):
    log = os.path.join(a.out, "run.log")
    room, nxt = a.room, CH1_ORDER[CH1_ORDER.index(a.room) + 1]
    work = os.path.join(BUILD, "record_hunt", f"{room}_k{a.k}_w{a.width}")
    r = dict(mode="candidate", room=room, k=a.k, width=a.width, next=nxt, beam=a.beam)

    # 1. the faster ending, found again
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

    # 3. the beam, from that entry
    frames, best = solve(room_file(nxt), entry, a.beam, os.path.join(work, "next"), log)
    r["beam_next"] = frames
    routes = {}
    if m and m <= limit:
        routes["tas"] = tas_route(nxt)
    if frames is not None and frames <= limit:
        routes["beam"] = best
        shutil.copy(best, os.path.join(a.out, f"{nxt}_after_{room}_k{a.k}.tas"))
    r["beats"] = bool(routes)

    # 4. the whole chapter, for any next-room route within the limit
    r["chapter"] = {}
    for kind, route in routes.items():
        try_tas = os.path.join(a.out, f"1A_{room}_k{a.k}_{kind}.tas")
        rooms = ["--room", f"{room}={ending}"] + (["--room", f"{nxt}={route}"] if kind == "beam" else [])
        code, out = run(["python3", "tools/splice_tas.py", "chapter", *rooms, "-o", try_tas], log)
        code, out = run(["python3", "tests/chain_tas.py", "--no-map", "--tas", try_tas], log)
        r["chapter"][kind] = out.strip().splitlines()[-1] if out.strip() else f"exit {code}"
    line = (f"{room} K={a.k} W={a.width}: leaves on {n_new} (TAS {n_tas}, -{s}); {nxt}: TAS inputs "
            + (f"leave on {m}" if m else "fail") + f", beam {frames}, limit {limit}"
            + (" -> CANDIDATE, chapter: " + "; ".join(f"{k}: {v}" for k, v in r["chapter"].items())
               if r["beats"] else " -> no"))
    return r, line


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="mode", required=True)
    s = sub.add_parser("sweep")
    s.add_argument("room")
    s.add_argument("--beam", type=int, default=100000)
    s.add_argument("--out", required=True)
    c = sub.add_parser("candidate")
    c.add_argument("room")
    c.add_argument("k", type=int)
    c.add_argument("width", type=int)
    c.add_argument("--beam", type=int, default=200000)
    c.add_argument("--timeout", type=int, default=10800, help="seconds for the window query")
    c.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    r, line = sweep(a) if a.mode == "sweep" else candidate(a)
    json.dump(r, open(os.path.join(a.out, "result.json"), "w"), indent=1)
    print(line)


if __name__ == "__main__":
    main()
