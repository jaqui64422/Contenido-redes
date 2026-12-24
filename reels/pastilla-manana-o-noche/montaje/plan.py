import json
# (inicio, fin) en el original
SEG=[(0,5.75),(9.9,19.95),(24.8,28.55),(31.0,37.1),(40.55,58.6)]
FREEZE=1.2; FPS=30
def out(s):
    t=0
    for a,b in SEG:
        if s<=b: return t+max(0,s-a)
        t+=b-a
DUR=sum(b-a for a,b in SEG)+FREEZE
fix={'pastillada':'pastilla','atención':'tensión','levantas':'levantes','noticia':'noticia:','días':'días,','café':'café','sí':'sí:','conciencia':'con ciencia'}
KEY=set('mañana noche tensión noticia protegen igual corazón no olvida café cepillo diurético orinar médico sígueme ciencia miedo todos'.split())
def caps():
    ws=json.load(open('words.json'));L=[];cur=[]
    groups="ahora me tomo|la pastillada de la atención|en la mañana|o en la noche|me lo preguntan|muchísimo en consulta|y te tengo una|buena noticia|estudios grandes|compararon las|dos opciones|y protegen|de igual manera|tu corazón|entonces ¿cuál es|la mejor hora|la que no|se te olvida|pega tu pastilla|algo que haces|todos los días|como tu café|en la mañana|o tu cepillo|de dientes|en la noche|eso sí|si tomas un|diurético|suele ir mejor|en la mañana|para que no te|levantas a orinar|varias veces|y antes de|cambiar de hora|por favor|háblalo con|tu médico|y tú la tomas|en la mañana|o en la noche|escríbemelo|aquí abajo|y sígueme|para cuidar|tu corazón|sin miedo|y conciencia".split('|')
    i=0
    for g in groups:
        n=len(g.split());x=ws[i:i+n];assert [w[2].lower() for w in x]==g.replace('¿','').split(),(g,x);i+=n
        W=[]
        for a,b,w in x:
            t=fix.get(w,w)
            W.append(dict(a=out(a),b=out(b),t=t,k=any(q.strip(':,') in KEY for q in t.split())))
        L.append(dict(w=W,a=W[0]['a']-.05,b=W[-1]['b']+.35))
    assert i==len(ws)
    def rep(j,k,t): L[j]['w'][k]['t']=t
    rep(0,0,'¿A qué hora');rep(3,3,'noche?');rep(14,1,'¿cuál');rep(15,2,'hora?');rep(14,0,'Entonces,')
    rep(18,0,'Pega');rep(19,0,'a algo');rep(4,0,'Me');rep(26,0,'Eso');rep(39,0,'¿Y');rep(41,3,'noche?');rep(42,0,'Escríbemelo')
    for p,q in zip(L,L[1:]): p['b']=min(p['b'],q['a']) if q['a']-p['b']<.25 else p['b']
    for p,q in zip(L,L[1:]):
        if 0<q['a']-p['b']<.25:p['b']=q['a']
    return L
if __name__=='__main__':
    json.dump(caps(),open('caps.json','w'),ensure_ascii=False);print('DUR',DUR)
    for c in caps():print(round(c['a'],2),round(c['b'],2),' '.join(w['t'] for w in c['w']))
