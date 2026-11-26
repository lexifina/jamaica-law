# How this repository was made (Jamaica)

This file is written by the build on 2026-10-30, the day the source data was retrieved.

## Sources

| Source | Address | Retrieved | Licence |
| --- | --- | --- | --- |
| Report on Acts passed in Parliament, legislative year 2010/2011 | <https://www.japarliament.gov.jm/attachments/502_Report%20of%20Acts%20Passed%20during%20the%20Legislative%20Year%202010-2011.pdf> | 2026-10-30 | Facts only; the page states "Copyright (c) 2008 Jamaica Houses of Parliament", so no descriptive wording is copied. |
| Report on Acts passed in Parliament, legislative year 2011/2012 | <https://www.japarliament.gov.jm/attachments/663_Report%20of%20Acts%20that%20have%20been%20passed%20for%20the%20Legislative%20Year%202011-2012.pdf> | 2026-10-30 | Facts only; the page states "Copyright (c) 2008 Jamaica Houses of Parliament", so no descriptive wording is copied. |
| Acts Passed in 2016 (Houses of Parliament) | <https://www.japarliament.gov.jm/index.php?option=com_content&view=article&id=1621> | 2026-10-30 | Facts only (Act number, title, year, link). |
| Acts Passed in 2017 (Houses of Parliament) | <https://www.japarliament.gov.jm/index.php?option=com_content&view=article&id=1722> | 2026-10-30 | Facts only (Act number, title, year, link). |
| Acts Passed in 2018 (Houses of Parliament) | <https://www.japarliament.gov.jm/index.php?option=com_content&view=article&id=1889> | 2026-10-30 | Facts only (Act number, title, year, link). |
| Acts Passed in 2019 (Houses of Parliament) | <https://www.japarliament.gov.jm/index.php?option=com_content&view=article&id=2129> | 2026-10-30 | Facts only (Act number, title, year, link). |
| Acts Passed in 2020 (Houses of Parliament) | <https://www.japarliament.gov.jm/index.php?option=com_content&view=article&id=2239> | 2026-10-30 | Facts only (Act number, title, year, link). |
| Acts Passed in 2021 (Houses of Parliament) | <https://www.japarliament.gov.jm/index.php?option=com_content&view=article&id=2362> | 2026-10-30 | Facts only (Act number, title, year, link). |
| Acts Passed in 2022 (Houses of Parliament) | <https://www.japarliament.gov.jm/index.php?option=com_content&view=article&id=2518> | 2026-10-30 | Facts only (Act number, title, year, link). |
| UN Treaty Collection (MTDSG status pages) | <https://treaties.un.org/> | 2026-10-29 | Facts only (treaty action, date, depositary); no text copied |
| WIPO Lex member profile | <https://www.wipo.int/wipolex/en/members/profile/JM> | 2026-10-30 | WIPO content: CC BY 4.0 (https://www.wipo.int/web/terms-of-use); only facts copied |

Every word of law in this repository comes from these sources. Lexifina reads them and records each act's dated versions, and the laws that made each change, in one corpus file. This repository is built from that file.

## What is in it

| Act | Title | Versions | Span |
| --- | --- | ---: | --- |
| `catalogue` | Catalogue of Acts of Jamaica: Houses of Parliament reports of 2010-2012 and WIPO Lex records (facts only), no law text | 50 | 1888-05-02 to 2022-02-11 |
| `catalogue-by-year` | Catalogue of Acts of Jamaica passed 2016-2022, by year (facts only), no law text | 7 | 2016-12-31 to 2022-12-31 |
| `un-treaties` | Treaty actions of Jamaica on multilateral treaties deposited with the UN Secretary-General (UN Treaty Collection; no treaty text) | 64 | 1963-03-21 to 2020-10-23 |
| `wipo-treaties` | Treaty actions of Jamaica recorded by WIPO Lex (facts only; no treaty text) | 42 | 1963-03-26 to 2026-07-16 |

The build made 185 commits:

| Commits | Kind |
| ---: | --- |
| 4 | first version of an act |
| 181 | one law on its in-force day |
| 0 | changes no amendment note explains, credited to the publisher |

Other counts:
- 0 commits on the branch `future`: laws not yet in force on 2026-10-30.
- 24 commits dated 1 January 1970: in force before 1970, with the real day in their `In-force` trailer.
- 187 laws in the record.
- 344 tags.

## Dates

Each commit is dated at noon (America/Jamaica) on the day the change took effect. The other dates, enacted and published, are trailers.

When a law gives no date of its own, the default rule applies: Not applicable: this repository lists the date each Act received the Governor-General's assent, not the date it came into operation. https://www.japarliament.gov.jm/

## How the history is built

