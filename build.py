#!/usr/bin/env python3
"""Make offline, attributed reading copies, coverage reports and measured ZIPs."""
import csv, hashlib, html, json, re, unicodedata, zipfile
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path
from Tools.order import BOOKS, NAMES, slug

ROOT = Path(__file__).resolve().parent
REPORT = ROOT/'Reports'
MM = ROOT/'Sources/Mishneh_Torah/Mechon_Mamre'
MT, SA = 'Mishneh-Torah', 'Shulchan-Arukh'
PAGES = dict(Introduction='0000', Positive_commandments='0001', Negative_commandments='0002',
             Division_of_the_books='0003', Order_of_prayer='2700', Passover_Haggadah='3509')
POINTS = re.compile('[\u05b0-\u05bc\u05bf\u05c1\u05c2\u05c7]')
ACCENTS = re.compile('[\u0591-\u05af\u05bd]')
VOWELS = re.compile('[\u05b0-\u05bb\u05c7]')
TAGS = re.compile('<[^>]+>')
BR = re.compile('<br\\s*/?>',re.I)
SPACES = re.compile(r'\s+')
HE = re.compile('[א-ת]')
MM_TITLE={'Transmission of the Oral Law':'Introduction','Positive Mitzvot':'Positive_commandments',
          'Negative Mitzvot':'Negative_commandments','Overview of Mishneh Torah Contents':'Division_of_the_books',
          'The Order of Prayer':'Order_of_prayer'}
EDITION = {
 'Tanakh':('Miqra according to the Masorah (MAM), after the Aleppo Codex and related witnesses. CC BY-SA.',
           'Tanakh, The Holy Scriptures. Jewish Publication Society, 1985. CC BY-NC.'),
 'Mishnah':("Dan Be'eri, Mishnah based on the Kaufmann manuscript. Public domain.",
            "Dr. Joshua Kulp, Mishnah Yomit. CC BY."),
 'Bavli':("William Davidson Edition, Vocalized Aramaic. Koren, with vocalization by Dicta. CC BY-NC.",
          "William Davidson Edition, English. Koren Noe Talmud, Rabbi Adin Even-Israel Steinsaltz. CC BY-NC. Includes elucidation. Chapter-end formulas generally have no English counterpart."),
 MT:("Torat Emet 363 and 370 via Sefaria, CC BY-NC. Introduction, commandment lists, book division, Order of Prayer and Haggadah from © 2017 Mechon Mamre, https://mechon-mamre.org/i/0n.htm. Includes Sefaria's supplied closing line in Repentance. Composite study copy for private reading.",
     "Primarily Eliyahu Touger, Mishneh Torah. Copyright by Moznaim Publications. CC BY-NC. Supplements as listed. Order of Prayer translation is partial."),
 SA:("Torat Emet 363 and 357 via Sefaria, CC BY-NC. Includes Rema. Yoreh De'ah 21:5 separated from 21:4 at its internal marker.",
     "Partial English collection from multiple contributors. Coverage and reuse permissions vary. No missing paragraphs were machine translated.")
}

