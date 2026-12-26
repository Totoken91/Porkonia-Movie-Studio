import * as T from 'three';
import {OrbitControls} from './OrbitControls.js';
import {MeshoptDecoder} from './meshopt_decoder.js';
const $=i=>document.getElementById(i), ZC=1.32, calme=matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---------- textes ---------- */
// v vitesse, s secousse, l lampes, r respiration, f fumee, a teinte de l'ambre, b clignotement, j jauges
const MODES=[
 {n:'Digestion',v:.05,s:0,l:.12,r:.010,f:.12,a:0xb85a10,b:.15,o:312,j:[.3,.2,.9],k:['1,5 sur 5','14 lm','Totale'],d:"L'appareil dort et se souvient de repas anciens. Ne pas parler jambon à côté."},
 {n:'À jeun',v:.7,s:.001,l:.55,r:.006,f:.3,a:0xf06a08,b:.4,o:11399,j:[.5,.4,.6],k:['2,5 sur 5','31 lm','Polie'],d:"Une oscillation de moins que la normale. Personne ne sait laquelle, mais elle manque."},
 {n:'Pombardage',v:1.15,s:.0025,l:1,r:.010,f:.55,a:0xf06a08,b:.7,o:11400,j:[.8,.74,.5],k:['4 sur 5','74 lm','Moyenne'],d:"Régime normal. Les trois lampes rougissent, la couenne chante et le voisin comprend."},
 {n:'Turbo ambré',v:3.2,s:.008,l:1.9,r:.018,f:1.3,a:0xff8c08,b:1.3,o:30000,j:[1,1,.22],k:['8 sur 5','213 lm','Fragile'],d:"Le triple de tout. L'ambre devient philosophique et les gobelins posent leur chope."},
 {n:'Dégroinisage',v:-.9,s:.003,l:.7,r:.014,f:.7,a:0x9bd02a,b:.9,o:-4200,j:[.62,.1,.35],k:['3 sur 5','moins 9 lm','Verte'],d:"Tout tourne à l'envers pour rendre le gras à son propriétaire. À faire à froid, le mardi."},
 {n:'Panique',v:5,s:.022,l:2.4,r:.03,f:2.2,a:0xff3a10,b:3,o:0,j:[1,.95,.02],k:['oui','partout','Aucune'],d:"C'est prévu. Le bouton existe, donc c'est prévu. Changez tous les jambons et éloignez les oncles."}];
// nom, texte, position, module, matiere (pour la vue eclatee), recul camera
const DEHORS=[
 ['Boule de préavis',"Elle prévient. On ne sait pas de quoi, mais toujours trois secondes trop tard.",[-1.86,-.43,ZC],'boule'],
 ['Œil de la direction',"Surveille la cuisson et note les absences.",[-1.2,-.52,ZC+.2],'avant'],
 ['Robinet à jus',"Donne un jus par jour. Le deuxième est emprunté.",[-.7,-.68,ZC-.12],'avant'],
 ['Cheminée à soupirs',"Évacue la lassitude du moteur en bouffées réglementaires.",[-1.3,.05,ZC+.75],'dessus'],
 ['Lampes à lardon',"Quand les trois rougissent, c'est prêt. Quand deux rougissent, c'est vexé.",[0,-.08,ZC+.93],'dessus'],
 ['Cadran d’oscillations',"Affiche 11 400. Il affichait déjà 11 400 avant le branchement.",[-.02,-.72,ZC],'chambre'],
 ['Glandouillon',"Un quart de tour, jamais deux. Le deuxième quart appartient à quelqu'un.",[0,-.55,ZC-.72],'chambre'],
 ['Oreille utile',"Sur les deux, une seule écoute. L'autre fait semblant.",[.78,-.42,ZC+.62],'arriere'],
 ['Téléphone du gras',"Dix chiffres, un seul correspondant.",[.74,-.55,ZC+.17],'arriere'],
 ['Fermeture de secours',"Permet d'ouvrir la bête en cas de fête nationale.",[1.16,-.50,ZC+.27],'arriere'],
 ['Trifoulet',"Se dégroinise à froid, dans le sens de la rancune.",[1.44,-.66,ZC],'arriere'],
 ['Tire-bouchon de retour',"Renvoie les oscillations qui n'ont pas servi.",[2.45,-.12,ZC+.1],'queue'],
 ['Étiquette',"Homologué. Par qui, l'étiquette suivante le dira.",[1.98,-.4,.72],'suspendu'],
 ['Tiroirs à divers',"Gras, sel, os, vis, tampons, poils, clous, regrets, et un tiroir dont on ne parle pas.",[-1.84,-1.05,-.35],'meuble'],
 ['Leviers d’état',"Trois positions : non, encore, mou.",[0,-1.1,-.4],'meuble'],
 ['Grille à griefs',"Parlez plus gras. Encore plus gras. Voilà.",[.92,-1.05,-.4],'meuble'],
 ['Fusibles comestibles',"Un fusible grillé se remplace. Un fusible bien grillé se partage.",[1.84,-1.05,-.36],'meuble']];
const DEDANS=[
 ['Pombardeur du pombardeur',"Il pombarde le pombardeur. Il en contient un aussi, et ainsi de suite jusqu'au charcutier.",[-1.86,-.1,ZC],'boule'],
 ['Moteur à couenne alternative',"Douze bobines, dont onze consentent à tourner.",[-1.02,-.28,ZC],'avant'],
 ['Courroie de chipolatas',"À remplacer tous les 400 repas, ou dès qu'elle sent bon.",[-.7,-.3,ZC-.05],'avant'],
 ['Couenne, gras, maigre',"Trois couches d'isolation, dans l'ordre de l'affection.",[-.62,-.35,ZC+.40],'avant'],
 ['Turbine d’ambre',"Brasse l'ambre jusqu'à ce qu'il avoue.",[.09,-.28,ZC+.05],'chambre'],
 ['Fossiles de service',"Une rondelle, un cornichon, un œil, une clé. La clé ouvre le cornichon.",[-.1,-.45,ZC-.17],'chambre'],
 ['Réservoir à gras vivant',"Surveillé par un gobelin maître-nageur, depuis l'incident.",[.8,-.2,ZC],'arriere'],
 ['Carte mère-truie',"Pilote tout, sauf la cassette Best of Porc, qui pilote la carte.",[1.24,-.22,ZC-.08],'arriere'],
 ['Vis sans fin',"Elle en a une, juste là. On n'a pas osé lui dire.",[1.8,-.05,ZC],'arriere'],
 ['Chaudière à saucissons',"Consomme quatre saucissons à l'heure, dont un pour le chauffeur.",[-1.84,-.75,-.45],'meuble'],
 ['Orgue à pistons',"Six pistons accordés en la mineur et en rosette.",[-.92,-.6,-.4],'meuble'],
 ['Roue motrice',"Puissance : un gobelin-vapeur. Le saucisson est juste hors de portée, c'est le réglage.",[0,-.6,-.45],'meuble'],
 ['Cave à ambre',"Bocaux millésimés. Ne pas regarder les bocaux qui regardent.",[.92,-.6,-.45],'meuble'],
 ['Taverne des gobelins',"Pause légale de onze minutes, renouvelable onze fois.",[1.84,-.6,-.5],'meuble']];
const STATS=[['Oscillations','11 400 par minute'],['À jeun','11 399 par minute'],['Couple de couenne','74 lardons-mètres'],['Autonomie','2 banquets et demi'],['Indice de moiteur','8 sur 5'],['Oreilles utiles','1'],['Gobelins embarqués','12, dont 1 perdu'],['Puissance motrice','1 gobelin-vapeur'],['Bruit','Un oncle au dessert'],['Garantie','Jusqu’au portail']];
const NOTICE=['Vérifier que l’appareil est à l’endroit. S’il n’y a pas d’endroit, continuer.','Dégroiniser le trifoulet à froid.','Donner un quart de tour au glandouillon. Jamais deux.','Attendre que les trois lampes rougissent.','Pombarder.','Refermer la fermeture et ne plus en parler.'];

/* ---------- scene ---------- */
const boite=$('scene'), R=new T.WebGLRenderer({antialias:true,alpha:true,powerPreference:'high-performance'}); boite.prepend(R.domElement); boite.prepend($('alerte'));
R.toneMapping=T.NeutralToneMapping; R.toneMappingExposure=1.1; R.shadowMap.enabled=true; R.shadowMap.type=T.PCFShadowMap; R.shadowMap.autoUpdate=false;
const S=new T.Scene(), cam=new T.PerspectiveCamera(32,1,.05,90), ctl=new OrbitControls(cam,R.domElement);
ctl.enableDamping=true; ctl.dampingFactor=.08; ctl.minDistance=.3; ctl.maxDistance=40; ctl.maxPolarAngle=1.72; ctl.autoRotate=!calme; ctl.autoRotateSpeed=.55; ctl.enablePan=true;
{ // studio qui se reflete dans le laiton
  const e=new T.Scene(); e.background=new T.Color(.10,.085,.08); const p=(c,i,x,y,z,w,h)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(i),side:2})); m.position.set(x,y,z); m.lookAt(0,0,0); e.add(m)};
  p(0xfff0dc,9,-4,5,4,4,2.4); p(0xffe2c0,6,5,4,2,1.2,4); p(0xcfe9ff,4,0,3,-6,7,1.4); p(0xffffff,7,0,7,0,3,3); p(0xffc496,1.9,0,-5,0,14,14); p(0xffffff,3,-6,.5,-1,.6,5); p(0xfff4e6,2.2,3,.8,7,.5,4); p(0x9fd8d8,.9,6,0,-4,5,5);
  const g=new T.PMREMGenerator(R); S.environment=g.fromScene(e,.015).texture; S.environmentIntensity=.9; }
