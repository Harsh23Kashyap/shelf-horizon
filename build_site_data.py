"""Lossless unique-point projection; all exact raw calendars stay in results/."""
from collections import defaultdict
import gzip
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent

def project():
    summary=json.loads((ROOT/'results/summary.json').read_text());worlds=[]
    for w in summary['worlds_detail']:
        full=json.loads(gzip.decompress((ROOT/f'results/world-{w["id"]:03d}.json.gz').read_bytes()))
        obj={k:w[k] for k in ['id','weights','revenues','capacities','horizon']};obj['cloud']={};obj['comparisons']=[]
        for mode,rows in full['calendars'].items():
            cloud=defaultdict(list)
            for row in rows:cloud[(row['mean'],row['tail20'])].append(row['calendar'])
            obj['cloud'][mode]=[{'mean':m,'tail20':t,'count':len(cals),'calendar':min(cals)} for (m,t),cals in cloud.items()]
            assert sum(p['count'] for p in obj['cloud'][mode])==4**w['horizon']
        for row in w['comparisons']:
            clean={k:v for k,v in row.items() if not k.endswith('_trace')}
            lookup={tuple(r['calendar']):r['distribution'] for r in full['calendars'][row['mode']]}
            for arm in ['support','global','risk']:clean[arm+'_distribution']=lookup[tuple(row[arm+'_calendar'])]
            obj['comparisons'].append(clean)
        worlds.append(obj)
    data={'worlds':worlds,'totals':summary['totals'],'description':'All unique exact mean/tail points, with calendar multiplicities and representative calendar; all selected distributions. Full raw calendar ledger remains in repository.'}
    return (json.dumps(data,separators=(',',':'))+'\n').encode()

if __name__=='__main__':
    body=project();target=ROOT/'site/study.json'
    if '--check' in sys.argv:assert body==target.read_bytes();print('PASS: all unique exact points, multiplicities and selected PMFs match original census.')
    else:target.write_bytes(body)
