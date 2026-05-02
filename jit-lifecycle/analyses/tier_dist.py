#!/usr/bin/env python3
"""
Tier distribution over execution lifetime.

Divides the event stream into N buckets and tracks cumulative live bytes
per tier (baseline, ion, ic) at each bucket boundary. Output is suitable
for a stacked area chart showing how JIT code volume distributes across
tiers over the program lifetime.
"""
import json, sys, re

obs = json.load(sys.stdin)
events = []

for line in obs.get("stderr", []):
    m = re.match(r'^jit-compile tier=(\w+) bytes=(\d+)', line)
    if m:
        events.append(("compile", m.group(1), int(m.group(2))))
        continue
    m = re.match(r'^jit-discard tier=(\w+) bytes=(\d+)', line)
    if m:
        events.append(("discard", m.group(1), int(m.group(2))))
        continue
    m = re.match(r'^ic-attach kind=\w+ code=(\d+)', line)
    if m:
        events.append(("compile", "ic", int(m.group(1))))
        continue
    m = re.match(r'^ic-detach kind=\w+ code=(\d+)', line)
    if m:
        events.append(("discard", "ic", int(m.group(1))))

if not events:
    json.dump({"buckets": [], "peak": {}}, sys.stdout)
    sys.exit(0)

n = len(events)
num_buckets = 20
size = max(n // num_buckets, 1)

live = {"baseline": 0, "ion": 0, "ic": 0}
peak = {"baseline": 0, "ion": 0, "ic": 0}
buckets = []

for b in range(num_buckets):
    start = b * size
    end = n if b == num_buckets - 1 else (b + 1) * size
    for action, tier, sz in events[start:end]:
        if action == "compile":
            live[tier] = live.get(tier, 0) + sz
        else:
            live[tier] = max(0, live.get(tier, 0) - sz)
        peak[tier] = max(peak[tier], live.get(tier, 0))
    buckets.append({
        "bucket": b,
        "baseline_bytes": live["baseline"],
        "ion_bytes": live["ion"],
        "ic_bytes": live["ic"],
        "total_bytes": live["baseline"] + live["ion"] + live["ic"],
    })

output = {
    "buckets": buckets,
    "peak": peak,
    "final": dict(live),
}

json.dump(output, sys.stdout)
