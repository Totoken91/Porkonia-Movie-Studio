"""Le pombardeur habite. etat : ferme | coupe"""
from arch import *
import fou,coupe,off2
def mats4():
    mats3(); mats_arch(); mat('ampoule',(1,.62,.25),0,.4,emit=5); mat('pepite',(1,.36,.02),0,.12,emit=.25,coat=1); mat('pierre',(.34,.32,.28),0,.75,bump=.3)
# presence anecdotique : seuls ces gobelins sont poses (numero = graine)
GARDE={3,4,9,21,32,41,51,63,71,75,102,122}
def g(*a,**k):
    if a[3] in GARDE: ens(lambda:gobelin(*a,**k))
def coque(x,f,mur,sol,zb):
    """revetement d'une piece du meuble"""
    box((x,-.20,zb-.009),(.866,1.49,.018),sol,0); box((x,.520,-.455),(.866,.010,.79),mur,0); [box((x+s*(.392 if s*x>1.5 else .4085),-.205,-.455),(.006,1.44,.79),mur,0) for s in (-1,1)]; box((x,-.20,-.0685),(.80,1.46,.005),'m_planche',0)
    for s in (-1,1): box((x+s*(.384 if s*x>1.5 else .400),-.205,zb+.012),(.010,1.42,.026),'wood',0)
    box((x,.510,zb+.012),(.80,.010,.026),'wood',0); [box((x,-.80+.33*i,-.080),(.80,.03,.018),'wood',.003) for i in range(4)]
def mezz(x0,x1,y0,y1,z,m='m_planche',gauche=False):
    box(((x0+x1)/2,(y0+y1)/2,z-.010),(x1-x0,y1-y0,.018),m,0); [box((x,(y0+y1)/2,z-.028),(.014,y1-y0,.020),'iron',0) for x in np.linspace(x0+.02,x1-.02,4)]; pl(lambda:garde((x1-x0)/G-.05),((x0+x1)/2,y0+.008,z)); 
    if gauche: pl(lambda:garde((y1-y0)/G-.3),(x0+.008,(y0+y1)/2,z),pi/2)
def lum(x,y,z,e=2.2,c=(1,.72,.42)):
    l=bpy.data.lights.new('m','POINT'); l.energy=e; l.color=c; l.shadow_soft_size=.05; o=bpy.data.objects.new('m',l); bpy.context.collection.objects.link(o); o.location=(x,y,z)
