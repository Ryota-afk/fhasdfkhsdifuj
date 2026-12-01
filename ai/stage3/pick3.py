# 段階3の選出決め
#   python3 pick3.py A <結果フォルダ> <出力フォルダ>  … 下調べの結果から、相手構築ごとに上位3つの組を候補にする（cand_<メガ>.json）
#   python3 pick3.py B <結果フォルダ> <出力フォルダ>  … 下調べ＋追加の結果から、相手構築ごとに1つの組を選ぶ（pick_<メガ>.json）
# 勝率の見積もり：(勝ち + m×その組の全相手での勝率) / (試合 + m)。試合が少ない組の見積もりを、その組の平均に寄せる
import json,os,sys,glob,collections
mode,src,dst=sys.argv[1:4]; os.makedirs(dst,exist_ok=True); m=2.0
R=collections.defaultdict(lambda:collections.defaultdict(lambda:[0.0,0]))
for f in glob.glob(os.path.join(src,'*.jsonl')):
    for l in open(f):
        d=json.loads(l)
        if d['phase'] not in ('A','B'): continue
        x=R[d['mega']][(d['trio'],d['rank'])]; x[0]+=d['wins']; x[1]+=d['games']
for mg,tab in R.items():
    tm=collections.defaultdict(lambda:[0.0,0])
    for (tr,rk),(w,g) in tab.items(): tm[tr][0]+=w; tm[tr][1]+=g
    mean={tr:w/g for tr,(w,g) in tm.items()}
    by=collections.defaultdict(list)
    for (tr,rk),(w,g) in tab.items(): by[rk].append(((w+m*mean[tr])/(g+m),tr))
    if mode=='A':
        out={rk:[tr for _,tr in sorted(v,reverse=True)[:3]] for rk,v in by.items()}
        json.dump(out,open(os.path.join(dst,f'cand_{mg}.json'),'w'))
    else:
        # 追加で打った上位3つの組の中から選ぶ
        cf=os.path.join(dst,f'cand_{mg}.json'); C={int(k):v for k,v in json.load(open(cf)).items()} if os.path.exists(cf) else {}
        out={rk:max([x for x in v if not C.get(rk) or x[1] in C[rk]])[1] for rk,v in by.items()}
        json.dump(out,open(os.path.join(dst,f'pick_{mg}.json'),'w'))
    print(mg,mode,len(out),'相手構築')
