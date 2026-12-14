"""Exact finite MNL calendars; no fitted demand or author-code execution."""
from collections import defaultdict
from fractions import Fraction as Q
from functools import lru_cache
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import time
import traceback

ROOT=Path(__file__).resolve().parent
VECTORS=[(1,1),(1,3),(3,1),(3,3)]
REVENUES=[(1,2),(2,1),(1,5),(5,1)]
CAPACITIES=[(1,1),(1,2),(2,1),(2,2)]
MODES=['agnostic','aware']


def enc(q): return str(q.numerator)+'/'+str(q.denominator)
def pmf_json(p): return [[x,enc(y)] for x,y in sorted(p.items()) if y]
def metrics(p):
    assert sum(p.values())==1
    mean=sum((x*y for x,y in p.items()),Q(0)); left=Q(1,5); tail=Q(0)
    for x,y in sorted(p.items()):
        mass=min(left,y);tail+=x*mass;left-=mass
        if left==0:break
    assert left==0
    return mean,tail*5


class World:
    def __init__(self,v,r,c):
        self.v,self.r,self.c=tuple(v),tuple(r),tuple(c)
        self.prefix=lru_cache(None)(self._prefix)

    def transition(self,states,mixture,mode):
        dest=defaultdict(Q)
        for sold,p in states.items():
            for mask,weight in mixture:
                offer=[i for i in range(2) if mask&(1<<i) and (mode=='agnostic' or sold[i]<self.c[i])]
                den=1+sum(self.v[i] for i in offer)
                dest[sold]+=p*weight/den
                for i in offer:
                    nxt=list(sold)
                    if sold[i]<self.c[i]:nxt[i]+=1
                    dest[tuple(nxt)]+=p*weight*Q(self.v[i],den)
        assert sum(dest.values())==1
        return dict(dest)

    def _prefix(self,calendar,mode):
        if not calendar:return (((0,0),Q(1)),)
        prev=dict(self.prefix(calendar[:-1],mode))
        return tuple(sorted(self.transition(prev,[(calendar[-1],Q(1))],mode).items()))

    def distribution(self,calendar,mode):
        states=dict(self.prefix(tuple(calendar),mode));return self.to_revenue(states)

    def to_revenue(self,states):
        result=defaultdict(Q)
        for sold,p in states.items():result[sum(self.r[i]*sold[i] for i in range(2))]+=p
        return dict(result)

    def mixed(self,plan,mode):
        states={(0,0):Q(1)}
        for mixture in plan:states=self.transition(states,mixture,mode)
        return self.to_revenue(states)

    def support(self,name):
        if name=='uniform_nonempty':return [1,2,3]
        order=sorted(range(2),key=lambda i:(-self.r[i],i)); masks=[];mask=0
        for i in order:mask|=1<<i;masks.append(mask)
        vals=[sum(Q(self.r[i]*self.v[i],1+sum(self.v[j] for j in range(2) if m&(1<<j))) for i in range(2) if m&(1<<i)) for m in masks]
        best=max(vals);k=vals.index(best)+1
        return masks[:k]

    def greedy(self,T,support,global_search):
        mix=[(m,Q(1,len(support))) for m in support];plan=[mix for _ in range(T)];trace=[]
        for t in range(T):
            before=metrics(self.mixed(plan,'agnostic'))[0]
            choices=[]
            for m in range(4) if global_search else sorted(support):
                trial=list(plan);trial[t]=[(m,Q(1))]
                choices.append((metrics(self.mixed(trial,'agnostic'))[0],m))
            after=max(x[0] for x in choices);chosen=min(m for mean,m in choices if mean==after)
            assert after>=before
            plan[t]=[(chosen,Q(1))]
            trace.append({'period':t,'before':enc(before),'after':enc(after),'mask':chosen,'candidates':[[m,enc(mean)] for mean,m in choices]})
        return tuple(m[0][0] for m in plan),trace


def write_gzip(path,data):
    raw=json.dumps(data,separators=(',',':'),sort_keys=True).encode()+b'\n'
    path.write_bytes(gzip.compress(raw,mtime=0));return hashlib.sha256(raw).hexdigest()