const cle=new T.DirectionalLight(0xfff0de,2.5); cle.position.set(-3.5,6.5,5); cle.castShadow=true; cle.shadow.mapSize.set(2048,2048); Object.assign(cle.shadow.camera,{left:-4,right:4,top:3.6,bottom:-3.4,near:1,far:16}); cle.shadow.bias=-.0006; cle.shadow.normalBias=.014; cle.shadow.radius=2.2; S.add(cle);
const lueur=new T.PointLight(0xff8a2a,1.2,3,2); lueur.position.set(0,ZC,.75); S.add(lueur);
const racine=new T.Group(); racine.rotation.x=-Math.PI/2; S.add(racine);
const corps=new T.Group(); racine.add(corps);
{ // ombre au sol
  const c=document.createElement('canvas'); c.width=c.height=128; const x=c.getContext('2d'),g=x.createRadialGradient(64,64,20,64,64,64); g.addColorStop(0,'rgba(3,22,26,.75)'); g.addColorStop(1,'rgba(3,22,26,0)'); x.fillStyle=g; x.fillRect(0,0,128,128);
  const m=new T.Mesh(new T.PlaneGeometry(7.6,4.2),new T.MeshBasicMaterial({map:new T.CanvasTexture(c),transparent:true,depthWrite:false})); m.position.z=-1.27; m.name='ombre'; racine.add(m); S.userData.ombre=m; }

