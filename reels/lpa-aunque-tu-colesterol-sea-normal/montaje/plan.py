import json
# (clip, inicio, fin, zoom inicial, zoom final)
SEG=[(1,0,4.85,1,1.05),(2,.42,6.0,1.07,1.10),(3,.42,6.45,1.0,1.04),(4,.5,8.1,1.05,1.05),(5,.3,5.84,1.0,1.03),(5,5.84,8.5,1.07,1.09),(5,8.78,13.8,1.0,1.05),(6,.5,5.4,1.06,1.08),(7,.22,1.95,1.0,1.03)]
FREEZE=2.2; FPS=30
DUR=sum(s[2]-s[1] for s in SEG)+FREEZE
def out(c,s):
    t=0;r=None
    for k,a,b,*_ in SEG:
        if k==c:
            if s<=b: return t+max(0,s-a)
            r=t+b-a
        t+=b-a
    return r
G={1:"¿Sabías que|aunque tengas|el *colesterol|*malo _ *normal,|tu *riesgo|*cardiovascular|puede estar|*elevado?",
2:"¿Por qué?|Te presento|la *lipoproteína *(a),|una partícula|parecida|al *colesterol *malo|y *se~hereda.",
3:"¿Por qué~importa?|Si está *alta,|tu *riesgo|de *infarto *sube,|aunque tu *LDL,|colesterol malo,|esté *normal",
4:"¿Y cuánto|es *alto?|Menos de *30|es *deseable.|De *30 a *50|es una|*zona *gris|y más de *50|definitivamente|es *elevado.",
5:"Se mide|*una *vez|*en *la *vida.|Las guías|recomiendan|medirla|al menos|*una *vez|en toda|tu vida.|No *baja *mucho|ni con *dietas|ni con *estatinas.|Y en este caso|lo que hacemos es|*controlar *más|todos los otros|*factores de *riesgo",
6:"¿A quién se|la pedimos?|Pídela si hubo|un *infarto *joven|o *colesterol *alto|en tu *familia.",
7:"¿Y te la han|*medido|alguna vez?"}
def caps():
    ws=json.load(open('words.json'));L=[]
    for c,g in G.items():
        w=ws[str(c)];i=0
        # uniones de palabras mal separadas por la transcripción
        if c==3: w=[[w[0][0],.42+.25,'por'],[.67,w[1][1],'x']]+w[2:]
        if c==6: w=w[:5]+[[w[5][0],w[6][1]-.02,'pidela'],[w[6][1],w[6][1]+.15,'si'],[w[6][1]+.15,w[7][1],'hubo']]+w[8:]
        for grp in g.split('|'):
            W=[]
            for t in grp.split():
                a,b,_=w[i];i+=1
                if t=='_':continue
                W.append(dict(a=round(out(c,a),3),b=round(out(c,b),3),t=t.strip('*').replace('~',' '),k=t[0]=='*'))
            L.append(dict(w=W,a=W[0]['a']-.05,b=W[-1]['b']+.35))
        assert i==len(w),(c,i,len(w),w)
    for p,q in zip(L,L[1:]):
        if q['a']-p['b']<.25:p['b']=q['a']
    return L
if __name__=='__main__':
    json.dump(caps(),open('caps.json','w'),ensure_ascii=False);print('DUR',DUR)
    for c in caps():print(round(c['a'],2),round(c['b'],2),' '.join(w['t'] for w in c['w']))
