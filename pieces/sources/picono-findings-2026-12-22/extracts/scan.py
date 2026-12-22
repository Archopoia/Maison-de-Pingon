import re, os, sys, glob, unicodedata
# tolerant regex for Pingon/Pigon/Picon/Pincon families
SEP = r'[\s\-\.,;:\'’]*'
CORE = r'[pb][il1!|][nm]{0,2}[cg][cg]?[o0e][nm]'
RX = re.compile(r'(?<![a-z])' + CORE + r'[a-z]{0,4}', re.I)
def norm(s):
    s = unicodedata.normalize('NFKD', s)
    return ''.join(c for c in s if not unicodedata.combining(c))
files = sys.argv[1:]
for f in files:
    try:
        t = open(f, encoding='utf-8', errors='ignore').read()
    except Exception as e:
        continue
    lines = t.split('\n')
    hits = []
    for i, l in enumerate(lines):
        ln = norm(l)
        # also join with next line for hyphenation
        for m in RX.finditer(ln):
            w = m.group(0)
            hits.append((i+1, w, l.strip()))
    if hits:
        print(f'=== {os.path.basename(f)}: {len(hits)}')
        for h in hits:
            print(f'  {h[0]} [{h[1]}] {h[2][:150]}')
