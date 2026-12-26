"""Rewrites data/index.json from every surah built in data/. Usage: python3 make_index.py info.json quran.json
(info.json from fawazahmed0/quran-api, quran.json from the quran-json package)"""
import json,os,sys
I=json.load(open(sys.argv[1]))['chapters'];Q=json.load(open(sys.argv[2]))
ar=lambda n:str(n).translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'))
ORD='الأول الثاني الثالث الرابع الخامس السادس السابع الثامن التاسع العاشر'.split()
def name(j):
    if j<=10: return 'الجزء '+ORD[j-1]
    if j in(20,30): return 'الجزء '+{20:'العشرون',30:'الثلاثون'}[j]
    one='الحادي' if j%10==1 else ORD[j%10-1]
    return 'الجزء '+one+(' عشر' if j<20 else ' والعشرون')
NAMES={76:'الإنسان',78:'النبأ',82:'الانفطار',84:'الانشقاق'}   # usual spelling where the source differs
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));J={}
for no in range(1,115):
    f=f'{R}/data/{no:03}.json'
    if not os.path.exists(f): continue
    D=json.load(open(f));U=D['units'];vs=sorted({u['v'] for u in U});V=I[no-1]['verses']
    assert vs==list(range(vs[0],vs[-1]+1)),no
    for v in vs:
        ps=[u for u in U if u['v']==v];assert [u['p'] for u in ps]==list(range(1,ps[0]['n']+1)),(no,v)
        assert ' '.join(u['t'] for u in ps).replace(' ','')!=''
    for u in U: assert u['t'] and os.path.getsize(f"{R}/audio/{no:03}/{u['v']:03}-{u['p']}.mp3")>4000,(no,u)
    for j in sorted({V[v-1]['juz'] for v in vs}):
        x=[v for v in vs if V[v-1]['juz']==j]
        e={'no':no,'name':NAMES.get(no,Q[no-1]['name']),'verses':len(x),'units':sum(x[0]<=u['v']<=x[-1] for u in U)}
        if len(x)<len(V):      # a part of a surah: its verses and its pages
            e['part']=f'من آية {ar(x[0])} لـ {ar(x[-1])}';e['v']=[x[0],x[-1]]
            e['p']=[next(k for k,p in enumerate(D['pages']) if U[p[2]]['v']>=x[0]),max(k for k,p in enumerate(D['pages']) if U[p[1]]['v']<=x[-1])]
        J.setdefault(j,[]).append(e)
out=[{'juz':j,'name':name(j),'suras':s} for j,s in sorted(J.items())]
json.dump(out,open(f'{R}/data/index.json','w'),ensure_ascii=False,indent=1)
print({o['juz']:(o['name'],[(s['no'],s['name'],s['units'],s.get('part'),s.get('page')) for s in o['suras']]) for o in out})
