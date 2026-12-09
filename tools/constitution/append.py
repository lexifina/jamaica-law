"""Recreate constitution/ (the Constitution of Jamaica, as in force) and its commits.

Run from the repository root, with standard-library Python only:

    python tools/constitution/append.py --src DIR             # write constitution/ (current text)
    python tools/constitution/append.py --src DIR --commit    # write and commit both versions on HEAD
    python tools/constitution/append.py --src DIR --check     # compare the files with the sources

What it does:

1. Reads the English text of "Jamaica 1962 (rev. 2023)" from the Constitute Project
   (the Constitution of Jamaica, the Second Schedule to the Jamaica (Constitution) Order
   in Council 1962, as amended to the Constitution (Amendment of Sections 96(1) and
   121(1)) Act, 2023, Act 10 of 2023). It is saved as DIR/Jamaica_2023.service.json
   unless that file is already there.
2. Splits it into one file per section (constitution/section-NNN.md; a lettered section
   is section-003a.md; a repealed section keeps its file with the note the text prints)
   and one per schedule (constitution/schedule-NN.md). Each file starts with "# ", the
   number and the marginal note; subsection and paragraph labels are written as the
   printed Constitution has them: (1), (1A), (a), (i); schedule paragraphs as 1., 2.
3. Applies CORRECTIONS: the places where that edition departs from the official text,
   which is the consolidated text the Ministry of Justice publishes (MOJ_URL; pages
   authorised to L.N. 92C/2012) or, for later or misprinted words, the amending Act.
4. --commit: commits that text (version 1, in force 2023-07-31), then applies the
   Constitution (Amendment of Section 61) Act, 2024 (Act 5 of 2024) to section 61 as its
   section 2 directs and commits that (version 2, in force 2024-08-13). Author: the
   amending Act; committer: Lexifina; date: noon in Jamaica (17:00Z).
5. --check: (a) every file equals the source text with only the listed corrections
   applied (whitespace normalised); (b) word 4-grams of each file found in the
   official texts: DIR/moj.txt (a text extraction of the Ministry of Justice PDF, which
   is a scan with a machine-read text layer) and the amending Acts of 2011, 2015, 2017,
   2023 and 2024 as this repository already holds them under acts-of-parliament/.
"""
import argparse, hashlib, json, os, re, subprocess, sys, urllib.request
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "constitution")
CCP_URL = "https://www.constituteproject.org/service/html?cons_id=Jamaica_2023&lang=en"
CCP_PAGE = "https://www.constituteproject.org/constitution/Jamaica_2023?lang=en"
MOJ_URL = "https://laws.moj.gov.jm/library/statute/the-jamaica-constitution-order-in-council-1962"
MOJ_PDF = MOJ_URL + "/download"
ACT_2023 = "https://lipj.gov.jm/record/91336"
ACT_2024 = "https://lipj.gov.jm/record/91702"
ACT_2024_PDF = "https://lipj.gov.jm/cms/uploads/No_5_The_Constitution_Amendment_of_Section_61_Act_2024_6b9c47c7d6.pdf"
ACT_DIRS = [
    "acts-of-parliament/2011-012-charter-of-fundamental-rights-and-freedoms-constitutional-amendment-act",
    "acts-of-parliament/2011-013-constitution-of-jamaica-amendment-act",
    "acts-of-parliament/2015-014-constitution-amendment-local-government-act",
    "acts-of-parliament/2017-023-constitution-amendment-established-fund-payment-of-pensions-act",
    "acts-of-parliament/2023-010-constitution-of-jamaica-amendment-act",
    "acts-of-parliament/2024-005-constitution-amendment-of-section-61-act",
]
UA = {"User-Agent": "Mozilla/5.0 (compatible; lexifina-law-archive; +https://github.com/lexifina)"}
COMMITTER = ("Lexifina", "jamaica-law@lexifina.com")
RETRIEVED = "2026-12-09"

# Titles the source prints as a bare number: marginal note from the official arrangement of sections.
NOTES = {"104": "104. Appointment of Judges of the Court of Appeal"}

