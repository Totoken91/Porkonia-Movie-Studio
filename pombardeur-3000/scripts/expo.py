"""python3 expo.py ferme|coupe : extrait la geometrie allegee vers /tmp/<etat>.pkl"""
import sys,pickle,time; from scene3 import *; import fou, hashlib, json
t0=time.time(); WEB[0]=1; et=sys.argv[1]; reset(); fou._P.clear(); tg(); (ouvre if et=='coupe' else ferme)(); bpy.context.view_layer.update(); d=bpy.context.evaluated_depsgraph_get(); d.update()
out=[]; n=0
for o in bpy.data.objects:
    if o.type not in('MESH','CURVE','FONT') or o.name.startswith('coin'): continue
    me=bpy.data.meshes.new_from_object(o.evaluated_get(d)); 
    if not len(me.polygons): continue
    ms=[m.name for m in me.materials] or ['steel']; k=len(me.polygons)
    if k<400 and o.type=='MESH' and max(o.dimensions)>.25 and 'a' not in o:
        bm=bmesh.new(); bm.from_mesh(me)
        for _ in range(6):
            E=[e for e in bm.edges if e.calc_length()>(.10 if ms[0][:2]=='m_' or ms[0] in('pierre','wood') else .17)]
            if not E: break
            bmesh.ops.subdivide_edges(bm,edges=E,cuts=1); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
        bm.to_mesh(me); bm.free()
    me.calc_loop_triangles(); L=len(me.loops); T=len(me.loop_triangles)
    v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); vi=np.empty(L,int); me.loops.foreach_get('vertex_index',vi)
    nr=np.empty(L*3); me.corner_normals.foreach_get('vector',nr); nr=nr.reshape(-1,3); tr=np.empty(T*3,int); me.loop_triangles.foreach_get('loops',tr); mi=np.empty(T,int); me.loop_triangles.foreach_get('material_index',mi)
    W=np.array(o.matrix_world); P=v[vi]@W[:3,:3].T+W[:3,3]; N=nr@np.linalg.inv(W[:3,:3]); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    if np.linalg.det(W[:3,:3])<0: tr=tr.reshape(-1,3)[:,::-1].ravel()
    a_=(o['a'],*[tuple(round(float(q),4) for q in o[z]) for z in('pv','ax')],round(float(o['k']),3)) if 'a' in o else None
    lo,hi=P.min(0),P.max(0); h=hashlib.md5((str(np.round(np.r_[lo,hi,P.mean(0)],3)+0.)+str(T)+ms[0]).encode()).hexdigest()
    out.append(dict(gid=o.get('gid',0),P=P[tr].astype('f4'),N=N[tr].astype('f4'),txt=o.type=='FONT',m=[ms[min(q,len(ms)-1)] for q in range(max(mi)+1)],mi=mi,a=a_,lo=lo,hi=hi,h=h)); n+=T
# ---- decoupe des grandes pieces pour l'eclate : faces tranchees net, sections rebouchees
ZX=1.32
def tranche(o,ax,v,capot):
    P=o['P'].reshape(-1,3,3).astype('f8'); N=o['N'].reshape(-1,3,3).astype('f8'); m=o['mi']; d=P[:,:,ax]-v; d[np.abs(d)<2e-5]=2e-5; s=(d>0).sum(1); R=[[],[]]
    for c in (0,1): q=s==(3 if c else 0); R[c].append((P[q],N[q],m[q]))
    q=np.nonzero((s>0)&(s<3))[0]; seg=np.empty((0,2,3))
    if len(q):
        p,n,dd,mm=P[q],N[q],d[q],m[q]; haut=s[q]==1; seul=np.where(haut,np.argmax(dd>0,1),np.argmax(dd<0,1)); r=np.arange(len(q)); I=[(seul+j)%3 for j in range(3)]; A,B,C=[p[r,i] for i in I]; a,b,c_=[n[r,i] for i in I]; da,db,dc=[dd[r,i] for i in I]
        t=(da/(da-db))[:,None]; u=(da/(da-dc))[:,None]; X=A+(B-A)*t; Y=A+(C-A)*u; X[:,ax]=v; Y[:,ax]=v; x=a+(b-a)*t; y=a+(c_-a)*u; seg=np.stack([X,Y],1); f=np.stack
        for c in (0,1): w=haut==bool(c); R[c].append((f([A,X,Y],1)[w],f([a,x,y],1)[w],mm[w])); w=~w; R[c].append((np.r_[f([X,B,C],1)[w],f([X,C,Y],1)[w]],np.r_[f([x,b,c_],1)[w],f([x,c_,y],1)[w]],np.r_[mm[w],mm[w]]))
        if capot and len(seg)>2:
            bm=bmesh.new(); D={}
            def vx(p):
                k_=tuple(np.round(p*3e4).astype(int)); 
                if k_ not in D: D[k_]=bm.verts.new(p)
                return D[k_]
            for g_ in seg:
                i_,j_=vx(g_[0]),vx(g_[1])
                if i_ is not j_ and not bm.edges.get((i_,j_)): bm.edges.new((i_,j_))
            nn=[0,0,0]; nn[ax]=1; bmesh.ops.triangle_fill(bm,edges=bm.edges[:],use_beauty=False,use_dissolve=False,normal=nn); F=np.array([[tuple(z.co) for z in f_.verts] for f_ in bm.faces if len(f_.verts)==3]); bm.free()
            if len(F):
                sg=np.cross(F[:,1]-F[:,0],F[:,2]-F[:,0])[:,ax]<0; F[sg]=F[sg][:,::-1]; K=np.zeros_like(F); K[:,:,ax]=1; mk=np.full(len(F),np.bincount(m).argmax()); R[0].append((F,K,mk)); R[1].append((F[:,::-1],-K,mk))
    res=[]
    for L in R:
        P_=np.concatenate([l[0] for l in L]); 
        if not len(P_): continue
        P_=P_.reshape(-1,3).astype('f4'); N_=np.concatenate([l[1] for l in L]).reshape(-1,3); N_=(N_/(np.linalg.norm(N_,axis=1,keepdims=True)+1e-9)).astype('f4'); lo,hi=P_.min(0),P_.max(0)
        res.append({**o,'P':P_,'N':N_,'mi':np.concatenate([l[2] for l in L]),'lo':lo,'hi':hi})
    return res
