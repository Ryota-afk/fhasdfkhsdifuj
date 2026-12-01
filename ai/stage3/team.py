# 段階2の結果から、メガごとに味方5体（単位）を選ぶ
import json,itertools,random,collections,math
here='/home/claude/work/ai/'
U=json.load(open(here+'megascr/units.json')); M=json.load(open(here+'megascr/megasets.json'))
flat=[(m['mega'],s) for m in M for s in m['sets']]
top=json.load(open(here+'megascr/top20.json'))
R=collections.defaultdict(list)
for l in open(here+'stage3/stage2.jsonl'):
    d=json.loads(l); R[d['set']].append(d)
sp=lambda i:U[i]['set']['species']
out=[]
for t in top:
    s=t['set']; rows=R[s]; W=sum(r['wins'] for r in rows); G=sum(r['games'] for r in rows); mu=W/G
    # 足し算の模型：組の勝率 ≈ mu + u_a + u_b（最小二乗、反復）
    u=collections.defaultdict(float)
    for _ in range(50):
        acc=collections.defaultdict(lambda:[0.0,0])
        for r in rows:
            for x,y in ((r['a'],r['b']),(r['b'],r['a'])):
                acc[x][0]+=r['wins']-r['games']*(mu+u[y]); acc[x][1]+=r['games']
        for x,(a,n) in acc.items(): u[x]=a/n
    m=8; est={}
    for r in rows:
        pr=mu+u[r['a']]+u[r['b']]; est[(r['a'],r['b'])]=est[(r['b'],r['a'])]=(r['wins']+m*pr)/(r['games']+m)
    cand=sorted(u,key=lambda x:-u[x])
    def ok(team):
        return len({U[i]['item'] for i in team})==5 and len({sp(i) for i in team})==5 and all((a,b) in est for a,b in itertools.combinations(team,2))
    def val(team): return sum(est[(a,b)] for a,b in itertools.combinations(team,2))/10
    best=None
    # 上位30単位から5体の組をすべて調べる
    pool=cand[:30]
    for team in itertools.combinations(pool,5):
        if not ok(team): continue
        v=val(team)
        if best is None or v>best[0]: best=(v,team)
    v,team=best
    out.append({'rank':t['rank'],'mega':t['mega'],'set':s,'mu':mu,'team_val':v,'team':list(team),
      'team_desc':[f"{U[i]['jp']}({U[i]['item']}) {u[i]*100:+.1f}" for i in team],
      'top_units':[f"{U[i]['jp']}({U[i]['item']}) {u[i]*100:+.1f}" for i in cand[:8]]})
    print(t['rank'],t['mega'],f"全組平均{mu*100:.1f} 5体の組{v*100:.1f}",' / '.join(out[-1]['team_desc']),flush=True)
json.dump(out,open(here+'stage3/teams.json','w'),ensure_ascii=False,indent=1)