`tools/build.py` turns the corpus into this history in one pass: one commit per law, on the day it took effect. The same corpus always gives the same commit hashes. `tools/check_repo.py` reads every version back from git and compares it with the corpus. `tools/on.py` shows the law as it stood on any date. The corpus format is described in `tools/SCHEMA.md`.

- Corpus: sha256 `50e5a3da39427832f942f5f7de8fc65e001a54b4d76e86a5a1304824763579e4` (1019290 bytes).
- Builder blob hashes (`git hash-object`): `build.py` `a4faa25af85facb64b956b372f6b528aafdd7ec1`, `check.py` `3e59cb6f05eccb94a9ec14431a7f6781221e83ef`, `on.py` `644a6c0857fbcc72562032b58d57aa113fee0641`.
- Python 3.12.10; git version 2.46.0.windows.1.

## Checks

Not yet run for this build.

No second build of this corpus has been compared yet.

## Decisions made by hand

- OCR was not attempted.
- Each unit is one Act from the Houses of Parliament's 'Report on Acts passed' for 2010/2011 and 2011/2012, with Act number, title and the Governor-General's assent date. Each version adds the Acts assented to on one date and is dated that day.
- The 2010/2011 report prints the number of the Jamaica International Financial Services Authority Act as '10/2001'; it is read as 10/2011 (the title says 2011 and the assent date is 1 April 2011).
- The title of Act 29/2010 is printed with the ministry name run into it ('Office of the Prime Minister Town and Country Planning ...'); the ministry was removed by hand.
- Acts 12/2011, 13/2011 and 14/2011 are not in the two reports and are not listed.
- Acts passed 2016-2022: 150 Acts from the Houses of Parliament's yearly lists. The lists give the year, not the assent date (the dates are handwritten on the PDF scans, and OCR of them was unreliable, so none was read), so each year's version is dated 31 December of that year as a placeholder. Only number, title and link are recorded. Items without an Act number in the list text were skipped: 0.
- UN Treaty Collection: 53 multilateral treaties deposited with the UN Secretary-General, with the state's signature, ratification, accession, succession, acceptance or approval dates. Facts only; one version per action date, with the first version credited to the action. Treaties outside the 78 status pages read are not listed.
- WIPO Lex: 28 laws from the member profile dated by the date WIPO Lex records (promulgation, entry into force, commencement, adoption, in that order); 11 laws with no recorded date are left out. Treaty actions: 50. Titles, dates and links only; no text. WIPO Lex gives some laws only 'January 1' of a year, a placeholder rather than a known date.

## What AI did and did not do

The scripts that read the sources and build this repository were written by Claude Code running Claude Opus 5.5 (`claude-opus-5-5`) under Lexifina's direction.

No model wrote, translated or corrected legal text. No model runs at build time. Every word of law in this repository comes from the official sources above.

The commit messages are written by `build.py` from the source data.

Model use at data-build time:
- none

## Law text from the Legal Information Portal of Jamaica (2026-11-26)

laws.moj.gov.jm, the Ministry of Justice's Laws of Jamaica, answered 503 with a maintenance notice pointing to the Legal Information Portal of Jamaica (lipj.gov.jm), which now carries the laws. The portal is a Strapi CMS: `https://lipj.gov.jm/cms/api/categories?populate=*` lists every record of each category, and `/cms/api/records/<id>` with `populate[ocr]`, `populate[document]` and `populate[sourceFile]` gives the record, its dates and the portal's own machine-read text of each page. robots.txt disallows nothing and states no rate; `tools/lipj_fetch.py` used five requests in flight with backoff on 429/5xx: 2,716 records in 28 minutes, no 429 or 5xx seen.

The PDFs are page scans (producers "Microsoft: Print To PDF", "Paper Capture", "Scan Plug-in"; most pages have no text layer). No OCR is run here: the text is the portal's served text, copied as it is, minus each page's running header, a bare page number and the "[The inclusion of this page is authorized by L.N. ...]" line. Records whose pages have no served text are held.

Terms: the portal's Terms of Use page (`/cms/api/pages/4`) is an unfilled template ("Welcome to [Company Name]"), whose "no reproduction without express permission" clause names no one. Lexifina's decision: these are official texts of Jamaica, kept unaltered with the source in every commit, as for the other non-commercial official sources.

Layout (`tools/lipj_build.py`):

