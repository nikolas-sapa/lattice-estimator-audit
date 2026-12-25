#!/bin/bash
# Build dbs at the two anomalous sub-1 points found by the full-seed-pool
# analysis: (n=45, alpha=0.005) and (n=40, alpha=0.0075), 3 seeds each.
cd /Users/nikolassapalidis/crypto-deep-research
exec ./venv/bin/python - <<'PYEOF'
import os, subprocess, time
R = 'dualattacks/results'
jobs = [(45, '0.005', s) for s in (3000, 3001, 3002)] + \
       [(40, '0.0075', s) for s in (3000, 3001, 3002)]
jobs = [j for j in jobs if not os.path.exists(f"{R}/dbs/db_n{j[0]}_a{j[1]}_binary_s{j[2]}.npz")]
print(f"anomaly jobs: {len(jobs)}", flush=True)
i = 0
while i < len(jobs):
    batch = jobs[i:i+4]
    ps = []
    for n, a, s in batch:
        out = f"{R}/seed_sieve_n{n}_a{a}_binary_s{s}.json"
        db  = f"{R}/dbs/db_n{n}_a{a}_binary_s{s}.npz"
        p = subprocess.Popen(['nice','-n','19','./venv/bin/python','-m','dualattacks.run_seed_sieve',
            '--n',str(n),'--alpha',a,'--dist','binary','--seed',str(s),'--out',out,'--save-db',db],
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        ps.append((p, n, a, s))
    for p, n, a, s in ps:
        rc = p.wait()
        if rc != 0:
            print(f"FAIL n{n} a{a} s{s}: {p.stderr.read().decode()[-300:]}", flush=True)
    i += len(batch)
    print(f"[{time.strftime('%H:%M:%S')}] anomaly progress {i}/{len(jobs)}", flush=True)
print("ANOMALY BUILD DONE", flush=True)
PYEOF