/* ---------- matieres ---------- */
const U={uT:{value:0},uEx:{value:0},uCap:{value:1},uOuv:{value:-9},uAx:{value:new T.Vector3(0,-1,0)},uPos:{value:9},uResp:{value:0},uLamp:{value:1},uBlk:{value:.5},uRX:{value:0},uAmb:{value:new T.Color(0xf06a08)},uOs:{value:null},uPal:{value:null},uDed:{value:0},uSans:{value:0}};
const BRUIT=`
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float vn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fb(vec3 p){return vn(p)*.5+vn(p*2.03+3.)*.27+vn(p*4.1+7.)*.15+vn(p*8.3)*.08;}
float h2(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}
vec2 plan(){vec3 a=abs(vNr);return a.z>.6?vP.xy:a.x>a.y?vec2(vP.y,vP.z):vec2(vP.x,vP.z);}
// joints d'un appareillage : x masque du joint, y tirage par carreau
vec2 joint(vec2 u,vec2 t,float e,float d){vec2 q=u/t;float r=floor(q.y);q.x+=d*mod(r,2.);vec2 c=floor(q),f=(q-c)*t;vec2 m=min(f,t-f);float w=fwidth(u.x)+fwidth(u.y);float k=1.-smoothstep(e,e+max(w*.8,.0008),min(m.x,m.y));return vec2(k*(1.-smoothstep(t.y*.5,t.y*1.5,w)),h2(c));}
vec3 bosse(vec3 n,float h,float k){vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition),r1=cross(sy,n),r2=cross(n,sx);float d=dot(sx,r1);vec3 g=sign(d)*(dFdx(h)*r1+dFdy(h)*r2);return normalize(abs(d)*n-k*g*(gl_FrontFacing?1.:-1.));}`;
// numero de peinture par matiere
const TEX={wood:1,pork:2,maigre:3,gras:4,cuir:5,gcuir:5,corn:6,copper:7,brass:7,gold:7,patine:7,steel:7,iron:7,lead:7,chrome:7,dark:7,green:8,hot:8,glow:9,coeur:10,feu:10,amber:11,ambrecoupe:11,jelly:11,m_brique:12,m_damier:13,m_carreau:14,m_papier:15,m_planche:16,m_tole:17,pierre:18,gbleu:19,grouge:19,gkaki:19,gorange:19,gviolet:19,gblanc:19,grayure:20,gmarine:19,gpeau0:21,gpeau1:21,gpeau2:21,gpeau3:21,gpeau4:21,ampoule:22,pepite:23,string:24,paper:25,peau:26,casque:27,enam:27,red:27,wine:27};
const LUIT={green:.75,hot:.72,glow:.8,coeur:.95,feu:1.05,ampoule:1.9};
const RETOUCHE={peau:[.93,.52,.44],paper:[.93,.86,.70],ivory:[.90,.85,.72],white:[.92,.91,.87],iron:[.17,.175,.19],gpoil:[.09,.05,.026],gmarine:[.05,.085,.17],gviolet:[.22,.09,.27],gsemelle:[.045,.038,.034]};
const PEINT=`
float bh=0.,bk=0.,pr=1./(1.+60.*length(fwidth(vP))),loin=fwidth(vP.x)+fwidth(vP.y)+fwidth(vP.z);int tx=vTx;
#define FIN(f) (1.-smoothstep(.25,1.1,loin*f))
if(tx==1){float w=fb(vec3(vP.x*1.6,vP.y*22.,vP.z*22.)+fb(vP*3.)*1.6),g=vn(vec3(vP.x*26.,vP.y*300.,vP.z*300.))*FIN(300.);diffuseColor.rgb=mix(vec3(.085,.026,.010),vec3(.42,.17,.062),smoothstep(.25,.72,w))*(1.-.35*g);bh=g;bk=.0012;}
else if(tx==2){float w=fb(vP*3.1+fb(vP*5.)*1.3);vec3 c=mix(vec3(.44,.075,.065),vec3(.86,.36,.29),smoothstep(.28,.66,w));float t=vn(vP*13.)*vn(vP*7.+4.);c=mix(c,vec3(.92,.60,.47),smoothstep(.42,.6,t)*.75);float p=vn(vP*150.)*FIN(150.),q=vn(vP*48.);c*=1.-.22*smoothstep(.55,.9,p);diffuseColor.rgb=c;roughnessFactor*=.8+.7*vn(vP*45.);bh=q*.6-p*.35;bk=.0035;}
else if(tx==3){float w=fb(vP*13.+fb(vP*9.)*3.2),f=vn(vec3(vP.x*30.,vP.yz*190.))*FIN(190.);vec3 c=mix(vec3(.32,.02,.018),vec3(.50,.05,.04),smoothstep(.36,.52,w));diffuseColor.rgb=mix(c,vec3(.86,.45,.35),smoothstep(.54,.60,w))*(1.-.3*f);bh=f+w;bk=.002;}
else if(tx==4){float w=fb(vP*22.);diffuseColor.rgb*=.80+.32*w;bh=vn(vP*70.)*FIN(70.)+w;bk=.003;}
else if(tx==5){float w=fb(vP*60.);diffuseColor.rgb*=.5+1.0*w;bh=w;bk=.0025*FIN(90.);}
else if(tx==6){diffuseColor.rgb*=.5+1.1*vn(vP*70.);}
else if(tx==7){float w=fb(vP*9.),r=vn(vP*vec3(340.,60.,340.))*FIN(340.),s=smoothstep(.62,.8,fb(vP*31.));roughnessFactor=clamp(roughnessFactor+(w-.45)*.34+r*.12+s*.16,.05,.85);diffuseColor.rgb*=(.80+.34*w)*(1.-.12*r)*mix(vec3(1.),vec3(.62,.55,.45),s*.55);}
else if(tx==12){vec2 j=joint(plan(),vec2(.066,.026),.0011,.5);float w=fb(vP*70.);diffuseColor.rgb=mix(vec3(.33,.085,.045)*(.55+.9*j.y)*(.7+.6*w),vec3(.34,.30,.25)*(.7+.5*w),j.x);roughnessFactor=.85;bh=(1.-j.x)+w*.35;bk=.0030;}
else if(tx==13){vec2 u=plan(),t=vec2(.072),j=joint(u,t,.0006,0.),c=floor(u/t);float d=mod(c.x+c.y,2.),w=fb(vec3(u*26.,d*9.)+fb(vec3(u*17.,2.))*2.);w=smoothstep(.45,.52,w)-smoothstep(.52,.62,w);diffuseColor.rgb=mix(mix(vec3(.70,.63,.50),vec3(.115,.024,.026),d)*(.85+.3*j.y),d>.5?vec3(.45,.2,.18):vec3(.40,.33,.27),w*.45);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.05,.035,.03),j.x);roughnessFactor=.13+.5*j.x+.25*vn(vP*30.)*vn(vP*8.);bh=1.-j.x;bk=.0008;}
else if(tx==14){vec2 j=joint(plan(),vec2(.060,.030),.0008,.5);diffuseColor.rgb=mix(vec3(.80,.77,.66)*(.86+.2*j.y),vec3(.16,.22,.21),j.x);if(j.y>.93)diffuseColor.rgb=mix(vec3(.05,.23,.24),vec3(.16,.22,.21),j.x);roughnessFactor=.10+.6*j.x;bh=1.-j.x+.10*vn(vP*24.);bk=.0016;}
else if(tx==15){vec2 u=plan();float s=smoothstep(.47,.5,abs(fract(u.x/.052)-.5)*2.*.5+.25);vec2 q=vec2(fract(u.x/.052+.5*mod(floor(u.y/.045),2.))-.5,fract(u.y/.045)-.5)*vec2(.052,.045);float m=min(length(q*vec2(1.,1.25))-.0088,min(length(q-vec2(.0072,.0068))-.0030,length(q-vec2(-.0072,.0068))-.0030));float g=1.-smoothstep(0.,.0008+loin,abs(length(q)-.0031)-.0006);diffuseColor.rgb=mix(vec3(.10,.235,.20),vec3(.14,.29,.245),s);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.72,.52,.28),(1.-smoothstep(0.,.0008+loin,m))*FIN(30.)*.85);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.10,.235,.20),g*FIN(60.));diffuseColor.rgb*=.8+.3*fb(vP*9.);roughnessFactor=.75;}
else if(tx==16){vec2 u=abs(vNr.z)>.6?vP.yx:plan().yx;vec2 j=joint(u.yx,vec2(.42,.040),.0007,.37);float w=fb(vec3(u.y*7.+j.y*30.,u.x*95.,j.y*9.)+fb(vP*11.)*.9);diffuseColor.rgb=mix(vec3(.13,.05,.020),vec3(.44,.215,.085),smoothstep(.2,.75,w))*(.72+.5*j.y);diffuseColor.rgb*=1.-.88*j.x;roughnessFactor=.42+.3*w;bh=(1.-j.x)*1.4+w*.4;bk=.0016;}
else if(tx==17){vec2 u=plan()/.021;vec2 c=floor(u),f=fract(u)-.5;float a=mod(c.x+c.y,2.)>.5?.785:-.785;f=mat2(cos(a),-sin(a),sin(a),cos(a))*f;float d=1.-smoothstep(.0,.16,length(f*vec2(1.,3.1))-.22);d*=FIN(70.);float w=fb(vP*24.);diffuseColor.rgb=mix(vec3(.24,.245,.25),vec3(.30,.15,.07),smoothstep(.52,.72,w)*.7)*(.8+.45*d);roughnessFactor=.38+.35*w;bh=d;bk=.0022;}
else if(tx==18){float w=fb(vP*18.),g=vn(vP*130.)*FIN(130.);diffuseColor.rgb=mix(vec3(.20,.175,.15),vec3(.50,.45,.37),w)*(.8+.35*g);if(abs(vNr.z)>.6){vec2 j=joint(vP.xy+.012*vec2(vn(vP*14.),vn(vP*14.+5.)),vec2(.13,.085),.0028,.43);diffuseColor.rgb*=(.7+.55*j.y)*(1.-.75*j.x);bh=(1.-j.x)*1.2;}bh+=w+g*.3;bk=.0030;roughnessFactor=.8;}
else if(tx==19||tx==20){vec3 q=vP*640.;float f=FIN(640.);float w=(sin(q.x+q.y)*sin(q.z+q.x-q.y))*f,s=fb(vP*46.+vId*17.);diffuseColor.rgb*=(.68+.62*s)*(1.+.16*w);if(tx==20)diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.30,.05,.045),smoothstep(-.1,.1,sin(vP.z*560.))*.8*FIN(170.));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.10,.065,.04),smoothstep(.60,.78,fb(vP*27.+vId*9.))*.6);bh=w*.35+vn(vP*90.)*1.3;bk=.0022*FIN(120.);roughnessFactor=.88;}
else if(tx==21){float m=fb(vP*52.+vId*3.),p=vn(vP*420.)*FIN(420.),v=smoothstep(.70,.80,vn(vP*150.+vId*31.));diffuseColor.rgb*=mix(vec3(1.15,1.2,1.0),vec3(2.05,1.85,1.75),m);diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.55,.74,.72),smoothstep(.52,.75,fb(vP*24.+vId*13.+4.))*.75);diffuseColor.rgb*=1.-.18*p-.22*v;roughnessFactor=.34+.22*m;bh=v*.55-p*.3+vn(vP*85.)*.7;bk=.0010*FIN(150.);}
else if(tx==23){diffuseColor.rgb*=.6+.8*vn(vP*60.);}
else if(tx==24){float w=sin((vP.x*1.7+vP.y+vP.z)*520.)*FIN(200.);diffuseColor.rgb*=.8+.2*w;bh=w;bk=.0008;}
else if(tx==25){float w=fb(vP*26.);diffuseColor.rgb*=.82+.26*w;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.50,.33,.15),smoothstep(.62,.8,w)*.35);roughnessFactor=.85;}
else if(tx==26){float w=fb(vP*20.+vId*5.),p=vn(vP*170.)*FIN(170.);diffuseColor.rgb*=mix(vec3(.80,.66,.62),vec3(1.1,1.08,1.05),w)*(1.-.12*p);bh=w+p*.3;bk=.002;}
else if(tx==27){float w=smoothstep(.60,.72,fb(vP*34.+vId*7.));roughnessFactor=mix(max(roughnessFactor,.12),.45,w);diffuseColor.rgb*=1.-.30*w;}
else if(tx==0){diffuseColor.rgb*=.86+.24*fb(vP*30.);roughnessFactor+=.12*(vn(vP*60.)-.5);}
`;
function habille(m,v,cl,ec){
  m.defines={...(m.defines||{}),['CL'+cl]:1,...(ec?{ECRAN:1}:{})};
  m.onBeforeCompile=s=>{ Object.assign(s.uniforms,U,{uV:{value:v},uFX:{value:m.userData.fx||0}});
    s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>
#ifndef ECRAN
in vec4 aux;in uvec2 osm;uniform highp sampler2D uOs,uPal;flat out vec4 vA,vB;flat out int vTx;
#endif
out vec3 vP;out vec3 vC;out vec3 vNr;out float vAo;out float vLu;flat out float vId;out float vCap;uniform float uT,uResp,uEx;vec4 o0,o1,o2,o3;float bi;`)
     .replace('#include <beginnormal_vertex>',`#ifndef ECRAN
{int i=int(osm.x);o0=texelFetch(uOs,ivec2(0,i),0);o1=texelFetch(uOs,ivec2(1,i),0);o2=texelFetch(uOs,ivec2(2,i),0);o3=texelFetch(uOs,ivec2(3,i),0);if(uEx>.5&&o3.w>.5){o0=o1=o2=vec4(0.);}}
vNr=normal;vec3 objectNormal=vec3(dot(o0.xyz,normal),dot(o1.xyz,normal),dot(o2.xyz,normal));
#else
vec3 objectNormal=normal;
#endif`)
     .replace('#include <begin_vertex>',`
#ifdef ECRAN
o0=vec4(1,0,0,0);o1=vec4(0,1,0,0);o2=vec4(0,0,1,0);o3=texelFetch(uOs,ivec2(3,uEc),0);vNr=vec3(0.,-1.,0.);
#endif
vec4 p4=vec4(position,1.);vec3 transformed=vec3(dot(o0,p4),dot(o1,p4),dot(o2,p4));vP=position;
#ifndef ECRAN
vA=texelFetch(uPal,ivec2(0,int(osm.y)),0);vB=texelFetch(uPal,ivec2(1,int(osm.y)),0);vTx=int(vB.y+.5);vCap=aux.x<.001?1.:0.;vAo=vCap>.5?.8:aux.x;vId=aux.y;vLu=aux.z*aux.z*4.;bi=aux.w;
if(vTx>1&&vTx<5||vTx==24&&position.z>.6){float s=uResp*sin(position.x*4.5-uT*4.)*smoothstep(0.,.3,position.z-.6);transformed.y*=1.+s;transformed.z=1.32+(transformed.z-1.32)*(1.+s);}
#else
vCap=0.;vAo=1.;vId=0.;vLu=0.;bi=1.;
#endif
vC=transformed;transformed+=o3.xyz;`)
     // les faces confondues gardent toujours le meme ordre : les petites pieces devant les grandes
     .replace('#include <project_vertex>',`vec4 mvPosition=modelViewMatrix*vec4(transformed,1.);mvPosition.xyz*=1.-bi*2.6e-4;gl_Position=projectionMatrix*mvPosition;`);
    if(ec){ s.vertexShader=s.vertexShader.replace('float bi;','float bi;uniform highp sampler2D uOs;uniform int uEc;'); s.uniforms.uEc={value:ec-1}; }
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
#ifndef ECRAN
flat in vec4 vA,vB;flat in int vTx;
#endif
in vec3 vP;in vec3 vC;in vec3 vNr;in float vAo;in float vLu;flat in float vId;in float vCap;uniform float uCap;uniform vec3 uAx,uAmb;uniform float uV,uOuv,uPos,uT,uLamp,uBlk,uRX,uDed,uFX,uEx;
#ifndef ECRAN
${BRUIT}
#endif`)
     .replace('#include <clipping_planes_fragment>',`if(uCap*vCap>.999)discard;
if(uRX<.5&&uEx<.5){if(uV<.5&&vC.x<uOuv)discard;if(uV>.5&&uV<1.5&&vC.x>uOuv)discard;}if(dot(vC,uAx)>uPos)discard;
#ifndef ECRAN
if(uRX>.5&&uV>.5&&uV<1.5&&vTx==2)discard;
#endif`);
    if(!ec) s.fragmentShader=s.fragmentShader.replace('#include <roughnessmap_fragment>',`float roughnessFactor=vA.w;
#ifdef CL2
diffuseColor.rgb=vec3(1.);roughnessFactor=.04;
#else
diffuseColor.rgb=vA.rgb;
${PEINT}
if(tx==11)diffuseColor.rgb=uAmb*vec3(1.,.82,.5)*(.40+.62*fb(vP*6.+vec3(0.,0.,-uT*.25)));
diffuseColor.rgb*=mix(tx==7?vec3(.34,.20,.12):vec3(.40,.31,.30),vec3(1.),smoothstep(0.,.8,vAo));
#endif`)
     .replace('#include <metalnessmap_fragment>','float metalnessFactor=vB.x;')
     .replace('#include <normal_fragment_maps>',`
#ifdef CL0
if(bk>0.)normal=bosse(normal,bh,bk);
#endif`)
     .replace('#include <emissivemap_fragment>',`
#ifdef CL0
if(vB.z>0.){float cl=tx==10?.8+.3*sin(uT*7.+vId*40.):tx==9?.85+.2*sin(uT*9.+vId*60.):tx==22?1.05:mix(.25,1.35,step(.42,fract(vId*9.7+uT*uBlk*(.5+vId))));vec3 ce=vA.rgb;if(tx==10){float w=fb(vP*vec3(30.,30.,16.)-vec3(0.,0.,uT*1.6));ce=mix(vec3(.85,.05,.0),vec3(1.,.42,.03),smoothstep(.3,.6,w))*.72;}totalEmissiveRadiance+=ce*vB.z*cl*(tx==22?1.:uLamp);if(tx!=8)diffuseColor.rgb*=.22;}
if(tx==23)totalEmissiveRadiance+=uAmb*(.10+.12*uLamp)*(.5+vn(vP*40.+uT*.3));
#endif
#ifndef CL2
if(tx==11)totalEmissiveRadiance=uAmb*vec3(1.,.8,.4)*(.05+.13*uLamp)*(.7+.5*vn(vP*5.-vec3(0.,0.,uT*.4)));
#endif`)
     .replace('#include <aomap_fragment>',`
#ifndef CL2
{float a=mix(mix(.55,.20,uDed),1.,smoothstep(0.,.9,vAo));reflectedLight.indirectDiffuse*=a;reflectedLight.indirectSpecular*=a;vec3 l=vec3(1.,.60,.28)*(vB.z>0.?0.:vLu)*(.94+.06*sin(uT*13.+vP.x*3.));reflectedLight.indirectDiffuse+=l*mix(.55,1.05,uDed)*diffuseColor.rgb*(1.-.6*metalnessFactor);reflectedLight.indirectSpecular+=l*(.10*metalnessFactor+.03)*mix(vec3(1.),diffuseColor.rgb,metalnessFactor)*pow(1.-roughnessFactor,2.);}
#endif`)
     .replace('#include <opaque_fragment>',`
#ifdef CL0
if(!gl_FrontFacing&&uPos<8.)outgoingLight=tx==1?vec3(.55,.30,.13):(tx>1&&tx<5)||tx==24?vec3(.80,.30,.24):tx==7?vec3(.72,.42,.12):diffuseColor.rgb*.8+.05;
#endif
#ifdef CL1
diffuseColor.a=.72;
#endif
if(uFX>0.)diffuseColor.a=vTx==1||vTx==2?.20:.22;
if(uV<1.5&&uRX<.5&&uEx<.5&&uOuv>-2.9&&uOuv<3.){float k=1.-smoothstep(0.,.022,abs(vC.x-uOuv));outgoingLight+=vec3(1.,.42,.05)*k*2.2;}
#include <opaque_fragment>`);
    else s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`#include <opaque_fragment>`); };
  m.customProgramCacheKey=()=>'pb3-'+cl+(ec?'e':''); return m; }

