import json
FPS=30;SRC=1303;FREEZE=1.5;N=SRC+int(FREEZE*FPS);DUR=N/FPS   # cierre congelado para la tarjeta final
G="""El -colesterol LDL salió perfecto,|pero un número|-de este examen|-que no te mostró|y puede venir|de tu familia.
Este examen|del corazón,|a+la mayoría|le basta con|hacérselo|una vez|en la vida.
Se llama|lipoproteína (a),|que es|una partícula|parecida|al colesterol malo,|y tu nivel|depende sobre todo|de tus genes.
En la última|guía del 2026|de prevención|cardiovascular,|la guía americana|pide que|todo adulto|se lo mida|aunque sea|una vez|en la vida.
¿Cuáles son|los valores?|Menor de 30|estás bien;|de 30 a 50|es una zona gris;|pero mayor de 50|ya está en riesgo.
Esto no significa|que te va a dar|un infarto,|pero debemos cuidar|con mucho más cuidado|los otros factores|de riesgo.
Importa, y mucho,|si hay infartos|en jóvenes|en tu familia.
Guarda este video|y pregúntale|a tu cardiólogo|por este examen."""
KEY=set('perfecto número mostró familia corazón vez vida lipoproteína (a) partícula malo genes 2026 americana adulto 30 50 bien gris riesgo infarto factores importa mucho infartos jóvenes guarda cardiólogo examen'.split())
def caps():
    ws=json.load(open('words.json'));i=0;L=[]
    for g in G.replace('\n','|').split('|'):
        W=[]
        for tok in g.split():
            a,b,w=ws[i];i+=1
            if tok[0]=='-':continue
            t=tok.replace('+',' ')
            W.append(dict(a=a,b=b,t=t,k=any(q.strip('.,;:¿?').lower() in KEY for q in t.split()) and not(t=='examen' and i<60)))
        L.append(dict(w=W,a=W[0]['a']-.05,b=W[-1]['b']+.35))
    assert i==len(ws),(i,len(ws))
    for p,q in zip(L,L[1:]):
        if q['a']-p['b']<.25:p['b']=q['a']
    return L
if __name__=='__main__':
    c=caps();json.dump(c,open('caps.json','w'),ensure_ascii=False);print(N,DUR)
    for x in c:print(round(x['a'],2),round(x['b'],2),' '.join(w['t'] for w in x['w']))
