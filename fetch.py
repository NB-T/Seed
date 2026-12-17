#!/usr/bin/env python3
"""Fetch only selected public Sefaria source files. Caches each version separately."""
from pathlib import Path
import concurrent.futures, json, os, re, sys, time
from urllib.parse import quote, unquote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
INDEX = 'https://raw.githubusercontent.com/Sefaria/Sefaria-Export/master/books.json'
BASE = 'https://storage.googleapis.com/sefaria-export/json/'
TANAKH = """Genesis|Exodus|Leviticus|Numbers|Deuteronomy|Joshua|Judges|I Samuel|II Samuel|I Kings|II Kings|Isaiah|Jeremiah|Ezekiel|Hosea|Joel|Amos|Obadiah|Jonah|Micah|Nahum|Habakkuk|Zephaniah|Haggai|Zechariah|Malachi|Psalms|Proverbs|Job|Song of Songs|Ruth|Lamentations|Ecclesiastes|Esther|Daniel|Ezra|Nehemiah|I Chronicles|II Chronicles""".split('|')
SHAS = """Berakhot|Shabbat|Eruvin|Pesachim|Yoma|Sukkah|Beitzah|Rosh Hashanah|Taanit|Megillah|Moed Katan|Chagigah|Yevamot|Ketubot|Nedarim|Nazir|Sotah|Gittin|Kiddushin|Bava Kamma|Bava Metzia|Bava Batra|Sanhedrin|Makkot|Shevuot|Avodah Zarah|Horayot|Zevachim|Menachot|Chullin|Bekhorot|Arakhin|Temurah|Keritot|Meilah|Tamid|Niddah""".split('|')
SA = ['Shulchan Arukh, '+s for s in ['Orach Chayim',"Yoreh De'ah",'Even HaEzer','Choshen Mishpat']]

def classify(b):
    t=b['title']
    c=b.get('categories') or []
    if t in TANAKH and 'Tanakh' in c: return 'Tanakh'
    if (t.startswith('Mishnah ') or t=='Pirkei Avot') and 'Mishnah' in c and 'Commentary' not in c: return 'Mishnah'
    if t in SHAS and 'Bavli' in c: return 'Bavli'
    if t.startswith('Mishneh Torah, ') and 'Commentary' not in c: return 'Mishneh-Torah'
    if t in SA: return 'Shulchan-Arukh'

# Named alternatives are retained separately. Do not silently conflate editions.
WANT={
    'Tanakh':(r'miqra according|mi[kq]ra.*masor|westminster leningrad|unicode.xml leningrad|^tanach with ta',r'1917|jps.*1985|jps.*2023|1985.*jps'),
    'Mishnah':(r'kauf+man|gemara.*vocali|torat emet|kehati|vocalized mishnah',r'kulp|william davidson|bartenura.*translation'),
    'Bavli':(r'vocali[sz]ed aramaic|dicta.*ni[kq]|william davidson edition - aramaic$',r'william davidson.*english|steinsaltz.*english'),
    'Mishneh-Torah':(r'torat emet|wikisource|vocali[sz]ed|makbili|mamre',r'touger'),
    'Shulchan-Arukh':(r'.',r'.')
}

def select(b):
    group=classify(b)
    if not group or not b.get('json_url'):return
    lang={'he':'he','hebrew':'he','en':'en','english':'en'}.get(b.get('language','').lower())
    if not lang:return
    version=b['versionTitle']
    if lang=='en' and re.search(r'\[(?!en\])[a-z]{2,3}\]$',version,re.I):return
    if version.lower()!='merged' and not re.search(WANT[group][int(lang=='en')],version,re.I):return
    link=b['json_url']
    if not link.startswith(BASE):return
    url=BASE+quote(unquote(link[len(BASE):]),safe='/')
    from Tools.order import sourcepath
    return dict(work=group,title=b['title'],lang=lang,version=version,url=url,file=sourcepath(group,b['title'],lang,version))

def save(path,data):
    path.parent.mkdir(exist_ok=True,parents=True)
    part=path.with_suffix('.part')
    part.write_bytes(data)
    os.replace(part,path)

def fetch(url,p,index=False):
    if p.is_file():
        return
    for attempt in range(4):
        try:
            req=Request(url,headers={'User-Agent':'Personal-public-text-library/1.0'})
            with urlopen(req,timeout=70) as response:
                data=response.read()
            obj=json.loads(data)
            if not isinstance(obj,dict) or ('books' if index else 'text') not in obj:
                raise ValueError('Unexpected JSON structure')
            save(p,data)
            return
        except (OSError,ValueError) as err:
            if attempt==3 or getattr(err,'code',0) in (403,404): raise
            time.sleep(1.5**attempt)

def one(b):
    try:
        fetch(b['url'],ROOT/b['file'])
    except (OSError,ValueError) as exc:return dict(b,error=str(exc))

def main():
    p=ROOT/'Tools/books.json'
    print('Loading Sefaria public export index...',flush=True)
    try: fetch(INDEX,p,True)
    except (OSError,ValueError) as e: sys.exit(f'Index unavailable: {e}')
    rows=[r for b in json.loads(p.read_bytes())['books'] if (r:=select(b))]
    rows=list({b['url']:b for b in rows}.values())
    if not rows:sys.exit('No matching public editions in the index. Check the export schema.')
    save(ROOT/'Tools/selection.json',json.dumps(rows,ensure_ascii=False,indent=1).encode())
    for key in WANT:
        print(key,len({r['title'] for r in rows if r['work']==key}), 'titles',flush=True)
    if '--list' in sys.argv:return
    issues=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        for i,err in enumerate(pool.map(one,rows),1):
            if err:issues.append(err)
            if i%50==0 or i==len(rows):print(f'{i}/{len(rows)} files checked, {len(issues)} errors',flush=True)
    save(ROOT/'Tools/download-errors.json',json.dumps(issues,ensure_ascii=False,indent=2).encode())
    if issues:print('Re-run to retry missing files. See Tools/download-errors.json.')
    print('Public source files in',ROOT/'Sources')

if __name__=='__main__':main()
