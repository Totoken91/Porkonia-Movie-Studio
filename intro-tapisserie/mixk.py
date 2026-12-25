# Kenny : luth seul, coupe net quand le pays s'arrete ; le bourdon du debut revient et enfle jusqu'a la rupture du fil ; puis orgue et choeur
TOFF=P['conge'][0]+.75; ton=P['conge'][1]+.28
L_=rd('son/mus_kenny.wav'); L_=L_[int(max(0,onset(L_,.08)-.03)*SR):]; t0=P['kenny'][0]-1.05; L_=L_[:int((TOFF-t0)*SR)]; L_=fade(L_*db(-23.0-lev(L_,2)),.02,.09); put(M,L_,t0)
B_=rd('mus.wav')[int(2.2*SR):int(9.2*SR)]; d_=TS1-ton; u=np.arange(int(d_*SR))/SR; hi=B_[:len(u)]; low=np.stack([np.interp(np.arange(len(u))*.5,np.arange(len(B_)),B_[:,c]) for c in(0,1)],1); lo2=fl(np.stack([np.interp(np.arange(len(u))*.25,np.arange(len(B_)),B_[:,c]) for c in(0,1)],1),420)
tr=(.62+.38*np.sin(2*np.pi*np.cumsum(6.0+3.4*u/d_)/SR))[:,None]; k_=(u/d_)[:,None]; X_=.6*hi*k_+1.1*low*tr+1.4*lo2*tr; X_=X_*db(-12.0-lev(X_,.5))*db(-26*(1-k_)**1.15); X_=fade(X_,.35,.006); put(M,X_,ton)
O_=rd('son/mus_salle.wav'); O_*=db(-17.5-lev(O_,3)); s_=TX-40.95; q_=np.arange(len(O_))/SR+s_; au=np.interp(q_,[TCUT+.15,TCUT+2.4,TB,TB+.6,P['triporcat'][1],TU,TU+.3,TD-.3,TD+.5,P['final'][1],TX],[-60,-15,-9,-4.5,-2,-1,-11,-9,-3,2.5,3.5]); O_=O_*db(au)[:,None]; i_=int((TCUT+.15-s_)*SR); put(M,O_[i_:],TCUT+.15)