# (file, source text, official text, authority). Each must occur exactly once.
CORRECTIONS = [
    ("section-014", "awaiting trail", "awaiting trial", "Act 12 of 2011 (s. 14(4) as enacted)"),
    ("section-014", "as mientioned in", "as mentioned in", "Act 12 of 2011 (s. 14(3)(b) as enacted)"),
    ("section-020", "a defence force or of police officers", "a defence force or police officers", "official consolidation"),
    ("section-040", "on him by a such a court", "on him by such a court", "official consolidation"),
    ("section-064", "with the advice of the Prime Minister:", "with the advice to the Prime Minister:", "official consolidation (as printed)"),
    ("section-046", "a penalty of ten pounds", "a penalty of twenty dollars", "official consolidation"),
    ("section-066", "democratic sytem", "democratic system", "Act 14 of 2015, s. 2"),
    ("section-077", "under sections 67, 115", "under section 67, 115", "official consolidation"),
    ("section-096", "Commissions of Enquiry Law", "Commissions of Enquiry Act", "official consolidation"),
    ("section-096", "under that Law", "under that Act", "official consolidation"),
    ("section-100", "Commissions of Enquiry Law", "Commissions of Enquiry Act", "official consolidation"),
    ("section-100", "under that Law", "under that Act", "official consolidation"),
    ("section-106", "Commissions of Enquiry Law", "Commissions of Enquiry Act", "official consolidation"),
    ("section-106", "under that Law", "under that Act", "official consolidation"),
    ("section-110", "Council is of the value of five hundred pounds", "Council is of the value of one thousand dollars",
     "official consolidation"),
    ("section-110", "a right of the value of five hundred pounds", "a right of the value of one thousand dollars",
     "official consolidation"),
    ("section-121", "Commissions of Enquiry Law", "Commissions of Enquiry Act", "official consolidation"),
    ("section-121", "under that Law", "under that Act", "official consolidation"),
    ("section-133", "paid out of the Consolidated Fund\n", "paid out of the Consolidated Fund.\n", "Act 23 of 2017, s. 2"),
    ("schedule-02", "Counties and Parishes Law", "Counties and Parishes Act", "official consolidation"),
    ("schedule-03", "Commissions of Enquiry Law to", "Commissions of Enquiry Act to", "official consolidation"),
    ("schedule-03", "provisions of the Law shall not apply, that is say", "provisions of the Act shall not apply, that is to say", "official consolidation"),
    ("schedule-03", "under the Law shall", "under the Act shall", "official consolidation"),
]
SPACED = re.compile(r"\( ?(\d{1,3}[A-Z]?) ?\)")  # "( 4 )" -> "(4)"; the source's spacing only

REPEALED = {"5": "Act 18 of 1999", "6": "Act 18 of 1999", "21": "Act 12 of 2011", "22": "Act 12 of 2011",
            "23": "Act 12 of 2011", "24": "Act 12 of 2011", "26": "Act 12 of 2011", "50": "Act 12 of 2011"}

Q = "“"  # opening quote as the source writes it
QE = "”"
ENACT_49 = ("in accordance with the provisions of section 49 of the Constitution of Jamaica, "
            "and by the authority of the same, as follows:—" + QE + ".")
# Act 5 of 2024, s. 2: (old text, new text) for section 61, in the order of its paragraphs (a) to (e).
AMEND_2024 = [
    ("(1) In every Bill presented to the Governor-General for assent, other than",
     "(1) In every Bill presented to Parliament, other than"),                            # (a)(i)
    (" or a Bill for an Act to which section 50 of this Constitution refers, the words",
     ", the words"),                                                                      # (a)(ii)
    (Q + "Be it enacted by The Queen’s Most Excellent Majesty, by and with the advice and consent of the Senate and House",
     Q + "Be it enacted by the Parliament of Jamaica, by and with the advice and consent of the Senate and House"),  # (a)(iii)
    ("Constitution presented to the Governor-General for assent the words",
     "Constitution presented to Parliament the words"),                                  # (b)(i)
    (Q + "Be it enacted by The Queen’s Most Excellent Majesty, by and with the advice and consent of the Senate and the House of Representatives of Jamaica in accordance with the provisions of subsection (3)",
     Q + "Be it enacted by the Parliament of Jamaica, by and with the advice and consent of the Senate and the House of Representatives of Jamaica in accordance with the provisions of subsection (3)"),  # (b)(ii)
    (re.compile(r"\(3\) In every Bill presented to the Governor-General for assent under section 49.*?(?=\n\n\(5\))", re.S),
     "(3) In every Bill presented to Parliament under section 49 of this Constitution, other than a Bill to which "
     "section 49(3) applies, the words of enactment shall be as follows:—\n\n"
     + Q + "Be it enacted by the Parliament of Jamaica, by and with the advice and consent of the Senate and the "
     "House of Representatives of Jamaica (or the House of Representatives of Jamaica, as the case may be) " + ENACT_49
     + "\n\n(4) In every Bill presented to Parliament under section 49 of this Constitution, and to which section "
     "49(3) applies, the words of enactment shall be as follows:—\n\n"
     + Q + "Be it enacted by the Parliament and people of Jamaica, by and with the advice and consent of the Senate "
     "and the House of Representatives of Jamaica (or the House of Representatives of Jamaica, as the case may be) "
     + ENACT_49),                                                                         # (c)
    ("(5) In every Bill presented to the Governor-General for assent under sections 56 and 57",
     "(5) In every Bill presented to under sections 56 and 57"),                          # (d)(i), as the Act words it
    (Q + "Be it enacted by The Queen’s Most Excellent Majesty, by and with the advice and consent of the House of Representatives of Jamaica in accordance with the provisions of section 56",
     Q + "Be it enacted by the Parliament of Jamaica, by and with the advice and consent of the House of Representatives of Jamaica in accordance with the provisions of section 56"),  # (d)(ii)
    ("subsection (3) or subsection (5)", "subsection (3), subsection (4) or subsection (5)"),  # (e)
]

