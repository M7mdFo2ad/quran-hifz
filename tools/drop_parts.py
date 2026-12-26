"""Keeps the first KEEP parts of a verse and gives the last of them all the remaining words; deletes the other recordings.
For stray or run-on audio in the source. Usage: python3 drop_parts.py SURAH VERSE KEEP"""
import json,sys,glob,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));c,v,k=map(int,sys.argv[1:])
for f in glob.glob(f'{R}/parts/{c:03}-*.json'):
    D=json.load(open(f));U=[u for u in D if u['v']==v]
    if U:
        U[k-1]['t']=' '.join(u['t'] for u in U[k-1:])
        for u in U[k:]: os.remove(f"{R}/audio/{c:03}/{v:03}-{u['p']}.mp3")
        D=[u for u in D if u['v']!=v or u['p']<=k]
        for u in D:
            if u['v']==v: u['n']=k
        json.dump(D,open(f,'w'),ensure_ascii=False);print([u['t'] for u in D if u['v']==v])