def entrailles(X,H,f):
    zb=B0+.082; C=-.092
    # ---- 1. chaufferie
    x=X[0]; coque(x,f,'m_brique','m_tole',zb); bx,bz=x-.175,zb+.30; cyl((bx,-.18,bz),.215,.62,'iron','y',.02); [ring((bx,y,bz),.225,.20,.022,'brass','y') for y in (-.40,-.20,.0)]; 
    for y in (-.40,-.20,.0): [ball((bx+.226*math.cos(t),y,bz+.226*math.sin(t)),.007,'gold') for t in np.arange(20)*pi/10]
    ring((bx,-.50,bz),.222,.125,.04,'brass','y'); bolts((bx,-.523,bz),.178,16,ax='y',r=.009,h=.014); cyl((bx,-.488,bz),.13,.02,'black','y')
    for i in range(16): o=ball((bx+.085*math.sin(i*2.4),-.505,bz-.075+.028*(i%5)),.030,'feu' if i%3 else 'hot',s=(.7,.5,1.6))
    [saucisson((bx-.085+.042*i,-.53,bz-.10+.008*(i%2)),.11,.017,'y') for i in range(5)]; tube([(bx-.12,-.525,bz-.118),(bx+.12,-.525,bz-.118)],.008,'iron')
    ring((bx-.182,-.645,bz),.135,.105,.022,'brass',(pi/2,0,1.60)); cyl((bx-.182,-.645,bz),.112,.012,'iron','x'); torus((bx-.160,-.70,bz),.022,.004,'gold',(pi/2,0,1.60)); [ball((bx-.170,-.645+.12*math.cos(t),bz+.12*math.sin(t)),.005,'gold') for t in np.arange(12)*pi/6]; [torus((bx+.01*i,-.50,zb+.02),.0,.0001,'iron') for i in range(0)]
    [box((bx+s*.15,-.18,zb+.045),(.05,.50,.09),'pierre',.008) for s in (-1,1)]; pipe([(bx,-.05,bz+.20),(bx,-.05,C+.02)],.045,'copper'); pipe([(bx+.12,-.30,bz+.16),(bx+.12,-.30,C-.05),(x+.36,-.30,C-.05),(x+.36,-.30,C+.02)],.018,'copper',.05)
    gauge((bx-.14,-.52,bz+.245),.055,(0,0,0),'CUIT',.8); gauge((bx+.155,-.52,bz+.235),.045,(0,0,0),'TROP',.9); cyl((bx+.155,-.44,bz+.20),.008,.12,'brass'); cyl((bx-.14,-.44,bz+.20),.008,.12,'brass')
    zm=zb+.40; mezz(x+.075,x+.40,-.52,.50,zm,gauche=True); pl(lambda:echelon((zm-zb)/G+.45),(x+.13,-.545,zb)); pl(lambda:bureau(),(x+.25,-.08,zm),.0); pl(chaise,(x+.27,-.21,zm),pi); g((x+.27,-.20,zm+.0),.165,.0+pi,31,'assis',None,'haut',0,'gmarine','gblanc',"Le rapport dit que tout brûle normalement.",barbe=2)
    pl(lambda:etagere(1.5,2,3,'livre'),(x+.25,.40,zm)); pl(horloge,(x+.30,.508,zm+.26)); pl(lambda:lampe(.25),(x+.24,-.22,C+.0)); pl(lambda:panneau('CHEF'),(x+.24,-.527,zm-.03)); pl(lambda:affiche(('PLUS','CHAUD','SVP')),(x+.4045,-.30,zm+.20),-pi/2)
    for j in range(4): [saucisson((x+.13+.052*i+.026*(j%2),-.02,zb+.026+.045*j),.30,.024,'y') for i in range(5-j)]
    pl(lambda:rails(5.2),(x+.02,-.72,zb+.001)); pl(lambda:wagonnet('sau'),(x+.27,-.72,zb+.002)); pl(seau,(x-.36,-.62,zb)); pl(extincteur,(x+.375,-.60,zb)); pl(lambda:tas(26,'pepite',.05,.28),(x-.35,-.40,zb)); 
    g((x-.10,-.66,zb),G,-.5,32,'travail','pelle','casque',1,dit="Un pour la chaudière, un pour moi."); g((x+.13,-.86,zb),G,-1.9,33,'pousse',None,'soudeur',0,dit="Il est lourd. Il est bon. C'est lourd.")
    pl(lambda:panneau('CHAUFFERIE','enam','white'),(x-.20,-.90,C-.045)); lum(x-.05,-.75,-.20)
    # ---- 2. orgue a pistons
    x=X[1]; coque(x,f,'m_papier','m_damier',zb); cyl((x,-.12,zb+.10),.024,.78,'chrome','x')
    for i in range(6):
        q=x-.33+i*.118; h=.075*math.sin(i*2.1); y=-.12; lathe([(.036,0),(.044,0),(.044,.21),(.036,.21)],'verre',(q,y,zb+.36)); tg('pis',(0,0,0),(0,0,1),i*2.1); cyl((q,y,zb+.455+h*.7),.034,.055,'chrome'); [torus((q,y,zb+.44+.02*k+h*.7),.0345,.0025,'black') for k in range(2)]; tube([(q,y,zb+.43+h*.7),(q,y+.02,zb+.20)],.009,'steel'); tg(); cyl((q,y,zb+.10),.052,.026,'gold','x'); ring((q,y,zb+.575),.050,.016,.022,'brass'); ring((q,y,zb+.355),.050,.014,.016,'brass'); coil((q,y,zb+.545),.022,.0035,.045,5,'copper'); tube([(q,y,zb+.58),(q,y+.05,zb+.64),(q,.28,zb+.60)],.010,'copper')
        for k in range(2): zt=zb+.38+.045*((i*2+k*5)%6); r=.022+.004*(i%3); q2=x-.36+i*.128+.06*k; cyl((q2,.38-.05*k,(zt+zb)/2+.05),r,zt-zb,'brass',n=20); lathe([(r*.4,-.05),(r,0),(r*.98,0),(r*.3,-.05)],'brass',(q2,.38-.05*k,zb+.10)); box((q2,.38-.05*k-r,zb+.15),(r*1.1,.012,.018),'black',.001); lathe([(r,.0),(r*1.25,.025),(r*1.1,.025),(r*.9,.0)],'gold',(q2,.38-.05*k,zt+.05),n=20)
    box((x,-.12,zb+.335),(.80,.13,.020),'patine',.004); [bolts((x-.33+.118*i,-.12,zb+.345),.052,6,r=.005,h=.008) for i in range(6)]; [box((x+s*.385,-.12,zb+.17),(.03,.12,.34),'iron',.004) for s in (-1,1)]
    for i in range(3): tg('rot',(x-.24+i*.150,-.215,zb+.10),(0,1,0),(.5,-.5,.5)[i]); gear((x-.24+i*.150,-.215,zb+.10),.083,.022,18,('brass','steel','copper')[i],'y',ph=i*.17)
    tg(); chapelet([(x-.36,-.24,zb+.235),(x-.1,-.25,zb+.205),(x+.15,-.25,zb+.24),(x+.37,-.24,zb+.21)],.013,'peau')
    def console():
        box((0,.10,.33),(1.5,.35,.62),'wood',.02); box((0,-.12,.44),(1.4,.24,.05),'wood',.01); [box((-.63+.045*i,-.15,.475),(.040,.17,.02),'ivory',.003) for i in range(29)]; [box((-.608+.045*i,-.11,.492),(.024,.10,.022),'black',.003) for i in range(28) if i%7 not in(2,6)]; [cyl((-.60+.10*i,-.085,.60),.022,.04,('ivory','red','gold')[i%3],'y',.004,12) for i in range(13)]; box((0,.02,.86),(.5,.02,.34),'wood',.01,(-.2,0,0)); [box((s*.12,-.0,.87),(.22,.008,.28),'paper',0,(-.2,0,0)) for s in (-1,1)]; [box((s*.12,-.008+.01*0,.80+.045*i),(.18,.004,.006),'black',0,(-.2,0,0)) for s in (-1,1) for i in range(5)]; [box((s*.72,-.12,.22),(.05,.05,.44),'wood',.008) for s in (-1,1)]
        [box((-.3+.12*i,-.28,.04),(.06,.20,.02),'gold',.004,(.15,0,0)) for i in range(6)]
    pl(console,(x-.12,-.52,zb),0); box((x-.12,-.665,zb+.042),(.12,.05,.012),'wood',.003); [cyl((x-.12+s*.045,-.665,zb+.02),.005,.04,'wood') for s in (-1,1)]
    g((x-.12,-.665,zb+.004),G,pi,41,'assis',None,'haut',3,'gmarine','gblanc',"C'est du Bach. Enfin, c'est du lard.",tourne=.25); g((x+.22,-.74,zb),G,.3,42,'debout','burette','casque',4,dit="Je graisse le do dièse."); g((x+.34,-.52,zb),G,-.6,43,'salut',None,'bonnet',2,dit="Plus fort, on entend encore le moteur !")
    pl(lambda:lampe(.35,'vert'),(x-.12,-.60,C)); pl(lambda:lampe(.35,'vert'),(x+.22,-.60,C)); pl(lambda:panneau('ORGUE','gold','black'),(x,-.90,C-.045)); pl(lambda:affiche(('CE SOIR','PET','EN LA','MINEUR')),(x-.4045,-.55,zb+.42),pi/2); pl(lambda:affiche(('MOLLET','AU','TRIANGLE'),'bleute','white'),(x+.4045,-.62,zb+.40),-pi/2); pl(tabouret,(x+.33,-.84,zb)); lum(x,-.75,-.22)
    # ---- 3. la roue
    x=X[2]; coque(x,f,'m_carreau','m_planche',zb); R_=.285; c=Vector((x-.08,-.36,zb+R_+.045))
    tg('rot',c,(0,1,0),.6)
    for y_ in (-.13,.13): torus(c+Vector((0,y_,0)),R_,.010,'gold','y'); torus(c+Vector((0,y_,0)),R_-.03,.005,'brass','y'); [tube([c+Vector((0,y_,0)),c+Vector((R_*math.cos(t),y_,R_*math.sin(t)))],.007,'brass') for t in (np.arange(8)*pi/4 if y_>0 else [])]
    for i in range(44): t=2*pi*i/44; o=box(c+Vector((R_*math.cos(t),0,R_*math.sin(t))),(.008,.26,.026),'wood',.002); o.rotation_euler=(0,-t,0)
    tg(); cyl(c+Vector((0,.26,0)),.016,.34,'chrome','y'); ring(c+Vector((0,.16,0)),.035,.015,.03,'brass','y'); box((c.x,.02,(zb+c.z)/2),(.05,.05,c.z-zb),'iron',.006); box((c.x,.02,zb+.012),(.22,.10,.022),'iron',.005); tg('rot',c+Vector((0,.10,0)),(0,1,0),.6); gear(c+Vector((0,.10,0)),.09,.02,22,'steel','y'); tg('rot',(c.x+.135,-.26,c.z+.07),(0,1,0),-1.05); gear((c.x+.135,-.26,c.z+.07),.052,.018,13,'brass','y'); tg()
    g((c.x-.01,-.42,c.z-R_+.012),G,-pi/2,51,'course',None,'lunettes',0,'grouge','gblanc',"Je cours depuis mardi. Quel mardi, on ne sait plus."); g((c.x+.03,-.30,c.z-R_+.012),G,-pi/2,52,'course',None,'meche',0,'gbleu',None,"Il paraît qu'on gagne le saucisson.")
    tube([(c.x-.16,-.36,C+.01),(c.x-.16,-.36,zb+.27)],.0022,'string'); saucisson((c.x-.16,-.36,zb+.235),.075,.016,'z')
    for i in range(3): box((x+.28,-.10+.13*i,zb+.045+.075*i),(.24,.13,.09+.15*i),'wood',.004); 
    for i,(yy,zz) in enumerate(((-.10,.09),(.03,.165),(.16,.24))): g((x+.28+.05*(i-1),yy-.0,zb+zz-.030),.16,-.9,53+i,'assis',('chope','chapelet',None)[i],None,(0,2,2)[i],dit=("Il ralentit. Mets de la moutarde.","J'ai parié mes bottes.","Allez Grinchu !")[i])
    pl(tableau,(x-.05,.505,zb+.58)); g((x+.30,-.66,zb),G,-1.2,56,'salut','sifflet','marin',2,dit="Tour 41 200 ! Plus que beaucoup !"); pl(lambda:caisse(t='MISES'),(x+.33,-.84,zb),-.3); pl(lambda:lampe(.2),(x+.26,-.40,C)); pl(lambda:lampe(.2),(x-.28,-.70,C)); pl(lambda:panneau('SALLE DE COURSE','red','white'),(x,-.90,C-.045)); pl(ventilo,(x+.385,.30,zb+.62),-pi/2); lum(x+.05,-.75,-.20)
    # ---- 4. la cave a ambre
    x=X[3]; coque(x,f,'m_brique','pierre',zb)
    for j in range(3):
        z=zb+.12+j*.215; box((x-.05,.36,z-.010),(.66,.24,.018),'wood',.003); [box((x-.05+s*.33,.36,zb+.33),(.022,.24,.66),'wood',.003) for s in (-1,1)] if j==0 else 0
        for i in range(5): bocal_((x-.31+i*.13,.33,z),.050,.125,('corn','peau','oeil','corn','maigre')[(i+j*2)%5],i+7*j); 
    for i in range(3): pl(lambda:tonneau('y'),(x+.13+.066*i*1.05,-.02,zb),0,.19); 
    for i in range(2): pl(lambda:tonneau('y'),(x+.165+.07*i,-.02,zb+.058),0,.19)
    pl(lambda:tonneau('y'),(x+.20,-.02,zb+.114),0,.19); 
    for i in range(3): cyl((x+.13+.069*i,-.075,zb+.030),.006,.02,'gold','y')
    pl(table,(x-.20,-.52,zb)); pl(tabouret,(x-.32,-.50,zb)); pl(tabouret,(x-.09,-.47,zb)); g((x-.325,-.50,zb+.004),G,.9+.4,61,'assis','chope','toque',0,dit="Notes de cèdre, de couenne, et d'un peu de Gérard."); g((x-.085,-.465,zb+.004),G,-1.3,62,'assis','chope','bonnet',0,dit="Millésime 2002. L'année de la pub.")
    pl(lambda:echelon(3.6),(x-.28,.20,zb),0,G,(-.10,0,0)); g((x-.285,.155,zb+.30),G,pi,63,'pousse',None,'lunettes',3,dit="Le bocal du milieu m'a regardé.")
    pl(tonneau,(x+.20,-.66,zb)); g((x+.32,-.58,zb),G,-1.0,64,'travail','marteau','soudeur',1,dit="Un tonneau, ça se convainc."); pl(lambda:wagonnet(),(x+.26,-.38,zb),.2); pl(lambda:tas(20,'pepite',.05,.22,4),(x+.02,-.24,zb)); [pl(lambda:lampe(.3),(x+d,y,C)) for d,y in ((-.20,-.50),(.24,-.55),(0,.10))]; pl(lambda:panneau('CAVE','ivory','wine'),(x,-.90,C-.045)); pl(lambda:affiche(('NE PAS','BOIRE','LE BOCAL','7')),(x+.4045,-.45,zb+.40),-pi/2); pl(lambda:tuyaux(4,2,3),(x-.395,-.30,C-.06),pi/2); lum(x,-.70,-.22); lum(x,.10,-.20,1.2)
    # ---- 5. taverne et dortoir
    x=X[4]; coque(x,f,'m_papier','m_damier',zb); zm=zb+.385; mezz(x-.40,x+.40,-.18,.51,zm)
    pl(lambda:bar(3.4),(x+.04,.16,zb),0); pl(lambda:etagere(3.3,2,11,'bout'),(x+.03,.47,zb+.02)); g((x+.10,.30,zb),G,.0,71,'debout','chiffon','toque',3,'gblanc','gblanc',"La maison ne fait pas crédit, elle fait peur.",barbe=1); [pl(tabouret,(x-.20+.15*i,.03,zb)) for i in range(4)]; g((x-.05,.03,zb+.004),G,pi+.3,72,'assis','chope',None,0,dit="Onze minutes. La douzième est offerte.",tourne=.5)
    pl(lambda:escalier((zm-zb)/G,1.9),(x-.395,-.50,zb),pi/2*.0+.0) if 0 else pl(lambda:escalier((zm-zb)/G,2.0,.40),(x-.345,-.535,zb),pi/2)
    pl(table,(x+.18,-.50,zb)); [pl(tabouret,(x+.18+.125*math.cos(t),-.50+.125*math.sin(t),zb)) for t in (.3,2.6,4.4)]; g((x+.30,-.46,zb+.004),G,-1.3,73,'assis','chope','casque',0,dit="Santé ! À la couenne !"); g((x+.065,-.44,zb+.004),G,1.2,74,'assis','chapelet','lunettes',0,dit="Il est à toi ce saucisson ? Il est à moi ce saucisson."); g((x+.13,-.79,zb),G,-.4,75,'salut','chope','meche',2,dit="Kenny paie la tournée !")
    pl(lits,(x-.14,.36,zm)); pl(lits,(x+.24,.36,zm)) if 0 else 0; g((x-.235,.36,zm+.158),.145,0,76,'couche',None,'bonnet',0,dit="Zzz… resserrer… le trifoulet… zzz",rot=(-pi/2,0,-pi/2)); pl(lambda:linge(1.9),(x+.18,.05,C-.03)); pl(lambda:porte('SORTIE (non)'),(x+.24,.495,zm),0,.155); pl(lambda:caisse('gcuir'),(x+.05,.10,zm)); g((x+.30,.12,zm),G,.2,77,'debout','balai','bonnet',3,dit="La sortie est une décoration.")
    pl(lambda:lampe(.3,'grouge'),(x+.18,-.50,C)); [pl(lambda:lampe(.12,'grouge'),(x-.15+.3*i,.10,zm-.036)) for i in range(2)]; pl(lambda:lampe(.2),(x-.05,.20,C)); pl(lambda:panneau('TAVERNE','vert','ivory'),(x,-.90,C-.045)); pl(lambda:affiche(('11 MIN','DE PAUSE','X 11')),(x+.388,-.60,zb+.38),-pi/2); box((x+.386,-.25,zb+.30),(.010,.26,.20),'gold',.006); box((x+.381,-.25,zb+.30),(.006,.22,.16),'bleute',.002); saucisson((x+.374,-.25,zb+.30),.15,.028,'y'); lum(x+.10,-.72,-.20); lum(x,.05,-.52,1.1); lum(x,.10,-.18,1.1)
    # du bazar partout
    x=X[0]; pl(lambda:tuyaux(5.5,1,4),(x-.376,-.32,zb+.60),pi/2); pl(lambda:armoire(1),(x+.375,-.30,zb),-pi/2,.16); pl(lambda:etagere(1.3,3,21),(x-.02,.42,zb)); pl(lambda:affiche(('ICI ON','BRÛLE','PROPRE')),(x-.388,-.74,zb+.36),pi/2); pl(lambda:caisse(t='LARD'),(x+.05,-.42,zb),.2); pl(outils,(x-.05,-.88,zb),.3); pl(tasse,(0,0,0)) if 0 else 0; pl(lambda:panneau('0 JOUR SANS ACCIDENT','ivory','red'),(x+.10,.508,zb+.70)); g((x+.36,-.42,zb),G,-1.4,34,'debout','plan','casque',0,dit="Zéro jour sans accident. Record à battre : zéro.")
    x=X[1]; pl(lambda:etagere(1.6,2,22,'livre'),(x-.36,-.05,zb),pi/2); pl(lambda:caisse(t='LA'),(x-.33,-.86,zb),.3); pl(chaise,(x+.10,-.90,zb),2.5); pl(lambda:tuyaux(4.4,3,3),(x+.392,-.25,zb+.66),-pi/2); pl(outils,(x+.12,-.72,zb),.6); pl(lampadaire,(x-.35,-.60,zb),0,.13); pl(lambda:panneau('SILENCE (non)','ivory','wine'),(x,.505,zb+.70)); pl(ventilo,(x-.388,-.30,zb+.62),pi/2); g((x+.05,-.30,zb),G,2.6,44,'travail','cle','soudeur',4,dit="J'accorde. À la clé de douze.")
    x=X[2]; pl(lambda:affiche(('COURS','OU','CUIS')),(x-.4045,-.55,zb+.42),pi/2); pl(lambda:affiche(('DOPAGE :','SAINDOUX','TOLÉRÉ')),(x+.4045,-.62,zb+.44),-pi/2); pl(horloge,(x-.30,.508,zb+.62)); pl(lambda:etagere(1.5,3,23),(x-.26,.42,zb)); pl(seau,(x-.34,-.86,zb)); pl(lambda:cordon(6,.42),(x+.02,-.68,zb)); pl(outils,(x+.12,.10,zb),1.); pl(lambda:armoire(7),(x-.375,.10,zb),pi/2,.16); pl(lambda:tuyaux(5,2,3),(x-.392,-.30,zb+.70),pi/2); g((x-.31,-.72,zb),G,.5,57,'debout','plan','lunettes',0,dit="Selon mes calculs, il tourne.")
    x=X[3]; pl(lambda:etagere(1.6,3,24,'bout'),(x+.355,.02,zb),-pi/2); [pl(tonneau,(x-.35+.03*(i%2),-.80+.09*i,zb)) for i in range(2)]; pl(lambda:caisse(t='2002'),(x+.02,-.84,zb),-.2); pl(lambda:caisse(t='1999'),(x+.02,-.84,zb+.29*G),.15); pl(lambda:affiche(('CAVE À','AMBRE','DEPUIS','HIER')),(x-.4045,-.60,zb+.44),pi/2); pl(seau,(x+.36,-.80,zb)); pl(lampadaire,(x-.36,-.28,zb),0,.13); pl(outils,(x+.12,-.52,zb),.4); g((x+.02,-.68,zb),G,.3,65,'debout','burette','casque',4,dit="Je sers à la burette. C'est plus précis.")
    x=X[4]; pl(tonneau,(x-.35,-.86,zb)); pl(tonneau,(x-.27,-.88,zb)); pl(lambda:affiche(('MENU','GRAS 2 F','GRAS + 3 F','EAU 90 F')),(x-.4045,-.10,zb+.20),pi/2); pl(table,(x-.10,-.33,zb)); [pl(tabouret,(x-.10+.125*math.cos(t),-.33+.125*math.sin(t),zb)) for t in (1.,3.4)]; g((x-.165,-.365,zb+.004),G,1.9,78,'assis','chope','casque',0,dit="Je ne suis pas en pause. Je suis en réunion."); pl(lampadaire,(x+.36,-.86,zb),pi,.12); pl(lambda:caisse(t='FÛTS'),(x+.33,-.72,zb),.3)
    # canalisations traversantes
    tube([(X[0]-.4,-.925,C-.004),(X[2],-.925,C-.010),(X[4]+.4,-.925,C-.004)],.008,'red'); tube([(X[0]-.4,-.910,C-.022),(X[2],-.910,C-.028),(X[4]+.4,-.910,C-.022)],.006,'copper')