CHAPTERS = [  # (roman numeral, heading as the official text prints it)
    ("I", "Preliminary"), ("II", "Citizenship"), ("III", "Charter of Fundamental Rights and Freedoms"),
    ("IV", "The Governor-General"), ("V", "Parliament"), ("VI", "Executive Powers"), ("VII", "The Judicature"),
    ("VIII", "Finance"), ("IX", "The Public Service"), ("X", "Miscellaneous"),
]


class Node:
    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.parent, self.kids = tag, dict(attrs), parent, []

    def text(self):
        return "".join(k if isinstance(k, str) else k.text() for k in self.kids)


class Tree(HTMLParser):
    VOID = {"br", "img", "hr", "meta", "link", "input"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root", {}, None)
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.kids.append(n)
        if tag not in self.VOID:
            self.cur = n

    def handle_endtag(self, tag):
        c = self.cur
        while c is not self.root and c.tag != tag:
            c = c.parent
        if c is not self.root:
            self.cur = c.parent

    def handle_data(self, d):
        self.cur.kids.append(d)


def clean(t):
    return re.sub(r"\s+", " ", t).strip()


def bare_title(div):
    """True for a div headed by a number alone (a schedule paragraph, or section 104)."""
    first = next((k for k in div.kids if not isinstance(k, str)), None)
    return (first is not None and first.tag == "p" and "content" not in (first.attrs.get("class") or "")
            and re.fullmatch(r"\d+[A-Z]?", clean(first.text())) is not None)


def blocks(html):
    """Linear list of (kind, depth, label, text); kind is chapter, part, title or text."""
    tr = Tree()
    tr.feed(html)
    out = []

    def walk(n, depth, label):
        for k in n.kids:
            if isinstance(k, str) or k.tag == "h1":
                continue
            cls = k.attrs.get("class", "") or ""
            if k.tag == "h2":
                out.append(("chapter", 0, "", clean(k.text())))
            elif k.tag == "h3" or (k.tag == "p" and "content" not in cls and k.parent.tag == "div"):
                t = clean(k.text())
                out.append(("part" if t.startswith("PART ") else "title", 0, "", t))
            elif k.tag == "p" and "content" in cls:
                out.append(("text", depth, label, clean(k.text())))
                label = ""
            elif k.tag == "li":
                m = re.search(r"list-style-type:\s*'([^']*)'", k.attrs.get("style", "") or "")
                walk(k, depth + 1, m.group(1).strip() if m else "")
            elif k.tag in ("ol", "ul"):
                walk(k, depth, "")
            else:
                walk(k, depth + (1 if k.tag == "div" and bare_title(k) else 0), label)
                if k.tag == "div":
                    label = ""
    walk(tr.root, 0, "")
    return out


def slug(title):
    m = re.match(r"(\d+)([A-Z]?)(\.(\s|$)|$)", title)
    if m:
        return "section-%03d%s" % (int(m.group(1)), m.group(2).lower())
    m = re.match(r"(FIRST|SECOND|THIRD) SCHEDULE", title)
    if m:
        return "schedule-%02d" % (["FIRST", "SECOND", "THIRD"].index(m.group(1)) + 1)
    raise ValueError(title)


def sections(html):
    """[[file stem, title, chapter, part, [paragraphs]]] in source order.

    In a section every list label is a subsection or paragraph label: (1), (a), (i).
    In a schedule the outermost labels are paragraph numbers (1., 2.) and a paragraph
    the source heads with its bare number is written "2.—(1) ..." as printed.
    The source lists a repealed section as a numbered item of the section before it;
    it gets its own file."""
    res, chap, part, sched, pending = [], "", "", False, ""
    for kind, depth, label, text in blocks(html):
        if kind == "chapter":
            chap, part = text, ""
        elif kind == "part":
            part = text
        elif kind == "title":
            if sched and re.fullmatch(r"\d+", text):
                pending = text + ".—"
            elif re.match(r"\d+[A-Z]?(\.\s|$)|(FIRST|SECOND|THIRD) SCHEDULE", text):
                text = NOTES.get(text, text)
                if "SCHEDULE" in text:
                    sched, chap, part = True, "", ""
                res.append([slug(text), text, chap, part, []])
            elif res:
                res[-1][4].append(text)
        elif (kind == "text" and res and not sched and depth == 1 and label.isdigit()
              and text.startswith("[Repealed") and int(label) > int(re.match(r"\d+", res[-1][1]).group())):
            res.append([slug(label + "."), label + ".", res[-1][2], res[-1][3], [text]])
        elif kind == "text" and res:
            lab = "" if not label else (label + ". " if sched and depth == 1 else "(%s) " % label)
            res[-1][4].append(pending + lab + text)
            pending = ""
    return res


def render(sec):
    return "# " + sec[1] + "\n\n" + "\n\n".join(sec[4]) + "\n"


def corrected(secs):
    """{stem: text} with CORRECTIONS applied."""
    files = {s[0]: SPACED.sub(r"(\1)", render(s)) for s in secs}
    for stem, old, new, _ in CORRECTIONS:
        assert files[stem].count(old) == 1, (stem, old)
        files[stem] = files[stem].replace(old, new)
    return files


def amend_2024(text):
    for old, new in AMEND_2024:
        if isinstance(old, str):
            assert text.count(old) == 1, old
            text = text.replace(old, new)
        else:
            text, n = old.subn(lambda m: new, text)
            assert n == 1, old.pattern
    return text


def fetch(url, path):
    if not os.path.exists(path):
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=180) as r, open(path, "wb") as f:
            f.write(r.read())
    return open(path, "rb").read()


