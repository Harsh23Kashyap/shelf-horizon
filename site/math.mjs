export function number(q){if(typeof q==='number')return q;const [a,b]=q.split('/').map(Number);return a/b;}
export function distribution(world,calendar,mode){
  let states=new Map([['0,0',1]]);
  for(const mask of calendar){
    const next=new Map();const add=(key,p)=>next.set(key,(next.get(key)||0)+p);
    for(const [key,mass] of states){
      const sold=key.split(',').map(Number);
      const offered=[0,1].filter(i=>(mask&(1<<i))&&(mode==='agnostic'||sold[i]<world.capacities[i]));
      const den=1+offered.reduce((sum,i)=>sum+world.weights[i],0);
      add(key,mass/den);
      for(const i of offered){const copy=[...sold];if(copy[i]<world.capacities[i])copy[i]++;add(copy.join(','),mass*world.weights[i]/den);}
    }states=next;
  }
  const out=new Map();for(const [key,mass] of states){const sold=key.split(',').map(Number);const revenue=sold.reduce((sum,x,i)=>sum+x*world.revenues[i],0);out.set(revenue,(out.get(revenue)||0)+mass);}
  return [...out].sort((a,b)=>a[0]-b[0]);
}
export function metrics(pmf){let mean=0,tail=0,left=.2;for(const [x,p]of pmf){mean+=x*p;const take=Math.min(left,p);tail+=x*take;left=Math.max(0,left-take);}return {mean,tail20:tail/.2};}
