import json
# (clip, inicio, fin) en cuadros de 30 fps
SEG=[(1,0,179),(6,0,129),(6,147,274),(6,288,442),(2,0,196),(3,15,255),(4,18,351),(5,16,232)]
FREEZE=36; FPS=30
START=[];_t=0
for _c,_a,_b in SEG: START.append(_t);_t+=_b-_a
N=_t+FREEZE; DUR=N/FPS
fix={'Vuelve a':'¿Subes','salir,':'salir?','le preguntamos':'preguntamos','conciencia.':'con ciencia','síntomas,':'síntomas,','exámenes':'exámenes:'}
KEY=set('imagina camiones oxígeno menos más viajes rápido subes escaleras corazón sangre palpitaciones cansancio aire sano anemia insuficiencia cardíaca síntomas hemoglobina hematología ferritina hierro reservas qué cansada sígueme ciencia miedo médico no'.split())
G=["¿Subes unas escaleras|y sientes que|el corazón|se te quiere salir?|A veces la causa|no está en|tu corazón,|está en tu sangre.",
"Imagina que|tu hemoglobina|son camiones|que reparten|oxígeno|por todo tu cuerpo.",
"Si tienes anemia,|hay menos|camiones.|¿Y qué hace|tu corazón?",
"Los pone|a dar más viajes.|Por eso|late más rápido|y pues|trabaja de más.",
"Por eso puedes|sentir|palpitaciones,|cansancio|o falta de aire,|aunque tu corazón|esté totalmente|sano.",
"Pero si tienes|insuficiencia cardíaca,|la anemia|puede empeorar|tus síntomas.|Por eso los|cardiólogos también|preguntamos por|la hemoglobina.",
"Pregúntale a|tu médico por|dos exámenes:|la hematología|completa|y la ferritina,|que habla de|tus reservas|de hierro.|Y por favor,|no tomes hierro|por tu cuenta:|primero hay|que saber|por qué te falta.",
"Envíale este video|a esa persona|que siempre dice|«estoy cansada».|Y sígueme, que aquí|cuidamos el corazón|sin miedo|y con ciencia."]
def caps():
    raw=json.load(open('raw.json'));L=[]
    for (c,a,b),st,g in zip(SEG,START,G):
        ws=[w for w in raw[str(c)] if a/30-.2<=(w[0]+w[1])/2<b/30+.2]
        if c==1: ws=[[0,.4,'x']]+ws[2:]
        if c==3: k=[w[2] for w in ws].index('le');ws=ws[:k]+[[ws[k][0]+.5,ws[k+1][1],'x']]+ws[k+2:]
        if c==5: ws=ws[:-1]+[[7.18,7.3,'x'],[7.3,7.58,'x']]
        i=0
        for x in g.split('|'):
            t=x.split();W=ws[i:i+len(t)];i+=len(t)
            o=[dict(a=round((st-a)/30+max(w[0],a/30),3),b=round((st-a)/30+w[1],3),t=q,k=q.strip('¿?.,:«»').lower() in KEY) for w,q in zip(W,t)]
            L.append(dict(w=o,a=o[0]['a']-.05,b=o[-1]['b']+.35))
        assert i==len(ws),(c,i,len(ws))
    L[0]['a']=-1
    for p,q in zip(L,L[1:]):
        if q['a']-p['b']<.25:p['b']=q['a']
    return L
if __name__=='__main__':
    json.dump(caps(),open('caps.json','w'),ensure_ascii=False);print('N',N,DUR,START)
    for c in caps():print(round(c['a'],2),round(c['b'],2),' '.join(w['t'] for w in c['w']))
