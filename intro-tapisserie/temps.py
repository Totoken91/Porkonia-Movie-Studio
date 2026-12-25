"""temps.py : minutage. La voix est accelere de 5 %, decoupee en phrases et reposee sur l'horloge du film."""
SP=1.05; LEAD=4.6
RAW=[('commencement',0.0,2.9),('debout',3.66,7.9),('guerres',8.96,10.88),('douzesec',11.64,13.42),('morts',14.04,16.9),('douzi',17.88,19.66),('salle',20.38,23.36),('porte',23.82,25.36),('table',26.26,27.42),
('republique',28.3,30.72),('piliers',31.16,32.72),('pbt',33.24,36.36),('oser',37.12,39.68),('city',40.72,43.82),('hamelot',44.38,47.4),('cube',48.06,53.96),('dragon',54.56,58.0),('gobelins',58.52,61.98),('normaux',62.92,65.5),
('stanley',66.4,70.08),('stanley2',70.7,71.7),('kevin',72.82,76.62),('kevin2',77.08,78.66),('john',79.5,82.28),('john2',82.28,83.68),('bernis',84.62,89.2),('fatbass',90.0,92.36),('fatbass2',92.8,94.82),('jox',95.36,98.78),('retenez',99.52,101.22),
('kenny',102.0,103.72),('kenny2',104.56,111.66),('conge',112.26,115.12),('frappe',115.92,118.18),('tribunal',119.26,123.34),('juges',123.98,125.24),('conseil',125.78,126.84),('triporcat',127.5,130.54),('jamais',130.98,133.3),('final',134.02,136.88)]
EX={'douzi':.25,'city':.25,'normaux':.15,'stanley':.2,'retenez':.35,'kenny':.35,'frappe':.1,'tribunal':1.9,'jamais':.25,'final':.9}   # silences ajoutes avant la phrase
P={};_o=LEAD
for k,a,b in RAW: _o+=EX.get(k,0); P[k]=(_o+a/SP,_o+b/SP)
FIN=P['final'][1]+2.6
if __name__=='__main__':
    for k,v in P.items(): print(f'{k:14s}{v[0]:7.2f}{v[1]:7.2f}')
    print('FIN',FIN)
