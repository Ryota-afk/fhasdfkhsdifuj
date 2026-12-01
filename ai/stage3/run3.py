# 段階3：gen3.js で行を作り、pegame で打ち、（3体の組, 相手構築）ごとの勝ち数を書き出す。CPUの数だけ並べて動かす
# 使い方: python3 run3.py <出力ファイル> <gen3.js に渡す引数...>
import json,os,subprocess,sys,time,tempfile
from concurrent.futures import ThreadPoolExecutor
here=os.path.dirname(os.path.abspath(__file__)); ai=os.path.dirname(here)
out=sys.argv[1]; gargs=sys.argv[2:]
PEGAME=os.environ.get('PEGAME',os.path.join(ai,'..','pebench','target','release','pegame'))
NP=int(os.environ.get('NPROC',os.cpu_count() or 2))
T0=time.time()
extra=[]
if gargs[0]=='C' and gargs[-1]=='bare':
    c2=os.path.join(tempfile.gettempdir(),f'cands2_{gargs[1]}.txt'); gargs=gargs+[c2]; extra=[c2]
g=subprocess.run(['node',os.path.join(here,'gen3.js')]+gargs,capture_output=True,text=True,check=True).stdout.split('\n')
info=json.loads(g[0]); meta=info['meta']; lines=[x for x in g[1:] if x.strip()]
env=dict(os.environ,PE_NB='4')
def run(ch):
    r=subprocess.run([PEGAME,os.path.join(ai,'megascr','cands_mega.txt')]+extra,input='\n'.join(ch)+'\n',capture_output=True,text=True,env=env)
    o=r.stdout.strip().split('\n')
    if len(o)!=len(ch): raise RuntimeError(f'pegame の出力が足りない {len(o)}/{len(ch)} {r.stderr[-500:]}')
    return o
parts=[lines[i::NP] for i in range(NP)]
with ThreadPoolExecutor(NP) as ex: res=list(ex.map(run,parts))
outv=[None]*len(lines)
for i in range(NP): outv[i::NP]=res[i]
agg={}
for m,o in zip(meta,outv):
    v=float(o.split(':')[0]); r=0.5 if v==0 else ((1.0 if v>0 else 0.0) if not m['swap'] else (0.0 if v>0 else 1.0))
    x=agg.setdefault((m['trio'],m['rank']),[0.0,0,[]]); x[0]+=r; x[1]+=1; x[2].append([m['kind'],r])
tag=gargs[0]+('-bare' if gargs[-2:-1]==['bare'] else '')
with open(out,'w') as f:
    for (tr,rk),(w,gm,d) in agg.items():
        f.write(json.dumps({'mega':int(gargs[1]),'phase':tag,'trio':tr,'rank':rk,'wins':w,'games':gm,'d':d},ensure_ascii=False)+'\n')
print(f'メガ{gargs[1]} {tag} 組{len(agg)} 試合{len(lines)} {time.time()-T0:.0f}秒 並列{NP}')