class WithoutNotes(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts=[]
        self.skip=[]
    def handle_starttag(self,tag,attrs):
        if self.skip:
            if tag==self.skip[-1]:self.skip.append(tag)
        elif dict(attrs).get('class','').lower() in ('footnote','footnote-marker','endfootnote'):
            self.skip.append(tag)
        elif tag=='br':self.parts.append(' ')
    def handle_endtag(self,tag):
        if self.skip and tag==self.skip[-1]:self.skip.pop()
    def handle_data(self,data):
        if not self.skip:self.parts.append(data)

def plain(s):
    if 'footnote' in s.lower():
        reader=WithoutNotes()
        reader.feed(s)
        reader.close()
        s=''.join(reader.parts)
    elif '<' in s or '&' in s:
        s=html.unescape(TAGS.sub('',BR.sub(' ',s)))
    if '<' in s:
        s=re.sub(r'</?smalll?>|</?smal>', '',s,flags=re.I)
        s=re.sub(r'<(unclear[?]?)>',r'[\1]',s)
    # Expand a handful of precomposed Hebrew letters before deriving plain-text forms.
    s=re.sub('[\ufb1d-\ufb4f]',lambda m: unicodedata.normalize('NFKD',m[0]),s)
    return SPACES.sub(' ',s).strip()

def leaves(t,p=()):
    if isinstance(t,str):
        if t.strip():yield p,t
    elif isinstance(t,list):
        for i,v in enumerate(t,1):yield from leaves(v,p+(i,))
    elif isinstance(t,dict):
        for k,v in t.items():yield from leaves(v,p+((k,) if k else ()))
    elif t is not None:raise TypeError(type(t))

def ref(work,k):
    if work=='Bavli':
        n=k[0]
        k=(str((n+1)//2)+('a' if n%2 else 'b'),)+k[1:]
    return ':'.join(map(str,k))

def csvfile(name,headers,rows):
    with (REPORT/name).open('w',encoding='utf8',newline='') as stream:
        out=csv.writer(stream)
        out.writerow(headers)
        out.writerows(rows)

def records():
    groups=defaultdict(list)
    inventory=[]
    for m in ('selection','supplement'):
        for b in json.loads((ROOT/'Tools'/f'{m}.json').read_text()):
            data=(ROOT/b['file']).read_bytes()
            obj=json.loads(data)
            assert obj['title']==b['title'], (b['file'],obj['title'])
            b.update(license=obj.get('license') or 'see original',actual=obj['versionTitle'])
            inventory.append([b['file'],b['title'],b['actual'],b['license'],b['url'],len(data),hashlib.sha256(data).hexdigest()])
            groups[b['work'],b['title'],b['lang']].append(b)
    for name,code in PAGES.items():
        p=MM/(name+'.html')
        raw=p.read_bytes()
        inventory.append([p.relative_to(ROOT),'Mishneh Torah',name,'© Mechon Mamre 2017',f'https://mechon-mamre.org/i/{code}n.htm',len(raw),hashlib.sha256(raw).hexdigest()])
    csvfile('Sources.csv',['File','Title','Version','License','URL','Bytes','SHA256'],inventory)
    return groups

def read(b):
    return dict(leaves(json.loads((ROOT/b['file']).read_bytes())['text']))

def mm_text(name):
    # The two horizontal rules separate navigation from the text on these six pages.
    body=(MM/(name+'.html')).read_text(encoding='utf8').split('<HR>')[2]
    parts=[plain(t) for t in re.findall(r'<(?:P|H1|H2)>(.*?)</(?:P|H1|H2)>',body,re.S|re.I)]
    assert len(parts)=={'Introduction':46,'Positive_commandments':249,'Negative_commandments':371,
                      'Division_of_the_books':143,'Order_of_prayer':140,'Passover_Haggadah':42}[name], (name,len(parts))
    # Printed Hebrew paragraph labels already appear in the source.
    return {(i,):s for i,s in enumerate(parts) if s}

def hebrew(w,t,rows):
    label=t.removeprefix('Mishneh Torah, ')
    if w==MT and label in MM_TITLE:
        name=MM_TITLE[label]
        return mm_text(name),[MM/(name+'.html')]
    starts={'Tanakh':'Miqra according','Mishnah':'Mishnah based on the Kaufmann',
            'Bavli':'William Davidson Edition - Vocalized',MT:'Torat Emet 3',SA:'Torat Emet 3'}
    b=next(b for b in rows if b['version'].startswith(starts[w]) and 'censorship' not in b['version'])
    result=read(b)
    sources=[ROOT/b['file']]
    if w==MT:
        combined=next(b for b in rows if b['version']=='merged')
        extra={k:s for k,s in read(combined).items() if k not in result}
        if label=='Leavened and Unleavened Bread':
            assert {k[0] for k in extra}=={9}
            result.update({(9,)+k:s for k,s in mm_text('Passover_Haggadah').items()})
            sources.append(MM/'Passover_Haggadah.html')
        elif extra:
            assert label=='Repentance' and list(extra)==[(10,7)]
            sources.append(ROOT/combined['file'])
            result.update(extra)
    if w==SA and 'Yoreh' in t:
        first,second=result[21,4].split('. ה הָיָה חֲצִי',1)
        assert (21,5) not in result
        result[21,4]=first+'.'
        result[21,5]='הָיָה חֲצִי'+second
        result=dict(sorted(result.items()))
    return {k:plain(s) for k,s in result.items()},sources

def english(w,rows):
    def priority(b):
        v=b['version']
        if w=='Tanakh':return 0 if v=='Tanakh The Holy Scriptures, published by JPS' else None
        if w=='Mishnah':return 0 if 'Kulp' in v else None
        if w=='Bavli':return 0 if v=='William Davidson Edition - English' else None
        if w==MT:
            if 'Touger' in v:return 0
            if 'Nataf' in v:return 1
            if 'Hyamson' in v:return 2
            if 'Community Translation' in v:return 3
            return None
        if v=='merged' or v.startswith(('Dr J.Wilhelm','Schulchan Aruch','Natan Waingortin')):return None
        if 'Denburg' in v:return 0
        if b['license'] in ('CC-BY','Public Domain'):return 1
        if 'Community Translation' in v:return 2
        if 'Wikisource' in v:return 3
        return 4
    versions=sorted([b for b in rows if priority(b) is not None],key=priority)
    result={}
    provenance={}
    for b in versions:
        for k,s in read(b).items():
            if k in result:continue
            txt=plain(s)
            if txt and (w!=SA or re.search(r'[A-Za-z]',txt)):
                result[k]=txt
                provenance[k]=b
    order=lambda key:tuple((0,v) if isinstance(v,int) else (1,v) for v in key)
    return {key:result[key] for key in sorted(result,key=order)},provenance

def write_zip(path,source,note):
    path.parent.mkdir(exist_ok=True,parents=True)
    members=source+[('Credits.txt',note.encode())]
    if path.is_file() and zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            if z.namelist()==[k for k,_ in members] and all(z.read(k)==v for k,v in members):
                return path.stat().st_size
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for arcname,content in members:
            item=zipfile.ZipInfo(arcname)
            item.external_attr=0o644<<16
            z.writestr(item,content,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
    return path.stat().st_size

def main():
    REPORT.mkdir(exist_ok=True)
    groups=records()
    sizes=[];coverage=[];issues=[];mix=[];attribution=[];unpointed=[]
    for w,books in BOOKS.items():
        name=slug(NAMES[w])
        print('Building',name,flush=True)
        mainform='Vowels_and_Trope' if w=='Tanakh' else 'Vowels'
        variants=[mainform,'Unpointed','English']
        if w=='Tanakh':variants+=['Vowels','Trope_Only']
        files={v:[] for v in variants}
        hcredit=[];ecredit=[]
        for t,(section,book) in books.items():
            rows=groups[w,t,'he']
            h,origins=hebrew(w,t,rows)
            e,who=english(w,groups[w,t,'en'])
            assert h and e and all(h.values()),t
            rel=(Path(slug(section))/f'{slug(book)}.txt' if w!=SA else Path(f'{slug(book)}.txt'))
            txt=''.join(ref(w,k)+'\t'+s+'\n' for k,s in h.items())
            eng=''.join(ref(w,k)+'\t'+s+'\n' for k,s in e.items())
            unaccented=ACCENTS.sub('',txt)
            ready={mainform:txt,'English':eng,'Unpointed':POINTS.sub('',unaccented)}
            if w=='Tanakh':ready.update(Vowels=unaccented,Trope_Only=POINTS.sub('',txt))
            for v,s in ready.items():
                output=ROOT/'Library'/name/v/rel
                output.parent.mkdir(exist_ok=True,parents=True)
                data=s.encode()
                output.write_bytes(data)
                files[v].append(((Path(v)/rel).as_posix(),data))
            hcredit.append(t+' — '+' + '.join(p.stem for p in origins))
            for p in origins:attribution.append((name,t,'Hebrew',p.relative_to(ROOT),''))
            src=Counter(b['file'] for b in who.values())
            for path,n in src.items():
                b=next(r for r in who.values() if r['file']==path)
                ecredit.append(f"{t} — {b['actual']} ({b['license']})")
                attribution.append((name,t,'English',path,n))
            if len(src)>1:
                mix.extend((name,t,ref(w,k),b['file']) for k,b in who.items())
            missing=set(h)-set(e)
            if w==MT and (t.split(', ',1)[1] in MM_TITLE or 'Leavened and' in t):
                # The Mamre paragraphs are not aligned to Sefaria's numbering.
                baseline=read(next(x for x in rows if x['version']=='merged'))
                missing=set(baseline)-set(e)
            else:baseline=h
            for k in baseline:
                if k in missing:
                    text=plain(baseline[k])
                    what='chapter closing' if 'הדרן' in POINTS.sub('',text) else 'no parallel English address'
                    if text=='—':what='dash in Hebrew source'
                    issues.append((name,t,ref(w,k),what))
            novowel=sum(1 for s in h.values() if HE.search(s) and not VOWELS.search(s))
            coverage.append((name,t,len(h),novowel,len(e),len(baseline),len(missing),
                             sum(len(HE.findall(s)) for s in h.values()),len(ACCENTS.findall(txt))))
            unpointed.extend((name,t,ref(w,k)) for k,v in h.items() if HE.search(v) and not VOWELS.search(v))
        for form in variants:
            for bilingual in ([False,True] if form!='English' else [False]):
                label=form+('_and_English' if bilingual else '')
                members=files[form]+(files['English'] if bilingual else [])
                credits=[NAMES[w],label,'Private study copy. Consult Reports/Sources.csv and the original files for edition-specific terms.','https://github.com/Sefaria/Sefaria-Export','']
                if form!='English':credits += [EDITION[w][0],*hcredit,'']
                if bilingual or form=='English':credits += [EDITION[w][1],*ecredit]
                size=write_zip(ROOT/'ZIP'/name/f'{name}_{label}.zip',members,'\n'.join(credits)+'\n')
                raw=sum(len(content) for _,content in members)
                sizes.append((name,label,len(members),raw,size,round(raw/1e6,4),round(size/1e6,4)))
                print(f'  {label:29} {raw/1e6:7.3f} MB  {size/1e6:7.3f} MB',flush=True)
    csvfile('No_Vowel_Signs.csv',['Work','Title','Address'],unpointed)
    csvfile('Sizes.csv',['Work','Edition','Files','Text_bytes','ZIP_bytes','Text_MB','ZIP_MB'],sizes)
    csvfile('Coverage.csv',['Work','Title','Original_segments','Hebrew_segments_without_vowel_signs','English_segments','Sefaria_source_addresses','Unmatched_addresses','Hebrew_letters','Accent_marks'],coverage)
    csvfile('Unmatched_English.csv',['Work','Title','Address','Type'],issues)
    csvfile('Mixed_English_Provenance.csv',['Work','Title','Address','Source'],mix)
    csvfile('Editions.csv',['Work','Title','Language','File','English_segments_used'],attribution)
    totals=[]
    for translated in (False,True):
        contents=[]
        credits=['Seed · For private study. Check the original sources and permissions before sharing.',
                 'Vocalized Hebrew and Aramaic. Tanakh includes cantillation.']
        if translated:
            credits.append('English is partial, especially for Shulhan Arukh. Paragraph numbers and boundaries can differ. See the coverage tables.')
        for work in BOOKS:
            name=slug(NAMES[work])
            v=('Vowels_and_Trope' if work=='Tanakh' else 'Vowels')+('_and_English' if translated else '')
            with zipfile.ZipFile(ROOT/'ZIP'/name/f'{name}_{v}.zip') as z:
                credits.append(z.read('Credits.txt').decode())
                contents.extend((name+'/'+f,z.read(f)) for f in z.namelist() if f!='Credits.txt')
        nfiles=len(contents)
        total=sum(len(data) for _,data in contents)
        for x in ['Coverage','No_Vowel_Signs','Editions','Sources']+(['Unmatched_English','Mixed_English_Provenance'] if translated else []):
            contents.append((f'Reports/{x}.csv',(REPORT/f'{x}.csv').read_bytes()))
        archive='Seed_Vocalized'+('_and_English' if translated else '')+'.zip'
        zbytes=write_zip(ROOT/'ZIP'/archive,contents,'\n'.join(credits))
        totals.append([archive,nfiles,total,zbytes])
        print(archive,nfiles,total,zbytes,flush=True)
    csvfile('Bundles.csv',['Archive','Text_files','Text_bytes','ZIP_bytes_including_reports'],totals)

if __name__=='__main__':main()