/* ---------- morceaux ---------- */
const DEP={boule:[-1.15,0,.35],avant:[-.6,0,.35],chambre:[0,0,.35],arriere:[.65,0,.35],queue:[1.15,0,.35],suspendu:[1.15,0,.35],dessus:[0,0,1.05],socle:[0,0,-.75],meuble:[0,0,-.75]};
const eclatDe=(g,x)=>{const d=[...DEP[g]]; d[1]+={pork:1.5,string:1.7,gras:1.0,maigre:.5,porte:-.9,fil:-.3}[x]||0; return new T.Vector3(...d)};
const lots=[], os=[], parV=[[],[],[]], GOB=[[],[]]; let eclat=0, OSD, OST, PAL, PALT, MAT={};
const DEPTH=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,side:T.DoubleSide}); DEPTH.onBeforeCompile=s=>{Object.assign(s.uniforms,{uOs:U.uOs,uEx:U.uEx}); s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nin uvec2 osm;uniform highp sampler2D uOs;uniform float uEx;').replace('#include <begin_vertex>','int i=int(osm.x);vec4 p4=vec4(position,1.);vec3 transformed=vec3(dot(texelFetch(uOs,ivec2(0,i),0),p4),dot(texelFetch(uOs,ivec2(1,i),0),p4),dot(texelFetch(uOs,ivec2(2,i),0),p4))+texelFetch(uOs,ivec2(3,i),0).xyz;if(uEx>.5&&texelFetch(uOs,ivec2(3,i),0).w>.5)transformed=vec3(0.);')};
function matieres(){ for(const v of [0,1,2]){ const f=(cl,o)=>{const m=new T.MeshStandardMaterial(o); m.userData={fx:o.name==='fx'?1:0}; return habille(m,v,cl)};
  MAT[v+'0']=f(0,{side:T.DoubleSide}); MAT[v+'1']=f(1,{side:T.DoubleSide,transparent:true,depthWrite:false}); MAT[v+'2']=f(2,{transparent:true,opacity:.16,depthWrite:false,envMapIntensity:2.6}); }
  for(const cl of [0,1]){const m=new T.MeshStandardMaterial({side:T.DoubleSide,transparent:true,depthWrite:false}); m.userData={fx:1}; MAT['x'+cl]=habille(m,0,cl)} MAT.x2=MAT['02']; }
async function charge(){
  // le modele est range en morceaux de texte pour s'ouvrir aussi depuis un lien partage
  let fait=0; const J=(await import('./modele-0.js')).default; const M=await Promise.all([1,2,3,4,5,6].map(async i=>{const s=atob((await import(`./modele-${i}.js`)).default), u=new Uint8Array(s.length); for(let j=0;j<s.length;j++)u[j]=s.charCodeAt(j); $('barre').style.width=++fait*13+'%'; return u}));
  const B=new Uint8Array(await new Response(new Blob(M).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()); await MeshoptDecoder.ready; $('barre').style.width='88%';
  const nb=J.bones.length+1; OSD=new Float32Array(nb*16); OST=new T.DataTexture(OSD,4,nb,T.RGBAFormat,T.FloatType); U.uOs.value=OST;
  for(const b of J.bones){ const a=b.a; os.push({k:a?a[0]:'',p:a&&new T.Vector3(...a[1]),x:a&&new T.Vector3(...a[2]).normalize(),w:a?a[3]:0,ph:a?Math.abs(Math.sin(a[3]*12.9+a[1][0]*7))*6.28:0,g:b.g,d:b.d,q:b.q,h:b.x,c:b.c&&{p:new T.Vector3(...b.c[0]),x:new T.Vector3(...b.c[1]).normalize()},m:new T.Matrix4()}) } os.push({k:'',g:'meuble',d:J.ecran,q:.02,h:0,m:new T.Matrix4()});
  PAL=new Float32Array(J.mats.length*8); J.mats.forEach((m,i)=>{const c=RETOUCHE[m.n]||m.c; PAL.set([...c,m.n==='wood'?.5:m.co>.45?Math.min(m.r,.16):Math.max(m.r,.05),m.me,TEX[m.n]||0,LUIT[m.n]||0,0],i*8); if(m.n==='mousse')PAL.mousse=i*8}); PALT=new T.DataTexture(PAL,2,J.mats.length,T.RGBAFormat,T.FloatType); PALT.needsUpdate=true; U.uPal.value=PALT; matieres();
  const VV={A:0,B:1,C:2}; ['A','B'].forEach((k,i)=>{GOB[i]=J.gobs[k].map(g=>({p:new T.Vector3(g[0][0],g[0][2],-g[0][1]),r:g[1],d:g[2]}))});
  for(const p of J.M){ const V=new Uint8Array(p.nv*16), I=new Uint8Array(p.ni*4), L=new Uint8Array(p.nl*4), s=q=>B.subarray(q[0],q[0]+q[1]); MeshoptDecoder.decodeVertexBuffer(V,p.nv,16,s(p.V)); MeshoptDecoder.decodeIndexBuffer(I,p.ni,4,s(p.I)); if(p.L)MeshoptDecoder.decodeIndexBuffer(L,p.nl,4,s(p.L));
    const P=new Float32Array(p.nv*3), u=new Uint16Array(V.buffer), n8=new Int8Array(V.buffer), q=new Uint8Array(p.nv*4), N=new Int8Array(p.nv*4), om=new Uint16Array(p.nv*2); for(let i=0;i<p.nv;i++){for(let k=0;k<3;k++){P[i*3+k]=u[i*8+k]/65535*p.sc+p.lo[k];N[i*4+k]=n8[i*16+8+k]} om[i*2]=u[i*8+3]; om[i*2+1]=V[i*16+12]; q[i*4]=V[i*16+11]; q[i*4+1]=V[i*16+13]; q[i*4+2]=V[i*16+14]; q[i*4+3]=V[i*16+15]}
    const g=new T.BufferGeometry(); g.setAttribute('position',new T.BufferAttribute(P,3)); g.setAttribute('normal',new T.BufferAttribute(N,4,true)); g.setAttribute('aux',new T.BufferAttribute(q,4,true)); const ob=new T.BufferAttribute(om,2); ob.gpuType=T.IntType; g.setAttribute('osm',ob);
    const X=new Uint32Array(p.ni+p.nl); X.set(new Uint32Array(I.buffer)); X.set(new Uint32Array(L.buffer),p.ni); g.setIndex(new T.BufferAttribute(p.nv<65536?new Uint16Array(X):X,1)); g.computeBoundingSphere();
    const v=VV[p.v], o=new T.Mesh(g,MAT[v+''+p.c]), gr=p.g.slice(0,6)==='meuble'?'meuble':p.g; o.matrixAutoUpdate=false; o.frustumCulled=false; o.renderOrder=p.c===2?3:p.c?2:0; o.receiveShadow=!p.c; o.customDepthMaterial=DEPTH; o.castShadow=false;
    const loin=p.nl?[p.ni,p.nl]:[0,p.ni]; o.userData={v,c:p.c,t:p.t,g:gr,cel:p.g,ombre:!p.c&&!p.t,pres:[0,p.ni],loin,ici:[0,p.ni],s:g.boundingSphere,d:eclatDe(gr,''),on:true};
    o.onBeforeShadow=()=>g.setDrawRange(...loin); o.onBeforeRender=()=>g.setDrawRange(...o.userData.ici);
    (gr==='meuble'||gr==='socle'?racine:corps).add(o); lots.push(o); parV[v].push(o); }
  ecranFait(nb-1); $('barre').style.width='100%'; }
/* choix du detail selon la distance, tri des morceaux hors champ */
const fru=new T.Frustum(), PVM=new T.Matrix4(), sp=new T.Sphere(); let finesse=1;
function choisit(){ cam.updateMatrixWorld(); fru.setFromProjectionMatrix(PVM.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)); const seul=E.vis&&LIEUX[E.vis-1].cel;
  for(const o of lots){ const u=o.userData; let on=!!(u.v===0?E.va:u.v===1?E.vb:1); if(on){ sp.center.copy(u.s.center).addScaledVector(u.d,E.eclC); sp.radius=E.eclC?99:u.s.radius+.12; const c=sp.center; c.set(c.x,c.z,-c.y); const d=E.eclC?cam.position.distanceTo(ctl.target)*(1-.35*E.eclC):c.distanceTo(cam.position)-u.s.radius*.55;
      if(seul&&u.g==='meuble'&&u.cel!==seul&&u.cel!=='meubleX'||seul&&u.g!=='meuble'&&u.g!=='socle'||E.vis&&!seul&&u.g==='meuble'&&LIEUX[E.vis-1].haut) on=false; else if(!fru.intersectsSphere(sp)) on=false; else {const p=d<4.2*finesse; u.ici=p?u.pres:u.loin; if(u.t&&d>2.6*finesse)on=false; o.renderOrder=u.c?u.c+1:d*.01-1} }
    o.visible=on; } }

/* ecran a segments */
const ec=document.createElement('canvas'); ec.width=512; ec.height=300; const ex=ec.getContext('2d'), ect=new T.CanvasTexture(ec); ect.colorSpace=T.SRGBColorSpace; let ecran;
function ecranFait(i){ const g=new T.PlaneGeometry(.68,.40); g.rotateX(Math.PI/2); g.translate(-.92,-1.004,-.325); const m=habille(new T.MeshBasicMaterial({map:ect,toneMapped:false}),0,0,i+1); ecran=new T.Mesh(g,m); ecran.matrixAutoUpdate=false; ecran.frustumCulled=false; racine.add(ecran); }
function dessineEcran(t){ ex.fillStyle='#120a06'; ex.fillRect(0,0,512,300); ex.fillStyle=E.m===5?'#ff3b20':'#ff8a1a'; ex.textAlign='center'; const s=texteOsc(); let k=120; do{k-=4; ex.font=`700 ${k}px Rubik,Arial,sans-serif`}while(ex.measureText(s).width>480); ex.fillText(s,256,118); ex.font='500 24px Rubik,Arial,sans-serif'; ex.fillText(E.m===5?'NE PAS LIRE CECI':'OSC/MIN',256,150);
  for(let i=0;i<16;i++){const n=Math.min(8,Math.round((.25+Math.abs(Math.sin(i*1.3+t*2.3*(1+i%3))*Math.sin(t*1.7+i)))*(2+5*E.j[0]))); for(let j=0;j<n;j++){ex.fillStyle=j>5?'#ff3b20':j>3?'#ffb01a':'#5ee05a'; ex.fillRect(18+i*30,276-j*15,24,11)}} ect.needsUpdate=true; }

/* halos des lampes */
const hal=[]; { const c=document.createElement('canvas'); c.width=c.height=64; const x=c.getContext('2d'),g=x.createRadialGradient(32,32,0,32,32,32); g.addColorStop(0,'rgba(255,150,60,.9)'); g.addColorStop(.35,'rgba(255,90,20,.35)'); g.addColorStop(1,'rgba(255,60,0,0)'); x.fillStyle=g; x.fillRect(0,0,64,64); const tx=new T.CanvasTexture(c); tx.colorSpace=T.SRGBColorSpace;
  for(const [x,y,z,s,g,v] of [[-.2,0,ZC+.86,.42,'dessus',2],[0,0,ZC+.90,.52,'dessus',2],[.2,0,ZC+.86,.42,'dessus',2],[-1.86,-.05,ZC,.75,'boule',1],[-1.89,-.68,-.45,.6,'meuble',1]]){const m=new T.Sprite(new T.SpriteMaterial({map:tx,blending:T.AdditiveBlending,depthWrite:false,transparent:true})); m.scale.setScalar(s); m.renderOrder=5; m.userData={p:new T.Vector3(x,y,z),d:eclatDe(g,''),v,g}; (g==='meuble'?racine:corps).add(m); hal.push(m)} }

/* bulles */
const NB=46, bul=new T.InstancedMesh(new T.SphereGeometry(1,10,8),new T.MeshStandardMaterial({color:0xffe2a8,roughness:.05,transparent:true,opacity:.75,envMapIntensity:2}),NB); bul.frustumCulled=false; bul.renderOrder=1; corps.add(bul);
const bd=[...Array(NB)].map((_,i)=>({x:-.36+.72*((i*.618)%1),y:-.02+.34*((i*.387)%1),r:.007+.013*((i*.71)%1),v:.10+.2*((i*.53)%1),p:(i*.29)%1}));

/* ---------- etat ---------- */
const E={m:2,v:0,s:0,l:0,r:0,f:0,b:0,o:0,j:[0,0,0],rot:0,fum:0,boing:0,ouv:0,ouvC:0,ecl:0,eclC:0,tr:0,trC:0,ax:0,rx:0,trn:0,vis:0,va:1,vb:0,am:new T.Color(0xf06a08)};
const chiffre=n=>(n<0?'−':'')+Math.abs(Math.round(n)).toString().replace(/\B(?=(\d{3})+$)/g,'\u202f');
const texteOsc=()=>E.m===5?(Math.floor(U.uT.value*2)%2?'TROP':'BEAUCOUP'):chiffre(E.o);
const AXES=[[new T.Vector3(0,-1,0),1.3,-.55],[new T.Vector3(0,0,1),2.35,-.95],[new T.Vector3(1,0,0),2.85,-2.1]];
const M4=new T.Matrix4(), M5=new T.Matrix4(), Q=new T.Quaternion(), un=new T.Vector3(1,1,1), v3=new T.Vector3(), w3=new T.Vector3(), v0=new T.Vector3();
// les pieces du dehors partent d'abord, le coeur ensuite
const eclP=q=>{const k=Math.max(0,Math.min(1,(E.eclC-q)/(1-q))); return k*k*(3-2*k)};
const M6=new T.Matrix4(), zz=new T.Vector3(0,0,1);
function tourne(o,p,x,a){ Q.setFromAxisAngle(x,a); o.m.compose(p,Q,un).multiply(M5.makeTranslation(-p.x,-p.y,-p.z)); }
function voie(s){ const X=2.215,Y=.90,r=.14,h=Math.PI/2,a=2*(X-r),b=2*(Y-r),q=h*r; let d=(((s%1)+1)%1)*(2*a+2*b+4*q);
  for(const [x,y,c,l,arc] of [[-X+r,-Y,0,a,0],[X-r,-Y+r,0,q,1],[X,-Y+r,h,b,0],[X-r,Y-r,h,q,1],[X-r,Y,2*h,a,0],[-X+r,Y-r,2*h,q,1],[-X,Y-r,3*h,b,0],[-X+r,-Y+r,3*h,q,1]]){ if(d<=l){ if(arc){const t=c-h+d/r; return [x+r*Math.cos(t),y+r*Math.sin(t),t+h]} return [x+d*Math.cos(c),y+d*Math.sin(c),c] } d-=l } return [-X+r,-Y,0] }
/* gestes des gobelins : le corps, puis la tete et le bras qui le suivent */
function gobelin(o,t,vif){ const {p,x,w,c}=o, dort=E.m===0, pan=E.m===5, r=calme?.25:dort?.45:1, v=dort?.5:pan?3.2:1+vif*.22; const cp=c.p, cx=c.x;
  Q.setFromAxisAngle(zz,(pan?.5:.13)*r*Math.sin(t*(.9*v)+w*5)); Q2.setFromAxisAngle(cx,(dort?.10:.035)*r*Math.sin(t*1.3*v+w)); Q.multiply(Q2); const e=1+.012*r*Math.sin(t*2.6*v+w*3); v3.copy(cp); if(pan&&!calme)v3.z+=.022*Math.abs(Math.sin(t*8+w)); w3.set(1/Math.sqrt(e),1/Math.sqrt(e),e); M6.compose(v3,Q,w3).multiply(M5.makeTranslation(-cp.x,-cp.y,-cp.z));
  if(o.k==='gco'){o.m.copy(M6);return}
  if(o.k==='gte'){ const l=Math.sin(t*.43*v+w*7), a=(pan?.9:.42)*r*(l*l*l+.35*Math.sin(t*1.1+w)); Q.setFromAxisAngle(x,a); Q2.setFromAxisAngle(cx,dort?.28+.06*Math.sin(t*1.1+w):.09*r*Math.sin(t*1.7*v+w*2)); Q.multiply(Q2) }
  else { const k=o.k[2]; let a=0; const u=((t*(.75+.12*vif)*v+w)%1); if(k==='0')a=.09*Math.sin(t*1.6*v+w); else if(k==='1')a=u<.62?-1.05*(1-Math.cos(u/.62*Math.PI))/2:u<.74?-1.05*(1-(u-.62)/.12):.08*Math.sin((u-.74)*24)*Math.exp(-(u-.74)*14); else if(k==='2')a=.30*Math.sin(t*6*v+w); else if(k==='3')a=.20*Math.sin(t*5*v+w); else a=.38*Math.sin(t*2.4*v+w); Q.setFromAxisAngle(x,a*(r<.3?.3:1)); if(k==='2'){Q2.setFromAxisAngle(zz,.25*Math.sin(t*6*v+w+1));Q.multiply(Q2)} }
  o.m.compose(p,Q,un).multiply(M5.makeTranslation(-p.x,-p.y,-p.z)).premultiply(M6); }
const Q2=new T.Quaternion();
let ombreA=0;
function pas(dt){
  const C=MODES[E.m], k=1-Math.exp(-dt*2.6), q=1-Math.exp(-dt*9), t=U.uT.value+=dt; for(const a of 'vslrfb') E[a]+=(C[a]-E[a])*k; E.o+=(C.o-E.o)*(1-Math.exp(-dt*3.5)); if(Math.abs(C.o-E.o)<.6)E.o=C.o; for(let i=0;i<3;i++)E.j[i]+=(C.j[i]-E.j[i])*k;
  E.rot+=dt*E.v*5; E.fum+=dt*E.f*.5; E.boing*=Math.exp(-dt*2.2); E.am.lerp(new T.Color(C.a),k); U.uAmb.value.copy(E.am); U.uLamp.value=E.l; U.uBlk.value=E.b; U.uResp.value=calme?0:E.r;
  E.ouvC+=(E.ouv-E.ouvC)*q; E.eclC+=(E.ecl-E.eclC)*q; E.trC+=(E.tr-E.trC)*q; if(Math.abs(E.ouv-E.ouvC)<.0004)E.ouvC=E.ouv; if(Math.abs(E.tr-E.trC)<.0004)E.trC=E.tr; if(Math.abs(E.ecl-E.eclC)<.0004)E.eclC=E.ecl;
  const coupe=E.trC>0; U.uOuv.value=coupe?9:E.ouvC<=0?-9:E.ouvC>=1?9:-2.45+E.ouvC*5.25; U.uRX.value=E.rx; {const [x,a,b]=AXES[E.ax]; U.uAx.value.copy(x); U.uPos.value=coupe?a+(b-a)*E.trC:9}
  const voitA=E.rx||(!coupe&&E.ouvC<1), voitB=E.rx||coupe||E.ouvC>0||E.eclC>.002; U.uCap.value=E.eclC>.002?0:1; U.uEx.value=E.eclC>.002&&!coupe&&E.ouvC<=0&&!E.rx?1:0; E.va=voitA; E.vb=voitB; ecran.visible=!!voitA; S.userData.ombre.position.z=-1.27-2.15*eclP(0); U.uDed.value+=((E.vis?LIEUX[E.vis-1].cel?1:.6:0)-U.uDed.value)*q;
  const tr=calme||E.vis?0:E.s; if(!calme)E.trn+=dt*(.012+.022*Math.abs(E.v)); corps.position.set(Math.sin(t*71)*tr,Math.sin(t*83+1)*tr,Math.sin(t*61+2)*tr); corps.rotation.set(Math.sin(t*53)*tr*.5,Math.sin(t*47)*tr*.4,0);
  const vif=Math.min(3,Math.abs(E.v)), gaz=.35+vif;
  for(let i=0;i<os.length;i++){ const o=os[i], {p,x,w,ph}=o; if(!o.k&&o.e===E.eclC) continue; o.e=E.eclC;
    if(o.c)gobelin(o,t,vif); else switch(o.k){
      case 'tra': {const [X,Y,c]=voie(w+E.trn), a=voie(w); o.m.makeRotationZ(c-a[2]).setPosition(X,Y,0).multiply(M5.makeTranslation(-a[0],-a[1],0)); break}
      case 'rot': tourne(o,p,x,E.rot*w); break;
      case 'aig': tourne(o,p,x,Math.sin(t*2.1+ph)*.25*Math.min(1,gaz)+Math.sin(t*(9+ph)+ph)*.10*vif+(E.m===5?t*7:E.m===0?-1:0)); break;
      case 'gir': tourne(o,p,x,Math.sin(t*.5)*1.2+Math.sin(t*1.3)*.5*gaz+(E.m===5?t*8:0)); break;
      case 'dial': {const c=(t*.35*gaz)%1; tourne(o,p,x,(c<.55?c/.55:1-(c-.55)/.45)*3.6); break}
      case 'bou': {const c=1+Math.sin(t*3.2)*.012*gaz, b=E.boing*Math.sin(t*26); o.m.compose(v3.copy(p).multiplyScalar(0).add(p),Q.identity(),w3.set(c-b*.22,c+b*.12,c+b*.12)).multiply(M5.makeTranslation(-p.x,-p.y,-p.z)); break}
      case 'pis': o.m.makeTranslation(0,0,.11*(Math.sin(w+E.rot*.8)-Math.sin(w))); break;
      case 'tir': {const c=Math.max(0,Math.sin(t*.7+w)); o.m.makeTranslation(0,-.02-.10*c*c+(E.m===5?.05*Math.sin(t*19+w):0),0); break}
      case 'lev': tourne(o,p,x,(E.m===5?Math.sin(t*12+w*2):E.m===0?(w===0?-.3:.2):Math.sin(E.m*2.1+w*2.4))*.35); break;
      case 'iris': o.m.makeTranslation(Math.sin(t*.9)*.028+Math.sin(t*.37)*.012,0,Math.sin(t*1.3)*.016); break;
      case 'paup': o.m.makeTranslation(0,0,E.m===0?-.055:-(Math.pow(Math.max(0,Math.sin(t*1.15)),40))*.075); break;
      case 'gou': {const c=(t*.45*gaz)%1; o.m.makeTranslation(0,0,-.55*c*c); break}
      case 'fum': {const c=(E.fum+w*.25)%1, s=.35+1.5*c, y=c*.95-w*.115; o.m.makeScale(s,s,s).setPosition(p.x*(1-s)+.16*Math.sin(c*5+w)-.02*w,p.y*(1-s),p.z*(1-s)+y-.02); if(c>.97)o.m.scale(v0); break}
    }
    const m=o.m.elements, k=i*16, f=eclP(o.q); OSD[k]=m[0];OSD[k+1]=m[4];OSD[k+2]=m[8];OSD[k+3]=m[12];OSD[k+4]=m[1];OSD[k+5]=m[5];OSD[k+6]=m[9];OSD[k+7]=m[13];OSD[k+8]=m[2];OSD[k+9]=m[6];OSD[k+10]=m[10];OSD[k+11]=m[14];OSD[k+12]=o.d[0]*f;OSD[k+13]=o.d[1]*f;OSD[k+14]=o.d[2]*f;OSD[k+15]=o.h; } OST.needsUpdate=true;
  const oc=eclatDe('chambre','').multiplyScalar(E.eclC); for(let i=0;i<NB;i++){const b=bd[i], c=(b.p+t*b.v*gaz)%1, h=Math.sqrt(Math.max(.01,.165-b.y*b.y)), z=ZC-h+2*h*c; M4.makeScale(b.r,b.r,b.r).setPosition(b.x+oc.x+.01*Math.sin(t*4+i),b.y+oc.y,z+oc.z); bul.setMatrixAt(i,M4)} bul.instanceMatrix.needsUpdate=true; bul.visible=!coupe&&E.eclC<.02&&!(E.vis&&LIEUX[E.vis-1].cel);
  for(const h of hal){const u=h.userData; h.position.copy(u.p).addScaledVector(u.d,E.eclC); h.material.opacity=Math.min(1,E.l*.55)*(.85+.15*Math.sin(t*9+u.p.x*20)); h.visible=E.eclC<.02&&!E.rx&&!coupe&&!E.vis&&(u.v===2||U.uOuv.value>u.p.x+.3)}
  lueur.color.copy(E.am); lueur.intensity=.8*E.l*(1+.15*Math.sin(t*11)); lueur.position.y=ZC+oc.z; $('alerte').style.opacity=E.m===5?(calme?.25:.25+.22*Math.sin(t*3.5)):0;
  {const c=E.m===5?[.06,.05,.05]:E.m===4?[.55,.75,.25]:[.95,.9,.78]; if(PAL.mousse!=null&&PAL[PAL.mousse]!==c[0]){PAL.set(c,PAL.mousse); PALT.needsUpdate=true}}
  const sig=E.ouvC.toFixed(2)+E.eclC.toFixed(2)+E.rx+coupe+E.trC.toFixed(2); if(sig!==ombreA){ombreA=sig; const b=voitB&&(coupe||E.ouvC>.5); for(const o of parV[0])o.castShadow=!!o.userData.ombre&&!b&&!E.rx; for(const o of parV[1])o.castShadow=!!o.userData.ombre&&b&&!coupe&&!E.rx; for(const o of parV[2])o.castShadow=!!o.userData.ombre&&!coupe; R.shadowMap.needsUpdate=true}
}
function rayons(on){ E.rx=on?1:0; for(const o of parV[0]) o.material=MAT[(on?'x':'0')+o.userData.c]; $('rx').setAttribute('aria-pressed',on); }

/* ---------- camera ---------- */
let vol=null; const place=(c,d,az=-1.45,el=.2)=>({t:new T.Vector3(c[0],c[2],-c[1]),p:new T.Vector3(c[0]+d*Math.cos(el)*Math.cos(az),c[2]+d*Math.sin(el),-(c[1]+d*Math.cos(el)*Math.sin(az)))});
const recul=(e=0)=>{const h=Math.tan(cam.fov*Math.PI/360); return Math.max((2.05+2.2*e)/h,(2.72+1.75*e)/(h*cam.aspect))+1.0+.6*e};
function cadre(vite){ const c=place([.22,0,.60+.12*E.ecl],recul(E.ecl)); if(vite){cam.position.copy(c.p);ctl.target.copy(c.t)}else vol={a:cam.position.clone(),b:ctl.target.clone(),...c,k:0} }
function taille(){ const r=boite.getBoundingClientRect(); R.setPixelRatio(Math.min(devicePixelRatio||1,qual)); R.setSize(r.width,r.height,false); cam.aspect=r.width/r.height; cam.updateProjectionMatrix() }
let qual=1.75; const obs=new ResizeObserver(()=>{taille()}); obs.observe(boite);

/* ---------- points ---------- */
let cote=0, choisi=-1, onglet=1; const L=()=>cote?DEDANS:DEHORS;
function ecrisPoints(){ $('points').replaceChildren(...L().map((p,i)=>{const b=document.createElement('button'); b.setAttribute('aria-label',p[0]); b.onclick=()=>montre(i); return b})); $('liste').replaceChildren(...L().map((p,i)=>{const b=document.createElement('button'); b.textContent=p[0]; b.setAttribute('aria-pressed',i===choisi); b.onclick=()=>montre(i); return b})); }
function montre(i){ choisi=i; const p=L()[i]; $('pn').textContent=p[0]; $('pd').textContent=p[1]; [...$('liste').children].forEach((b,j)=>b.setAttribute('aria-pressed',j===i)); [...$('points').children].forEach((b,j)=>b.classList.toggle('la',j===i)); ctl.autoRotate=false; const d=eclatDe(p[3],'').multiplyScalar(E.ecl); const c=[p[2][0]+d.x,p[2][1]+d.y,p[2][2]+d.z]; vol={a:cam.position.clone(),b:ctl.target.clone(),...place(c,cam.aspect<1.2?2.3:2.1,-1.5+Math.max(-.35,Math.min(.35,p[2][0]*.12)),.22),k:0}; $('s3').scrollTo({top:0,behavior:calme?'auto':'smooth'}); }
function setCote(c){ if(E.ecl)reglage('eclat',0); cote=c; choisi=-1; document.querySelectorAll('[data-c]').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.c===c)); $('pn').textContent='Touchez un point rouge'; $('pd').textContent=c?'Tout ceci est normalement caché, pour le bien de chacun.':"Chaque pièce a un nom officiel et une raison d'être discutable."; reglage('ouvre',c?100:0); reglage('tranche',0); ecrisPoints(); }
function posePoints(){ const on=onglet===3, r=boite.getBoundingClientRect(), z=$('points').children; $('points').style.display=on?'':'none'; if(!on) return; L().forEach((p,i)=>{const d=eclatDe(p[3],'').multiplyScalar(E.eclC); v3.set(p[2][0]+d.x,p[2][2]+d.z,-(p[2][1]+d.y)); const der=cam.position.z-v3.z<.2&&p[2][1]<-.1; v3.project(cam); const x=(v3.x+1)/2*r.width, y=(1-v3.y)/2*r.height, vu=!der&&v3.z<1&&x>0&&y>0&&x<r.width&&y<r.height; z[i].style.display=vu?'':'none'; z[i].style.transform=`translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`}) }

