#!/usr/bin/env python3
"""Check the seed sources, derived forms, layout, size reports and ZIP contents offline."""
from collections import Counter
from pathlib import Path
import csv
import hashlib
from zipfile import ZipFile
from build import ACCENTS, POINTS, ROOT, REPORT
from Tools.order import NAMES, BOOKS, slug

def check(truth, message):
    if not truth:
        raise ValueError(message)

def rows(name):
    with (REPORT/name).open(encoding='utf8',newline='') as stream:
        return list(csv.DictReader(stream))

def main():
    for p in ROOT.rglob('*'):
        if '.git' not in p.parts:
            check(' ' not in p.name, f'Space in {p}')
    sources=rows('Sources.csv')
    for record in sources:
        p=ROOT/record['File']
        check(hashlib.sha256(p.read_bytes()).hexdigest()==record['SHA256'],f'Source changed: {p}')
    check(len(sources)==len(set(r['File'] for r in sources)), 'Duplicate input paths')
    counts=Counter(r['Work'] for r in rows('Coverage.csv'))
    for w,books in BOOKS.items():
        name=slug(NAMES[w])
        root=ROOT/'Library'/name
        form='Vowels_and_Trope' if w=='Tanakh' else 'Vowels'
        source=root/form
        check(len(books)==counts[name]==len(list(source.rglob('*.txt'))),name)
        for txt in source.rglob('*.txt'):
            rel=txt.relative_to(source)
            content=txt.read_text(encoding='utf8')
            plain=ACCENTS.sub('', content)
            check((root/'Unpointed'/rel).read_text(encoding='utf8')==POINTS.sub('',plain),f'Unpointed difference: {rel}')
            if w=='Tanakh':
                check((root/'Vowels'/rel).read_text(encoding='utf8')==plain,rel)
                check((root/'Trope_Only'/rel).read_text(encoding='utf8')==POINTS.sub('',content),rel)
            for data in (content,(root/'English'/rel).read_text(encoding='utf8')):
                lines=data.splitlines()
                check(lines and all('\t' in line and line.partition('\t')[2] for line in lines),rel)
                check(len(set(line.partition('\t')[0] for line in lines))==len(lines),f'Duplicate references: {rel}')
    paths=[]
    for r in rows('Sizes.csv')+rows('Bundles.csv'):
        if 'Work' in r:
            name=r['Work']
            p=ROOT/'ZIP'/name/(name+'_'+r['Edition']+'.zip')
            ref=ROOT/'Library'/name
            zsize=int(r['ZIP_bytes'])
        else:
            p=ROOT/'ZIP'/r['Archive']
            ref=ROOT/'Library'
            zsize=int(r['ZIP_bytes_including_reports'])
        paths.append(p)
        check(p.stat().st_size==zsize,p)
        total=0
        n=0
        with ZipFile(p) as z:
            check(len(set(z.namelist()))==len(z.namelist()),p)
            for fn in z.namelist():
                check(' ' not in fn and '..' not in Path(fn).parts and not Path(fn).is_absolute(),fn)
                data=z.read(fn)
                if fn=='Credits.txt':
                    check(len(data)>100,fn)
                elif fn.startswith('Reports/'):
                    check((ROOT/fn).read_bytes()==data,fn)
                else:
                    check((ref/fn).read_bytes()==data,fn)
                    n+=1
                    total+=len(data)
        check(total==int(r['Text_bytes']) and n==int(r.get('Text_files',r.get('Files'))),p)
    check(set(paths)==set((ROOT/'ZIP').rglob('*.zip')),'Unexpected or missing ZIP files')
    print(f'Checked {len(sources)} source files, {sum(counts.values())} titles, all text transformations and {len(paths)} archives.')

if __name__=='__main__':
    main()
