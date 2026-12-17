# Seed

Seed is an offline reading collection of Tanakh, Mishnah, Talmud Bavli, Mishneh Torah, and Shulhan Arukh. The selection favors documented Hebrew and Aramaic editions with extensive vocalization. The original source files are retained for checking variants, styling, notes and provenance.

## Start reading

- [Vocalized originals](ZIP/Seed_Vocalized.zip) contain 231 UTF-8 text files, with cantillation in Tanakh.
- [Originals and available English](ZIP/Seed_Vocalized_and_English.zip) contain 462 text files. English coverage is partial, especially in Shulhan Arukh.
- [Library](Library/) groups the text files by work, format, and traditional section. Each line begins with a reference and a tab. For example, the first Bavli reference is `2a:1`.
- [ZIP](ZIP/) also has individual archives for each work, with and without English. English has its own files because editions sometimes divide paragraphs differently.
- [Reports](Reports/) contains exact [sizes](Reports/Sizes.csv), [coverage](Reports/Coverage.csv), [unmatched addresses](Reports/Unmatched_English.csv), [passages without vowel signs](Reports/No_Vowel_Signs.csv), [edition choices](Reports/Editions.csv), [English sources by segment for mixed titles](Reports/Mixed_English_Provenance.csv), and the [source inventory with URLs, license labels and checksums](Reports/Sources.csv).

## Choosing an edition

No single critical edition serves every textual tradition. The choices below are documented reading texts. For a variant reading or a legal question, check the relevant source edition and its apparatus.