/* ---------- visite a hauteur de gobelin ---------- */
// nom, texte, oeil, regard, bornes [xmin,xmax,ymin,ymax] ; cel : piece du meuble
const LIEUX=[
 {n:'Chaufferie',cel:'meuble0',d:"La bête a faim depuis 1998. On la nourrit au saucisson, elle répond en chaleur.",o:[-1.70,-1.16,-.54],r:[-1.90,.1,-.52]},
 {n:'Salle de l’orgue',cel:'meuble1',d:"Six pistons, un organiste, aucun solfège. Le concert dure depuis l'inauguration.",o:[-.80,-1.12,-.57],r:[-1.0,.1,-.46]},
 {n:'Salle de course',cel:'meuble2',d:"Deux gobelins-vapeur font tourner le tout. Le public parie, le saucisson attend.",o:[.10,-1.10,-.56],r:[-.03,.1,-.48]},
 {n:'Cave à ambre',cel:'meuble3',d:"Le sommelier recrache par politesse et avale par conviction.",o:[1.06,-1.12,-.56],r:[.90,.1,-.52]},
 {n:'Taverne',cel:'meuble4',d:"Pause légale de onze minutes, renouvelable onze fois. Le dortoir est à l'étage, le silence aussi.",o:[1.84,-1.16,-.54],r:[1.84,.1,-.52]},
 {n:'Passerelle du moteur',haut:1,d:"Douze bobines, dont onze consentent à tourner. La douzième a un avocat.",o:[-1.32,-.74,1.34],r:[-.90,-.05,1.26]},
 {n:'Mine d’ambre',haut:1,d:"On creuse vers le passé. Les jours de chance, on tombe sur un cornichon.",o:[.10,-.80,1.33],r:[-.06,-.1,1.24]},
 {n:'Bassin à gras',haut:1,d:"Baignade surveillée. Le maître-nageur siffle quand ça frémit.",o:[.72,-.84,1.42],r:[.86,-.05,1.27]},
 {n:'Salle du cerveau',haut:1,d:"Quand la carte réfléchit, tout le monde baisse la voix. Elle réfléchit rarement.",o:[1.34,-.80,1.35],r:[1.24,-.05,1.29]},
 {n:'Musée de la boule',haut:1,d:"L'original, sous le regard d'une classe en sortie scolaire. Ne pas nourrir l'original.",o:[-1.80,-.56,1.30],r:[-1.88,0,1.28]},
 {n:'Grand parvis',dehors:1,d:"Guichet, file d'attente, petit train. On ne sait pas pour quoi on attend, mais on est bien placé.",o:[1.10,-1.10,.15],r:[1.12,-.4,.145]},
 {n:'Toit',dehors:1,d:"Vue imprenable sur les cheminées. L'air y est frais, puis tiède, puis gras.",o:[-.66,-.60,2.10],r:[.12,-.02,2.00]}];