S2=.145
def interieur():
    # passerelle du moteur
    z=ZC-.160; y=-.385
    pl(lambda:passerelle(.72/G,.60),(-.97,y,z)); [box((x,y+.0,z-.03),(.02,.11,.05),'iron',.003) for x in (-1.29,-.97,-.65)]
    g((-1.16,-.372,z),S2,pi-.5,101,'travail','burette','casque',4,dit="Une goutte pour lui, une goutte pour ma tartine."); g((-.76,-.372,z),S2,pi+.4,102,'travail','marteau','soudeur',1,dit="Quand ça grince, je tape. Quand ça ne grince plus, je tape aussi."); pl(outils,(-.95,-.38,z),.2,.13); pl(lambda:panneau('MOTEUR','enam','white'),(-.97,-.440,z-.015),0,.13); [pl(lambda:lampe(.18),(x,-.10,ZC+.355),0,.13) for x in (-1.22,-.97,-.72)]
    lum(-.97,-.40,ZC+.15,1.2)
    # mine d'ambre
    n=Vector((0,-n2[0],-n2[1])); q=lambda x,r: Vector((x,r*math.cos(A1),ZC+r*math.sin(A1)))
    g(tuple(q(-.24,.375)),S2,pi-.4,111,'travail','pioche','casque',1,dit="On creuse vers le passé. Il est collant."); g(tuple(q(.13,.385)),S2,.5,112,'salut','lampe','casque',2,dit="J'ai trouvé un cornichon ! Un vrai ! Du Jurassique !"); pl(lambda:wagonnet(),q(.29,.395)+Vector((0,0,.004)),0,.135); pl(lambda:tas(12,'pepite',.06,.2,7),q(-.10,.40)); pl(lambda:treuil(.5),(.29,-.30,ZC+.27),0,.13); pl(lambda:panneau('MINE','ivory','black'),(-.34,-.375,ZC-.02),0,.13); cyl((-.34,-.372,ZC-.085),.004,.13,'steel'); lum(0,-.40,ZC+.12,1.2,(1,.55,.2))
    for i in range(9): x=-.36+.09*i; t_=q(x,.30); ball(t_,.010+.004*(i%3),'pepite')
    # bassin a gras
    p=(.80,-.13,ZC-.155); g(p,S2,.35,121,'salut',None,'marin',2,'grouge',None,"Elle est bonne ! Elle est grasse ! Elle est bonne !"); torus((p[0],p[1],p[2]+.066),.040,.015,'red'); [cyl((p[0]+.040*math.cos(t),p[1]+.040*math.sin(t),p[2]+.066),.0165,.016,'white',(pi/2,0,t),0) for t in (0,pi/2,pi,3*pi/2)]
    pl(lambda:passerelle(.36/G,.42),(.80,-.385,ZC-.180)); pl(chaise_haute,(.695,-.378,ZC-.178),-.5,.115); g((.693,-.385,ZC-.178+.115*1.01-.030),.125,.4,122,'assis','sifflet','marin',0,'grouge','gblanc',"Interdit de courir, de plonger et de frire.")
    pl(lambda:panneau('BASSIN 40 % MG','bleute','white'),(.86,-.424,ZC-.197),0,.115)
    # salle des circuits
    pl(lambda:passerelle(.52/G,.50),(1.27,-.375,ZC-.168)); g((1.16,-.362,ZC-.168),S2,pi-.3,131,'travail','fer','lunettes',3,dit="Si ça fume, c'est soudé."); g((1.42,-.365,ZC-.168),S2,.2,132,'debout','plan','casque',0,dit="Selon le plan, nous n'existons pas."); pl(outils,(1.29,-.378,ZC-.168),-.3,.12); pl(lambda:panneau('CERVEAU','vert','white'),(1.27,-.421,ZC-.185),0,.115); pl(lambda:lampe(.15),(1.18,-.12,ZC+.335),0,.13); pl(lambda:lampe(.15),(1.40,-.12,ZC+.27),0,.13); lum(1.2,-.38,ZC+.12,1.0)
    pl(lambda:armoire(4),(1.035,-.225,ZC-.200),.0,.17)
    # galerie de la boule
    fl=ZC-.150; bm=[(0,0)]; box((-1.86,-.115,fl-.006),(.36,.13,.012),'m_damier',.003); pl(lambda:garde(.34/.12),(-1.86,-.178,fl),0,.12); pl(lambda:cordon(5,.42),(-1.86,-.075,fl),0,.13); g((-1.97,-.12,fl),.115,pi+.3,141,'debout',None,'bonnet',0,dit="Et dans le petit, il y a encore un petit ?"); g((-1.88,-.125,fl),.105,pi-.2,142,'salut',None,'meche',2,dit="Maman, il nous regarde."); g((-1.73,-.115,fl),.12,.3,143,'debout','lampe','marin',0,'gmarine','gmarine',"On ne touche pas l'original. L'original touche si il veut."); pl(lambda:panneau('MUSÉE','gold','black'),(-1.86,-.187,fl-.02),0,.12); lum(-1.86,-.20,ZC+.12,.7)
