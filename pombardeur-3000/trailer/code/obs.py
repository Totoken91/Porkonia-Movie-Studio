"""observation.json et titres.json, a partir des positions projetees par film.py (r/<plan>.reperes.json)"""
import json; from bande import Z
R=lambda n:json.load(open(f'r/{n}.reperes.json')); r1=lambda q:[round(v) for v in q]
FI=dict(oeil=14.08,ecran=31.48,repas=40.48,eclate=48.28,gobelin=53.68)
def coins(n,kx=1,ky=1):
    q=R(n); o=[]
    for e,g,d in zip(q['e'],q['g'],q['d']): l,h=(d[1]-g[1])*kx,(g[2]-d[2])*ky; cx,cy=(g[1]+d[1])/2,(g[2]+d[2])/2; o.append([round(Z[n]+e[0]/25,2),r1([cx-l/2,cy-h/2,l,h])])
    return o
def point(n,k,c): return [[round(Z[n]+q[0]/25,2),r1([q[1]-c/2,q[2]-c/2,c,c])] for q in R(n)[k]]
c=lambda n,a,b,**k:dict(a=round(Z[n]+a,2),b=round(Z[n]+b,2),**k)
REPAS=json.load(open('repas.json')) if __import__('os').path.exists('repas.json') else [[108,510,190,170],[970,490,165,165]]
P=[dict(plan=[Z['oeil'],FI['oeil']],cibles=[c('oeil',.15,2.46,reperes=coins('oeil',1.25,1.05),fiche=[980,600],nom='OEIL',code='ORGANE DE CONTRÔLE',lignes=[['VOUS REGARDE','OUI'],['DEPUIS','LE DÉBUT']])]),
 dict(plan=[Z['ecran'],FI['ecran']],cibles=[c('ecran',.8,5.3,reperes=coins('ecran',1.3,1.5),fiche=[1010,650],nom='OSCILLATIONS',code='UNITÉ NON PRÉCISÉE',lignes=[['PAR MINUTE','11 400'],['ANCIEN MODÈLE','11 399']],schema=dict(type='courbe',nom='NIVEAU DE TURBO'))]),
 dict(plan=[Z['repas'],FI['repas']],cibles=[c('repas',a,3.5,boite=q,repere=round(Z['repas']+2.0,2),note='CONQUIS',vers=v) for a,q,v in zip((1.0,1.45),REPAS,([60,-90],[60,-70]))]),
 dict(plan=[Z['eclate'],FI['eclate']],cibles=[c('eclate',.95,3.75,reperes=point('eclate','b',112),fiche=[60,70],nom='PIÈCES',code='INVENTAIRE OFFICIEL',lignes=[['INDISPENSABLES','1 093'],['DE TROP','1']]),c('eclate',1.9,4.72,reperes=point('eclate','t',50),note='À VÉRIFIER',vers=[45,-120])]),
 dict(plan=[Z['gobelin'],FI['gobelin']],cibles=[c('gobelin',.10,2.38,reperes=coins('gobelin',.80,1.1),fiche=[960,690],nom='GOBELIN',code='SUJET 0012  /  SERVICE CHAUDIÈRE',lignes=[['FONCTION','PELLE'],['AVIS','NON DEMANDÉ']])])]
json.dump(P,open('observation.json','w'),ensure_ascii=False,indent=1)
json.dump([[Z['sel']+.25,11.45,'Nouveau','Pombardeur Turbo Ambré 3000'],[58.15,61.75,'Ministère du Porc','Homologué']],open('titres.json','w'),ensure_ascii=False)