const W3=p=>new T.Vector3(p[0],p[2],-p[1]); let marche=0;
function visite(i){ const L0=LIEUX[i-1]; [...$('lieux').children].forEach((b,j)=>b.setAttribute('aria-pressed',j===i-1)); if(!i){ if(!E.vis)return; E.vis=0; tait(); Object.assign(ctl,{rotateSpeed:1,enableZoom:true,enablePan:true,minDistance:.3,maxDistance:40,maxPolarAngle:1.72,minPolarAngle:0}); cadre(true); return }
  if(E.rx)rayons(false); for(const k of ['eclat','tranche'])reglage(k,0); reglage('ouvre',L0.dehors?0:100); E.ouvC=E.ouv; E.eclC=0; E.trC=0; tait(); ctl.autoRotate=false; const o=W3(L0.o), r=W3(L0.r), t=o.clone().add(r.sub(o).setLength(.02)); $('vn').textContent=L0.n; $('vd').textContent=L0.d;
  Object.assign(ctl,{rotateSpeed:-.42,enableZoom:false,enablePan:false,minDistance:.001,maxDistance:99,maxPolarAngle:2.5,minPolarAngle:.6}); const loin=!E.vis; E.vis=i; U.uDed.value=L0.cel?1:.6; const c=loin?o.clone().add(new T.Vector3(0,.15,L0.dehors?1.4:.9)):cam.position.clone(), saut=!loin; if(saut||calme){cam.position.copy(o);ctl.target.copy(t);vol=null;arrive()} else {cam.position.copy(c);ctl.target.copy(r.add(o));vol={a:c,b:ctl.target.clone(),p:o,t,k:0,fin:arrive}} }