| Work | Main reading text | English |
|---|---|---|
| Tanakh | [Miqra according to the Masorah](https://www.sefaria.org/Genesis.2?lang2=en&with=About), based on the Aleppo Codex and related witnesses. The traditional 24 books occupy 39 files, with Samuel, Kings and Chronicles divided and the Twelve counted individually. | [Jewish Publication Society, 1985](https://www.sefaria.org/Genesis.1.1/?lang2=en&ven=english%7CTanakh%3A_The_Holy_Scriptures%2C_published_by_JPS&with=Translations). The public-domain JPS 1917 is also retained under Sources. |
| Mishnah | [Dan Be’eri’s edition based on the Kaufmann manuscript](https://archive.org/details/MishnaCorrectedKaufman00WHOLE), all 63 tractates. Torat Emet 357 is available separately. | [Joshua Kulp, Mishnah Yomit](https://www.sefaria.org/Mishnah_Berakhot.1.1?lang=en&ven=english%7CMishnah_Yomit_by_Dr._Joshua_Kulp&with=About), all 4,192 segment addresses. |
| Talmud Bavli | [William Davidson Edition](https://www.sefaria.org/william-davidson-talmud), Koren with Dicta vocalization, 37 tractates. Includes the embedded Mishnah. Excludes the Jerusalem Talmud’s Shekalim, later minor tractates and separate commentaries. | Koren and Rabbi Adin Even-Israel Steinsaltz, including explanatory prose. The 312 unmatched addresses are chapter endings. |
| Mishneh Torah | All 14 books and the introduction. [Torat Emet](https://www.sefaria.org/Mishneh_Torah%2C_Human_Dispositions?tab=versions) 363 and 370, with the [Mechon Mamre](https://mechon-mamre.org/i/0n.htm) introduction, lists of commandments, division into books, order of prayer, and Passover Haggadah. | Primarily Eliyahu Touger, **Copyright by Moznaim Publications**. Additional translations include Moses Hyamson, R. Francis Nataf and the Sefaria community. The Order of Prayer has 42 of 68 Sefaria addresses in English. |
| Shulhan Arukh | [Torat Emet](https://www.sefaria.org/Shulchan_Arukh%2C_Choshen_Mishpat?tab=versions) 363 for Orach Chayim and Choshen Mishpat, 357 for Yoreh De'ah and Even HaEzer. Includes Rema, Seder HaGet and Seder Halitzah. The Lemberg print witnesses are also in Sources. | Mixed translations, including community contributors and Chaim N. Denburg. Matched addresses by division are 3,869/4,171, 1,737/3,701, 1,957/1,988 and 576/3,692 respectively. |

### Reading the coverage reports

- The Hebrew text has 23,206 Tanakh addresses, including two dashes at Joshua 21:36–37. The 23,204 English addresses match the other verses. The Hebrew preserves both written and read forms where provided.
- The Bavli uses folio numbering. [Nazir 33b](https://www.come-and-hear.com/nazir/nazir_33.html) has no Gemara, and Tamid begins at 25b. The 35 unpointed Hebrew segments are closing formulas and mnemonics. One closing in Mishneh Torah, Repentance 10:7, is also unpointed. No missing vowels were generated. The check counts Hebrew-bearing segments with at least one vowel sign. It cannot certify every word or vowel.
- Mishneh Torah is a composite. Mechon Mamre is a separate manuscript-based edition with different divisions. Its six units replace entire sections in the reading copy. A zero reference marks a heading and subsequent numbers follow the paragraphs on those pages. See the [introduction](https://mechon-mamre.org/i/00n.htm), [Order of Prayer](https://mechon-mamre.org/i/2700n.htm) and [Haggadah](https://mechon-mamre.org/i/3509n.htm). English coverage is measured against the parallel Sefaria edition. The alternative Kings and Wars text with restored censored passages is retained in Sources.
- In Shulhan Arukh, Yoreh De'ah 168–169 is combined at 168. The reading copy splits 21:5 at the internal marker in 21:4. Choshen Mishpat 41 follows the four-section edition. A fifth address in some witnesses duplicates material under this numbering. Of 13,552 Hebrew addresses, 8,139 match an English address. Four additional English addresses reflect numbering differences. No automatic translations were inserted. An address match does not establish a complete translation of every clause.
- The raw [Sefaria export](https://github.com/Sefaria/Sefaria-Export) includes merged files that can mix languages and editions. The English reading copies select named sources. Source HTML and JSON retain inline notes, illustration data where present and typographic distinctions that plain text cannot carry. Reading copies remove HTML, associated footnotes and redundant spacing. Keep the original sources for close study.

## Storage

Each cell gives **text MB / ZIP MB**, with 1 MB equal to 1,000,000 bytes. The measurements include references. ZIPs use DEFLATE level 9, one member per text file and a credits file. The two collection bundles also include reports.

| Work | Unpointed | Unpointed + English | Vocalized | Vocalized + English |
|---|---:|---:|---:|---:|
| Tanakh with trope when vocalized | 2.95 / 0.81 | 6.02 / 1.85 | 5.55 / 1.45 | 8.61 / 2.49 |
| Mishnah | 1.84 / 0.47 | 4.12 / 1.16 | 3.10 / 0.63 | 5.37 / 1.32 |
| Talmud Bavli | 18.02 / 4.24 | 63.39 / 15.56 | 29.84 / 5.57 | 75.21 / 16.89 |
| Mishneh Torah | 7.18 / 1.75 | 16.44 / 4.32 | 12.31 / 2.32 | 21.57 / 4.90 |
| Shulhan Arukh | 6.69 / 1.65 | 10.93 / 2.94 | 11.35 / 2.18 | 15.59 / 3.47 |
| Total of individual files | 36.69 / 8.92 | 100.90 / 25.84 | 62.14 / 12.16 | 126.35 / 29.08 |

Tanakh with vowels alone measures 4.97 / 1.10 MB or 8.03 / 2.15 MB with English. Trope alone measures 3.53 / 1.11 MB or 6.60 / 2.15 MB with English. The accent layer includes U+0591–U+05AF and U+05BD, which encodes both meteg and silluq. The vowel layer includes dagesh, rafe and shin/sin dots. Punctuation, maqaf and extraordinary dots remain in the unpointed copy.

The Shulhan Arukh English file sizes above reflect the text actually available. A full English version of similar density might occupy about 7.5 MB, or 2.3 MB compressed. This estimate scales the available English by the 56.8% of vocalized Hebrew bytes at matching addresses. A complete bilingual edition could therefore be roughly 18.8 / 4.5 MB with vowels or 14.2 / 3.9 MB without vowels. Editorial style and annotation can move that estimate substantially.

## Reproduce and verify

The measured Sefaria index is dated 2026-12-02. Run from the repository directory with Python 3.11 or newer. The first two commands need internet access for missing inputs. The last two work offline once all inputs are cached.

```bash
python3 -B fetch.py
python3 -B Tools/supplement.py
python3 -B build.py
python3 -B verify.py
```

The scripts use the Python standard library. A fresh download can differ from the measured snapshot as upstream editions change. The offline check compares each cached source to the latest build inventory, validates the derived text variants and checks the ZIP members against the reading files.

This is a personal study collection. Public access does not imply a single reuse license. Some editions have noncommercial or share-alike terms, and some have no clear redistribution grant. The Mechon Mamre pages carry © 2017 Mechon Mamre. Review the source-specific terms before sharing. Downloaded texts and generated outputs are excluded from Git by default.
