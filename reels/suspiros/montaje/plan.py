import json
SEG=[(1,.06,7.12),(2,.5,5.33),(3,.5,9.55),(4,0,5.7),(5,.42,6.22),(5,6.72,10.3),(6,.45,6.65)]
Z=[(1.10,1.16),(1.16,1.12),(1.10,1.10),(1.12,1.18),(1.10,1.10),(1.15,1.18),(1.10,1.14)]
FREEZE=1.0;FPS=30
nf=[round((b-a)*30) for _,a,b in SEG];N=sum(nf)+30;DUR=N/30
ST=[sum(nf[:i])/30 for i in range(len(nf))]
def out(c,s):
    for (k,a,b),t in zip(SEG,ST):
        if k==c and s<=b:return t+max(0,s-a)
B=[(4.15,7.06),(21.8,23.62),(34.2,36.05)]
KEY=set('suspiras corazón consulta suspiro cardíaco normal doce hora pulmones abrir estrés ansiedad cansancio aire caminar acostarte hinchan pies palpitaciones revisamos envíaselo sígueme miedo ciencia'.split())
G={1:"Si tú suspiras así|todo el día,|tu corazón|probablemente|no es el que|esté hablando",
2:"Me lo preguntan|en consulta:|“Doctora, yo|suspiro mucho,|¿será que tengo|un problema|cardíaco?”",
3:"Suspirar es normal.|Lo haces unas|doce veces|por hora,|casi sin|darte cuenta.|Es la forma|de que tus pulmones|se vuelven a|abrir por completo",
4:"Pero… ¿y si|suspiras|mucho más?|Muchas veces|es estrés,|ansiedad|o cansancio|acumulado",
5:"Lo que sí quiero|que me cuentes|es si te falta|el aire|al caminar|o al acostarte,|si se te hinchan|los pies|o si sientes|palpitaciones.|Ahí sí|revisamos|el corazón",
6:"Envíaselo|a esa persona|que suspira|todo el día.|Y sígueme,|que aquí cuidamos|el corazón|sin miedo|y con ciencia"}
def caps():
    R=json.load(open('raw.json'));L=[]
    for c in range(1,7):
        ws=R[str(c)]
        if c==6:a,b,_=ws[-1];ws=ws[:-1]+[[a,a+.12,'con'],[a+.12,b,'ciencia']]
        i=0
        for g in G[c].split('|'):
            T=g.split();x=ws[i:i+len(T)];i+=len(T);W=[]
            for t,(a,b,_) in zip(T,x):
                a=out(c,a);W.append(dict(a=a,b=max(a+.1,out(c,b) or a+.3),t=t,k=t.lower().strip('.,¿?“”:') in KEY))
            L.append(dict(w=W,a=max(0,W[0]['a']-.05),b=W[-1]['b']+.3))
        assert i==len(ws),(c,i,len(ws))
    for p,q in zip(L,L[1:]):
        if q['a']-p['b']<.3:p['b']=q['a']
    return L
if __name__=='__main__':
    json.dump(caps(),open('caps.json','w'),ensure_ascii=False);print(N,DUR,ST)
    for c in caps():print(round(c['a'],2),round(c['b'],2),' '.join(w['t'] for w in c['w']),end=' / ')
