# 段階3の点数：メガごとに 環境メタ（本番の勝率）・型バレ（相手が型を知っているときの勝率）・基本選出（メガを選んだ割合）
# 合計 = 環境メタ×0.5 + 型バレ×0.25 + 基本選出×0.25（どれも 0〜100%）
# 使い方: python3 score3.py <結果フォルダ> <選出フォルダ> <出力md>
import json,os,sys,glob,collections,math
src,pk,outp=sys.argv[1:4]
here=os.path.dirname(os.path.abspath(__file__))
TEAMS=json.load(open(os.path.join(here,'teams.json')))
TRIOS=[(a,b,c) for a in range(6) for b in range(a+1,6) for c in range(b+1,6)]
W=collections.defaultdict(lambda:[0.0,0])
for f in glob.glob(os.path.join(src,'*.jsonl')):
    for l in open(f):
        d=json.loads(l)
        if d['phase'] in ('C','C-bare'): x=W[(d['mega'],d['phase'])]; x[0]+=d['wins']; x[1]+=d['games']
rows=[]
for mg,tm in enumerate(TEAMS):
    pf=os.path.join(pk,f'pick_{mg}.json')
    if not os.path.exists(pf) or (mg,'C') not in W: continue
    P=json.load(open(pf)); sel=sum(1 for v in P.values() if 0 in TRIOS[v])/len(P)
    w,g=W[(mg,'C')]; wb,gb=W.get((mg,'C-bare'),[0,0])
    meta=w/g; bare=wb/gb if gb else float('nan')
    tot=0.5*meta+0.25*bare+0.25*sel
    rows.append((tot,tm['mega'],meta,math.sqrt(meta*(1-meta)/g),bare,sel,g,gb,tm['team_desc']))
rows.sort(key=lambda r:-r[0])
L=['| 順位 | メガ | 合計 | 環境メタ（勝率） | 型バレ（勝率） | 基本選出（メガを選んだ割合） | 試合数 |','|---|---|---|---|---|---|---|']
for i,r in enumerate(rows,1):
    L.append(f'| {i} | {r[1]} | {r[0]*100:.1f} | {r[2]*100:.1f}（±{r[3]*100:.1f}） | {r[4]*100:.1f} | {r[5]*100:.1f} | {r[6]}+{r[7]} |')
L.append(''); L+= [f'- {r[1]}：'+' / '.join(r[8]) for r in rows]
open(outp,'w').write('\n'.join(L)+'\n'); print('\n'.join(L))
