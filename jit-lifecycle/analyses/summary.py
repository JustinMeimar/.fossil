#!/usr/bin/env python3
import json, sys, re

obs = json.load(sys.stdin)

compiles = {"baseline": 0, "ion": 0}
discards = {"baseline": 0, "ion": 0}
compile_bytes = {"baseline": 0, "ion": 0}
discard_bytes = {"baseline": 0, "ion": 0}
ic_attaches = 0
ic_detaches = 0
ic_bytes = 0

stderr = obs.get("stderr", [])
lines = stderr if isinstance(stderr, list) else stderr.splitlines()
for line in lines:
    m = re.match(r'^jit-compile tier=(\w+) bytes=(\d+)', line)
    if m:
        tier = m.group(1)
        sz = int(m.group(2))
        compiles[tier] = compiles.get(tier, 0) + 1
        compile_bytes[tier] = compile_bytes.get(tier, 0) + sz
        continue
    m = re.match(r'^jit-discard tier=(\w+) bytes=(\d+)', line)
    if m:
        tier = m.group(1)
        sz = int(m.group(2))
        discards[tier] = discards.get(tier, 0) + 1
        discard_bytes[tier] = discard_bytes.get(tier, 0) + sz
        continue
    m = re.match(r'^ic-attach kind=\w+ code=(\d+)', line)
    if m:
        ic_attaches += 1
        ic_bytes += int(m.group(1))
        continue
    if line.startswith("ic-detach"):
        ic_detaches += 1

metrics = {
    "baseline_compiles": compiles["baseline"],
    "baseline_compile_bytes": compile_bytes["baseline"],
    "ion_compiles": compiles["ion"],
    "ion_compile_bytes": compile_bytes["ion"],
    "baseline_discards": discards["baseline"],
    "baseline_discard_bytes": discard_bytes["baseline"],
    "ion_discards": discards["ion"],
    "ion_discard_bytes": discard_bytes["ion"],
    "ic_attaches": ic_attaches,
    "ic_detaches": ic_detaches,
    "ic_bytes": ic_bytes,
    "total_jit_bytes_generated": (
        compile_bytes["baseline"] + compile_bytes["ion"] + ic_bytes
    ),
}

json.dump(metrics, sys.stdout)