def dehors(ouvert_):
    """gobelins et amenagements communs du plateau et du toit"""
    g((-1.04,-.06,ZC+.505),.19,-.4,1,'travail','balai','casque',3,dit="La suie, c'est de la fumée qui a renoncé."); g((1.60,.02,ZC+.345),.18,.5,2,'travail','cle','casque',4,dit="Je serre. Dans le doute, je serre."); g((.30,-.105,ZC+.648),.17,-.3,3,'travail','chiffon','lunettes',3,dit="Trois ampoules, douze gobelins. C'est la norme.")
    pl(lambda:garde(1.0/G,.45),(0,-.135,ZC+.645)); pl(lambda:garde(.9/G,.45),(-.97,-.13,ZC+.48),0) if 0 else 0
    g((.62,-.625,.62),.17,pi,4,'pousse',None,'casque',0,dit="Je monte. Je suis dans l'escalade sociale."); g((1.40,-.62,.005),G,-.3,5,'debout','plan','haut',0,'gmarine','gblanc',"Vous avez rendez-vous ? Moi non plus.")
    pl(kiosque,(1.08,-.42,.005),.0); pl(lambda:panneau('FERMÉ','ivory','red'),(1.08,-.468,.085)); g((1.08,-.40,.02),G,0,6,'debout',None,'marin',0,'gmarine',dit="Un ticket. Deux tickets. Le tampon est en panne depuis l'invention du tampon."); g((.86,-.66,.005),G,.9+pi*.5,7,'debout','chapelet','bonnet',0,dit="Je fais la queue. Laquelle, on ne m'a pas dit.")
    for x,y,r in ((-1.24,-.80,0),(-.36,-.62,0),(.86,-.80,0),(2.02,-.80,pi),(-1.24,.70,0),(.4,.70,0),(2.02,.6,pi)): pl(lampadaire,(x,y,.004),r)
    pl(caisse,(-1.72,-.12,.005),.3); pl(lambda:caisse(t='GRAS'),(-1.60,-.22,.005),-.2); pl(caisse,(-1.67,-.17,.005+.29*G),.6); pl(tonneau,(-1.45,-.10,.005)); pl(tonneau,(-1.36,-.18,.005)); pl(outils,(-.55,-.52,.005),.4); pl(seau,(-1.02,-.50,.005)); g((-1.16,-.46,.005),G,.4,8,'debout','balai','bonnet',3,dit="Je balaie autour. Le reste, c'est un autre service."); g((-.98,-.76,.005),G,-.8,9,'salut',None,'meche',2,dit="Il y a une chope géante ! On peut nager dedans !"); pl(lambda:echelon(1.35,.34),(-.62,-.80,.004),.0,G,(-.12,0,0))
    pl(lambda:porte('PERSONNEL'),(-.95,-.255,.03),0,.15); pl(lambda:armoire(9),(1.12,-.16+.36,.005),0) if 0 else pl(lambda:armoire(9),(-.42,.30,.005),.3); pl(lambda:rails(3),(-1.55,.35,.004),1.2); pl(lambda:wagonnet(),(-1.55,.35,.006),1.2); g((-1.48,.18,.005),G,2.7,10,'pousse',None,'soudeur',0,dit="Je pousse depuis l'autre côté du décor.")
    # voie ferree
    N=300; P=[voie(i/N) for i in range(N)]
    for d in (-.024,.024): tube([(x-d*math.sin(c),y+d*math.cos(c),.012) for x,y,c in P],.0035,'steel',cyc=True,poly=True)
    for i in range(210): x,y,c=voie(i/210); box((x,y,.0075),(.010,.078,.007),'wood',0,(0,0,c))
    x0,y0=voie(.20)[:2]; 
    for i,(f,s0) in enumerate(((loco,.20),(lambda:wagonnet('sau'),.1885),(lambda:wagonnet(),.1795),(lambda:wagonnet('sau'),.1705))):
        x,y,c=voie(s0); tg('tra',(x,y,0),(math.cos(c),math.sin(c),0),s0); pl(f,(x,y,.012),c+(pi if i==0 else 0),.185); tg()
    x,y,c=voie(.1775); 
