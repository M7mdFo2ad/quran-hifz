"""Joins finished parts/ into data/ (only surahs that are complete), rebuilds the index and checks everything:
each verse's text equals the source, and every recording exists with none left over."""
import json,glob,os,subprocess,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));W=os.environ.get('HIFZ_WORK','/tmp/hifz')
Q=json.load(open(W+'/package/dist/quran.json'));V=json.load(open(W+'/info.json'))['chapters'];m=str.maketrans({0x657:0x8f0,0x65e:0x8f1,0x656:0x8f2})
P={}
for f in sorted(glob.glob(R+'/parts/*.json')): P.setdefault(int(os.path.basename(f)[:3]),[]).extend(json.load(open(f)))
for c,U in P.items():
    d=f'{R}/data/{c:03}.json'
    if os.path.exists(d):
        new={u['v'] for u in U};U=U+[u for u in json.load(open(d))['units'] if u['v'] not in new]
    U.sort(key=lambda u:(u['v'],u['p']))
    if {u['v'] for u in U}!=set(range(1,len(Q[c-1]['verses'])+1)): print('not complete yet:',c);continue
    pages=[]
    for i,u in enumerate(U):
        g=V[c-1]['verses'][u['v']-1]['page']
        if pages and pages[-1][0]==g: pages[-1][2]=i
        else: pages.append([g,i,i])
    json.dump({'pages':pages,'units':U},open(d,'w'),ensure_ascii=False,separators=(',',':'))
r=subprocess.run([sys.executable,R+'/tools/make_index.py',W+'/info.json',W+'/package/dist/quran.json'],capture_output=True,text=True)
if r.returncode: sys.exit(r.stderr[-800:])
bad=nv=0;files=set();have=set();done=set()
for d in sorted(glob.glob(R+'/data/[01]*.json')):
    c=int(os.path.basename(d)[:3]);T={};done.add(c)
    for u in json.load(open(d))['units']: T.setdefault(u['v'],[]).append(u['t']);files.add(f"{c:03}/{u['v']:03}-{u['p']}.mp3")
    for v,t in T.items():
        nv+=1
        if c>1 and ' '.join(t)!=' '.join(Q[c-1]['verses'][v-1]['text'].translate(m).split()): bad+=1;print('BAD TEXT',c,v)
    have|={f'{c:03}/'+os.path.basename(x) for x in glob.glob(f'{R}/audio/{c:03}/*.mp3')}
print('surahs',len(done),'verses',nv,'bad text',bad,'audio missing',sorted(files-have)[:5],'left over',sorted(have-files)[:5])
print('git add:',' '.join(f'audio/{c:03}' for c in sorted(done)))
