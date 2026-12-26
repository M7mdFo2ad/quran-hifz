"""Rewrites data/index.json from the surahs already built. Add a surah's juz and name here before running."""
import json,os
G=[('الجزء الأول',[(1,'الفاتحة')]),('الجزء الخامس والعشرون',[(41,'فصلت'),(42,'الشورى'),(43,'الزخرف'),(44,'الدخان'),(45,'الجاثية')])]
FULL={1:7,41:54,42:53,43:89,44:59,45:37}
ar=lambda n:str(n).translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'))
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));J=[]
for name,l in G:
    o=[]
    for no,nm in l:
        U=json.load(open(f'{R}/data/{no:03}.json'))['units'];vs=sorted({u['v'] for u in U})
        assert vs==list(range(vs[0],vs[-1]+1))
        for u in U: assert os.path.getsize(f"{R}/audio/{no:03}/{u['v']:03}-{u['p']}.mp3")>5000 and u['t']
        e={'no':no,'name':nm,'verses':len(vs),'units':len(U)}
        if len(vs)<FULL[no]: e['part']=f'من آية {ar(vs[0])} لـ {ar(vs[-1])}'
        o.append(e)
    J.append({'name':name,'suras':o})
json.dump(J,open(f'{R}/data/index.json','w'),ensure_ascii=False,indent=1);print(J)