function avance(dt){ if(!E.vis||!marche) return; const L0=LIEUX[E.vis-1], d=ctl.target.clone().sub(cam.position); d.y=0; d.normalize().multiplyScalar(marche*dt*(L0.dehors?.42:.26)); const c=cam.position, n=c.clone().add(d), x=n.x, y=-n.z, b=L0.o; let X,Y;
  if(L0.cel){const cx=-1.84+.92*(E.vis-1); X=Math.min(cx+.37,Math.max(cx-.37,x)); Y=Math.min(.42,Math.max(-1.5,y))} else {const l=L0.dehors?1.3:.34; X=Math.min(b[0]+l*(L0.dehors?1.5:1),Math.max(b[0]-l*(L0.dehors?1.5:1),x)); Y=Math.min(b[1]+(L0.dehors?.75:.36),Math.max(b[1]-.6,y))}
  n.set(X,c.y,-Y); for(const g of GOB[L0.dehors?0:1]){const e=n.x-g.p.x,f=n.z-g.p.z,q=Math.hypot(e,f); if(q<.07&&Math.abs(n.y-g.p.y)<.12&&q>1e-4){n.x+=e/q*(.07-q);n.z+=f/q*(.07-q)}} d.copy(n).sub(c); c.add(d); ctl.target.add(d); }
/* repliques */
let bul0=null, bulT=0; function tait(){bul0=null;$('bulle').hidden=true}
function parle(g){ bul0=g; bulT=5.5; $('bulle').textContent=g.d; $('bulle').hidden=false; pouet(.45,1.7+Math.random()*.6) }
function arrive(){ const L0=LIEUX[E.vis-1]; if(!L0) return; let b=null,bd=9; cam.updateMatrixWorld(); for(const g of GOB[L0.dehors?0:1]){v3.copy(g.p); const d=v3.distanceTo(cam.position); v3.project(cam); if(Math.abs(v3.x)<.8&&Math.abs(v3.y)<.75&&v3.z<1&&d<bd){bd=d;b=g}} if(b&&bd<1.4)parle(b) }
function poseBulle(dt){ if(!bul0) return; bulT-=dt; if(bulT<0||E.ecl>0) return tait(); const r=boite.getBoundingClientRect(), e=$('bulle'), w=e.offsetWidth, h=e.offsetHeight; v3.copy(bul0.p); v3.y+=bul0.r*1.05; v3.project(cam); if(v3.z>1||Math.abs(v3.x)>1.15||Math.abs(v3.y)>1.3) return tait(); const x=(v3.x+1)/2*r.width, y=(1-v3.y)/2*r.height, X=Math.max(8,Math.min(r.width-w-8,x-w/2)), Y=Math.max(64,Math.min(r.height-h-10,y-h-12)); e.style.transform=`translate(${X.toFixed(1)}px,${Y.toFixed(1)}px)`; e.style.setProperty('--b',Math.max(14,Math.min(w-14,x-X)).toFixed(0)+'px') }
function touche(){ let b=null,bd=1e9; if(E.ecl>.05||E.rx) return false; const ouv=E.ouvC>=1, L=GOB[E.ouvC>0||E.tr>0?1:0]; for(const g of L){ sph.center.copy(g.p); sph.radius=g.r*1.02; const x=g.p.x; if(E.ouvC>0&&!ouv&&x>U.uOuv.value) continue; const h=ray.ray.intersectSphere(sph,w3); if(h){const d=h.distanceTo(ray.ray.origin); if(d<bd){bd=d;b=g}} } if(b)parle(b); return !!b }

