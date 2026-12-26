"""Builds a stretch of the Quran and checks it. Usage: python3 range.py NAME SURAH:FIRST-LAST [SURAH:FIRST-LAST ...]
Resumable: run it again and it continues. Writes parts/SSS-VVV.json (units) and audio/, and prints a review list when finished."""
import sys,os,subprocess,json,time
from concurrent.futures import ThreadPoolExecutor
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);W=os.environ.get('HIFZ_WORK','/tmp/hifz');L=f'{W}/logs';os.makedirs(L,exist_ok=True);os.makedirs(R+'/parts',exist_ok=True)
want=[(int(x.split(':')[0]),*map(int,x.split(':')[1].split('-'))) for x in sys.argv[2:]]
files=[f'{c:03}/{c:03}{v:03}.mp3' for c,a,b in want for v in range(a,b+1)]
miss=[f for f in files if not os.path.exists(f'{W}/src/{f}')]
if miss:
    if os.path.exists(f'{W}/src/.git/index.lock'): os.remove(f'{W}/src/.git/index.lock')
    print('downloading',len(miss),'recordings',flush=True);subprocess.run(['git','-C',W+'/src','checkout','HEAD','--',*miss],check=True)
J=[(c,s,min(s+19,b)) for c,a,b in want for s in range(a,b+1,20)]
def go(j):
    c,a,b=j;o=f'{R}/parts/{c:03}-{a:03}.json';l=f'{L}/{c:03}-{a:03}'
    if not os.path.exists(o):
        r=subprocess.run([sys.executable,T+'/build_audio.py',str(c),str(a),str(b),o],capture_output=True,text=True);open(l+'.build','w').write(r.stdout)
        if r.returncode: print('FAILED',j,r.stderr[-600:],flush=True);return
    if not os.path.exists(l+'.check'):
        r=subprocess.run([sys.executable,T+'/check.py',o],capture_output=True,text=True)
        if r.returncode: print('FAILED CHECK',j,r.stderr[-600:],flush=True);return
        open(l+'.check','w').write(r.stdout)
    print('done',j,time.strftime('%H:%M'),flush=True)
with ThreadPoolExecutor(os.cpu_count() or 2) as p: list(p.map(go,J))
ok=all(os.path.exists(f'{L}/{c:03}-{a:03}.check') for c,a,b in J)
print('ALL DONE' if ok else 'NOT FINISHED, run again')
if ok:
    print('REVIEW LIST');[print(open(f'{L}/{c:03}-{a:03}.check').read(),end='') for c,a,b in J]
    for c,a,b in J: print(''.join(l for l in open(f'{L}/{c:03}-{a:03}.build') if l.startswith('TEXT')),end='')
