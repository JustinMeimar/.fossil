#!/usr/bin/env python3
import json, sys, re

obs = json.load(sys.stdin)
events = []

for line in obs.get("stderr", []):
    m = re.match(r'^ic-(attach|detach) kind=(\w+) code=(\d+)', line)
    if m:
        events.append((m.group(1), m.group(2), int(m.group(3))))

if not events:
    json.dump({}, sys.stdout)
    sys.exit(0)

n = len(events)
buckets = 10
size = max(n // buckets, 1)

rows = []
population = 0
pop_bytes = 0
for b in range(buckets):
    start = b * size
    end = n if b == buckets - 1 else (b + 1) * size
    chunk = events[start:end]
    a = sum(1 for e in chunk if e[0] == "attach")
    d = sum(1 for e in chunk if e[0] == "detach")
    a_bytes = sum(e[2] for e in chunk if e[0] == "attach")
    d_bytes = sum(e[2] for e in chunk if e[0] == "detach")
    population += a - d
    pop_bytes += a_bytes - d_bytes
    rows.append({
        "bucket": f"p{b}",
        "attach": a,
        "detach": d,
        "net": a - d,
        "population": population,
        "bytes": pop_bytes,
    })

output = {
    "timeline": rows,
    "total_events": n,
    "final_population": population,
    "final_bytes": pop_bytes,
}

json.dump(output, sys.stdout)
