import sys,json,numpy as np,cv2; H_='/home/user/work/trailer/hab/habillage-canal-pork-3000'; sys.path.insert(0,H_)
import titres_3000 as T, observation_3000 as O
from PIL import ImageFont,Image,ImageDraw
OBS=dict(oeil=[dict(boite=[440,255,350,375],fiche=[980,600],nom='OEIL',code='ORGANE DE CONTRÔLE',lignes=[['VOUS REGARDE','OUI'],['DEPUIS','LE DÉBUT']])],
 ecran=[dict(boite=[369,369,430,250],fiche=[1010,650],nom='OSCILLATIONS',code='UNITÉ NON PRÉCISÉE',lignes=[['PAR MINUTE','11 400'],['ANCIEN MODÈLE','11 399']],schema=dict(type='courbe',nom='NIVEAU DE TURBO'))],
 repas=[dict(boite=[108,510,190,170],note='CONQUIS',vers=[60,-90]),dict(boite=[970,490,165,165],note='CONQUIS',vers=[60,-70])],
 eclate=[dict(boite=[222,325,112,112],fiche=[60,70],nom='PIÈCES',code='INVENTAIRE OFFICIEL',lignes=[['INDISPENSABLES','1 093'],['DE TROP','1']]),dict(boite=[1068,368,50,50],note='À VÉRIFIER',vers=[45,-120])],
 gobelin=[dict(boite=[575,530,215,420],fiche=[960,690],nom='GOBELIN',code='SUJET 0012  /  SERVICE CHAUDIÈRE',lignes=[['FONCTION','PELLE'],['AVIS','NON DEMANDÉ']])])
TI=dict(sel=('Nouveau','Pombardeur Turbo Ambré 3000'),pack=('Ministère du Porc','Homologué'))
LEG="Ne pas secouer. Ne pas raisonner avec l'appareil. Tenir hors de portée des personnes qui posent des questions. Offre valable jusqu'à l'an 3000 inclus, hors dimanches."
def h(n):
    x=cv2.imread(f'r/{n}.png')[...,::-1].copy()
    if n in OBS:
        N_=100; c=[dict(q,a=.4,b=3.9,reperes=[[1,q['boite']]],fixe=True) for q in OBS[n]]
        o=O.Observation((x for _ in range(N_)),[dict(plan=[0,4],cibles=c)]); x=o.image(75,x)
    if n in TI: x=T.poser(x,T.titre_3000(2.6,0,5.5,*TI[n]))
    if n=='pack':
        im=Image.fromarray(x); d=ImageDraw.Draw(im); f=ImageFont.truetype(H_+'/polices/Montserrat-wght.ttf',16); f.set_variation_by_axes([600]); w=d.textlength(LEG,font=f); 
        for dx,dy,co in ((1,1,(20,4,8)),(0,0,(240,230,214))): d.text(((1440-w)/2+dx,1040+dy),LEG,font=f,fill=co)
        x=np.array(im)
    x=T.poser(x,T.logo_3000()); cv2.imwrite(f'h/{n}.jpg',np.asarray(x)[...,::-1],[1,90]); return n
if __name__=='__main__':
    import os; os.makedirs('h',exist_ok=True); from multiprocessing import Pool
    with Pool(2) as p: print(p.map(h,sys.argv[1:]))
