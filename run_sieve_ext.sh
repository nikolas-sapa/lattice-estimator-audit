#!/bin/bash
# Extended sieve grid: strengthen the strong-signal finding.
# Points: n=40 with alpha in {0.0025, 0.0075, 0.005} x secrets x seeds 1100-1119
#         plus n=45,50 at alpha=0.005 (both secrets), seeds 1100-1114.
# Cap: 4 concurrent, nice 19. Skips existing outputs.
cd /Users/nikolassapalisc 2>/dev/null; cd /Users/nikolassapalidis/crypto-deep-research
exec ./venv/bin/python - <<'PYEOF'
import os, subprocess, time
R = 'dualattacks/results'
CONC = int(os.environ.get('CONCURRENCY', '4'))
jobs = []
for a in ['0.0025', '0.005', '0.0075']:
    for dist in ['binary', 'cbd']:
        for s in range(1100, 1120):
            jobs.append((40, a, dist, s))
for n in (45, 50):
    for dist in ['binary', 'cbd']:
        for s in range(1100, 1115):
            jobs.append((n, '0.005', dist, s))
jobs = [j for j in jobs if not os.path.exists(f"{R}/seed_sieve_n{j[0]}_a{j[1]}_{j[2]}_s{j[3]}.json")]
print(f"ext jobs remaining: {len(jobs)}", flush=True)
i = 0
while i < len(jobs):
    batch = jobs[i:i+CONC]
    ps = []
    for n, a, d, s in batch:
        out = f"{R}/seed_sieve_n{n}_a{a}_{d}_s{s}.json"
        p = subprocess.Popen(['nice','-n','19','./venv/bin/python','-m','dualattacks.run_seed_sieve',
            '--n',str(n),'--alpha',a,'--dist',d,'--seed',str(s),'--out',out],
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        ps.append(p)
    for p in ps: p.wait()
    i += len(batch)
    done = sum(1 for f in os.listdir(R) if f.startswith('seed_sieve'))
    print(f"[{time.strftime('%H:%M:%S')}] ext progress: {done} total sieve results", flush=True)
print("EXT ALL DONE", flush=True)
PYEOF
