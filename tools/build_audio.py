"""Builds data/NNN.json and audio/NNN/VVV-P.mp3 for the site from the verse-by-verse recordings.
Usage: python3 build_audio.py SURAH FIRST LAST [UNITS_FILE]
With UNITS_FILE only the units are written there, so a long surah can be built in chunks and joined by join_units.py.
Long verses are split where the sheikh pauses; the words of each part are found by speech recognition."""
from common import *
c,a,b=map(int,sys.argv[1:4])
info=json.load(open(WORK+'/info.json'))['chapters'][c-1]
Q=json.load(open(WORK+'/package/dist/quran.json'))[c-1]
m=str.maketrans({0x657:0x8f0,0x65e:0x8f1,0x656:0x8f2})
text=[' '.join(v['text'].translate(m).split()) for v in Q['verses']]
ref=[x['text'] for x in json.load(open(WORK+'/uthmani.json'))['quran'] if x['chapter']==c]
S=lambda s:''.join(sorted(unicodedata.normalize('NFD',s).replace(' ','').replace('ـ','').replace('\u200f','')))
for i,(x,y) in enumerate(zip(text,ref)):
    if S(x)!=S(y): print('TEXT',c,i+1,x,'##',y,flush=True)
os.makedirs(f'{OUT}/audio/{c:03}',exist_ok=True)
units=[]
for v in range(a,b+1):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{SRC}/{c:03}/{c:03}{v:03}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
    w=SR//50;N=len(x)//w;db=20*np.log10(np.sqrt((x[:N*w].reshape(N,w)**2).mean(1))+1e-9)
    loud=np.flatnonzero(db>-42);runs=[];s=p=loud[0]
    for k in loud[1:]:
        if k-p>70: runs.append((s,p));s=k
        p=k
    runs.append((s,p));runs=[r for r in runs if r[1]-r[0]>=10]
    clips=[]
    for s,e in runs:
        y=x[max(0,s*w-SR//8):min(len(x),e*w+SR*2//5)].copy();f=SR//10
        y[:f//4]*=np.linspace(0,1,f//4);y[-f:]*=np.linspace(1,0,f);clips.append(y)
    total=sum(map(len,clips))/SR;parts=[]
    for y in clips:
        if parts and (total<=18 or (len(parts[-1])+len(y))/SR<=MAX): parts[-1]=np.concatenate([parts[-1],np.zeros(SR//2,np.float32),y])
        else: parts.append(y)
    W=text[v-1].split(' ');H=[asr(y) for y in parts];K=len(parts)
    cuts,fit=cut(H,W)
    for j in range(K):
        t=' '.join(W[cuts[j]:cuts[j+1]]);q=fit[j]
        fn=f'{OUT}/audio/{c:03}/{v:03}-{j+1}.mp3'
        subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','40k',fn],input=parts[j].tobytes())
        units.append({'v':v,'p':j+1,'n':K,'t':t})
        if K>1 or q<.75: print(f'{c}:{v} {j+1}/{K} {len(parts[j])/SR:.1f}s sim={q:.2f}{"  <<CHECK" if q<.75 else ""} {t}',flush=True)
if len(sys.argv)>4: json.dump(units,open(sys.argv[4],'w'),ensure_ascii=False);print('DONE chunk',c,a,b);sys.exit()
pages=[]
for i,u in enumerate(units):
    pg=info['verses'][u['v']-1]['page']
    if pages and pages[-1][0]==pg: pages[-1][2]=i
    else: pages.append([pg,i,i])
json.dump({'pages':pages,'units':units},open(f'{OUT}/data/{c:03}.json','w'),ensure_ascii=False,separators=(',',':'))
print('DONE',c,len(units),'units',pages,flush=True)
