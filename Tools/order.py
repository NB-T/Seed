"""Traditional reading order. Names on the right are Sefaria index titles."""
from pathlib import Path
import re
NAMES={'Tanakh':'Tanakh','Mishnah':'Mishnah','Bavli':'Talmud Bavli','Mishneh-Torah':'Mishneh Torah','Shulchan-Arukh':'Shulhan Arukh'}
SECTIONS={
'Tanakh':"""Torah:Genesis|Exodus|Leviticus|Numbers|Deuteronomy
Neviim:Joshua|Judges|I Samuel|II Samuel|I Kings|II Kings|Isaiah|Jeremiah|Ezekiel|Hosea|Joel|Amos|Obadiah|Jonah|Micah|Nahum|Habakkuk|Zephaniah|Haggai|Zechariah|Malachi
Ketuvim:Psalms|Proverbs|Job|Song of Songs|Ruth|Lamentations|Ecclesiastes|Esther|Daniel|Ezra|Nehemiah|I Chronicles|II Chronicles""",
'Mishnah':"""Zeraim:Berakhot|Peah|Demai|Kilayim|Sheviit|Terumot|Maasrot|Maaser Sheni|Challah|Orlah|Bikkurim
Moed:Shabbat|Eruvin|Pesachim|Shekalim|Yoma|Sukkah|Beitzah|Rosh Hashanah|Ta'anit|Megillah|Moed Katan|Chagigah
Nashim:Yevamot|Ketubot|Nedarim|Nazir|Sotah|Gittin|Kiddushin
Nezikin:Bava Kamma|Bava Metzia|Bava Batra|Sanhedrin|Makkot|Shevuot|Eduyot|Avodah Zarah|Pirkei Avot|Horayot
Kodashim:Zevachim|Menachot|Chullin|Bekhorot|Arakhin|Temurah|Keritot|Meilah|Tamid|Middot|Kinnim
Tahorot:Kelim|Oholot|Negaim|Parah|Tahorot|Mikvaot|Niddah|Makhshirin|Zavim|Tevul Yom|Yadayim|Oktzin""",
'Bavli':"""Zeraim:Berakhot
Moed:Shabbat|Eruvin|Pesachim|Yoma|Sukkah|Beitzah|Rosh Hashanah|Taanit|Megillah|Moed Katan|Chagigah
Nashim:Yevamot|Ketubot|Nedarim|Nazir|Sotah|Gittin|Kiddushin
Nezikin:Bava Kamma|Bava Metzia|Bava Batra|Sanhedrin|Makkot|Shevuot|Avodah Zarah|Horayot
Kodashim:Zevachim|Menachot|Chullin|Bekhorot|Arakhin|Temurah|Keritot|Meilah|Tamid
Tahorot:Niddah""",
'Mishneh-Torah':"""Introduction:Transmission of the Oral Law|Positive Mitzvot|Negative Mitzvot|Overview of Mishneh Torah Contents
Knowledge:Foundations of the Torah|Human Dispositions|Torah Study|Foreign Worship and Customs of the Nations|Repentance
Love:Reading the Shema|Prayer and the Priestly Blessing|Tefillin, Mezuzah and the Torah Scroll|Fringes|Blessings|Circumcision|The Order of Prayer
Times:Sabbath|Eruvin|Rest on the Tenth of Tishrei|Rest on a Holiday|Leavened and Unleavened Bread|Shofar, Sukkah and Lulav|Sheqel Dues|Sanctification of the New Month|Fasts|Scroll of Esther and Hanukkah
Women:Marriage|Divorce|Levirate Marriage and Release|Virgin Maiden|Woman Suspected of Infidelity
Holiness:Forbidden Intercourse|Forbidden Foods|Ritual Slaughter
Vows:Oaths|Vows|Nazariteship|Appraisals and Devoted Property
Seeds:Diverse Species|Gifts to the Poor|Heave Offerings|Tithes|Second Tithes and Fourth Year's Fruit|First Fruits and other Gifts to Priests Outside the Sanctuary|Sabbatical Year and the Jubilee
Service:The Chosen Temple|Vessels of the Sanctuary and Those Who Serve Therein|Admission into the Sanctuary|Things Forbidden on the Altar|Sacrificial Procedure|Daily Offerings and Additional Offerings|Sacrifices Rendered Unfit|Service on the Day of Atonement|Trespass
Offerings:Paschal Offering|Festival Offering|Firstlings|Offerings for Unintentional Transgressions|Offerings for Those with Incomplete Atonement|Substitution
Purity:Defilement by a Corpse|Red Heifer|Defilement by Leprosy|Those Who Defile Bed or Seat|Other Sources of Defilement|Defilement of Foods|Vessels|Immersion Pools
Damages:Damages to Property|Theft|Robbery and Lost Property|One Who Injures a Person or Property|Murderer and the Preservation of Life
Acquisition:Sales|Ownerless Property and Gifts|Neighbors|Agents and Partners|Slaves
Judgments:Hiring|Borrowing and Deposit|Creditor and Debtor|Plaintiff and Defendant|Inheritances
Judges:The Sanhedrin and the Penalties within Their Jurisdiction|Testimony|Rebels|Mourning|Kings and Wars""",
'Shulchan-Arukh':"""Four divisions:Orach Chayim|Yoreh De'ah|Even HaEzer|Choshen Mishpat"""}
BOOKS={}
for work,s in SECTIONS.items():
    idx=BOOKS[work]={}
    for j,line in enumerate(s.splitlines(),0 if work=='Mishneh-Torah' else 1):
        section,names=line.split(':')
        for label in names.split('|'):
            prefix={'Mishnah':'Mishnah ','Mishneh-Torah':'Mishneh Torah, ','Shulchan-Arukh':'Shulchan Arukh, '}.get(work,'')
            title=prefix+label if label!='Pirkei Avot' else label
            label=label.replace("Ta'anit","Taanit").replace("Even HaEzer","Even HaEzer")
            idx[title]=(f'{j:02d} - {section}', f'{len(idx)+1:02d} - {label}')

def versionname(v):
    table={'merged':'Sefaria combined','Miqra according to the Masorah':'Miqra according to the Masorah',
     "Mishnah based on the Kaufmann manuscript, edited by Dan Be'eri":"Kaufmann - Dan Be'eri",
     'The Holy Scriptures A New Translation JPS 1917':'JPS 1917',
     'Mishnah Yomit by Dr. Joshua Kulp':'Mishnah Yomit - Joshua Kulp',
     'Mishneh Torah, trans. by Eliyahu Touger. Jerusalem, Moznaim Pub. c1986-c2007':'Eliyahu Touger - Moznaim',
     'httpswww.nli.org.ilhebooksNNL_ALEPH002084080':'National Library of Israel fragment',
     '1':'Untitled version 1','[fr]':'French fragment'}
    v=table.get(v,v)
    v=re.sub(r'[<>:"/\\|?*\x00-\x1f;]+',' - ',v)
    return re.sub(' +',' ',v).strip(' .')[:100].strip(' .')
def slug(name):
    name=re.sub(r'\s+-\s+','_',name)
    name=re.sub(r"[,;:'’()]","",name)
    return re.sub(r'[\s_]+','_',name).strip('_')

def sourcepath(work,title,lang,v):
    section,book=BOOKS[work][title]
    name=('English' if lang=='en' else 'Hebrew')+' - '+versionname(v)+'.json'
    return (Path('Sources')/slug(NAMES[work])/slug(book)/slug(name)).as_posix()
