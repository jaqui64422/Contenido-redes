import json,glob
FPS=30;FREEZE=1.4
U='tomas/'  # carpeta con las 5 tomas originales
# toma, primer y último cuadro
SEG=[('ddf',2,138),('c46',2,361),('87a',2,417),('330',1,346),('129',1,244)]
SRC={k:glob.glob(U+k+'*.mp4')[0] for k,_,_ in SEG}
OFF={};n=0
for k,a,b in SEG: OFF[k]=(n-a)/FPS;n+=b-a
NF=n;N=n+round(FREEZE*FPS);DUR=N/FPS
o=lambda k,t:round(OFF[k]+t,3)
fix={'triglicerios':'triglicéridos','150':'150','y500':'500','conciencia.':'con ciencia','noticia,':'noticia:','Enviale':'Envíale','tomando.':'tomando','5':'5'}
KEY=set('frituras triglicéridos altos tomando azúcar harinas refinadas alcohol hígado jugo refresco traguitos 150 499 500 deseable riesgo páncreas noticia hábitos 5 10 20 30% % peso camina sígueme miedo ciencia exámenes'.split())
G={'ddf':"¿Dejaste las|frituras y|tus triglicéridos|siguen altos?|Mira lo que|te estás tomando",
'c46':"Los triglicéridos|son energía|guardada.|Cuando te sobra|azúcar,|harinas refinadas|o alcohol,|tu hígado|lo convierte en|triglicéridos.|Por eso el jugo,|el refresco|y los traguitos|también cuentan.",
'87a':"Busca tu|examen.|En ayunas,|menos de 150|es lo deseable.|De 150 a 499,|toca revisar|tu riesgo|cardiovascular|completo.|Y con más|de 500,|consulta pronto,|porque también|hay que proteger|el páncreas.",
'330':"La buena noticia:|responden muy|bien a tus|hábitos.|Si tienes|sobrepeso,|si bajas entre|5 y 10 %|de tu peso,|puedes reducirlo|entre un|20 y 30%|Empieza por|lo que tomas|y camina.",
'129':"Envíale esto|a quien dejó|las frituras,|pero no|el refresco.|Y sígueme:|aquí te explico|tus exámenes,|sin miedo|y con_ciencia"}
def caps():
    R=json.load(open('raw.json'));L=[]
    for k in G:
        ws=R[k];i=0;Lk=[]
        for g in G[k].split('|'):
            W=[]
            for t in g.split():
                _,a,b=ws[i];i+=1;t=t.replace('_',' ')
                if t=='30%':t='30 %'
                W.append(dict(a=o(k,a),b=o(k,b),t=t,k=any(q.strip('¿?:,.') in KEY for q in t.split())))
            Lk.append(dict(w=W,a=W[0]['a']-.05,b=W[-1]['b']+.3))
        assert i==len(ws),(k,i,len(ws));L+=Lk
    L[0]['a']=0
    for p,q in zip(L,L[1:]):
        if q['a']-p['b']<.25:p['b']=q['a']
    return L
if __name__=='__main__':
    json.dump(caps(),open('caps.json','w'),ensure_ascii=False)
    json.dump(dict(off=OFF,N=N,B=[[o('ddf',2.9),OFF['c46']+2/30],[o('330',9.45),OFF['129']+1/30]]),open('t.json','w'))
    print('DUR',DUR,OFF)
