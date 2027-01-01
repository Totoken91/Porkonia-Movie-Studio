"""Le décor du guichet zéro, mesuré sur la référence : murs, plafond, sol, pavés lumineux. Tout est en mètres."""
import numpy as np, cv2
from scipy.interpolate import RBFInterpolator
from cam import *
def haut(xy,y):                      # hauteur, sur la verticale de xy, vue à la ligne y de l'image
    a,b=0.,3.2
    for _ in range(50):
        m=(a+b)/2
        if proj([*xy,m])[0,1]>y: a=m
        else: b=m
    return a
sol=lambda x,y:surz(x,y,0)[:2]
# nom : (pied gauche, pied droit, haut gauche, haut droit) en pixels
PX=dict(L1=((90,758),(190,733),(80,284),(179,296.5)),L2=((187,627),(300,631),(181,363),(293,358)),L2r=((300,631),(314,628),(293,358),(305.5,360)),
 L3=((313,573),(377,565),(308,399),(372.5,401)),L4=((376.5,549.5),(426,544),(372.5,411),(421,418)),L5=((424,525),(463.5,521.5),(421,431),(461,435)),
 L6=((463,514.5),(477.5,514.5),(461,437),(475.5,437)),R3=((477,530.5),(517,531.5),(475.5,427),(514,426)),R2=((517,579),(606,582),(514,390),(603,386.5)),
 G=((606.5,765),(985,794),(603,250),(984,226)))
# ce que l'image cache : prolongements (m) à gauche et à droite du morceau visible
EXT=dict(L1=(.9,0),L2=(2.6,0),L2r=(0,0),L3=(2.2,0),L4=(1.2,0),L5=(3.0,0),L6=(2.,1.),R3=(0,4.),R2=(0,3.5),G=(0,2.6))
M={};C_=[]
for n,(a,b,c,d) in PX.items():
    A_,B_=sol(*a),sol(*b);L=np.linalg.norm(B_-A_);u=(B_-A_)/L;za,zb=haut(A_,c[1]),haut(B_,d[1]);e0,e1=EXT[n]
    M[n]=dict(a=A_-u*e0,u=u,L=L+e0+e1,e0=e0,Lv=L,z=(za,zb));C_+=[(*A_,za-H),(*B_,zb-H)]
C_=np.array(C_);ok=np.hypot(C_[:,0],C_[:,1])<36
_r=RBFInterpolator(np.r_[C_[ok][:,:2],[[-3.4,4.2],[-3.4,4.6],[-1.1,3.3],[-1.1,4.3],[-2.5,3.4],[-2.5,4.9],[0,0],[3,8],[-8,0],[-7.1,8.4],[-7.2,8.9]]],np.r_[C_[ok][:,2],np.zeros(11)],kernel='linear',smoothing=0)
def zplaf(xy):
    xy=np.atleast_2d(xy);return H+np.where(np.hypot(xy[:,0],xy[:,1])<34,_r(xy),0)
def plafond(x,y):                     # pixel du plafond -> point du monde, plafond gondolé compris
    p=surz(x,y,H)
    for _ in range(6): p=surz(x,y,float(zplaf(p[:2])[0]))
    return p
# murs du premier plan
_p=lambda x,y,d:C+ray(x,y)*d
Pd=_p(984,543,2.56);M['D']=dict(a=Pd[:2],u=np.array([1,0.]),L=1.6,e0=0,Lv=1.6)
Pg=_p(83,543,2.07);M['F']=dict(a=np.array([Pg[0],Pg[1]-1.3]),u=np.array([0,1.]),L=1.3,e0=0,Lv=1.3)
# guichet
ug=M['G']['u'];ng=np.array([-ug[1],ug[0]])          # ng : vers le fond
Pg0=np.array([*M['G']['a'],0]);N3=np.array([*ng,0])
def surG(x,y,d=0): return surp(x,y,Pg0+N3*d,N3)
sG=lambda p:float((np.asarray(p)[:2]-M['G']['a'])@ug)
OUV=dict(x0=sG(surG(784.6,480)),z0=surG(785.5,571.5)[2],z1=surG(784,391)[2])
def prof(x,y,s):                      # profondeur derrière le mur, au droit de l'abscisse s, du rayon (x,y)
    r=ray(x,y)[:2];a=M['G']['a']+ug*s;A_=np.array([r,-ng]).T;return float(np.linalg.solve(A_,a-C[:2])[1])
OUV['e']=prof(802.5,480,OUV['x0'])
FOND=dict(d=OUV['e']+1.35);_q=surG(868,440,FOND['d']);FOND['s']=sG(_q)
# pavés lumineux (pixels du plafond), coins dans l'ordre
LAMPES=dict(N1=((60,217.5),(75,191.3),(320,166.5),(386.5,186.2)),N2=((170,338.8),(170,328.4),(290,322),(325,328.4)),N3=((296,371.9),(296,365.3),(346,364),(357.5,367)),
 N4=((371,408.8),(371,405.2),(404,403.9),(412,406)),N5=((420.5,425.7),(420.5,422.7),(442,421.9),(448,424)),N6=((452,433.5),(450,431.5),(476.5,431.3),(476.5,433.5)),
 R1=((612,361),(574,355.8),(612,351.8)),R2=((487,387.5),(465,383.6),(563,378),(569.5,382.2)),R3=((517,412.6),(501,412.6),(489,411),(517,408.7)))
# ossature du plafond, lue sur le plafond redressé (y constants puis x constants : x, y0, y1)
OSSY=[3.36,4.26,4.95,5.80,6.42,7.20,7.90,8.62]
OSSX=[(-2.53,2.6,6.45),(-1.13,2.6,4.28),(-3.41,5.80,6.44),(-4.75,4.95,7.2),(-5.88,5.55,10.2),(-6.63,6.42,7.2),(-3.85,3.36,4.2)]
if __name__=='__main__':
    for n,m in M.items(): print(n,{k:np.round(v,3) for k,v in m.items()})
    print(OUV,FOND);print(np.round(C_,3))
    t=surG(950,575)[:2]
    for y in(563,565,571): print(y,[np.round(surz(x,y,OUV['z0']),3) for x in(870,950)],[round(float((surz(x,y,OUV['z0'])[:2]-M['G']['a'])@ng),3) for x in(780,870,950)])
