import json,re
d=json.load(open('falas.json'))
R=[tuple(x) for x in json.load(open('trocas.json'))]
caps=[]
for f in d['falas']:
    w=[list(x) for x in f['w']]
    for a,b in R:
        A=a.split();i=0
        while i<=len(w)-len(A):
            seg=[re.sub(r'[^\wáéíóúãõâêôç]','',x[0].lower()) for x in w[i:i+len(A)]]
            if seg==A:
                tail=re.search(r'[.,?!:]*$',w[i+len(A)-1][0]).group()
                w[i:i+len(A)]=[[k+(tail if j==len(b.split())-1 else ''),w[i][1]+0.2*j] for j,k in enumerate(b.split())]
            i+=1
    g=[];cur=[]
    for x in w:
        L=sum(len(y[0])+1 for y in cur)
        if cur and (L+len(x[0])>15 or len(cur)>=3 or re.search(r'[.,?!:]$',cur[-1][0])): g.append(cur);cur=[]
        cur.append(x)
    if cur: g.append(cur)
    for i,c in enumerate(g):
        caps.append([c[0][1], g[i+1][0][1] if i+1<len(g) else f['fim']+.12, ' '.join(y[0] for y in c).upper().rstrip('.,:')])
json.dump(dict(dur=d['dur']+.35,L=[[f['ini'],f['fim']] for f in d['falas']],W=[f['w'] for f in d['falas']],caps=caps),open('data.json','w'),ensure_ascii=False)
open('data.js','w').write('window.D='+open('data.json').read())
print(len(caps),[c[2] for c in caps][:60])