/* ---------- commandes ---------- */
const reglage=(id,v)=>{const e=$(id); e.value=v; e.style.setProperty('--v',v+'%'); e.dispatchEvent(new Event('input'))};
function mode(i){ E.m=i; const C=MODES[i]; [...$('modes').children].forEach((b,j)=>b.setAttribute('aria-pressed',i===j)); $('dit').textContent=C.d; C.k.forEach((s,j)=>$('k'+j).textContent=s); }
$('modes').append(...MODES.map((m,i)=>{const b=document.createElement('button'); b.textContent=m.n; b.onclick=()=>mode(i); return b}));
for(const [a,b] of STATS){const t=document.createElement('dt'), d=document.createElement('dd'); t.textContent=a; d.textContent=b; $('stats').append(t,d)} for(const s of NOTICE){const l=document.createElement('li'); l.textContent=s; $('notice').append(l)}
for(const [id,k] of [['ouvre','ouv'],['eclat','ecl'],['tranche','tr']]) $(id).addEventListener('input',e=>{E[k]=+e.target.value/100; e.target.style.setProperty('--v',e.target.value+'%'); if(k==='ecl'&&!vol&&E.tr===0) sui=1; if(E.rx&&k!=='ecl')rayons(false)}); let sui=0;
$('eclat').addEventListener('change',()=>cadre());
document.querySelectorAll('[data-a]').forEach(b=>b.onclick=()=>{E.ax=+b.dataset.a; document.querySelectorAll('[data-a]').forEach(c=>c.setAttribute('aria-pressed',c===b)); reglage('tranche',[45,32,40][E.ax]); if(E.ax===1&&!vol) {vol={a:cam.position.clone(),b:ctl.target.clone(),...place([.22,0,.6],recul()*.95,-1.45,.85),k:0}} else if(E.ax===2) vol={a:cam.position.clone(),b:ctl.target.clone(),...place([.0,0,.8],recul()*.85,-.75,.28),k:0}; else cadre()});
document.querySelectorAll('[data-c]').forEach(b=>b.onclick=()=>setCote(+b.dataset.c));
$('rx').onclick=()=>{const on=!E.rx; if(on){reglage('ouvre',0);reglage('tranche',0)} rayons(on)}; $('ferme').onclick=()=>{rayons(false); for(const i of ['ouvre','eclat','tranche'])reglage(i,0); cadre()}; $('centre').onclick=()=>{if(E.vis)return visite(E.vis); cadre(); ctl.autoRotate=!calme};
for(let i=1;i<6;i++) $('o'+i).onclick=()=>{const av=onglet; if(i===av)return; onglet=i; if(av===5)visite(0); for(let j=1;j<6;j++){if(!$('o'+j))continue; $('o'+j).setAttribute('aria-selected',i===j); $('s'+j).hidden=i!==j} if(i===2&&av!==2&&E.ouv===0&&E.tr===0&&!E.rx) {reglage('ouvre',55)} if(i>1) ctl.autoRotate=false; if(i===5) visite(1); if(i===3) {setCote(E.ouv>.5?1:0)} };
ctl.addEventListener('start',()=>{ctl.autoRotate=false; if(vol&&!E.vis)vol=null});
$('lieux').append(...LIEUX.map((l,i)=>{const b=document.createElement('button'); b.textContent=l.n; b.onclick=()=>visite(i+1); return b}));
for(const [id,k] of [['av',1],['re',-1]]){const b=$(id); b.addEventListener('pointerdown',e=>{marche=k;try{b.setPointerCapture(e.pointerId)}catch(_){}}); for(const n of ['pointerup','pointercancel','lostpointercapture','blur'])b.addEventListener(n,()=>marche=0); b.addEventListener('contextmenu',e=>e.preventDefault()); b.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){marche=k;e.preventDefault()}}); b.addEventListener('keyup',()=>marche=0)}
addEventListener('keydown',e=>{if(E.vis&&(e.key==='ArrowUp'||e.key==='ArrowDown')&&!e.target.matches('input')){marche=e.key==='ArrowUp'?1:-1;e.preventDefault()}}); addEventListener('keyup',e=>{if(e.key.startsWith('Arrow'))marche=0});
/* toucher la boule */
const ray=new T.Raycaster(), sph=new T.Sphere(); let bas=null; R.domElement.addEventListener('pointerdown',e=>bas=[e.clientX,e.clientY]); R.domElement.addEventListener('pointerup',e=>{ if(!bas||Math.hypot(e.clientX-bas[0],e.clientY-bas[1])>9) return; const r=R.domElement.getBoundingClientRect(); ray.setFromCamera(new T.Vector2((e.clientX-r.left)/r.width*2-1,1-(e.clientY-r.top)/r.height*2),cam); sph.set(new T.Vector3(-1.86+DEP.boule[0]*E.eclC,ZC+DEP.boule[2]*E.eclC,0),.5); const boule=!E.vis&&E.ouvC<=0&&!E.tr&&ray.ray.intersectsSphere(sph); if(touche()) return; if(boule){E.boing=1; pouet()} else tait() });

/* ---------- son ---------- */
let au=null; function allume(){ const c=new (window.AudioContext||window.webkitAudioContext)(), g=c.createGain(), f=c.createBiquadFilter(), a=c.createOscillator(), b=c.createOscillator(), l=c.createOscillator(), lg=c.createGain(); a.type='sawtooth'; b.type='triangle'; f.type='lowpass'; f.frequency.value=320; g.gain.value=0; lg.gain.value=.35; const vca=c.createGain(); vca.gain.value=.6; l.connect(lg).connect(vca.gain); a.connect(f); b.connect(f); f.connect(vca).connect(g).connect(c.destination); a.start(); b.start(); l.start(); au={c,g,a,b,l,f,on:true}; }
function pouet(vo=.5,ha=1){ if(!au||!au.on) return; const {c}=au,t=c.currentTime,o=c.createOscillator(),g=c.createGain(),f=c.createBiquadFilter(); o.type='sawtooth'; f.type='bandpass'; f.frequency.value=700; f.Q.value=1.2; o.frequency.setValueAtTime(230*ha,t); o.frequency.linearRampToValueAtTime(310*ha,t+.12); o.frequency.exponentialRampToValueAtTime(120*ha,t+.5); g.gain.setValueAtTime(0,t); g.gain.linearRampToValueAtTime(vo,t+.03); g.gain.exponentialRampToValueAtTime(.001,t+.55); o.connect(f).connect(g).connect(c.destination); o.start(t); o.stop(t+.6); }
$('son').onclick=()=>{ try{ if(!au)allume(); else au.on=!au.on; au.c.resume(); if(!au.on) au.g.gain.setTargetAtTime(0,au.c.currentTime,.1); $('son').setAttribute('aria-pressed',au.on)}catch(e){$('son').disabled=true} };
function bruit(){ if(!au||!au.on) return; const t=au.c.currentTime, v=Math.abs(E.v), al=E.m===5?1+.35*Math.sin(U.uT.value*6):1; au.a.frequency.setTargetAtTime((38+v*24)*al,t,.08); au.b.frequency.setTargetAtTime((76+v*49)*al*1.01,t,.08); au.l.frequency.setTargetAtTime(2+v*5,t,.1); au.f.frequency.setTargetAtTime(220+v*230,t,.1); au.g.gain.setTargetAtTime(.05+.03*Math.min(2,v),t,.1); }

/* ---------- boucle ---------- */
let der=0, ecT=0, lent=0, nI=0;
function image(dt){ pas(dt); if(vol){vol.k=Math.min(1,vol.k+dt/(calme?.01:.9)); const e=1-Math.pow(1-vol.k,3); cam.position.lerpVectors(vol.a,vol.p,e); ctl.target.lerpVectors(vol.b,vol.t,e); if(vol.k===1){const f=vol.fin;vol=null;if(f)f()}}
  avance(dt); ctl.update(dt); {const f=E.vis?64:32, a=cam.fov+(f-cam.fov)*(1-Math.exp(-dt*7)), n=E.vis?.006:Math.max(.008,Math.min(.4,cam.position.distanceTo(ctl.target)*.04)); if(Math.abs(a-cam.fov)>.01||Math.abs(n-cam.near)>1e-4){cam.fov=Math.abs(f-a)<.05?f:a;cam.near=n;cam.updateProjectionMatrix()}} choisit(); posePoints(); poseBulle(dt); ecT-=dt; if(ecT<0){ecT=.09; if(ecran.visible)dessineEcran(U.uT.value); $('oscn').textContent=texteOsc(); for(let i=0;i<3;i++)$('j'+i).style.width=Math.max(2,Math.min(100,E.j[i]*100+(E.m===0?0:3*Math.sin(U.uT.value*(5+i)))))+'%'; bruit()} R.render(S,cam); }
function boucle(t){ requestAnimationFrame(boucle); if(window.__arret) return; const dt=Math.min(.05,(t-der)/1000||.016), vrai=t-der; der=t; image(dt); if(++nI>40&&vrai<400){lent=lent*.95+vrai*.05; if(lent>42&&qual>.9&&nI%60===0){qual-=.25; finesse*=.8; taille()}} }
window.__p={image,E,U,cam,ctl,mode,reglage,setCote,montre,rayons,cadre,R,lots,taille:()=>taille(),visite,ray,GOB,os,LIEUX,va:n=>{marche=n},parle};
/* la visite est mise de cote : le code reste, l'onglet est cache */
const VISITE=false; if(!VISITE){$('o5').remove(); $('onglets').style.gridTemplateColumns='repeat(4,minmax(0,1fr))'}
taille(); cadre(true); mode(2); ecrisPoints(); mode(2);
charge().then(()=>{ $('attente').remove(); E.v=1; E.l=1; E.o=11400; der=performance.now(); window.__pret=1; requestAnimationFrame(boucle) }).catch(e=>{ $('attente').textContent='Le pombardeur refuse de se charger. Rechargez la page. ('+e.message+')'; window.__err=e.stack });
