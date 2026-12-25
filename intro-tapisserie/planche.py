"""planche.py : carnet de notes avant / apres. Images prises dans les segments rendus (seg_v2 = avant, seg = apres)."""
import subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
F='/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf'
def ft(s,w=400):
    f=ImageFont.truetype(F,s); f.set_variation_by_axes([w]); return f
def im(d,t):
    i=int(round(t*24)); n,k=divmod(i,48)
    b=subprocess.run(f"ffmpeg -v error -i {d}/{n:03d}.mkv -vf \"select=eq(n\\,{k})\" -frames:v 1 -f rawvideo -pix_fmt rgb24 -",shell=True,stdout=subprocess.PIPE).stdout
    return np.frombuffer(b,np.uint8).reshape(1080,1920,3)
# nom, temps avant, cadre (x,y,l) avant, temps apres, cadre apres, note avant, note apres, defaut, correction
R=[
("La truie et ses petits",5.0,(280,590,900),5.0,(280,590,900),5,8,"Pattes en tubes, corps en patate, petits en file de boudins.","Un seul contour du groin à la queue, onglons, oreilles, queue en tire-bouchon."),
("Personne ne sait où s'asseoir",6.3,(540,380,1000),6.3,(540,380,1000),5,7.5,"Bras en saucisses collés au ventre, cous en poteaux, mains en fourchettes.","Corps refaits en entier : épaules, coudes, vraies mains, mollets, chevilles."),
("Les marches",11.6,(360,60,1560),11.6,(360,60,1560),4.5,7.5,"L'escalier : des cartons de déménagement. La tour : un crayon.","Marches en pierre taillée, tour avec corniche, tuiles et fenêtres à rebord."),
("Les douze guerres",15.5,(560,330,1000),15.5,(560,330,1000),4,8,"Fourches en travers des visages, cavaliers posés à côté du cochon.","Armes levées, étriers, boucliers devant les bras, un vrai terrain vallonné."),
("Sofiane Douzi et la foule",27.2,(0,70,1480),27.2,(0,70,1480),5,8,"Une bouillie de têtes sous une arche en sucre d'orge.","Rangs lisibles, colonnes à chevrons, chapiteaux, tours en pierre."),
("La table qui rallonge",31.0,(0,360,1200),31.0,(0,360,1200),5,8,"Nappe découpée aux ciseaux d'école, pieds riquiqui.","Nappe brodée à franges, tréteaux en X qui portent vraiment."),
("Les piliers",39.3,(0,240,1080),39.3,(0,240,1080),5.5,7.5,"Cochon d'or en ballon, colonnes toutes plates.","Cochon d'or redessiné, chope sur un vrai chapiteau, fûts en relief."),
("Douzi City",46.0,(150,60,1500),46.0,(150,60,1500),5.5,8.5,"Câble du téléphérique accroché à rien, toits en triangles nus.","Vrais pylônes, tuiles, pierres, corniches, cheminées."),
("Hamelot",49.3,(150,90,1560),49.3,(150,90,1560),5,8,"Un caillou lisse avec un château collé dessus.","Rocher à facettes, herse, corniches, corbeaux avec de vraies ailes."),
("Le Cube de Porc",54.5,(0,260,1400),54.5,(0,260,1400),6,8,"Bonne idée, mais du steak plat et des montagnes en papier plié.","Couenne, gras qui suit les arêtes, montagnes avec du relief."),
("Le dragon de Brassefort",59.6,(150,100,1740),59.6,(150,100,1740),3.5,9,"Une chaussette avec des dents. Pas d'aile, mâchoire décalée.","Redessiné de zéro : aile, ventre écaillé, griffes, queue en boucle, cornes annelées."),
("Les gobelins",63.8,(320,240,1300),63.8,(320,240,1300),5.5,7.5,"Tonneaux qui rentrent dans le titre, échafaudage en allumettes.","Échafaudage baissé et contreventé, tonneaux cerclés, tenues à plis."),
("Le chat qui fume",66.8,(740,330,1050),66.8,(740,330,1050),4.5,8.5,"Tête carrée, corps en sac, assis dans une étagère.","Tête de chat, plastron blanc, pattes, queue à bout blanc, vrai banc."),
("Stanley Ferret",71.5,(320,110,1500),71.5,(320,110,1500),6,8,"Verre à moutarde, corbeaux qui ressemblent à des pigeons.","Verre à pied, corbeaux refaits, jupe à plis, arche en vraies pierres."),
("Kevin Ranga",77.5,(380,200,1330),77.5,(380,200,1330),5,8,"Marmite en pot de yaourt, bras qui sort du néant.","Marmite ventrue à anses et à pieds, bras avec un coude."),
("John Pork",85.2,(200,30,1600),85.2,(200,30,1600),5.5,7.5,"Montagne en drap froissé, épaules en ballons.","Facettes, neige en dents, bras repliés dans le bon sens."),
("Le général Bernis Mano",89.5,(200,60,1560),89.5,(200,60,1560),4.5,8,"Réacteurs en cornets de frites, tonneau rectangulaire.","Tuyères cerclées, vraies flammes, tonneau bombé à la bonne taille."),
("Fatbass",93.0,(200,60,1560),93.0,(200,60,1560),5.5,8,"Sous-marin en boîte de sardines, hélice qui flotte.","Coque rivetée, kiosque à hublots, gouvernail, hélice fixée."),
("Mickael Jox",96.9,(400,300,1350),96.9,(400,300,1350),4,7.5,"Il jouait sans short. Sans short.","Il a un short. Et des épaules, des genoux, un appui."),
("Toute la bande",101.6,(0,140,1660),101.6,(0,140,1660),5,7.5,"Tout le monde en X avec un nœud noir au coude.","Bras le long du corps, vestes et carrures différentes, estrade en pierre."),
("Kenny",109.5,(420,100,1500),107.2,(420,100,1500),5,8,"La chope passait derrière les cheveux, le bras sortait de la nuque.","Il boit devant lui, le bras part de l'épaule, coude et poignet compris."),
("Le messager",117.6,(560,170,1360),117.3,(560,170,1360),4.5,8.5,"Une quille rouge avec un bras qui sort de la capuche.","Robe à plis, manches en cloche, pèlerine, convocation avec sceau au groin."),
("Les frises du haut et du bas",49.3,(0,0,880),49.3,(0,0,880),5,8,"Houblon illisible, marmite en bol, cochons en tubes.","Tous les motifs redessinés : cochon, corbeau, houblon, marmite, poisson."),
]
PAP,ENC,GAR,GRI,OR=(239,229,206),(38,32,38),(158,38,48),(112,100,92),(196,146,38)
def wrap(d,s,f,w):
    L=[];c=''
    for m in s.split(' '):
        if d.textlength((c+' '+m).strip(),font=f)<=w: c=(c+' '+m).strip()
        else: L.append(c); c=m
    return L+[c]
