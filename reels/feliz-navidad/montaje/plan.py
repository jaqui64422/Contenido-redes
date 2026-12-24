import json
W=json.load(open('../words.json'))
FIX={0:'No te',5:'tensión',6:'ni',39:'cardióloga',43:'es:',56:'corazón.',57:'¡Feliz',58:'Navidad!',59:None,60:'Escríbeme',66:'das',71:'Navidad',77:'ves,'}
KEY=set('gracias casa corazón muchísimo consejo cardióloga noche abraza fuerte ríete disfruta culpa feliz navidad escríbeme ciudad abrazo'.split())
for i,t in FIX.items(): W[i]['w']=t
words=[w for w in W if w['w']]
G="No te vengo a hablar|de tensión ni de colesterol,|te vengo a dar las gracias,|porque este año|me dejaste entrar a tu casa|a hablarte de tu corazón|y eso para mí|vale muchísimo.|Mi único consejo|de cardióloga|para esta noche es:|abraza fuerte,|ríete mucho|y disfruta sin culpa.|Eso también|cuida el corazón.|¡Feliz Navidad!|Escríbeme aquí abajo|por qué le das las gracias|en esta Navidad|y de qué ciudad me ves,|que quiero|mandarte un abrazo.".split('|')
L=[];i=0
for g in G:
    n=len(g.split())-(1 if g.startswith('No te') else 0);cur=words[i:i+n]
    assert ' '.join(w['w'] for w in cur)==g,(g,[w['w'] for w in cur]);i+=n
    ws=[dict(a=w['s'],b=w['e'],t=w['w'],k=w['w'].strip('¿?,.:!¡').lower() in KEY) for w in cur]
    L.append(dict(w=ws,a=ws[0]['a']-.05,b=ws[-1]['b']+.35))
assert i==len(words)
for p,q in zip(L,L[1:]):
    p['b']=min(p['b'],q['a'])
    if 0<q['a']-p['b']<.3: p['b']=q['a']
json.dump(L,open('caps.json','w'),ensure_ascii=False)
for x in L: print(round(x['a'],2),round(x['b'],2),' '.join(w['t'] for w in x['w']))
