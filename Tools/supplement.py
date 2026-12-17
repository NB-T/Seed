#!/usr/bin/python3
"""Get six alternative vocalized Rambam readings for private study and a few translation witnesses."""
import json, sys, time
from pathlib import Path
from urllib.request import Request, urlopen
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
root=here.parent
sys.path.insert(0,str(root))
import fetch
from Tools.order import slug, NAMES
dest=root/'Sources'/'Mishneh_Torah'/'Mechon_Mamre'
dest.mkdir(parents=True,exist_ok=True)
pages={'0000':'Introduction','0001':'Positive commandments','0002':'Negative commandments',
       '0003':'Division of the books','2700':'Order of prayer','3509':'Passover Haggadah'}
for code,label in pages.items():
    out=dest/(slug(label)+'.html')
    url='https://mechon-mamre.org/i/'+code+'n.htm'
    if out.exists():continue
    try:
        with urlopen(Request(url,headers={'User-Agent':'Private study library/1.0'}),timeout=25) as f:
            data=f.read()
        if data.decode('utf8','ignore').count(chr(0x05b0))<10:
            raise ValueError('No substantial vocalized UTF-8 text found')
        fetch.save(out,data)
        print('Saved',label,flush=True)
    except (OSError,ValueError) as ex:print(label,ex)
    time.sleep(1)
index=root/'books.json'
if not index.is_file():index=here/'books.json'
records=[]
for b in json.loads(index.read_bytes())['books']:
    work=fetch.classify(b)
    v=b['versionTitle']
    if b['language']!='English':continue
    if work=='Tanakh' and v=='Tanakh The Holy Scriptures, published by JPS':
        label='JPS 1985'
    elif work=='Mishneh-Torah' and b['title'].split(', ',1)[1] in ('Rest on a Holiday','Leavened and Unleavened Bread','The Order of Prayer','Repentance','Overview of Mishneh Torah Contents','Torah Study') and v.startswith(('Sefaria Community','Sefaria Edition. Translated by R. Francis','The Mishneh Torah by Maimonides. trans. by Moses Hyamson')):
        label='Hyamson' if 'Hyamson' in v else 'Nataf' if 'Nataf' in v else 'Sefaria Community'
    else:continue
    b['versionTitle']='merged'
    r=fetch.select(b)
    if not r:continue
    r['version']=v
    title=r['title'].replace('Mishneh Torah, ','')
    r["file"]=f"Sources/{slug(NAMES[work])}/Additional_English/{slug(title)}_{slug(label)}.json"
    records.append(r)
issues=[]
for r in records:
    err=fetch.one(r)
    if err:issues.append(err)
fetch.save(here/'supplement.json',json.dumps(records,ensure_ascii=False,indent=1).encode())
print(len(records)-len(issues),'additional translation files saved.',len(issues),'errors.')