def load_source(src):
    raw = fetch(CCP_URL, os.path.join(src, "Jamaica_2023.service.json"))
    return json.loads(raw.decode("utf-8"))["html"], hashlib.sha256(raw).hexdigest()


def sha(src, name, url):
    try:
        return hashlib.sha256(fetch(url, os.path.join(src, name))).hexdigest()
    except Exception:
        return "(not fetched)"


def readme(secs, version, hashes):
    chap_rows, cur = [], None
    for s in secs:
        if s[0].startswith("schedule"):
            continue
        m = re.match(r"CHAPTER ([IVX]+)", s[2])
        num = m.group(1) if m else "?"
        if num != cur:
            chap_rows.append([num, s[1].split(".")[0], s[1].split(".")[0]])
            cur = num
        else:
            chap_rows[-1][2] = s[1].split(".")[0]
    heads = dict(CHAPTERS)
    nsec = sum(1 for s in secs if s[0].startswith("section"))
    nrep = len(REPEALED)
    lines = [
        "# The Constitution of Jamaica",
        "",
        "The Constitution of Jamaica, the Second Schedule to the Jamaica (Constitution) Order in Council 1962",
        "(S.I. 1962 No. 1550), in force from the appointed day, 6 August 1962; English is its only language.",
        "",
    ]
    if version == 1:
        lines += ["Version: as amended to the Constitution (Amendment of Sections 96(1) and 121(1)) Act, 2023",
                  "(Act 10 of 2023), in force 2023-07-31. Section 61 is not yet amended by Act 5 of 2024.", ""]
    else:
        lines += ["Version: as amended to the Constitution (Amendment of Section 61) Act, 2024 (Act 5 of 2024),",
                  "in force 2024-08-13. The Legal Information Portal of Jamaica publishes no later amendment as of",
                  RETRIEVED + "; the Constitution (Amendment) (Republic) Bill, 2024 has not been enacted.", ""]
    lines += [
        "%d section files (%d of them repealed, kept with the note the text prints; there is no section 25 in"
        % (nsec, nrep),
        "the printed text) and 3 schedule files: `section-NNN.md`, `section-003a.md`, `schedule-NN.md`.",
        "Each starts with the section number and marginal note; labels are written as printed: (1), (a), (i).",
        "",
        "| Chapter | Heading | Sections |",
        "|---|---|---|",
    ]
    lines += ["| %s | %s | %s–%s |" % (n, heads.get(n, ""), a, b) for n, a, b in chap_rows]
    lines += [
        "",
        "## Sources (retrieved %s)" % RETRIEVED,
        "",
        "- Text: Constitute Project, \"Jamaica 1962 (rev. 2023)\", %s" % CCP_PAGE,
        "  (service file sha256 `%s`)." % hashes["ccp"],
        "- Checked against the official consolidated text, Ministry of Justice laws portal,",
        "  %s (scanned reprint, pages authorised" % MOJ_URL,
        "  to L.N. 92C/2012; PDF sha256 `%s`), and the amending Acts of 2011, 2015, 2017 and" % hashes["moj"],
        "  2023 as the Legal Information Portal of Jamaica publishes them (acts-of-parliament/ in this repository).",
    ]
    if version == 2:
        lines += ["- Act 5 of 2024: %s (PDF sha256 `%s`)," % (ACT_2024, hashes["act2024"]),
                  "  applied as its section 2 directs. Paragraph (d)(i) deletes \"the Governor-General for assent\" from",
                  "  section 61(5) and puts nothing in its place, so the subsection reads \"presented to under sections",
                  "  56 and 57\" as the Act leaves it."]
    lines += [
        "",
        "## Where this text follows the official text, not the Constitute edition",
        "",
        "Spacing inside parentheses is normalised (\"( 4 )\" to \"(4)\"). The marginal note of section 104 is",
        "taken from the official arrangement of sections. The words below are as the official consolidation or",
        "the amending Act prints them:",
        "",
        "| File | Constitute edition | This text | Authority |",
        "|---|---|---|---|",
    ]
    for stem, old, new, why in CORRECTIONS:
        lines.append("| %s | %s | %s | %s |" % (stem, old.strip(), new.strip(), why))
    return "\n".join(lines) + "\n"


