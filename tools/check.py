"""Second, independent reading of a parts file. Prints only what needs a look.
CUT  = the two new readings disagree with where a long verse was cut (ends = what is heard in the last seconds of the part, next = start of the following part)
WEAK = the clip does not sound like its text, or sounds more like another verse"""
from common import *
P=sys.argv[1];c=int(os.path.basename(P)[:3]);U=json.load(open(P));i=0
rank=[(u['v'],u['p'],n(u['t'])) for u in U]
while i<len(U):
    K=U[i]['n'];v=U[i]['v'];G=U[i:i+K];i+=K
    H=[[n(heard(clip(c,v,j+1),pad)) for j in range(K)] for pad in((6000,14000) if K>1 else (8000,))]
    old=[0]
    for u in G: old.append(old[-1]+len(u['t'].split(' ')))
    W=[w for u in G for w in u['t'].split(' ')]
    if K>1:
        new=[cut(h,W)[0] for h in H]
        for j in range(1,K):
            d=[x[j]-old[j] for x in new]
            if any(d):
                print(f"CUT {c}:{v} after part {j}/{K} now: …{' '.join(W[max(0,old[j]-4):old[j]])} ‖ {' '.join(W[old[j]:old[j]+4])}… suggested move A{d[0]:+} B{d[1]:+} | ends: {heard(clip(c,v,j),8000,3)} / {heard(clip(c,v,j),8000,5)} | next: {heard(clip(c,v,j+1))[:60]}",flush=True)
    for j,u in enumerate(G):
        t=n(' '.join(W[max(0,old[j]-6):old[j+1]]));own=n(u['t'])
        best=max(max(sim(h[j],own),sim(h[j],t),max(sim(h[j],n(' '.join(W[max(0,old[j]-k):old[j+1]]))) for k in range(0,7))) for h in H)
        if best<.72:
            o=max((sim(H[0][j],x[2]),x[0],x[1]) for x in rank)
            print(f"WEAK {c}:{v} part {j+1}/{K} match {best:.2f}, closest {o[1]}.{o[2]} {o[0]:.2f} | text: {u['t']} | heard: {heard(clip(c,v,j+1))[:160]}",flush=True)
