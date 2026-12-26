"""Moves the end of a part by whole words. Usage: python3 fix_cut.py SURAH VERSE PART WORDS  (+2 takes two words from the next part, -1 gives one back)"""
import json,sys,glob,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));c,v,p,k=map(int,sys.argv[1:])
for f in glob.glob(f'{R}/parts/{c:03}-*.json'):
    D=json.load(open(f));U=[u for u in D if u['v']==v]
    if U:
        a,b=U[p-1],U[p];W=(a['t']+' '+b['t']).split(' ');n=len(a['t'].split(' '))+k;assert 0<n<len(W)
        a['t'],b['t']=' '.join(W[:n]),' '.join(W[n:]);json.dump(D,open(f,'w'),ensure_ascii=False);print(a['t'],'‖',b['t'])