def facade_plus(X,H,f):
    """nacelle de peinture, laveur et petits gobelins de la face fermee"""
    z=ZC-.30; pl(lambda:passerelle(3.4,.55,True,True),(-1.0,-.66,z)); [tube([(-1.0+s*.28,-.66,z),(-1.0+s*.28,-.60,ZC+.30),(-1.0+s*.26,-.30,ZC+.46)],.005,'string') for s in (-1,1)]; g((-1.12,-.645,z),G,pi+.3,21,'travail','pinceau','bonnet',3,dit="Rose jambon, deuxième couche. La première a été mangée."); pl(seau,(-.86,-.66,z)); g((-.93,-.65,z),G,.2,22,'debout','chope','casque',0,dit="Moi je supervise la peinture. De loin. Avec une chope.")
    [pl(lambda:lampe(.1),(x,f-.06,-.075),0,.11) for x in X]; [box((x,f-.035,-.072),(.012,.07,.008),'iron',0) for x in X]
def ferme():
    mats4(); SOL[0]=B0-.36; old=off2.plinth; off2.plinth=lambda *a_,**k:None; P4(); off2.plinth=old; fou.cochonnet=lambda *a_,**k:None
    dessus(); couronne_boule(); devant(); meuble(False); plateau(False); X=[-1.84+i*.92 for i in range(5)]; facade_plus(X,(B0-.03)/2+.01,-.95); dehors(False)
