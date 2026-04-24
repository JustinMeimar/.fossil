#!/usr/bin/env python3
import json, sys, re

obs = json.load(sys.stdin)
attaches = {}
detaches = {}

for line in obs.get("stderr", []):
    m = re.match(r'^ic-attach kind=(\w+)', line)
    if m:
        kind = m.group(1)
        attaches[kind] = attaches.get(kind, 0) + 1
        continue
    m = re.match(r'^ic-detach kind=(\w+)', line)
    if m:
        kind = m.group(1)
        detaches[kind] = detaches.get(kind, 0) + 1

all_kinds = sorted(set(attaches) | set(detaches), key=lambda k: -(detaches.get(k, 0)))
metrics = {}
total_a = 0
total_d = 0
for kind in all_kinds:
    a = attaches.get(kind, 0)
    d = detaches.get(kind, 0)
    total_a += a
    total_d += d
    metrics[f"attach_{kind}"] = a
    metrics[f"detach_{kind}"] = d
    metrics[f"churn_{kind}"] = round(d / a, 3) if a > 0 else 0

metrics["total_attaches"] = total_a
metrics["total_detaches"] = total_d
metrics["churn_rate"] = round(total_d / total_a, 3) if total_a > 0 else 0

json.dump(metrics, sys.stdout)
