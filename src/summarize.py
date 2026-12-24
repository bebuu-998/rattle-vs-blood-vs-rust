import hashlib,json,itertools,collections,statistics,sys
from pathlib import Path
import numpy as np
base=Path.cwd()
sets=[json.loads((base/f'set-{n}.json').read_text()) for n in [1,2,3]]
common={k:v for k,v in sets[0].items() if k not in ('trials','median_ms')}
for session in sets:
    assert all(session[k]==v for k,v in common.items())
    assert collections.Counter((x['seed'],tuple(x['order'])) for x in session['trials'])==collections.Counter({(s,p):2 for s in (42,314,2026) for p in itertools.permutations(('rattle','rust','blood'))})
trials=[x for s in sets for x in s['trials']]
assert len(trials)==108
names=['rattle','blood','rust']
ts=np.array([[t['ns'][n] for n in names] for t in trials])/1e6
assert (np.diff(ts,axis=2)>0).all()
ms=ts[:,:,-1]
med=np.median(ts,axis=0)
assert (np.diff(med,axis=1)>0).all()
summary={'n':len(trials),'checkpoints_ms':dict(zip(names,med.tolist())),'median_ms':dict(zip(names,med[:,-1].tolist())),'rounds_first':{n:int((ms.argmin(axis=1)==i).sum()) for i,n in enumerate(names)},'quartiles_ms':dict(zip(names,np.percentile(ms,[25,50,75],axis=0).T.tolist())),'session_medians':[s['median_ms'] for s in sets]}
rng=np.random.default_rng(321)
sims=np.median(ms[rng.integers(len(ms),size=(10000,len(ms)))],axis=1)
summary['paired_round_bootstrap_95_ms']={f'{names[a]} minus {names[b]}':np.percentile(sims[:,a]-sims[:,b],[2.5,97.5]).tolist() for a,b in [(1,0),(2,0),(2,1)]}
print({k:v for k,v in summary.items() if k!='checkpoints_ms'})
print('median ms after counting and grouping',med[:,[0,10]])
(base/'results.json').write_text(json.dumps(dict(**common,**summary),indent=2))