def main():
    out=ROOT/'results'
    if out.exists():raise SystemExit('First execution directory exists; refusing overwrite.')
    out.mkdir();started=time.monotonic();manifest=[];summaries=[]
    try:
        for wid,(v,r,c,T) in enumerate(itertools.product(VECTORS,REVENUES,CAPACITIES,[3,4,5])):
            w=World(v,r,c);calendars=list(itertools.product(range(4),repeat=T));lookup={};saved={}
            for mode in MODES:
                rows=[]
                for cal in calendars:
                    p=w.distribution(cal,mode);mean,tail=metrics(p)
                    row={'calendar':cal,'distribution':pmf_json(p),'mean':enc(mean),'tail20':enc(tail)};rows.append(row);lookup[(mode,cal)]=(mean,tail)
                saved[mode]=rows
            comparisons=[]
            for baseline in ['uniform_myopic','uniform_nonempty']:
                support=w.support(baseline);plan=[[(m,Q(1,len(support))) for m in support] for _ in range(T)]
                support_cal,support_trace=w.greedy(T,support,False);global_cal,global_trace=w.greedy(T,support,True)
                for mode in MODES:
                    random_p=w.mixed(plan,mode);random_mean,random_tail=metrics(random_p)
                    global_mean,global_tail=lookup[mode,global_cal];support_mean,support_tail=lookup[mode,support_cal]
                    feasible=[cal for cal in calendars if lookup[mode,cal][0]>=global_mean]
                    best_tail=max(lookup[mode,cal][1] for cal in feasible)
                    best_mean=max(lookup[mode,cal][0] for cal in feasible if lookup[mode,cal][1]==best_tail)
                    risk_cal=min(cal for cal in feasible if lookup[mode,cal]==(best_mean,best_tail))
                    unique=sorted(set(lookup[mode,cal] for cal in calendars),reverse=True);front=[];max_tail=None
                    for mean,tail in unique:
                        if max_tail is None or tail>max_tail:front.append([enc(mean),enc(tail)]);max_tail=tail
                    comparisons.append({'baseline':baseline,'mode':mode,'support_masks':support,'random_distribution':pmf_json(random_p),'random_mean':enc(random_mean),'random_tail20':enc(random_tail),'support_calendar':support_cal,'support_mean':enc(support_mean),'support_tail20':enc(support_tail),'support_trace':support_trace,'global_calendar':global_cal,'global_mean':enc(global_mean),'global_tail20':enc(global_tail),'global_trace':global_trace,'risk_calendar':risk_cal,'risk_mean':enc(best_mean),'risk_tail20':enc(best_tail),'feasible_calendars':len(feasible),'frontier':front})
            record={'id':wid,'weights':v,'revenues':r,'capacities':c,'horizon':T,'calendars':saved,'comparisons':comparisons}
            name=f'world-{wid:03d}.json.gz';digest=write_gzip(out/name,record)
            manifest.append({'id':wid,'file':name,'uncompressed_sha256':digest,'calendars_per_mode':len(calendars)})
            summaries.append({k:record[k] for k in ['id','weights','revenues','capacities','horizon','comparisons']})
            print(json.dumps({'worlds_completed':wid+1,'total_worlds':192,'elapsed_seconds':round(time.monotonic()-started,2)}),flush=True)
        totals=[]
        for mode,base in itertools.product(MODES,['uniform_myopic','uniform_nonempty']):
            rows=[r for w in summaries for r in w['comparisons'] if r['mode']==mode and r['baseline']==base]
            totals.append({'mode':mode,'baseline':base,'comparisons':len(rows),'global_mean_below_random':sum(Q(x['global_mean'])<Q(x['random_mean']) for x in rows),'global_mean_not_lower_tail_lower':sum(Q(x['global_mean'])>=Q(x['random_mean']) and Q(x['global_tail20'])<Q(x['random_tail20']) for x in rows),'global_tail_below_random':sum(Q(x['global_tail20'])<Q(x['random_tail20']) for x in rows),'global_tail_above_random':sum(Q(x['global_tail20'])>Q(x['random_tail20']) for x in rows),'global_tail_ties_random':sum(Q(x['global_tail20'])==Q(x['random_tail20']) for x in rows),'risk_tail_improves_global':sum(Q(x['risk_tail20'])>Q(x['global_tail20']) for x in rows),'global_mean_below_support':sum(Q(x['global_mean'])<Q(x['support_mean']) for x in rows)})
        (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
        (out/'summary.json').write_text(json.dumps({'worlds':len(summaries),'world_calendar_pairs_per_mode':sum(x['calendars_per_mode'] for x in manifest),'totals':totals,'worlds_detail':summaries},indent=2)+'\n')
        (out/'terminal.json').write_text(json.dumps({'state':'completed','worlds':192,'elapsed_seconds':time.monotonic()-started},indent=2)+'\n')
    except BaseException:
        (out/'FIRST_FAILURE.txt').write_text(traceback.format_exc());raise

if __name__=='__main__':main()
