#!/usr/bin/env python3
"""Garde un livre d'Internet Archive dans la bibliothèque du site.

  python3 scripts/garder_livre.py ID [ID...]     textes entiers et passages où le nom paraît
  python3 scripts/garder_livre.py                 tous les livres cités qui n'ont pas encore de copie

Une œuvre encore protégée : ajouter d'abord son ID à « proteges » dans pieces/bibliotheque/catalogue.json ;
seuls de courts passages sont alors gardés. Ensuite, donner un titre en français dans « titres »,
puis lancer scripts/bibliotheque.py.
"""
import concurrent.futures as cf, gzip, html, json, os, re, subprocess, sys, time, urllib.request

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B = "pieces/bibliotheque/"
PROT = json.load(open(B + "catalogue.json"))["proteges"]
NOM = r"A?[Pp]ing[ou]n\w*|(?:Ad)?Pigon\w*|Picon\w*|Pignon[ei]\w*|Pinzon\w*|Malilepor\w*"
RP = re.compile(rf"\b(?:{NOM})")
RX = re.compile(rf"\b(?:{NOM}|Pingu[ie]\w*|Beg[ou]n?\b|Begon\w*|Bigon\w*|Pinger\w*|Maul[ée]vrier)")


def lit(u):
    for k in range(4):
        try:
            return urllib.request.urlopen(u, timeout=60).read()
        except Exception as e:
            err = e
            time.sleep(2 * (k + 1))
    raise err


def garde(i):
    m = json.loads(lit(f"https://archive.org/metadata/{i}"))
    meta = m["metadata"]
    f = [x["name"] for x in m["files"] if x["name"].endswith("_djvu.txt")]
    if not f:
        return f"{i} : pas de texte en ligne"
    x = lit(f"https://archive.org/stream/{i}/{urllib.request.quote(f[0])}").decode("utf-8", "replace")
    if "<pre>" in x:
        x = html.unescape(x.split("<pre>", 1)[1].rsplit("</pre>", 1)[0])
    if len(x) < 5000 or "<!DOCTYPE" in x[:300]:
        return f"{i} : texte illisible"
    un = lambda v: ", ".join(v) if isinstance(v, list) else v or ""
    tete = f"{un(meta['title'])}\n{un(meta.get('creator'))}\n{un(meta.get('date'))}\nSource : https://archive.org/details/{i}\nTexte lu par une machine : la page imprimée fait foi.\n\n"
    prot = i in PROT
    if not prot:
        open(f"{B}textes/{i}.txt.gz", "wb").write(gzip.compress((tete + x).encode(), 9, mtime=0))
    large, cap = (130, 8) if prot else (260, 60)
    h = [a.span() for a in RP.finditer(x)]
    if len(h) < cap and not (prot and h):
        h = sorted(set(h + [a.span() for a in RX.finditer(x)]))
    out, fin = [], -1
    for a, b in h:
        if a >= fin:
            fin = min(len(x), b + large)
            out.append(f"[{100 * a / len(x):.1f} % du volume] … " + re.sub(r"\s+", " ", x[max(0, a - large):fin]).strip() + " …")
    if out:
        note = "" if len(out) <= cap else f"Les {cap} premiers passages sur {len(out)}.\n"
        open(f"{B}passages/{i}.txt", "w").write(tete + note + "\n" + "\n\n".join(out[:cap]) + "\n")
    return f"{i} : {un(meta['title'])[:90]}, {un(meta.get('date'))}, {len(out)} passages"


ids = sys.argv[1:] or re.findall(r"livre sans copie : (\S+)", subprocess.run(
    [sys.executable, "scripts/bibliotheque.py", "--verifier"], capture_output=True, text=True).stdout)
with cf.ThreadPoolExecutor(5) as ex:
    for f in cf.as_completed([ex.submit(garde, i) for i in ids]):
        try:
            print(f.result(), flush=True)
        except Exception as e:
            print("échec :", e, flush=True)
