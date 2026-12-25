#!/bin/bash
# Sieve-grid driver. Workers capped at 4; jobs niced so foreground apps win.
cd /Users/nikolassapalidis/crypto-deep-research
exec ./venv/bin/python - <<'PYEOF'
import json, os, subprocess, time, sys
sys.path.insert(0, '.')
RESULT_DIR = 'dualattacks/results'
jobs_spec = []
for n in [40, 50, 60, 70]:
    for alpha in ['0.005', '0.01']:
        for dist in ['binary', 'cbd']:
            for seed in range(1000, 1010):
                out = f"{RESULT_DIR}/seed_sieve_n{n}_a{alpha}_{dist}_s{seed}.json"
                jobs_spec.append((n, alpha, dist, seed, out))
remaining = [j for j in jobs_spec if not os.path.exists(j[3])] if False else [j for j in jobs_spec if not os.path.exists(j[3])]
print(f"jobs remaining: {len(remaining)}", flush=True)
i = 0
while i < len(remaining):
    batch = remaining[i:i+4]
    procs = []
    for n, alpha, dist, seed, out in batch:
        cmd = ['nice', '-n', '19', './venv/bin/python', '-m', 'dualattacks.run_seed_sieve',
               '--n', str(n), '--alpha', str(alpha), '--dist', dist,
               '--seed', str(seed), '--out', out]
        p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        procs.append(p)
    for p in procs:
        p.wait()
    print(f"wave done at {time.strftime('%H:%M:%S')}; done {i+len(batch)}/{len(remaining)} in this batch set", flush=True)
    i += 4
print("ALL DONE", flush=True)
PYEOF