def write(files, secs, version, hashes):
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        os.remove(os.path.join(OUT, f))
    for stem, text in files.items():
        with open(os.path.join(OUT, stem + ".md"), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(readme(secs, version, hashes))


def git(*args, env=None):
    return subprocess.run(["git", "-c", "user.name=" + COMMITTER[0], "-c", "user.email=" + COMMITTER[1]] + list(args),
                          cwd=ROOT, check=True, capture_output=True, text=True, env=env).stdout.strip()


def commit(author, email, date, message):
    env = dict(os.environ, GIT_AUTHOR_NAME=author, GIT_AUTHOR_EMAIL=email, GIT_AUTHOR_DATE=date,
               GIT_COMMITTER_NAME=COMMITTER[0], GIT_COMMITTER_EMAIL=COMMITTER[1], GIT_COMMITTER_DATE=date)
    git("add", "-A", "--sparse", "constitution")
    git("commit", "-q", "-m", message, env=env)
    return git("rev-parse", "HEAD")


MSG1 = """The Constitution of Jamaica: as amended to Act 10 of 2023, 2023-07-31

The Constitution of Jamaica (the Second Schedule to the Jamaica (Constitution) Order in Council 1962),
as amended to the Constitution (Amendment of Sections 96(1) and 121(1)) Act, 2023 (Act 10 of 2023),
with Chapter III as the Charter of Fundamental Rights and Freedoms (Constitutional Amendment) Act, 2011
enacted it. {nsec} section files ({nrep} repealed sections keep the note the text prints) and 3 schedules.
Text: Constitute Project, "Jamaica 1962 (rev. 2023)", checked word by word against the official
consolidated text on the Ministry of Justice laws portal (to L.N. 92C/2012) and the amending Acts of
2011, 2015, 2017 and 2023; {ncor} places follow the official wording (constitution/README.md).

Kind: constitution
In-force: 2023-07-31
In-force-basis: assent to Act 10 of 2023 (31 July 2023); the Act names no commencement day
Source: {ccp}
Official-text: {moj}
Amending-act: {act}"""

MSG2 = """The Constitution of Jamaica: section 61 as amended by Act 5 of 2024, 2024-08-13

The Constitution (Amendment of Section 61) Act, 2024 (Act 5 of 2024), applied as its section 2 directs:
Bills are presented to Parliament, and the words of enactment name the Parliament of Jamaica (for a Bill
to which section 49(3) applies, the Parliament and people of Jamaica) in place of the Sovereign. The
Legal Information Portal of Jamaica publishes no later amendment of the Constitution as of {ret}.

Kind: constitution
In-force: 2024-08-13
In-force-basis: date of the Act (13 August 2024); the Act names no commencement day
Source: {act}
Source-pdf: {pdf}"""


def check(src, secs, files, current):
    """Print (a) source match count and (b) 4-gram coverage against the official texts."""
    v1 = corrected(secs)
    raw = {s[0]: SPACED.sub(r"(\1)", render(s)) for s in secs}
    norm = lambda t: re.sub(r"\s+", " ", t).strip()
    same = sum(norm(raw[k]) == norm(v1[k]) for k in raw)
    print("files equal to the source text: %d/%d (the other %d differ only by CORRECTIONS)"
          % (same, len(raw), len(raw) - same))
    on_disk = {f[:-3]: open(os.path.join(OUT, f), encoding="utf-8").read() for f in os.listdir(OUT)
               if f != "README.md"}
    print("files on disk equal to the rebuilt text: %d/%d" % (sum(on_disk.get(k) == v for k, v in current.items()),
                                                            len(current)))
    words = lambda t: re.findall(r"[a-z0-9]+", t.lower().replace("’", "'"))
    off = words(open(os.path.join(src, "moj.txt"), encoding="utf-8", errors="replace").read())
    for d in ACT_DIRS:
        names = git("ls-tree", "--name-only", "HEAD", d + "/").split()
        for n in names:
            off += words(git("show", "HEAD:" + n))
    grams = {tuple(off[i:i + 4]) for i in range(len(off) - 3)}
    tot = hit = 0
    low = []
    for k, t in sorted(current.items()):
        w = words(t.split("\n", 1)[1])
        g = [tuple(w[i:i + 4]) for i in range(len(w) - 3)]
        h = sum(x in grams for x in g)
        tot += len(g)
        hit += h
        if g and h / len(g) < 0.8:
            low.append("%s %.2f" % (k, h / len(g)))
    print("word 4-grams found in the official texts: %d/%d (%.1f%%); under 80%%: %s"
          % (hit, tot, 100 * hit / tot, ", ".join(low) or "none"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--commit", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.src, exist_ok=True)
    html, h_ccp = load_source(a.src)
    hashes = {"ccp": h_ccp, "moj": sha(a.src, "moj-constitution.pdf", MOJ_PDF),
              "act2024": sha(a.src, "act-2024-5.pdf", ACT_2024_PDF)}
    secs = sections(html)
    v1 = corrected(secs)
    v2 = dict(v1, **{"section-061": amend_2024(v1["section-061"])})
    nsec = sum(1 for k in v1 if k.startswith("section"))
    if a.commit:
        write(v1, secs, 1, hashes)
        c1 = commit("Act 10 of 2023", "act-2023-10@japarliament.gov.jm.invalid", "2023-07-31T12:00:00-05:00",
                    MSG1.format(nsec=nsec, nrep=len(REPEALED), ncor=len(CORRECTIONS), ccp=CCP_PAGE, moj=MOJ_URL,
                                act=ACT_2023))
        write(v2, secs, 2, hashes)
        c2 = commit("Act 5 of 2024", "act-2024-5@japarliament.gov.jm.invalid", "2024-08-13T12:00:00-05:00",
                    MSG2.format(ret=RETRIEVED, act=ACT_2024, pdf=ACT_2024_PDF))
        print(c1, c2)
    else:
        write(v2, secs, 2, hashes)
    if a.check:
        check(a.src, secs, v1, v2)
    print("%d files (%d sections, 3 schedules)" % (len(v2), nsec))


if __name__ == "__main__":
    main()
