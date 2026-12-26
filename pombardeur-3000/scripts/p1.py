"""tri des objets en lots (variante, classe, cellule, taille, os, matiere) -> /tmp/l1.bin + .json"""
import pickle,json,numpy as np,time
from collections import Counter,defaultdict
t0=time.time(); A,col,LA,GA=pickle.load(open('/tmp/ferme.pkl','rb')); B,cb,LB,GB=pickle.load(open('/tmp/coupe.pkl','rb')); col.update(cb)
com=Counter(o['h'] for o in A)&Counter(o['h'] for o in B); k=Counter(); AA=[];C=[]
for o in A:
    if k[o['h']]<com[o['h']]: k[o['h']]+=1; C.append(o)
    else: AA.append(o)
k=Counter(); BB=[]
for o in B:
    if k[o['h']]<com[o['h']]: k[o['h']]+=1
    else: BB.append(o)
f=lambda L:sum(len(o['P'])//3 for o in L); print('A',len(AA),f(AA),'B',len(BB),f(BB),'C',len(C),f(C))
corps={round(o['a'][3],3):o['a'] for o in A+B if o['a'] and o['a'][0]=='gco'}; GK={'gco','gte','gb0','gb1','gb2','gb3','gb4'}
NM=sorted({m.split('.')[0] for m in col}); MI={m:i for i,m in enumerate(NM)}; print(len(NM),'matieres',len(corps),'gobelins')
VIT={'glass':2,'verre':2,'amber':1,'jelly':1}
def cel(x): return 'meuble%d'%int(np.clip(np.floor((x+2.3)/.92),0,4))
def mod(o):
    c=(o['lo']+o['hi'])/2; g=bool(o['a'] and o['a'][0] in GK)
    if g: c=np.array(corps[round(o['a'][3],3)][1])+[0,0,.05]
    m=o['m'][0]; z=c[2]
    if o['a'] and o['a'][0]=='tra': return 'socle'
    if g and z>.7: return 'boule' if c[0]<-1.47 else 'dessus' if z>1.9 else 'avant' if c[0]<-.5 else 'chambre' if c[0]<.5 else 'arriere'
    if (o['hi'][2]<.02 and z<0) or (g and z<.0): return cel(c[0]) if o['hi'][0]-o['lo'][0]<1.2 else 'meubleX'
    if z<.7: return 'suspendu' if m=='paper' and c[0]>1.8 or (m in('wine','string') and c[0]>1.7 and z>.45) else 'socle'
    if min(abs(c[0]+.95),abs(c[0]-1.12))<.02 and z<1.35 and m in('brass','gold','steel') and o['hi'][1]-o['lo'][1]>.05 and abs(c[1])<.75 and (c[1]<.3 or o['hi'][2]<1.24) and (z<1.0 or abs(c[1])>.5): return 'socle'
    if m=='black' and z<1.05 and o['lo'][2]<.2: return 'socle'
    if o['lo'][2]<.05: return 'socle'
    if c[0]<-1.47 and o['hi'][0]<-1.2: return 'boule'
    if z>1.92 and o['lo'][2]>1.7: return 'dessus'
    return 'avant' if c[0]<-.5 else 'chambre' if c[0]<.5 else 'queue' if c[0]>1.9 else 'arriere'
# ---- unites de l'eclate : tout ce qui tient ensemble, les petites pieces suivent leur voisine
UN={}
for v,L in (('A',AA),('B',BB),('C',C)):
    for o in L:
        o['v']=v; k=(v,o['gid']) if not(o['a'] and o['a'][0] not in GK) else (v,'t',o['a'])
        if o['a'] and o['a'][0] in GK: k=(v,'g',round(o['a'][3],3))
        u=UN.setdefault(k,dict(lo=o['lo'].copy(),hi=o['hi'].copy(),v=v,o=[])); u['lo']=np.minimum(u['lo'],o['lo']); u['hi']=np.maximum(u['hi'],o['hi']); u['o'].append(o)
U=list(UN.values())
for u in U: u['c']=(u['lo']+u['hi'])/2; u['t']=float((u['hi']-u['lo']).max()); b=max(u['o'],key=lambda o:(o['hi']-o['lo']).max()); u['g']=mod(b); u['m']=b['m'][0].split('.')[0]; u['p']=u
GR_=[u for u in U if u['t']>=.105]
for u in U:
    if u['t']>=.105: continue
    K=[w for w in GR_ if (w['v']==u['v'] or w['v']=='C') and w['g']==u['g']] or [w for w in GR_ if w['v'] in(u['v'],'C')]
    lo=np.array([w['lo'] for w in K]); hi=np.array([w['hi'] for w in K]); d=np.linalg.norm(np.maximum(0,np.maximum(lo-u['c'],u['c']-hi)),axis=1); vol=np.prod(hi-lo+.01,axis=1); u['p']=K[int(np.argmin(np.maximum(d,.012)+vol*.02))]
ZC=1.32
def depart(u):
    x,y,z=u['c']; g,v,m=u['g'],u['v'],u['m']; e=u['hi']-u['lo']; grand=e[1]>.25 and e[2]>.25; q=.4
    if g[:6]=='meuble':
        if z<-.9: return [x*.75,y*.8,-2.05],.0
        if v=='A': return [x*.75,-1.35,-1.0+(z+.45)*1.0],.02
        i=int(np.clip(np.floor((x+2.3)/.92),0,4)); cx=-1.84+.92*i
        if e[1]>.55 and e[0]<.12: return [cx*.75+(x-cx)*1.05,y*.8,-1.0+(z+.45)*.9],.15
        return [cx*.75+(x-cx)*.85,(y+.2)*.9,-1.0+(z+.45)*1.15],.15 if y>.4 or z>-.12 or z<-.82 else .36
    if g=='socle': return [x*.75,y*.55,-.42+max(0,z)*.75],.10
    if g=='dessus': return [x*.75,y*1.3,2.0+(z-1.9)*1.5],.0
    if g=='suspendu': return [x*.75+.25,-.3,.75],.0
    R=np.array([y,z-ZC]); n=np.linalg.norm(R); k=.95; k0=.10
    if m in('pork',) or (m=='string' and v!='B'): k,k0,q=(1.55,.34,.0) if m=='pork' else (1.8,.5,.0)
    elif m=='gras': k,k0,q=1.25,.24,.12
    elif m=='maigre': k,k0,q=1.05,.14,.2
    elif n>.40: k,k0,q=1.35,.24,.06
    elif m in('glass','amber','ambrecoupe'): k,k0,q=1.15,.2,.1
    f=k+(k0/n if n>.03 else 0); return [x*.78+(.0 if g!='queue' else .1),y*f,1.0+(z-ZC)*f],q
for u in U:
    if u['p'] is u: d,q=depart(u); u['d']=[round(float(a),3) for a in d]; u['q']=q
for i,u in enumerate(U):
    p=u['p']; e=p['hi']-p['lo']; u['id']=i; m=p['m']
    u['x']=int(u['v']=='B' and (any(o.get('cp') for o in p['o']) and m in('pork','red','brass','gold','glass','ambrecoupe') and p['c'][2]>.6 or m=='string' and p['t']>.4 and p['g']=='avant'))
    for o in u['o']: o['u']=u
print(len(GR_),'pieces', {v:sum(1 for w in GR_ if w['v']==v) for v in 'ABC'})
ec=min((u for u in U if u['v']=='A' and u['p'] is u and u['g']=='meuble1'),key=lambda u:np.linalg.norm(u['c']-[-.92,-.96,-.45]))
G=defaultdict(list); os_={}; bones=[]; R=np.random.default_rng(4)
def bone(a,g,u):
    p=u['p']; k=(a,tuple(p['d']),p['q'],u['x'])
    if k not in os_: os_[k]=len(bones); bones.append(dict(a=[a[0],list(a[1]),list(a[2]),a[3]] if a else None,g=g[:6] if g[:6]=='meuble' else g,d=p['d'],q=p['q'],x=u['x']))
    return os_[k]
for v,L in (('A',AA),('B',BB),('C',C)):
    for o in L:
        if o['a'] and o['a'][0]=='ecran': continue
        g=mod(o); d=max(o['hi']-o['lo']); lv=int(15*(1-np.clip(np.log(d/.004)/np.log(5/.004),0,1)))*16+int(R.integers(16)); idn=int(R.integers(256)); gob=o['a'] and o['a'][0] in GK
        if o.get('cp'): idn=120; lv=(lv&240)+sum(map(ord,o['m'][0]))%16  # morceaux d'une meme piece : meme teinte, meme profondeur
        for j,m in enumerate(o['m']):
            m=m.split('.')[0]; q=np.repeat(o['mi']==j,3)
            if not q.any(): continue
            G[(v,VIT.get(m,0),g,int(d<(.012 if gob else .024)),bone(o['a'],g,o['u']),m,o['txt'])].append((o['P'][q],o['N'][q],idn,lv))
man=[]; fb=open('/tmp/l1.bin','wb'); off=0; D=np.dtype([('p','<f4',3),('n','i1',3),('id','u1'),('lv','u1'),('_','u1',3)])
for key,L in sorted(G.items(),key=lambda x:str(x[0])):
    n=sum(len(l[0]) for l in L); V=np.zeros(n,D); i=0
    for P,N,idn,lv in L: q=slice(i,i+len(P)); V['p'][q]=P; V['n'][q]=np.round(N*127); V['id'][q]=idn; V['lv'][q]=lv; i+=len(P)
    K=np.c_[np.round(V['p']*2e4).astype('i4'),(V['n'][:,0].astype('i4')+128)//3*65536+(V['n'][:,1].astype('i4')+128)//3*256+(V['n'][:,2].astype('i4')+128)//3,V['id'].astype('i4')]
    _,ix,inv=np.unique(K.view('V20'),return_index=True,return_inverse=True); W=V[ix]; inv=inv.reshape(-1,3); inv=inv[(inv[:,0]!=inv[:,1])&(inv[:,1]!=inv[:,2])&(inv[:,0]!=inv[:,2])]
    b=W.tobytes()+inv.astype('<u4').tobytes(); fb.write(b); v,c,g,t,bo,m,tx=key; man.append(dict(v=v,c=c,g=g,t=t,b=bo,m=MI[m],nm=m,tx=int(tx),nv=len(W),ni=int(inv.size),o=off)); off+=len(b)
for b in bones:
    if b['a'] and b['a'][0] in GK: b['c']=corps[round(b['a'][3],3)][1:3]
json.dump(dict(ecran=ec['d'],lots=man,bones=bones,mats=[dict(n=n,**{k:v for k,v in next(col[c] for c in col if c.split('.')[0]==n).items()}) for n in NM],lum=dict(A=LA,B=LB),gobs=dict(A=GA,B=GB)),open('/tmp/l1.json','w')); print(len(man),'lots',len(bones),'os',sum(x['ni'] for x in man)//3,'tri',off/1e6,'Mo',round(time.time()-t0),'s')