- `acts/<short-title>/`: Revised Laws of Jamaica (portal category 129), named from the short title the portal prints, without "The". Files: `title.md` (heading, arrangement of sections and margin notes before section 1), `section-NNN[a].md` (one per section, from the line "N." where the numbering restarts at 1 after the arrangement and runs on), `schedule-NN.md` (from "SCHEDULE" after the last section). Where no section numbering is found, one `text.md`.
- `subsidiary/<short-title>/page-NNN.md`: subsidiary legislation (category 131). Each record bundles many instruments whose sections restart, so one file per page.
- `acts-of-parliament/<year>-<number>-<short-title>/`: Acts as passed (categories 130 and 141), files as in `acts/`.
- One commit per record, noon America/Jamaica (UTC-05:00) on its day; before 1970, from 1970-01-01 a second apart. Revised Laws and subsidiary: the record's `lastAmendment`, else its `editionYear`, else the day the portal published it; author `Revised Laws of Jamaica, as amended to <day>`. Acts as passed: the commencement day in square brackets at the head of the Act, else the day of assent, else 31 December of its year (a placeholder); author `Act <n> of <year>`. Trailers `Kind`, `In-force`, `In-force-basis`, `Text-source`, `Lipj-record`, `Source`, `Source-pdf`. Days after 2026-11-26 are held.
- Judgments (Privy Council, Court of Appeal, Supreme Court) are in the private repository lexifina/jamaica-law-caselaw.

Result: 2,474 records committed (613 Revised Laws, 262 subsidiary volumes, 1,599 Acts as passed; 793 kept as one file). Held, 42:

- The Electoral Commission (Interim) Act (record 84476): no text: the portal serves only the page images (image-only PDF; not OCRed here)
- The Kingston and St. Andrew Corporation (Amendment) Act 1981 (record 85886): no text: the portal serves only the page images (image-only PDF; not OCRed here)
- The Dangerous Drugs (Amendment) Act (record 87273): no text: the portal serves only the page images (image-only PDF; not OCRed here)
- The University Council of Jamaica Act (record 87280): no text: the portal serves only the page images (image-only PDF; not OCRed here)
- The Real Estate (Dealers and Developers) Act (record 87288): no text: the portal serves only the page images (image-only PDF; not OCRed here)
- The Exclusive Economic Zone Act (record 87373): no text: the portal serves only the page images (image-only PDF; not OCRed here)
- The Securities (Amendment) Act (record 91407): no text: the portal serves only the page images (image-only PDF; not OCRed here)
- The Wildlife Protection (Amendment) Act, 2025 (record 85668): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1974 (record 87568): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1962 (record 87569): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1966 (record 87571): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1979 (record 87573): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1980 (record 87574): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1982 (record 87575): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1983 (record 87576): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1985 (record 87577): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1987 (record 87578): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1989 (record 87579): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1991 (record 87580): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1994 (record 87581): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1973 (record 87585): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1972 (record 87586): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1975 (record 87587): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1963 (record 87588): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 2003 (record 87589): no date: no number/year in the title or file name and no commencement day in the text
- Index 1968 (record 88447): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1968 (record 90220): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1964 (record 90395): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1967 (record 90396): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1984 (record 91481): no date: no number/year in the title or file name and no commencement day in the text
- The Companies Act (record 92065): no date: no number/year in the title or file name and no commencement day in the text
- The Registration of Titles, Cadastral Mapping and Tenure Clarification (Special Provisions) Act (record 92072): no date: no number/year in the title or file name and no commencement day in the text
- The Fisheries Act (record 92479): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1991 (record 92582): no date: no number/year in the title or file name and no commencement day in the text
- Alphabetical Index to Acts of 1996 (record 92583): no date: no number/year in the title or file name and no commencement day in the text
- The Appropriation Act, 2026 (record 94170): day 2027-03-31 is after the build day (day of the Governor-General's assent printed at the head of the Act (no commencement day given in the text))
- The Assets Tax (Specified Bodies) (Amendment) Act, 2026 (record 94171): day 2026-12-31 is after the build day (31 December of the Act's year (2026), a placeholder: the text states no day LIPJ's reader could find)
- The Criminal Records (Rehabilitation of Offenders) (Amendment) Act, 2026 (record 94172): day 2026-12-31 is after the build day (31 December of the Act's year (2026), a placeholder: the text states no day LIPJ's reader could find)
- The Cybercrimes (Amendment) Act, 2026 (record 94173): day 2026-12-31 is after the build day (31 December of the Act's year (2026), a placeholder: the text states no day LIPJ's reader could find)
- The Financial Administration and Audit (Amendment) Act, 2026 (record 94175): day 2026-12-31 is after the build day (31 December of the Act's year (2026), a placeholder: the text states no day LIPJ's reader could find)
- The Financial Investigations Division (Amendment) Act,2026 (record 94176): day 2026-12-31 is after the build day (31 December of the Act's year (2026), a placeholder: the text states no day LIPJ's reader could find)
- The Income Tax (Amendment) Act, 2026 (record 94177): day 2026-12-31 is after the build day (31 December of the Act's year (2026), a placeholder: the text states no day LIPJ's reader could find)
