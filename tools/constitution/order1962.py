"""Check constitution/order-in-council-1962/ (the Jamaica (Constitution) Order in Council 1962, preamble, sections 1
to 22 and First Schedule) against two plain-text readings of the official PDF.

    python -X utf8 tools/constitution/order1962.py LAYER.txt OCR.txt [--repo .]

LAYER.txt: the text layer of pages 1 to 16 of the Ministry of Justice PDF
(https://laws.moj.gov.jm/library/statute/the-jamaica-constitution-order-in-council-1962), e.g. from any PDF text
extractor; OCR.txt: an OCR reading of the same pages (e.g. Tesseract, eng). The script splits the held files and both
readings into lower-case words (line-end hyphens joined), aligns the files with each reading, and prints every stretch
of the held text that differs from both readings. Headings (lines starting with '#') are skipped. Standard library only.
"""
import difflib
import os
import re
import sys


def words(text):
    text = re.sub(r"-\s*\n\s*", "", text)
    return re.findall(r"[a-z0-9]+", text.lower())


def held(repo):
    folder = os.path.join(repo, "constitution", "order-in-council-1962")
    names = ["preamble.md"] + ["section-%03d.md" % i for i in range(1, 23)] + ["schedule-01.md"]
    out = []
    for name in names:
        lines = open(os.path.join(folder, name), encoding="utf-8").read().split("\n")
        out.append("\n".join(x for x in lines if not x.startswith("#")))
    return words("\n".join(out))


def differing(src, tgt):
    bad = set()
    for op, _a, _b, c, d in difflib.SequenceMatcher(None, src, tgt, autojunk=False).get_opcodes():
        if op != "equal":
            bad.update(range(c, d))
    return bad


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    repo = sys.argv[sys.argv.index("--repo") + 1] if "--repo" in sys.argv else "."
    if "--repo" in sys.argv:
        args.remove(repo)
    t = held(repo)
    a = words(open(args[0], encoding="utf-8").read())
    b = words(open(args[1], encoding="utf-8").read())
    both = sorted(differing(a, t) & differing(b, t))
    groups = []
    for i in both:
        if groups and i == groups[-1][-1] + 1:
            groups[-1].append(i)
        else:
            groups.append([i])
    print("%d words held; %d words differ from both readings" % (len(t), len(both)))
    for g in groups:
        print("  " + " ".join(t[j] for j in g))


if __name__ == "__main__":
    main()
