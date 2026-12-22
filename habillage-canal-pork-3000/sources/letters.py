"""Lettres sur mesure : traits epais a coins arrondis, coupes nettes. Unites : hauteur 1."""
import numpy as np
from shapely.geometry import LineString,Polygon,box,MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
S=.21                       # epaisseur du trait
def rr(w,h,r): return box(r,r,w-r,h-r).buffer(r,quad_segs=16)
def st(pts,cap=2): return LineString(pts).buffer(S/2,cap_style=cap,join_style=1,quad_segs=12)
def glyph(c):
    h=1.0; r=.30
    ring=lambda w: rr(w,h,r).difference(affinity.translate(rr(w-2*S,h-2*S,max(r-S,.09)),S,S))
    if c=='C': w=.92; g=ring(w).difference(box(w-S-.02,.33,w+1,.67)); 
    elif c=='O':                                   # le O est un groin : deux narines
        w=1.0; g=rr(w,h,r); 
        for x in (.335,.665): g=g.difference(affinity.scale(affinity.translate(rr(.17,.42,.085),x-.085,.29),1,1))
    elif c=='A': w=1.0; g=unary_union([Polygon([(0,0),(S*1.15,0),(.5+S*.25,1),(.5-S*.35,1)]),Polygon([(w,0),(w-S*1.15,0),(.5-S*.25,1),(.5+S*.35,1)]),box(.29,.19,.71,.19+S*.8)])
    elif c=='N': w=.94; g=unary_union([box(0,0,S,1),box(w-S,0,w,1),Polygon([(0,1),(S*1.2,1),(w,0),(w-S*1.2,0)])])
    elif c=='L': w=.80; g=unary_union([box(0,.3,S,1),rr(w+.6,.9,.15).intersection(box(0,0,w,S)),rr(w,.9,.15).intersection(box(0,0,S,.4))])
    elif c in 'PR':
        w=.90; b=rr(w,.64,.27).difference(affinity.translate(rr(w-2*S,.64-2*S,.09),S,S)); b=affinity.translate(b,0,.36)
        g=unary_union([b,box(0,0,S,1).union(box(0,.36,.4,.36+S)).union(box(0,1-S,.4,1))])
        if c=='R': g=g.union(Polygon([(.40,.40),(.40+S*1.3,.40),(w+.02,0),(w+.02-S*1.35,0)]))
    elif c=='K': w=.92; g=unary_union([box(0,0,S,1),Polygon([(S+.03,.50),(w-S*1.35,1),(w,1),(S+.03+.23,.5),(w+.02,0),(w+.02-S*1.35,0)])])
    return g.buffer(-.012).buffer(.024,quad_segs=6).buffer(-.012), w
def polys(g): return list(g.geoms) if isinstance(g,MultiPolygon) else [g]
def paths(g):
    out=[]
    for p in polys(g):
        out.append(np.array(p.exterior.coords)[:-1]); out+= [np.array(i.coords)[:-1] for i in p.interiors]
    return out
def line(text,gap=.17,space=.55):
    x=0; o=[]
    for c in text:
        if c==' ': x+=space; continue
        g,w=glyph(c); o.append((c,g,x,w)); x+=w+gap
    return o,x-gap
if __name__=='__main__':
    import cv2
    L,W=line('CANAL PORK'); im=np.zeros((260,int(W*200)+60),np.uint8)
    for c,g,x,w in L: cv2.fillPoly(im,[np.int32((p*[1,-1]+[x,1])*200+[30,30]) for p in paths(g)],255)
    cv2.imwrite('lt.png',im); print(W)