def ouvre():
    mats4(); SOL[0]=B0-.36; coupe.mats2=lambda:None; coupe.plinth=lambda *a_,**k:None; coupe.boule_coeur=lambda:None; fou.cochonnet=lambda *a_,**k:None; fou.entrailles=entrailles; P5(); tg()
    cyl((-1.50,0,ZC),.03,.42,'chrome','x'); mini(); tg('rot',(-1.86,0,ZC),(0,0,1),.25); torus((-1.86,0,ZC),.25,.008,'coeur','y'); tg()
    fou.pan_=0; dessus(); bourrage(); bourrage2(); meuble(True); plateau(True); interieur(); dehors(True)
VP=dict(tout=((.3,0,.62),12.4,-82,13,60),r1=((-1.84,-.35,-.45),2.6,-90,6,60),r2=((-.92,-.35,-.45),2.6,-90,6,60),r3=((0,-.35,-.45),2.6,-90,6,60),r4=((.92,-.35,-.45),2.6,-90,6,60),r5=((1.84,-.35,-.45),2.6,-90,6,60),av=((-1.0,-.2,1.36),2.9,-90,14,65),ce=((.0,-.2,1.34),2.7,-90,14,65),ar=((1.15,-.2,1.32),2.9,-86,14,65),bo=((-1.86,-.1,1.30),1.7,-90,12,60),pg=((-1.0,-.4,.35),4.2,-90,20,60),pd=((1.2,-.4,.35),4.2,-90,20,60))
if __name__=='__main__':
    et,vues,w,h,spp,pre=sys.argv[1],sys.argv[2].split(','),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
    reset(); fou._P.clear(); (ouvre if et=='coupe' else ferme)(); base=set(bpy.data.objects); S=bpy.context.scene
    for i,v in enumerate(vues):
        for o in set(bpy.data.objects)-base: bpy.data.objects.remove(o)
        studio(*VP[v]); 
        if i==0 and len(sys.argv)>7: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[7],compress=True)
        S.render.use_persistent_data=True; render(f'{pre}{v}.png',w,h,spp)