def plans(o):
    if o['a']: return []
    m=o['m'][0]; e=o['hi']-o['lo']; c=(o['hi']+o['lo'])/2; Q=[(1,0.),(2,ZX)]
    if m in('pork','gras','maigre') and e[0]>.8 and e[1]>.7: return Q+[(0,x) for x in ((-1.12,-.80) if c[0]<0 and e[0]<.95 and c[0]>-1.4 else (.86,1.24,1.64) if c[0]>0 else (-1.86,))]
    if c[0]<-1.5 and e[1]>.6 and e[2]>.6 and c[2]>1: return Q+([(0,-1.86)] if e[0]>.5 else [])
    if m in('brass','gold','glass','amber','ambrecoupe','copper') and e[1]>.65 and e[2]>.65 and c[2]>1: return Q
    if m=='string' and e[0]>.7 and c[2]>1: return [(0,-1.12),(0,-.80)]
    if e[0]>4: return [(0,x) for x in(-1.38,-.46,.46,1.38)]+([(1,0.)] if e[1]>1 else [])
    if m[:2]=='m_' and e[1]>1.3 or m=='pierre' and e[1]>1.3: return [(1,-.45),(1,.03)]+([(2,-.45)] if e[2]>.5 else [])
    if m=='wood' and e[1]>1.7 and e[0]<.1: return [(1,-.31),(1,.31)]
    return []
S_=[]; gm=max([o['gid'] for o in out])+1
for o in out:
    L=[o]; p_=plans(o)
    for ax,v in p_: L=[z for q in L for z in (tranche(q,ax,v,o['m'][0] not in('glass','amber')) if q['lo'][ax]<v-.004 and q['hi'][ax]>v+.004 else [q])]
    if p_:
        for q in L: q['gid']=gm; gm+=1; q['cp']=1; q['h']=hashlib.md5((str(np.round(np.r_[q['lo'],q['hi'],q['P'].mean(0)],3)+0.)+str(len(q['P']))+q['m'][0]).encode()).hexdigest()
    S_+=L
print('decoupe',len(out),'->',len(S_)); out=S_
col={}
for m in bpy.data.materials:
    b=m.node_tree.nodes.get('Principled BSDF'); 
    if b: I=b.inputs; col[m.name]=dict(c=list(I['Base Color'].default_value)[:3],me=I['Metallic'].default_value,r=I['Roughness'].default_value,co=I['Coat Weight'].default_value,e=I['Emission Strength'].default_value if m.name in('hot','glow','green','coeur','feu','ampoule') else 0,t=I['Transmission Weight'].default_value)
lum_=[(tuple((o.matrix_world@Vector((0,0,0)))),max(o.dimensions)) for o in bpy.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0].name in('ampoule','feu')]
pickle.dump((out,col,lum_,GOBS),open(f'/tmp/{et}.pkl','wb'),4); print(et,len(out),'objets',n,'triangles',round(time.time()-t0),'s')
