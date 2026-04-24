#!/usr/bin/env python3
import json, sys, re

obs = json.load(sys.stdin)
sizes = {}
counts = {}

for line in obs.get("stderr", []):
    m = re.match(r'^ic-attach kind=(\w+) code=(\d+) aot=(\d+)', line)
    if not m:
        continue
    kind = m.group(1)
    code_size = int(m.group(2))
    sizes[kind] = sizes.get(kind, 0) + code_size
    counts[kind] = counts.get(kind, 0) + 1

metrics = {}
for kind in sorted(sizes, key=lambda k: -sizes[k]):
    metrics[f"bytes_{kind}"] = sizes[kind]
    metrics[f"avg_{kind}"] = round(sizes[kind] / counts[kind], 1)

metrics["total_bytes"] = sum(sizes.values())
metrics["total_stubs"] = sum(counts.values())
metrics["avg_stub_size"] = round(metrics["total_bytes"] / metrics["total_stubs"], 1) if metrics["total_stubs"] > 0 else 0

json.dump(metrics, sys.stdout)
