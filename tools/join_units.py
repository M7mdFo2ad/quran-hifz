"""Joins the chunks written by build_audio.py into data/NNN.json. Usage: python3 join_units.py info.json SURAH chunk1.json chunk2.json ..."""
import json,sys,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));c=int(sys.argv[2])
V=json.load(open(sys.argv[1]))['chapters'][c-1]['verses'];units=[u for f in sys.argv[3:] for u in json.load(open(f))]
assert [u['v'] for u in units]==sorted(u['v'] for u in units)
pages=[]
for i,u in enumerate(units):
    pg=V[u['v']-1]['page']
    if pages and pages[-1][0]==pg: pages[-1][2]=i
    else: pages.append([pg,i,i])
json.dump({'pages':pages,'units':units},open(f'{R}/data/{c:03}.json','w'),ensure_ascii=False,separators=(',',':'));print(c,len(units),len(pages))