def note(x): return f'{x:g}'.replace('.',',')
def page(rows,k,n,out):
    TW,TH=704,396; M=36; RH=TH+30; Wd=M+TW+16+TW+34+390+M; Hd=150+RH*len(rows)+20
    P=Image.new('RGB',(Wd,Hd),PAP); d=ImageDraw.Draw(P)
    d.text((M,26),'Carnet de notes des broderies',font=ft(50,700),fill=ENC)
    s=f'planche {k} sur {n}'; d.text((Wd-M-d.textlength(s,font=ft(26)),46),s,font=ft(26),fill=GRI)
    d.text((M,102),'AVANT',font=ft(26,700),fill=GRI); d.text((M+TW+16,102),'APRÈS',font=ft(26,700),fill=GAR)
    for i,(nom,ta,ca,tb,cb,na,nb,de,co) in enumerate(rows):
        y=146+i*RH
        for j,(dd,t,c) in enumerate((('seg_v2',ta,ca),('seg',tb,cb))):
            x0,y0,l=c; h=int(l*TH/TW); y0=min(y0,1080-h); f=im(dd,t); a=f[y0:y0+h,x0:x0+l] if 'frises' not in nom else np.vstack([f[2:122,x:x+640] for x in(0,640,1280)]); assert 'frises' in nom or a.shape[:2]==(h,l),(nom,a.shape,h,l)
            a=cv2.resize(a,(TW,TH),interpolation=cv2.INTER_AREA if l>TW else cv2.INTER_CUBIC); P.paste(Image.fromarray(a),(M+j*(TW+16),y)); d.rectangle((M+j*(TW+16),y,M+j*(TW+16)+TW-1,y+TH-1),outline=ENC,width=2)
        x=M+2*TW+16+34; yy=y-4
        for l in wrap(d,nom,ft(32,700),390): d.text((x,yy),l,font=ft(32,700),fill=ENC); yy+=38
        yy+=6; f1,f2=ft(46,500),ft(74,700); s=note(na); d.text((x,yy+24),s,font=f1,fill=GRI); xx=x+d.textlength(s,font=f1)+18
        d.line((xx,yy+56,xx+44,yy+56),fill=ENC,width=4); d.polygon([(xx+58,yy+56),(xx+42,yy+47),(xx+42,yy+65)],fill=ENC); s=note(nb); d.text((xx+74,yy-2),s,font=f2,fill=GAR); d.text((xx+80+d.textlength(s,font=f2),yy+42),'/10',font=ft(28),fill=GRI); yy+=104
        for l in wrap(d,de,ft(23),390): d.text((x,yy),l,font=ft(23),fill=GRI); yy+=30
        yy+=10
        for l in wrap(d,co,ft(23,600),390): d.text((x,yy),l,font=ft(23,600),fill=ENC); yy+=30
        if yy>y+TH+14: print('deborde',nom,yy-y-TH)
    P.save(out,quality=91); print(out,P.size)
if __name__=='__main__':
    import sys
    A=np.mean([r[5] for r in R]); B=np.mean([r[6] for r in R]); print(len(R),'moyenne',round(A,1),'->',round(B,1))
    S=[R[:8],R[8:16],R[16:]]
    for k in map(int,sys.argv[1:] or (1,2,3)): page(S[k-1],k,3,f'/home/claude/envoi/broderies-notees-{k}.jpg')
