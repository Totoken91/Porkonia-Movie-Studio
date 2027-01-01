# ajoute la façade lointaine et les réglages de la gorge à la scène relevée
import json,math
D='/home/user/w/scn/quais-superposes/'; S=json.load(open(D+'scene.json')); P=S['pieces']; I=S['inst']
def idx(n):
    if n not in P: P.append(n)
    return P.index(n)
TR,HE,XG,XD,YG,YD,DZ=17.55,4.5,-7.30,4.90,4.80,18.2,1.60
def M(n,x,y,z,r,sx=1): c,s=round(math.cos(math.radians(r)),6),round(math.sin(math.radians(r)),6); return [idx(n),c*sx,-s,0,x,s*sx,c,0,y,0,0,1,z]
cel=[M('quais-loin',XG,YG,0,90),M('quais-loin',XD,YD,DZ,-90)]
pont=YG+13.515
# sur la façade de gauche, le quai que la passerelle traverse a son garde-corps ouvert
g=lambda n,a,sx=1: M(n,XG,YG+a,0,90,sx)
LG=TR/4; c=13.515
U=[g('quai-garde-corps',.35+LG/2),g('quai-garde-corps',.35+LG*1.5),g('quai-garde-corps-court',9.125+1.3025),g('quai-garde-corps-court',17.90-1.3025),g('quai-garde-corps-retour',c+1.18),g('quai-garde-corps-retour',c-1.18,-1)]
for i in range(3):
    x=-5.70+3*(i+.5); U.append(M('quai-passerelle',x,pont,0,180*(i%2))); U+= [M('quai-rampe',x,pont+s,.98,180*(s>0)) for s in (-1,1)]
gardes=[n for n,i in enumerate(I) if P[i[0]]=='quai-garde-corps' and i[4]<0]
assert len(gardes)==4,len(gardes)
v=[[round(i[4]+(.10 if i[4]<0 else -.10),3),round(i[8],3),round(i[12],3)] for i in I if P[i[0]]=='quai-veilleuse']
e=[[round(i[4],3),round(i[8],3),round(i[12],3)] for i in I if P[i[0]]=='quai-veilleuse-eteinte']
d=[x for x in e if x[0]>0][0]; h=[x for x in e if x[0]<0][0]; d[0]-=.006; h[0]+=.006
idx('quai-casier'); idx('quai-veilleuse')
json.dump(S,open(D+'scene.json','w'))
V=json.load(open(D+'vue-base.json')); V['gorge']=dict(py=TR,pz=HE,y0=YG,z0=0,yg=YG,yd=YD,sd=DZ,cote='g',etat='pied',sol=0,tous=[6,6],pres=[2,2],loin=[9,16],pont=pont,gardes=gardes,cellule=cel,uniques=U,veilleuses=v,reponse=d,reponseG=h,baies=[.70+4.3875/2+.30,.70+4.3875*2+TR/12,.70+4.3875*2+TR/6*2.5],forceReponse=V.pop('force',1.2),torche=V.pop('torche',[.5,.47,.42]))
json.dump(V,open(D+'vue.json','w'),indent=0)
print(len(I),'par travée, pièces',len(P),'veilleuses',v,d,h)
