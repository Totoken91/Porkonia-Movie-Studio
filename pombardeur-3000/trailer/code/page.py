import cv2,json,html,os
P='/home/user/work/trailer/page/'
S=[('boule','Studio noir','0:00',3.5,"Il y a des objets qu'on utilise.","La caméra rase la boule rouge, un reflet blanc la traverse."),
('salle','Le grand hall du ministère','0:03',3.5,"Et puis il y a celui-ci.","On avance au ras du marbre, les plafonniers s'allument un par un."),
('sel','Miroir de sel, au couchant','0:07',4.5,"Pombardeur Turbo Ambré 3000.","Travelling latéral, le soleil passe derrière. Premier titre."),
('oeil',"L'œil du hublot",'0:11',2.5,"","Silence. L'œil tourne et regarde la caméra. La machine du ministère l'identifie."),
('route','Route de corniche','0:14',3,"Sur la route.","Voiture-travelling à l'avant, phares allumés, plaque PK 3000."),
('tunnel','Tunnel','0:17',2.5,"Sous la route.","Pleine vitesse, les anneaux de néon défilent."),
('sommet','Sommet, au-dessus des nuages','0:19',3,"Au-dessus de la route.","Vue d'hélicoptère qui tourne autour du sommet."),
('tempete','Tempête en mer','0:22',3,"Et là où il n'y a plus de route.","Il monte la vague, la foudre tombe derrière."),
('ecran','Le tableau de bord','0:25',5,"Onze mille quatre cents oscillations par minute. Le modèle précédent s'arrêtait à onze mille trois cent quatre-vingt-dix-neuf.","L'aiguille s'affole, le compteur passe de 11 399 à 11 400."),
('dessus','Vu du dessus','0:30',2.5,"","Il tourne sur lui-même, le damier tourne dans l'autre sens."),
('jambons','La nef des jambons','0:33',3.5,"Certains y voient une machine.","Lente montée vers la voûte, les jambons se balancent."),
('repas','Salle à manger','0:36',3.5,"D'autres, un membre de la famille.","Plan fixe. Personne ne parle. Tout le monde est conquis."),
('ble','Champ de blé','0:40',3,"Aucun n'a posé de question.","On le suit par derrière, le blé ondule autour de lui."),
('eclate','Les 1 094 pièces','0:43',4.5,"Mille quatre-vingt-quatorze pièces. Toutes indispensables, sauf une.","Il éclate d'un coup, tout reste suspendu, puis se remonte."),
('coupe','Vue de coupe','0:47',3.5,"Nos équipes cherchent encore laquelle.","On longe l'intérieur, engrenages et chaudière en marche."),
('gobelin','Le service chaudière','0:51',2.5,"","Un gobelin pellette. On entend seulement la pelle."),
('orbite','En orbite','0:53',4,"On ne sait pas jusqu'où il ira. Lui non plus.","Il flotte au lever du soleil, des gouttes d'ambre autour."),
('pack','Le plateau final','0:57',10,"Pombardeur Turbo Ambré 3000. Homologué.","Confettis, second titre, petites lignes. Le plan continue pendant que la caméra recule dans le bureau du ministère.")]
for q in S: x=cv2.imread(f'h/{q[0]}.jpg'); cv2.imwrite(P+q[0]+'.jpg',cv2.resize(x,(1200,900),interpolation=cv2.INTER_AREA),[1,86])
f=lambda d:('%g s'%d).replace('.',',')
c=''.join(f'''<figure><a href="#p{i}" aria-label="Agrandir le plan {i}"><img src="{n}.jpg" alt="Plan {i} : {html.escape(t)}" width="1200" height="900" loading="{'eager' if i<3 else 'lazy'}"></a><figcaption><h2>{i}. {html.escape(t)}</h2><span>{d}, {f(l)}</span>{f'<blockquote>« {html.escape(v)} »</blockquote>' if v else '<blockquote class="non">Sans voix</blockquote>'}<p>{html.escape(m)}</p></figcaption></figure>''' for i,(n,t,d,l,v,m) in enumerate(S,1))
z=''.join(f'<div class="z" id="p{i}"><img src="{q[0]}.jpg" alt="Plan {i}" loading="lazy"><nav><a href="#p{(i-2)%18+1}">Précédent</a><a href="#plans">Fermer</a><a href="#p{i%18+1}">Suivant</a></nav></div>' for i,q in enumerate(S,1))
open(P+'index.html','w').write(f'''<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Trailer du Pombardeur, les plans</title><meta name="claude:search" content="Storyboard de 18 plans pour la pub du Pombardeur Turbo Ambré 3000 en habillage Canal Pork 3000. Chaque plan a son image, son minutage, sa voix off et son mouvement de caméra."><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;800&display=swap"><style>
*{{box-sizing:border-box;min-width:0}}:root{{color-scheme:dark}}body{{margin:0;background:#3a0712;color:#f6ead6;font:500 16px/1.5 Montserrat,system-ui,sans-serif;overflow-x:clip}}img{{display:block;width:100%;height:auto}}
header{{background:#5a0c1d}}header>div{{max-width:1240px;margin:auto;display:grid;grid-template-columns:3fr 2fr;align-items:center}}header section{{padding:28px}}h1{{font-weight:800;font-size:clamp(32px,4.4vw,52px);line-height:1.05;margin:0 0 14px;text-wrap:balance}}header p{{margin:0 0 10px;max-width:46ch}}
main{{max-width:1240px;margin:auto;padding:28px 16px 48px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:36px 24px}}figure{{margin:0}}figcaption{{padding-top:12px}}h2{{font-size:19px;font-weight:800;line-height:1.2;margin:0;display:inline}}span{{color:#e9b765;font-size:14px;margin-left:10px;white-space:nowrap}}blockquote{{margin:8px 0;font-size:19px;line-height:1.35;font-weight:600;color:#ffc9a8;max-width:40ch}}.non{{color:#c9a79a;font-weight:500;font-size:16px}}figcaption p{{margin:0;max-width:56ch}}
.z{{display:none;position:fixed;inset:0;background:#170206;z-index:9;flex-direction:column;justify-content:center;gap:8px}}.z:target{{display:flex}}.z img{{max-height:calc(100dvh - 72px);width:100%;object-fit:contain}}nav{{display:flex;justify-content:center;gap:8px}}nav a{{color:#f6ead6;padding:11px 18px;min-height:44px;text-decoration:none;background:#5a0c1d;font-weight:600}}a:focus-visible{{outline:3px solid #e9b765}}
@media(max-width:760px){{header>div,main{{grid-template-columns:minmax(0,1fr)}}header section{{padding:22px 16px}}main{{gap:32px;padding-top:24px}}}}
</style></head><body><header><div><img src="pack.jpg" alt="Le Pombardeur sur le plateau final" width="1200" height="900"><section><h1>Trailer du Pombardeur Turbo Ambré 3000</h1><p>18 plans, 1 min 07 de pub. L'intro et la fin de Canal Pork 3000 s'ajoutent autour.</p><p>Ce sont des images fixes : une par plan, déjà avec les décors, la lumière, le logo, les titres et la vision bleue du ministère.</p><p>Touche une image pour l'agrandir et passer de plan en plan.</p></section></div></header><main id="plans">{c}</main>{z}</body></html>''')
print(sum(q[3] for q in S))
