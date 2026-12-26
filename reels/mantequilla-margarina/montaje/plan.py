import json
# (clip, inicio, fin, zoom0, zoom1)
SEG=[(1,.06,3.64,1.0,1.03),(6,.56,2.80,1.05,1.07),(6,2.80,7.26,1.0,1.05),(3,.533,1.33,1.03,1.03),(3,1.33,4.50,1.0,1.03),(3,4.64,8.20,1.06,1.03),
(4,.30,1.86,1.0,1.0),(4,1.96,8.76,1.05,1.0),(4,8.98,13.70,1.07,1.10),
(5,.46,4.66,1.0,1.04),(5,4.74,9.16,1.06,1.03),(5,22.50,25.46,1.0,1.02),(5,25.46,28.14,1.07,1.07),(5,28.46,30.78,1.0,1.03),(5,30.78,34.98,1.05,1.0)]
FREEZE=.9;FPS=30
SEG=[(c,round(a*30)/30,round(b*30)/30,p,q) for c,a,b,p,q in SEG]
D=sum(s[2]-s[1] for s in SEG[:4])-6.3
DUR=sum(s[2]-s[1] for s in SEG)+FREEZE;N=round(DUR*30)
def out(c,s):
    t=0;best=None
    for k,a,b,*_ in SEG:
        if k==c:
            if s<a and best is not None:return best
            if s<=b:return t+max(s,a)-a
            best=t+b-a
        t+=b-a
    return best
# corte (clip, desde, hasta) -> palabras usadas; '_' une dos palabras oídas en un solo rótulo
G={1:["¿Mantequilla o","margarina","para tu arepa?","La pista","la tienes","en el dedo"],
6:["La mantequilla","es más natural,","sí,","pero más de","la mitad de","su grasa es","saturada,","la que sube","el colesterol","malo."],
3:["Por otro lado,","la margarina","se ganó su","mala fama","por las","grasas trans,","pero hoy","muchas ya","no las tienen,","pero no todas","son iguales"],
4:["Aquí te doy","una manera","de probar:","recién sacada","de la nevera,","tócala:","la blandita,","de pote,","suele tener","menos grasa","saturada","que la dura,","la de barra.","Y voltea","el envase:","si dice","parcialmente","hidrogenada,","no la compres"],
5:["Entonces,","entre las dos","gana la","margarina blanda","y sin","grasas trans.","Pero la campeona","ni siquiera","estaba en","la pelea:","el aceite","de oliva","o el aguacate.","¿Y tú amas","la mantequilla?","Poquito y de","vez en cuando.","Lo que cuenta","es lo de","los días.","Escríbeme:","¿eres equipo","mantequilla","o equipo","margarina?","Y sígueme,","que aquí te","enseño a","cuidar","tu corazón","sin miedo","y conciencia"]}
RANGE={2:7,3:(3,99)}
SHOW={"conciencia":"con ciencia","los":"todos los"}
G={k:G[k] for k in(1,6,3,4,5)}
KEY=set('mantequilla margarina dedo consulta trans iguales tócala blandita menos saturada natural colesterol malo parcialmente hidrogenada gana blanda campeona oliva aguacate poquito todos sígueme corazón miedo ciencia equipo duda'.split())
import re
def caps():
    raw=json.load(open('raw.json'));L=[]
    for c,gs in G.items():
        W=raw[c-1]
        i=0
        for g in gs:
            x=[]
            for w in g.split():
                a,b,o=W[i]
                n=lambda s:re.sub(r'\W','',s).lower()
                assert n(w)==n(o) or (c,o)==(5,'la') or (n(w),n(o))==('de','que'),(c,i,w,o)
                if (c,i)==(4,0):a=.42
                if (c,i)==(3,0):a=.56
                if (c,i)==(5,0):a=.5
                if o=='aguacate' and c==5:b=9.12
                if c==5 and n(o)=='y' and a>20:a=max(a,22.5)
                if c==5 and n(o)=='escríbeme':a=27.52
                t=SHOW.get(n(w),w) if (c==5 and i>20) else w
                x.append(dict(a=out(c,a),b=out(c,b),t=t,k=any(n(z) in KEY for z in t.split()),o=o));i+=1
            L.append(dict(w=x,a=x[0]['a']-.05,b=x[-1]['b']+.35))
        assert i==len(W),(c,i,len(W),W[i:])
    for p,q in zip(L,L[1:]):
        if q['a']-p['b']<.25:p['b']=q['a']
    return L
if __name__=='__main__':
    C=caps();json.dump(C,open('caps.json','w'),ensure_ascii=False);print('DUR',DUR,N,'D',D)
    t=0
    for s in SEG:print('  seg',round(t,2),s[:3]);t+=s[2]-s[1]
    for c in C:print(round(c['a'],2),round(c['b'],2),' '.join(w['t'] for w in c['w']))
