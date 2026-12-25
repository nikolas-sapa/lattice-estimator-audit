#!/bin/bash
# Build saved sieve dbs for the within-db (F2) and repetition-regime (F5)
# experiments: strong point (n=40, alpha=0.005, binary) and weak-bias point
# (n=40, alpha=0.01, binary), 5 seeds each. Cap 4 concurrent, nice 19.
cd /Users/nikolassapalidis/crypto-deep-research
exec ./venv/bin/python - <<'PYEOF'
import os, subprocess, time
R = 'dualattacks/results'
jobs = []
for a in ('0.005', '0.01'):
    for s in range(2000, 2005):
        jobs.append((40, a, 'binary', s))
jobs = [j for j in jobs if not os.path.exists(f"{R}/seed_sieve_n{j[0]}_a{j[1]}_{j[2]}_s{j[3]}.json")]
print(f"dbbuild jobs remaining: {len(jobs)}", flush=True)
i = 0
while i < len(jobs):
    batch = jobs[i:i+4]
    ps = []
    for n, a, d, s in batch:
        out = f"{R}/seed_sieve_n{n}_a{a}_{d}_s{s}.json"
        db  = f"{R}/dbs/db_n{n}_a{a}_{d}_s{s}.npz"
        p = subprocess.Popen(['nice','-n','19','./venv/bin/python','-m','dualattacks.run_seed_sieve',
            '--n',str(n),'--alpha',a,'--dist',d,'--seed',str(s),'--out',out,'--save-db',db],
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        ps.append(p)
    for p, (n,a,d,s) in zip(ps, batch):
        rc = p.wait()
        if rc != 0:
            print(f"FAIL n{n} a{a} {d} s{s}: {p.stderr.read().decode()[-400:]}", flush=True)
    i += len(batch)
    print(f"[{time.strftime('%H:%M:%S')}] dbbuild progress: {i}/{len(jobs)}", flush=True)
print("DBBUILD ALL DONE", flush=True)
PYEOF
