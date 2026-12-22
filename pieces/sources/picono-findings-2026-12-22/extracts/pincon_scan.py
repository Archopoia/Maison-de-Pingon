import re,glob,os,sys
pat=re.compile(r"\b(?:de\s+)?[pP][iIl1][nN][cCeEç][oO0][nN]?[iuoy]?[sS]?\b|\b[pP]in[cç]on\w*|\b[pP]incon\w*|\b[pP][il1]ncon\w*", re.U)
files=[]
for d in ['corpus','../sources','../followup','../']:
    files+=glob.glob(d+'/*.txt')
files+=['goussancourt-1643.txt','goussancourt-1663.txt']
files=sorted(set(files))
print('files',len(files))
for f in files:
    try: lines=open(f,encoding='utf-8',errors='ignore').read().split('\n')
    except: continue
    for i,l in enumerate(lines):
        s=re.sub(r'\s+',' ',l)
        for m in pat.finditer(s):
            print(os.path.basename(f), i+1, '|', s[max(0,m.start()-90):m.end()+90])
