import json
# (clip, inicio, fin) en segundos de cada toma original
SEG=[(1,0,4.6),(2,.5,3.8+1/15),(3,.4,5.75),(3,6.25,9.65),(3,10.2,14.95),(3,16.0,18.7),(3,18.95,27.1),(3,27.6,29.6),(4,.35,10.1),(5,.65,6.5)]
SEG=[(c,round(a*30),round(b*30)) for c,a,b in SEG]  # en cuadros
ZO=[(1,1.05),(1.07,1.03),(1,1.02),(1.05,1.06),(1,1.03),(1.06,1.10),(1,1.04),(1.07,1.12),(1.0,1.06),(1.03,1.0)]
FREEZE=39;N=sum(b-a for _,a,b in SEG)+FREEZE;DUR=N/30
START=[];_t=0
for _,a,b in SEG:START.append(_t);_t+=b-a
def out(c,s):
    r=None
    for (k,a,b),st in zip(SEG,START):
        if k==c and s*30<=b+3: return (st+max(0,s*30-a))/30
        if k==c:r=(st+b-a)/30
    return r
G={1:"Si tienes|diabetes,|cuidar|tu corazón|cabe en|una mano:|cinco dedos,|cinco cosas.",
2:"El azúcar|es solo uno.|Tu corazón|necesita|los cinco.",
3:"Tu azúcar:|hazte la|hemoglobina|glicosilada.|Ella te dice|cómo te ha ido|en los últimos|tres meses.|Tu tensión:|para la mayoría,|menos de|130 /80.|Tu colesterol|malo, el LDL:|con diabetes,|la meta suele|ser más baja.|El que casi|todos olvidan:|los riñones.|Un examen|de orina|con evaluación|de la albúmina,|al menos|una vez al año.|Ellos te pueden|orientar si|tus riñones|o tus arterias|necesitan ayuda.|Y el cigarrillo:|cero.",
4:"Y porque|en un estudio|con más de|270 mil|personas con|diabetes tipo 2,|las que tenían|los cinco|bajo control|no tuvieron|más infartos|que las personas|sin diabetes.",
5:"¿Cuántos dedos|tienes tú|al día?|Escríbeme|el número|y sígueme,|que en el próximo|te explico|el de los|riñones."}
KEY=set('diabetes corazón mano cinco azúcar glicosilada tres meses tensión 130 /80 malo ldl más baja riñones orina albúmina año cigarrillo cero 270 mil infartos cuántos número sígueme arterias control'.split())
def caps():
    ws=json.load(open('words.json'));L=[]
    for c,g in G.items():
        x=ws[str(c)];i=0
        for q in g.split('|'):
            n=len(q.split());W=[]
            for (a,b,_),t in zip(x[i:i+n],q.split()):
                W.append(dict(a=out(c,a),b=out(c,b),t=t,k=t.strip(':,.¿?').lower() in KEY))
            i+=n;L.append(dict(w=W,a=W[0]['a']-.04,b=W[-1]['b']+.35))
        assert i==len(x),(c,i,len(x))
    for p,q in zip(L,L[1:]):
        if q['a']-p['b']<.25:p['b']=q['a']
    return L
if __name__=='__main__':
    C=caps();json.dump(C,open('caps.json','w'),ensure_ascii=False);print('N',N,DUR,[round(s/30,2) for s in START])
    print(' '.join(f"{c['a']:.2f}[{' '.join(w['t'] for w in c['w'])}]" for c in C))
