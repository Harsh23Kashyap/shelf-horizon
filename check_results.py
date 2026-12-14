"""Independent input census, marginal means, tail identity and purchase-path oracle."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
import gzip
import hashlib
import itertools
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def unpack(items):
    d={int(x):F(p) for x,p in items}
    assert len(d)==len(items) and all(p>0 for p in d.values()) and sum(d.values())==1
    return d


def tail(p):
    alpha=F(1,5);cum=F(0)
    for x in sorted(p):
        cum+=p[x]
        if cum>=alpha:
            return x-sum((x-y)*q for y,q in p.items() if y<x)/alpha
    raise AssertionError('No quantile boundary')


@lru_cache(None)
def capped_mean(probabilities,capacity):
    # Distribution of total attempted demand, then cap at the end.
    coeff=[F(1)]
    for prob in probabilities:
        nxt=[F(0)]*(len(coeff)+1)
        for k,p in enumerate(coeff):nxt[k]+=p*(1-prob);nxt[k+1]+=p*prob
        coeff=nxt
    return sum(min(k,capacity)*p for k,p in enumerate(coeff))


def marginal_mean(w,plan):
    total=F(0)
    for i in range(2):
        ps=[]
        for mix in plan:
            ps.append(sum(weight*F(w['weights'][i],1+sum(w['weights'][j] for j in range(2) if mask&(1<<j))) for mask,weight in mix if mask&(1<<i)))
        total+=w['revenues'][i]*capped_mean(tuple(ps),w['capacities'][i])
    return total


def path_distribution(w,plan,mode):
    result=defaultdict(F)
    def visit(t,remaining,earned,mass):
        if t==len(plan):result[earned]+=mass;return
        probabilities=[F(0),F(0),F(0)] # no sale, product0, product1
        for mask,weight in plan[t]:
            offered=[i for i in range(2) if mask&(1<<i) and (mode=='agnostic' or remaining[i]>0)]
            denominator=1+sum(w['weights'][i] for i in offered)
            probabilities[0]+=weight/F(denominator)
            for i in offered:
                probability=weight*F(w['weights'][i],denominator)
                probabilities[1+i if remaining[i]>0 else 0]+=probability
        assert sum(probabilities)==1
        for outcome,prob in enumerate(probabilities):
            if not prob:continue
            inventory=list(remaining);revenue=earned
            if outcome:inventory[outcome-1]-=1;revenue+=w['revenues'][outcome-1]
            visit(t+1,tuple(inventory),revenue,mass*prob)
    visit(0,tuple(w['capacities']),0,F(1))
    return dict(result)


def independent_support(w,name):
    if name=='uniform_nonempty':return [1,2,3]
    order=sorted(range(2),key=lambda i:(-w['revenues'][i],i));prefixes=[1<<order[0],3]
    value=[]
    for mask in prefixes:
        value.append(sum(F(w['revenues'][i]*w['weights'][i],1+sum(w['weights'][j] for j in range(2) if mask&(1<<j))) for i in range(2) if mask&(1<<i)))
    return prefixes[:1+value.index(max(value))]


def main():
    out=ROOT/'results';assert not (out/'FIRST_FAILURE.txt').exists()
    terminal=json.loads((out/'terminal.json').read_text());assert terminal['state']=='completed' and terminal['worlds']==192
    manifest=json.loads((out/'manifest.json').read_text());summary=json.loads((out/'summary.json').read_text())
    cohort=list(itertools.product([(1,1),(1,3),(3,1),(3,3)],[(1,2),(2,1),(1,5),(5,1)],[(1,1),(1,2),(2,1),(2,2)],[3,4,5]))
    assert len(manifest)==len(summary['worlds_detail'])==192
    counts={'worlds':0,'calendar_rows_both_modes':0,'independent_marginal_means':0,'independent_endpoint_distributions':0,'coordinate_candidate_means':0}
    for wid,(v,r,c,T) in enumerate(cohort):
        item=manifest[wid];assert item['id']==wid and item['calendars_per_mode']==4**T
        raw=gzip.decompress((out/item['file']).read_bytes());assert hashlib.sha256(raw).hexdigest()==item['uncompressed_sha256'];w=json.loads(raw)
        assert (w['id'],tuple(w['weights']),tuple(w['revenues']),tuple(w['capacities']),w['horizon'])==(wid,v,r,c,T)
        assert {k:w[k] for k in summary['worlds_detail'][wid]}==summary['worlds_detail'][wid]
        expected=list(itertools.product(range(4),repeat=T));lookup={};pmfs={}
        for mode in ['agnostic','aware']:
            rows=w['calendars'][mode];assert [tuple(row['calendar']) for row in rows]==expected
            for row in rows:
                cal=tuple(row['calendar']);p=unpack(row['distribution']);mean=sum(x*y for x,y in p.items());lower=tail(p)
                assert F(row['mean'])==mean and F(row['tail20'])==lower
                assert all(0<=x<=sum(r[i]*c[i] for i in range(2)) for x in p)
                lookup[mode,cal]=(mean,lower);pmfs[mode,cal]=p
                if mode=='agnostic':
                    assert marginal_mean(w,[[(m,F(1))] for m in cal])==mean
                    counts['independent_marginal_means']+=1
                counts['calendar_rows_both_modes']+=1
        assert len(w['comparisons'])==4
        for row in w['comparisons']:
            mode=row['mode'];support=independent_support(w,row['baseline']);assert support==row['support_masks']
            plan=[[(m,F(1,len(support))) for m in support] for _ in range(T)]
            p=path_distribution(w,plan,mode);assert p==unpack(row['random_distribution']);counts['independent_endpoint_distributions']+=1
            assert F(row['random_mean'])==sum(x*y for x,y in p.items()) and F(row['random_tail20'])==tail(p)
            for arm in ['support','global']:
                candidate_masks=range(4) if arm=='global' else sorted(support);trace=row[arm+'_trace'];assert len(trace)==T
                before_plan=list(plan)
                for t,step in enumerate(trace):
                    assert step['period']==t and F(step['before'])==marginal_mean(w,before_plan)
                    values=[]
                    for mask in candidate_masks:
                        new=list(before_plan);new[t]=[(mask,F(1))];values.append((mask,marginal_mean(w,new)));counts['coordinate_candidate_means']+=1
                    assert [[m,str(q.numerator)+'/'+str(q.denominator)] for m,q in values]==step['candidates']
                    best=max(q for m,q in values);chosen=min(m for m,q in values if q==best)
                    assert step['mask']==chosen and F(step['after'])==best and best>=F(step['before'])
                    before_plan[t]=[(chosen,F(1))]
                assert tuple(x[0][0] for x in before_plan)==tuple(row[arm+'_calendar'])
            global_point=lookup[mode,tuple(row['global_calendar'])]
            feasible=[cal for cal in expected if lookup[mode,cal][0]>=global_point[0]];assert len(feasible)==row['feasible_calendars']
            chosen=min(feasible,key=lambda cal:(-lookup[mode,cal][1],-lookup[mode,cal][0],cal));assert list(chosen)==row['risk_calendar']
            points=set(lookup[mode,cal] for cal in expected)
            nondominated={point for point in points if not any(other[0]>=point[0] and other[1]>=point[1] and other!=point for other in points)}
            assert set((F(a),F(b)) for a,b in row['frontier'])==nondominated
            for arm in ['support','global','risk']:
                cal=tuple(row[arm+'_calendar']);p=path_distribution(w,[[(m,F(1))] for m in cal],mode);assert p==pmfs[mode,cal];counts['independent_endpoint_distributions']+=1
                mean,lower=lookup[mode,cal];assert mean==F(row[arm+'_mean']) and lower==F(row[arm+'_tail20'])
        counts['worlds']+=1
        if (wid+1)%24==0:print(json.dumps({'worlds_independently_checked':wid+1}),flush=True)
    assert counts['calendar_rows_both_modes']==172032 and counts['independent_marginal_means']==86016
    assert summary['worlds']==192 and summary['world_calendar_pairs_per_mode']==86016
    for total in summary['totals']:
        rows=[r for w in summary['worlds_detail'] for r in w['comparisons'] if r['mode']==total['mode'] and r['baseline']==total['baseline']];assert len(rows)==total['comparisons']==192
        checks={'global_mean_below_random':lambda x:F(x['global_mean'])<F(x['random_mean']), 'global_mean_not_lower_tail_lower':lambda x:F(x['global_mean'])>=F(x['random_mean']) and F(x['global_tail20'])<F(x['random_tail20']), 'global_tail_below_random':lambda x:F(x['global_tail20'])<F(x['random_tail20']), 'global_tail_above_random':lambda x:F(x['global_tail20'])>F(x['random_tail20']), 'global_tail_ties_random':lambda x:F(x['global_tail20'])==F(x['random_tail20']), 'risk_tail_improves_global':lambda x:F(x['risk_tail20'])>F(x['global_tail20']), 'global_mean_below_support':lambda x:F(x['global_mean'])<F(x['support_mean'])}
        for key,fn in checks.items():assert total[key]==sum(fn(row) for row in rows)
    print(json.dumps({'state':'passed','checks':counts},indent=2))

if __name__=='__main__':main()
