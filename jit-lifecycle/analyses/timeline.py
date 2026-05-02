#!/usr/bin/env python3
"""
Produces a time-ordered event list for jit-lifecycle plotting.

Each event has: sequence index, tier, action (compile/discard/ic-attach/ic-detach),
bytes. This is the raw data for the scatter plot described in the draft:
  - x = sequence (proxy for time)
  - y = tier band (baseline=1, ic=2, ion=3)
  - size = proportional to bytes
  - dotted = discard events
"""
import json, sys, re

obs = json.load(sys.stdin)
events = []

for line in obs.get("stderr", []):
    m = re.match(r'^jit-compile tier=(\w+) bytes=(\d+) script=(.+):(\d+)', line)
    if m:
        events.append({
            "action": "compile",
            "tier": m.group(1),
            "bytes": int(m.group(2)),
            "script": m.group(3),
            "line": int(m.group(4)),
        })
        continue
    m = re.match(r'^jit-discard tier=(\w+) bytes=(\d+) script=(.+):(\d+)', line)
    if m:
        events.append({
            "action": "discard",
            "tier": m.group(1),
            "bytes": int(m.group(2)),
            "script": m.group(3),
            "line": int(m.group(4)),
        })
        continue
    m = re.match(r'^ic-attach kind=(\w+) code=(\d+)', line)
    if m:
        events.append({
            "action": "ic-attach",
            "tier": "ic",
            "bytes": int(m.group(2)),
            "kind": m.group(1),
        })
        continue
    m = re.match(r'^ic-detach kind=(\w+) code=(\d+)', line)
    if m:
        events.append({
            "action": "ic-detach",
            "tier": "ic",
            "bytes": int(m.group(2)),
            "kind": m.group(1),
        })

for i, e in enumerate(events):
    e["seq"] = i

output = {
    "events": events,
    "total_events": len(events),
}

json.dump(output, sys.stdout)
