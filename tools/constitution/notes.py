"""Write constitution/notes.json: the official notes printed in the revised edition of the Jamaica
(Constitution) Order in Council 1962 published on the Ministry of Justice laws portal.

    python -X utf8 tools/constitution/notes.py                 # writes constitution/notes.json
    python -X utf8 tools/constitution/notes.py --check DIR...  # also checks each citation against page texts

Two kinds of note are recorded, each with the provision it sits beside:
  - the marginal amendment notes ("18/1999 S. 7 (b).": Act number/year and section of the amending Act),
    and the "Amended by" list printed beside the heading of the Constitution;
  - the bracketed editorial notes in the text ("[Repealed by Act 12 of 2011.]").
Marginal headings, marginal references to United Kingdom statutes and the page-authorisation footers are
not recorded. Every note was read from the page images of the edition (PDF sha256 below).

--check takes directories holding per-page OCR text files named pNNN*.txt (NNN = PDF page) and reports how
many notes have their Act citation(s) in the OCR text of their page; the rest were read from the images only.
If constitution/notes.json already exists, its entries are kept and only missing ones are added.
"""
import glob
import json
import os
import re
import sys

SOURCE = 'https://laws.moj.gov.jm/library/statute/the-jamaica-constitution-order-in-council-1962'
PDF_SHA256 = '7a8bd9c8ce272ee1b66c9004e05a9e2e8d54d5dcac6a12ee52bf5d6ac8770863'
C = 'Constitution s '

# (PDF page, provision, note text as printed)
NOTES = [
    (24, 'Constitution', 'Amended by: Acts 15 of 1971, 36 of 1975, 1 of 1977, 16 of 1986, 15 of 1990, '
                         '6 of 1993, 4 of 1994, 18 of 1999, 5 of 2009, 12 of 2011, 13 of 2011.'),
    (29, C + '3', '18/1999 S. 2.'),
    (29, C + '3A', '6/1993 S. 3.'),
    (30, C + '3B', '18/1999 S. 3.'),
    (31, C + '3C', '18/1999 S. 3.'),
    (31, C + '4(1)(a)', '4/1994 S. 2 (1) (a).'),
    (31, C + '4(1)(b)', '4/1994 S. 2 (1) (b).'),
    (31, C + '4(1)', '4/1994 S. 2 (1) (c).'),
    (32, C + '4(3)', '4/1994 S. 2 (2) (a).'),
    (32, C + '4(3)', '4/1994 S. 2 (2) (b).'),
    (32, C + '5', '[Repealed by Act 18 of 1999.]'),
    (32, C + '6', '[Repealed by Act 18 of 1999.]'),
    (32, C + '7(1)', '6/1993 S. 6 (a).'),
    (32, C + '7(1)', '6/1993 S. 6 (b).'),
    (32, C + '7(1)', '18/1999 S. 5 (a).'),
    (33, C + '7(2)', '18/1999 S. 5 (b).'),
    (33, C + '7(3)', '18/1999 S. 5 (b).'),
    (33, C + '8', '18/1999 S. 6.'),
    (35, C + '11(a)', '18/1999 S. 7 (b).'),
    (35, C + '11(a)', '[Deleted by Act 18 of 1999.]'),
    (35, C + '12(2)', '[Deleted by Act 6 of 1993.]'),
    (35, C + '12(4)', '6/1993 S. 7 (b).'),
    (36, C + '13', '12/2011 S. 2.'),
    (56, C + '21', '[Repealed by Act 12 of 2011.]'),
    (56, C + '22', '[Repealed by Act 12 of 2011.]'),
    (56, C + '23', '[Repealed by Act 12 of 2011.]'),
    (56, C + '24', '[Repealed by Act 12 of 2011.]'),
    (56, C + '25', '[Repealed by Act 12 of 2011.]'),
    (56, C + '26', '[Repealed by Act 12 of 2011.]'),
    (85, C + '50', '[Repealed by 12 of 2011, S. 3.]'),
    (97, C + '67(1)', '5/2009 S. 2.'),
    (101, C + '69(1)', '1/1977 S. 2.'),
    (101, C + '69(3)', '16/1986 S. 2.'),
    (101, C + '70(1)', '1/1977 S. 3.'),
    (101, C + '70(2)', '[Deleted by Act 16 of 1986.]'),
    (105, C + '77(1)', '36/1975 S. 3.'),
    (106, C + '78(2)', '[Deleted by Act 1 of 1977.]'),
    (106, C + '78(3)', '1/1977 S. 4.'),
    (112, C + '91(1)', '13/2011 S. 2(a).'),
    (113, C + '91(1A)', '13/2011 S. 2(a).'),
    (113, C + '91(1B)', '13/2011 S. 2(a).'),
    (113, C + '91(2)', '13/2011 S. 2(b).'),
    (113, C + '91(3)', '13/2011 S. 2(c).'),
    (113, C + '91(4)', '13/2011 S. 2(c).'),
    (114, C + '91(5)', '13/2011 S. 2(c).'),
    (121, C + '100(1)', '15/1990 S. 2(a) (b).'),
    (127, C + '106(1)', '15/1990 S. 3(a) (b).'),
    (133, C + '111(3)(b)', '15/1971 S. 42.'),
    (133, C + '111(3)(c)', '[Deleted by Act 15 of 1971.]'),
    (135, C + '111(11)', '[Deleted by Act 15 of 1971.]'),
    (162, 'Constitution First Schedule, Oath of allegiance', '36/2002 S. 2 (a).'),
    (162, 'Constitution First Schedule, Judicial Oath', '36/2002 S. 2 (b).'),
]


def citations(note):
    """Act citations in a note as (number, year) pairs."""
    return re.findall(r'(\d+)\s*(?:/|of)\s*((?:19|20)\d\d)', note)


def check(dirs):
    """A note counts as OCR-confirmed when each of its citations occurs on its page at least as often as the
    notes of that page that carry it (counted in the best of the given OCR readings)."""
    need, seen, ok = {}, {}, 0
    for page, prov, note in NOTES:
        for c in citations(note):
            need[(page, c)] = need.get((page, c), 0) + 1
    for page, c in need:
        best = 0
        for d in dirs:
            text = ' '.join(open(f, encoding='utf-8', errors='replace').read()
                            for f in glob.glob(os.path.join(d, 'p%03d*.txt' % page)))
            best = max(best, len(re.findall(r'(?<!\d)%s\s*(?:/|of)\s*%s' % c, text)))
        seen[(page, c)] = best
    for page, prov, note in NOTES:
        if all(seen[(page, c)] >= need[(page, c)] for c in citations(note)):
            ok += 1
        else:
            print('read from image only: p%d %s %s' % (page, prov, note))
    print('%d notes, %d OCR-confirmed, rest read by eye' % (len(NOTES), ok))


def main():
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    path = os.path.join(root, 'constitution', 'notes.json')
    data = {'status': [], 'notes': []}
    if os.path.exists(path):
        data = json.load(open(path, encoding='utf-8'))
        data.setdefault('status', []); data.setdefault('notes', [])
    have = {(n.get('provision'), n.get('note')) for n in data['notes']}
    for page, prov, note in NOTES:
        if (prov, note) not in have:
            data['notes'].append({'provision': prov, 'note': note, 'source': SOURCE})
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('%s: %d notes' % (path, len(data['notes'])))
    if '--check' in sys.argv:
        check(sys.argv[sys.argv.index('--check') + 1:])


if __name__ == '__main__':
    main()
