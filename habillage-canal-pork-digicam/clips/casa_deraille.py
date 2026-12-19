"""« Casa déraille » (Avril Lavigne · Sofiane Douzi · Freaky Kenny) : le clip complet en rendu Canal Pork DIGICAM.
C'est LE modèle de clip musical du rendu digicam (18 déc. 2026) : le copier pour une autre musique et changer le montage.

Ce qu'il fait, dans l'ordre : l'intro de la chaîne (y2k_intro : l'objectif de l'appareil, la traversée des nuages, le
groin chromé dans le O de PORK, V10 avec Le Matin de Grieg) ; puis 172 plans calés sur la musique (liste E plus bas : temps
musique, n° d'image, cadrage, zoom, panoramique ; snap=1 cale la coupe sur une vraie attaque) passés chacun dans un appareil
Porko Digicam (jour, soir, nuit, intérieur, néon) ; l'écran de l'appareil aux moments où l'histoire en a besoin (REC,
autofocus, zoom numérique, pile faible, photo au flash, mode lecture, MÉMOIRE PLEINE) ; UN SEUL titrage, le titre de la
musique en grand au début (y2k_aero.titre_musique, style « casa » : lettrage punk rouge et ivoire, éclairs et encre usée) ; les transitions aux
changements de partie ; le logo 2004 en haut à droite ; la date orange ; la fin « NO SIGNAL » (la dernière photo
tombe sur le dernier coup du morceau, la musique bégaie puis l'appareil s'éteint).

Matière (pas dans le dépôt) : le dossier CASA (variable d'environnement, par défaut ./casa) avec
    Images/        les images 4:3 du clip (numérotées comme dans la liste E)
    music.wav      la musique
    rythme.npz     python3 analyse_rythme.py music.wav rythme.npz

    python3 casa_deraille.py son  son.wav                       # la bande-son complète (jingle + musique + fin)
    python3 casa_deraille.py rendu a.mp4 0 117.66               # un morceau de la vidéo (secondes de vidéo), image seule
    python3 casa_deraille.py rendu b.mp4 117.66 230             #   (deux morceaux en parallèle : un par cœur, ~10 min)
    printf "file 'a.mp4'\nfile 'b.mp4'\n" > liste.txt
    ffmpeg -f concat -safe 0 -i liste.txt -i son.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart clip.mp4
    python3 casa_deraille.py images qc T1 T2 ...                # quelques images (secondes de MUSIQUE), pour contrôler
"""
import sys, os, wave, subprocess, numpy as np, cv2
DIGI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, DIGI)
CASA = os.environ.get("CASA", os.path.abspath("casa"))
import porko_digicam as PD, digicam_ui as UI, digicam_sfx as SFX
import rushes as RUS
import y2k_titles as T, y2k_logo as LG, y2k_intro as YI, y2k_transitions as TR, y2k_fin as FIN, y2k_aero as AE
cv2.setNumThreads(1)

IMAGES = os.path.join(CASA, "Images")
MUSIQUE = os.path.join(CASA, "music.wav")
W, H, FPS, SR = 1440, 1080, 50, 48000
W0, H0 = 768, 576                                         # le cadre de travail (avant l'appareil)
INTRO = YI.DUR                                            # l'intro de la chaîne
G_M = 212.50                                              # la dernière photo, sur le dernier coup du morceau (temps musique)
G = INTRO + G_M; TOTAL = G + FIN.END
def m2v(m): return INTRO + m

# ------------------------------------------------------------------------------------------- le rythme (v2)
AF = np.load(os.path.join(CASA, "rythme.npz"))
KT, KS, OT, OS = AF["kick_t"], AF["kick_s"], AF["on_t"], AF["on_s"]
def kick(t):
    i = np.searchsorted(KT, t) - 1
    if i < 0: return 0.0
    return max(min(KS[j], 1.2) * np.exp(-(t - KT[j]) / 0.085) for j in (i, max(i - 1, 0)))
def snap(t, win=0.09):
    m = np.abs(OT - t) < win
    if not m.any(): return t
    c = OT[m]; s = OS[m] - np.abs(c - t) * 4
    return float(c[np.argmax(s)])

# ------------------------------------------------------------------------------------------- le montage de la v2
SECT = [(0, .18), (9.38, .40), (12.1, .55), (16.8, .80), (21.8, .45), (43.6, .35), (51.2, .65), (53.9, .95), (72.0, .55),
        (76.3, .45), (87.6, .32), (95.8, .55), (97.25, .0), (98.6, .35), (106.4, .6), (109.3, .95), (129.8, .5), (130.9, .28),
        (139.6, .5), (143.8, .12), (150.9, 1.0), (160.9, .85), (172.66, 1.0), (195.7, .9), (206.5, .14), (210.7, 1.0), (213.3, 0)]

E = []
def S(t, n, **k): E.append([t, n, k])

# Intro instrumentale : la ville, la cassette, le toit
S(0.00, 1, c=(.62, .45), z=1.10, z2=1.22, pan=(-.05, 0))
S(2.80, 35, c=(.5, .5), z=1.12, z2=1.16, pan=(.08, 0), tilt=-2)
S(4.90, 2, c=(.42, .48), z=1.08, z2=1.30, snap=1)
S(7.00, 18, c=(.55, .55), z=1.30, z2=1.10)
# « Un, deux, trois, quatre ! » : un zoom par chiffre
S(9.38, 6, c=(.55, .45), z=1.10, z2=1.12)
S(10.06, 6, c=(.58, .45), z=1.30, z2=1.32, tilt=3)
S(10.74, 6, c=(.62, .42), z=1.55, z2=1.58, tilt=-2)
S(11.42, 6, c=(.64, .38), z=1.85, z2=1.9, tilt=4)
# Le groupe démarre, titre du caméscope
S(12.08, 13, c=(.45, .5), z=1.2, z2=1.35, flash=1)
S(12.78, 16, c=(.5, .55), z=1.25, z2=1.35)
S(13.48, 10, c=(.55, .45), z=1.12, z2=1.18)
S(14.94, 10, c=(.22, .5), z=1.9, z2=2.0, snap=1)               # « Casa, tu m'entends ? »
S(16.80, 14, c=(.5, .45), z=1.15, z2=1.25, flash=1)
S(17.50, 15, c=(.55, .4), z=1.15, z2=1.3)
S(18.20, 16, c=(.45, .4), z=1.5, z2=1.6, tilt=-3)
S(18.90, 13, c=(.35, .4), z=1.45, z2=1.55, whip="l")
S(19.60, 18, c=(.7, .55), z=1.6, z2=1.7)
S(20.30, 19, c=(.45, .6), z=1.15, z2=1.2, pan=(.12, 0), whip="r")
# Couplet 1 : on monte le matos
S(21.80, 4, c=(.45, .5), z=1.10, z2=1.2, rec=1)
S(23.20, 4, c=(.55, .72), z=1.6, z2=1.7, tilt=-2)
S(24.64, 3, c=(.5, .5), z=1.10, z2=1.35)
S(27.14, 5, c=(.5, .45), z=1.10, z2=1.15, pan=(.06, 0))
S(28.96, 5, c=(.78, .38), z=1.75, z2=1.8, snap=1)               # « vous jouez où ? »
S(30.04, 5, c=(.3, .38), z=1.75, z2=1.9, whip="l")              # Sofiane répond
S(31.70, 7, c=(.6, .5), z=1.12, z2=1.25, whip="r", tilt=5)      # « pousse-toi un coup »
S(32.64, 8, c=(.55, .4), z=1.15, z2=1.25, tilt=-4)
S(34.04, 8, c=(.45, .7), z=1.5, z2=1.6, tilt=3)
S(35.44, 11, c=(.45, .45), z=1.10, z2=1.45)                      # le gars du cinquième et ses tapis
S(38.12, 12, c=(.6, .5), z=1.10, z2=1.35)                        # il branche la gratte...
S(39.58, 12, c=(.72, .72), z=1.7, z2=1.72, power=1)             # ... le disjoncteur saute
S(40.84, 9, c=(.5, .45), z=1.12, z2=1.25)                        # « on fait l'intro sans électricité ! »
S(42.24, 9, c=(.5, .28), z=1.8, z2=1.9, snap=1)
# Pré-refrain : la nuit tombe
S(43.58, 37, c=(.5, .5), z=1.25, z2=1.10, pan=(-.04, 0))
S(45.84, 39, c=(.5, .45), z=1.10, z2=1.3)
S(49.06, 12, c=(.75, .75), z=1.9, z2=2.05)                       # « si le courant revient »
S(51.24, 9, c=(.5, .3), z=1.6, z2=1.7)
S(52.00, 6, c=(.55, .45), z=1.15, z2=1.2)
S(52.70, 6, c=(.6, .42), z=1.45, z2=1.5, tilt=3)
S(53.22, 6, c=(.62, .38), z=1.85, z2=1.95, tilt=-4)
# Refrain 1 : le toit en plein jour, le skate
S(53.92, 10, c=(.5, .5), z=1.10, z2=1.2, flash=1)
S(55.30, 14, c=(.5, .45), z=1.15, z2=1.3)
S(56.00, 15, c=(.55, .4), z=1.3, z2=1.4, tilt=-3)
S(57.12, 13, c=(.4, .5), z=1.2, z2=1.4, snap=1)
S(57.82, 16, c=(.55, .45), z=1.3, z2=1.4)
S(58.52, 18, c=(.55, .55), z=1.15, z2=1.25, whip="l")
S(59.22, 17, c=(.45, .45), z=1.2, z2=1.35)
S(60.24, 19, c=(.45, .6), z=1.2, z2=1.3, pan=(.15, 0), whip="r")
S(61.60, 20, c=(.5, .55), z=1.15, z2=1.3)
S(62.36, 35, c=(.5, .5), z=1.2, z2=1.3)
S(63.06, 10, c=(.2, .5), z=1.8, z2=1.9, snap=1)
S(64.46, 15, c=(.55, .4), z=1.6, z2=1.7, tilt=4)
S(65.16, 14, c=(.5, .4), z=1.6, z2=1.75, tilt=-3)
S(66.36, 6, c=(.55, .45), z=1.15, z2=1.4, flash=1)               # « oh-oh, encore ! »
S(67.76, 16, c=(.4, .4), z=1.6, z2=1.65)
S(68.46, 13, c=(.4, .45), z=1.3, z2=1.45, whip="l")
S(69.16, 18, c=(.85, .55), z=1.8, z2=1.9)                        # « oh-oh, plus fort ! »
S(70.56, 10, c=(.47, .5), z=1.8, z2=1.9)
S(71.26, 17, c=(.45, .45), z=1.5, z2=1.6)
S(72.00, 19, c=(.5, .7), z=1.6, z2=1.7, pan=(.1, 0))
S(73.40, 55, c=(.5, .42), z=1.10, z2=1.3, snap=1)              # Sofiane torse nu au skatepark, chaud pour le rail
S(74.80, 20, c=(.5, .55), z=1.08, z2=1.35)                       # « au skatepark t'as juré ce rail je le passe »
# Couplet 2 : skatepark, café, bus, la chute
S(79.22, 21, c=(.35, .5), z=1.12, z2=1.3)                        # elle filme
S(80.62, 24, c=(.5, .5), z=1.10, z2=1.25)
S(82.00, 25, c=(.45, .6), z=1.15, z2=1.2, pan=(.06, 0), rec=1)   # au café
S(83.36, 26, c=(.45, .4), z=1.10, z2=1.3)                        # le casque
S(84.70, 26, c=(.45, .38), z=1.75, z2=1.85, snap=1)              # « c'est pour le style »
S(85.90, 27, c=(.5, .5), z=1.10, z2=1.3)                          # la menthe
S(87.60, 31, c=(.6, .5), z=1.10, z2=1.25)                         # le dernier bus
S(88.94, 32, c=(.4, .5), z=1.12, z2=1.3)
S(90.30, 34, c=(.5, .5), z=1.10, z2=1.2, pan=(.05, 0))
S(91.70, 29, c=(.5, .5), z=1.12, z2=1.2)
S(93.18, 28, c=(.3, .45), z=1.12, z2=1.3, osd="rec")              # « la caméra clignote, il reste cinq minutes »
S(94.50, 33, c=(.5, .5), z=1.15, z2=1.25, osd="rec")
S(95.76, 21, c=(.78, .32), z=1.9, z2=2.1, snap=1)                 # « j'enregistre aussi le bruit de ta chute »
S(96.70, 21, c=(.8, .3), z=2.3, z2=2.4, tilt=6)
S(97.25, 22, c=(.5, .5), z=1.12, z2=1.16, freeze=1, flash=1)     # le gadin : la seconde de flottement
S(98.60, 22, c=(.32, .28), z=1.8, z2=1.85)                        # « la bande arrive au bout »
S(101.02, 30, c=(.5, .5), z=1.10, z2=1.3)
S(102.40, 36, c=(.5, .6), z=1.15, z2=1.25)
S(103.70, 40, c=(.6, .45), z=1.10, z2=1.3)                        # « tu frappes sur le toit »
S(105.10, 46, c=(.65, .4), z=1.5, z2=1.6, snap=1)
S(106.46, 48, c=(.6, .6), z=1.10, z2=1.3)                          # « et tout l'immeuble se lève »
S(108.00, 48, c=(.55, .45), z=1.5, z2=1.55)
S(108.66, 48, c=(.45, .6), z=1.9, z2=2.0, tilt=4)
# Refrain 2 : le concert de nuit commence
S(109.32, 43, c=(.5, .5), z=1.10, z2=1.2, flash=1)
S(110.70, 39, c=(.5, .45), z=1.2, z2=1.35)
S(111.40, 45, c=(.55, .4), z=1.2, z2=1.35, tilt=-3)
S(112.10, 46, c=(.5, .45), z=1.15, z2=1.3, whip="l")
S(113.30, 37, c=(.3, .45), z=1.7, z2=1.8)
S(114.00, 38, c=(.6, .5), z=1.2, z2=1.4)
S(115.14, 23, c=(.4, .45), z=1.15, z2=1.3, whip="r")              # « j'ai râpé mes genoux »
S(116.34, 22, c=(.65, .62), z=1.7, z2=1.8)
S(117.84, 43, c=(.33, .4), z=1.9, z2=2.0, snap=1)
S(119.24, 40, c=(.6, .45), z=1.4, z2=1.5)
S(119.94, 49, c=(.5, .6), z=1.2, z2=1.35)
S(121.26, 50, c=(.5, .5), z=1.15, z2=1.3, flash=1)
S(122.64, 46, c=(.65, .4), z=1.7, z2=1.75)
S(123.48, 17, c=(.45, .45), z=1.3, z2=1.45)                      # « encore ! »
S(124.08, 38, c=(.55, .5), z=1.6, z2=1.7, tilt=3)
S(125.44, 43, c=(.6, .4), z=1.9, z2=1.95)
S(126.84, 49, c=(.45, .55), z=1.6, z2=1.75, whip="l")
S(128.60, 45, c=(.55, .38), z=1.7, z2=1.9, snap=1)               # « plus fort ! »
S(129.76, 29, c=(.5, .5), z=1.12, z2=1.2)
# Pont : la cassette, la bande qui vrille, le replay du gadin
S(130.90, 41, c=(.5, .5), z=1.10, z2=1.35, rec=1)                # « sur la cassette j'ai écrit »
S(132.80, 41, c=(.4, .6), z=1.6, z2=1.75)
S(134.52, 2, c=(.4, .48), z=1.15, z2=1.35)                       # « j'ai dessiné tes deux genoux râpés »
S(136.78, 35, c=(.5, .5), z=1.10, z2=1.3, pan=(.05, 0))          # « si dans dix ans la bande se met à vriller »
S(139.62, 22, c=(.5, .5), z=1.12, z2=1.12, osd="rew", rew=1)     # rembobinage
S(141.02, 21, c=(.78, .32), z=1.9, z2=2.1, osd="slow", slow=1)  # replay au ralenti
S(142.24, 22, c=(.45, .45), z=1.12, z2=1.35, osd="slow", freeze=1, flash=1)
# Passage parlé
S(143.84, 12, c=(.6, .55), z=1.3, z2=1.45)
S(146.20, 39, c=(.5, .45), z=1.15, z2=1.3)                        # « Sofiane, t'as réparé la prise ? »
S(148.46, 40, c=(.62, .42), z=1.35, z2=1.5, freeze=1)            # (Pas du tout.)
S(149.04, 42, c=(.5, .45), z=1.25, z2=1.10)                       # « Bon. Un, deux, trois, quatre ! »
# Solo
S(150.90, 49, c=(.5, .6), z=1.15, z2=1.3, flash=1)
S(151.60, 38, c=(.6, .5), z=1.3, z2=1.45, tilt=-4)
S(152.30, 42, c=(.5, .35), z=1.5, z2=1.6)
S(153.00, 46, c=(.4, .45), z=1.3, z2=1.45, whip="r")
S(153.70, 49, c=(.62, .45), z=1.9, z2=2.0, tilt=5)
S(154.40, 43, c=(.5, .5), z=1.10, z2=1.25)
S(155.40, 50, c=(.5, .5), z=1.3, z2=1.45, flash=1)
S(156.10, 38, c=(.7, .4), z=1.8, z2=1.9)
S(156.80, 42, c=(.45, .3), z=1.6, z2=1.75, tilt=-5)
S(157.50, 46, c=(.65, .4), z=1.8, z2=1.9, whip="l")
S(158.20, 49, c=(.4, .7), z=1.7, z2=1.85)
S(158.90, 43, c=(.75, .5), z=1.9, z2=2.0, snap=1)
S(159.60, 42, c=(.5, .4), z=1.2, z2=1.3)
S(160.25, 49, c=(.55, .55), z=1.5, z2=1.7, tilt=4)
# Refrain : le toit prend le relais
S(160.92, 43, c=(.5, .5), z=1.10, z2=1.2, flash=1)
S(162.30, 39, c=(.5, .45), z=1.2, z2=1.35)
S(163.00, 45, c=(.55, .4), z=1.25, z2=1.35)
S(164.70, 48, c=(.6, .6), z=1.15, z2=1.3)
S(166.06, 50, c=(.5, .5), z=1.3, z2=1.4)
S(167.18, 47, c=(.5, .45), z=1.12, z2=1.3, flash=1)
S(168.58, 46, c=(.4, .45), z=1.3, z2=1.4, whip="r")
S(169.28, 49, c=(.5, .55), z=1.4, z2=1.5)
S(170.06, 45, c=(.55, .4), z=1.5, z2=1.6, tilt=-3)
S(171.40, 38, c=(.6, .5), z=1.4, z2=1.6)
# Double refrain final
S(172.66, 44, c=(.5, .5), z=1.10, z2=1.3, flash=1)
S(174.06, 43, c=(.5, .5), z=1.2, z2=1.3, whip="l")
S(174.76, 48, c=(.55, .5), z=1.5, z2=1.6)
S(175.72, 42, c=(.5, .4), z=1.3, z2=1.45)
S(177.10, 47, c=(.5, .45), z=1.4, z2=1.55, tilt=4)
S(178.22, 23, c=(.4, .45), z=1.3, z2=1.4)                          # « j'ai râpé mes genoux »
S(179.60, 55, c=(.45, .3), z=1.6, z2=1.75, tilt=-4)
S(180.30, 45, c=(.55, .4), z=1.4, z2=1.6, snap=1)
S(181.22, 51, c=(.55, .45), z=1.10, z2=1.3, flash=1)
S(182.62, 50, c=(.5, .5), z=1.5, z2=1.6)
S(183.32, 44, c=(.5, .55), z=1.6, z2=1.75, tilt=3)
S(184.52, 43, c=(.33, .4), z=1.9, z2=2.0, whip="r")
S(185.92, 46, c=(.65, .4), z=1.6, z2=1.75)
S(186.62, 49, c=(.5, .6), z=1.5, z2=1.6, tilt=-4)
S(187.24, 52, c=(.5, .5), z=1.10, z2=1.3)
S(188.62, 48, c=(.6, .55), z=1.4, z2=1.55)
S(189.94, 41, c=(.45, .55), z=1.4, z2=1.5, cut=1)                 # « même si la bande coupe »
S(191.04, 31, c=(.6, .5), z=1.2, z2=1.35, flash=1)                # « même si le bus est mort »
S(192.78, 47, c=(.5, .45), z=1.10, z2=1.5, snap=1, flash=1)       # « CASA DÉRAILLE ET J'EN REDEMANDE ENCORE ! »
S(194.18, 44, c=(.5, .5), z=1.5, z2=1.7, tilt=-4)
# Outro
S(195.74, 51, c=(.55, .45), z=1.2, z2=1.4, flash=1)
S(197.14, 43, c=(.5, .5), z=1.15, z2=1.25, whip="l")
S(198.54, 50, c=(.5, .5), z=1.4, z2=1.5)
S(199.50, 45, c=(.55, .4), z=1.4, z2=1.6, tilt=4)
S(200.20, 42, c=(.5, .4), z=1.3, z2=1.45)
S(201.74, 47, c=(.5, .45), z=1.3, z2=1.5, snap=1)
S(203.10, 48, c=(.6, .55), z=1.2, z2=1.35)
S(204.44, 49, c=(.5, .55), z=1.5, z2=1.65, tilt=-3)
S(205.74, 44, c=(.5, .5), z=1.7, z2=1.8, snap=1)                   # « Casa déraille ! »
S(206.50, 53, c=(.5, .55), z=1.10, z2=1.25, rec=1)               # le lendemain matin
S(208.40, 54, c=(.5, .5), z=1.10, z2=1.22, pan=(.04, 0))
S(210.70, 51, c=(.55, .45), z=1.5, z2=1.6, flash=1)
S(211.40, 47, c=(.5, .45), z=1.6, z2=1.75, tilt=4)
S(212.10, 52, c=(.6, .5), z=1.10, z2=1.6, cover=1)               # la main couvre l'objectif


# --- contrôle qualité plan par plan (17 déc.) : recadrages pour ne couper personne, nouvelles images avec Freaky Kenny
OV = {3: dict(c=(.5, .5), z=1.06, z2=1.12), 11: dict(c=(.2, .42), z=2.35, z2=2.45, snap=1), 14: dict(n=56, c=(.5, .42), z=1.12, z2=1.25, snap=1),
      16: dict(c=(.52, .45), z=2.35, z2=2.45), 27: dict(c=(.45, .42), z=1.10, z2=1.3), 28: dict(c=(.45, .45), z=1.08, z2=1.2),
      39: dict(c=(.5, .5), z=1.06, z2=1.12, flash=1), 44: dict(c=(.5, .5), z=1.05, z2=1.1, whip="l"), 47: dict(c=(.5, .5), z=1.06, z2=1.15),
      49: dict(c=(.2, .42), z=2.35, z2=2.45, snap=1), 55: dict(c=(.88, .42), z=1.9, z2=2.0), 56: dict(n=56, c=(.5, .45), z=1.2, z2=1.35),
      60: dict(c=(.5, .5), z=1.06, z2=1.2), 73: dict(c=(.72, .38), z=1.4, z2=1.55, snap=1), 74: dict(c=(.74, .34), z=1.75, z2=1.85, tilt=6),
      90: dict(c=(.5, .45), z=1.05, z2=1.12, whip="r"), 91: dict(c=(.3, .3), z=1.5, z2=1.6), 99: dict(c=(.55, .45), z=1.25, z2=1.35),
      108: dict(c=(.72, .38), z=1.4, z2=1.55, osd="slow", slow=1), 110: dict(c=(.45, .45), z=1.08, z2=1.2), 117: dict(c=(.5, .4), z=1.1, z2=1.2, whip="r"),
      122: dict(c=(.5, .4), z=1.25, z2=1.35, tilt=-5), 125: dict(c=(.66, .45), z=1.6, z2=1.7, snap=1), 134: dict(c=(.5, .4), z=1.1, z2=1.2, whip="r"),
      136: dict(c=(.55, .42), z=1.3, z2=1.4, tilt=-3), 139: dict(c=(.5, .5), z=1.1, z2=1.15, whip="l"), 141: dict(c=(.5, .5), z=1.1, z2=1.2),
      142: dict(c=(.5, .45), z=1.12, z2=1.25, tilt=4), 143: dict(c=(.5, .45), z=1.05, z2=1.12), 148: dict(c=(.5, .45), z=1.25, z2=1.4, tilt=3),
      156: dict(c=(.5, .45), z=1.10, z2=1.25, snap=1, flash=1), 157: dict(c=(.5, .42), z=1.2, z2=1.35, tilt=-4),
      163: dict(c=(.5, .45), z=1.12, z2=1.25, snap=1), 166: dict(c=(.5, .4), z=1.3, z2=1.4, snap=1), 169: dict(c=(.55, .45), z=1.2, z2=1.3, flash=1),
      170: dict(c=(.5, .45), z=1.15, z2=1.3, tilt=4)}
for i, o in OV.items():
    if "n" in o: E[i][1] = o.pop("n")
    E[i][2] = o
for e in E:
    if e[0] > 0.5: e[0] = snap(e[0])          # chaque coupe calée sur l'attaque la plus proche (comme la v2)

CUTS = np.array([e[0] for e in E])
def inten(t):
    v = SECT[0][1]
    for a, x in SECT:
        if t >= a: v = x
    return v
def shot_at(m): return max(int(np.searchsorted(CUTS, m, side="right") - 1), 0)
def cut_near(m0): return int(np.argmin(np.abs(CUTS - m0)))           # l'indice du plan qui commence le plus près de m0
def shot_end(i): return CUTS[i + 1] if i + 1 < len(CUTS) else G_M + 4

# ------------------------------------------------------------------------------------------- les réglages du digicam
# appareil par image (sinon d'après la lumière) : la nuit, l'intérieur jaune, le néon vert du bus
PRE = {21: "soir", 23: "soir", 24: "soir", 27: "interieur", 29: "nuit", 30: "nuit", 31: "soir", 33: "neon", 34: "nuit",
       39: "soir", 41: "interieur", 45: "soir", 47: "soir", 51: "soir", 52: "soir"}
DATE = {53: "'04 12 18", 54: "'04 12 18"}                                # le lendemain matin
PHOTO = {cut_near(82.00): (25, 125), cut_near(83.36): (26, 126), cut_near(84.70): (26, 126), cut_near(85.90): (27, 127)}   # le café : photos au flash
PZOOM = cut_near(84.70)                                                   # « c'est pour le style » : on zoome dans la photo du casque
GADIN = cut_near(97.25)                                                   # le gadin : photo au flash, image figée
COUNT = [cut_near(x) for x in (9.38, 10.06, 10.74, 11.42)]               # « un, deux, trois, quatre ! » : un cran de zoom par chiffre
ZDISP = [1.0, 1.8, 2.8, 4.6]                                              # ... affiché sur la barre de zoom (le dernier passe en numérique)
DZ_SHOT = cut_near(63.06)                                                 # un zoom numérique jusqu'aux pavés dans le refrain
POWER = [i for i, e in enumerate(E) if e[2].get("power")]
REW = [i for i, e in enumerate(E) if e[2].get("rew")]
SLOW = [i for i, e in enumerate(E) if e[2].get("slow") or e[2].get("osd") == "slow"]
# transitions (aux changements de partie) : (type, durée, avance sur la coupe)
TRANS = {cut_near(21.80): ("lecture", 0.40, 0.20), cut_near(53.92): ("declic", 0.35, 0.06), cut_near(72.00): ("swoosh", 0.45, 0.22),
         cut_near(82.00): ("lecture", 0.40, 0.20), cut_near(83.36): ("lecture", 0.40, 0.20), cut_near(85.90): ("lecture", 0.40, 0.20),
         cut_near(87.60): ("zoom_num", 0.55, 0.28), cut_near(109.32): ("etoile", 0.60, 0.30), cut_near(130.90): ("bulle", 0.55, 0.27),
         cut_near(160.92): ("swoosh", 0.45, 0.22), cut_near(206.50): ("declic", 0.35, 0.06)}
# la carte mémoire qui « vrille » (temps musique, durée, force)
GLITCH = [(CUTS[POWER[0]] + 0.04, 0.14, 0.6), (137.70, 1.25, 1.0), (CUTS[cut_near(189.94)], 0.22, 1.0)]
# enregistrements : (début, fin de l'affichage, réglages)
REC = [(CUTS[COUNT[0]], CUTS[COUNT[0]] + 2.70, dict(batt=3)), (CUTS[cut_near(21.80)] + 0.20, CUTS[cut_near(21.80)] + 2.80, dict(batt=3)),
       (CUTS[cut_near(87.60)] + 0.27, CUTS[cut_near(87.60)] + 2.30, dict(batt=2, fps=25)), (CUTS[cut_near(130.90)] + 0.28, CUTS[cut_near(130.90)] + 2.60, dict(batt=1)),
       (CUTS[cut_near(206.50)] + 0.30, CUTS[cut_near(206.50)] + 2.70, dict(batt=1))]
LOWBAT = (CUTS[cut_near(93.18)], CUTS[cut_near(95.76)])                  # « la caméra clignote, il reste cinq minutes »
FULL = (CUTS[cut_near(98.60)] + 0.10, CUTS[cut_near(98.60)] + 1.40)       # « la bande arrive au bout » : MÉMOIRE PLEINE
# habillage de la chaîne (temps musique) : un seul titrage, le générique au début (Kenny, 18 déc. : « le titrage revient
# trop souvent »), puis le logo
CRED = (0.35, 5.90, [("Casa", "rouge"), ("déraille", "ivoire")], "Avril Lavigne · Sofiane Douzi · Freaky Kenny", "")
LOGO_IN = 3.50

# ------------------------------------------------------------------------------------------- les images
IM, FL = {}, {}
RU = RUS.Rushes(os.path.join(CASA, "Videos"), nom=lambda n: f"{n:03d}.mp4")    # les plans animés (Kling), s'il y en a
# la partie utile de certains rushes (secondes de la vidéo), d'après les notes de la génération Kling
RUSH_WIN = {21: (0.0, 2.6),      # le passage sur le rail est au début ; ensuite Douzi s'éloigne
            46: (0.0, 3.0),      # Freaky Kenny sort du cadre sur la fin
            25: (0.0, 2.0),      # rester sur la conversation
            50: (0.0, 2.5)}      # préférer le début
def rush_t(i, lt):
    """où on en est dans la séquence animée. La 1re fois qu'une image sert, la vidéo part du début ; chaque reprise
    prend une autre fenêtre de la vidéo, assez tôt pour que le plan entier y tienne (jamais d'aller-retour : une
    vidéo qui recule se voit). Si le plan est plus long que la vidéo, la dernière image tient."""
    n = E[i][1]; k = sum(1 for j in range(i) if E[j][1] == n)
    a, b = RUSH_WIN.get(n, (0.0, RU.duree(n)))
    d = shot_end(i) - E[i][0]
    s0 = a + ((k * 0.618) % 1.0) * max(b - a - d, 0.0)
    return min(s0 + lt, b - 0.05)
def img(n):
    if n not in IM: IM[n] = cv2.imread(f"{IMAGES}/{n:03d}.jpg")[..., ::-1].copy()
    return IM[n]
def flash_img(n):
    if n not in FL: FL[n] = cv2.resize(PD.flash_photo(img(n), 0.85), (W0, H0), interpolation=cv2.INTER_AREA)
    return FL[n]

def ease_out(x): x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3
def ease_in(x): x = min(max(x, 0.0), 1.0); return x ** 3

def frame_cam(i, t, n=None, extra_dx=0.0):
    """le plan i au temps t (musique), cadré à la main : zoom, secousses, à-coups sur la grosse caisse (comme la v2)."""
    t0, n0, o = E[i]; t1 = shot_end(i); n = n0 if n is None else n
    lt, dur = t - t0, t1 - t0; u = min(max(lt / dur, 0), 1)
    src = RU.frame(n, rush_t(i, t - t0)) if RU.has(n) else img(n); sh_, sw_ = src.shape[:2]
    z = o.get("z", 1.12) + (o.get("z2", 1.18) - o.get("z", 1.12)) * u
    cx, cy = o.get("c", (.5, .5)); px, py = o.get("pan", (0, 0))
    if RU.has(n):                                    # plan en vidéo (Kling, 640 x 480) : on recadre beaucoup moins
        z = min(1 + (z - 1) * 0.35, 1.30)            # (Kenny : « fais gaffe aux plans trop zoomés »), plus près du centre
        cx, cy = 0.5 + (cx - 0.5) * 0.5, 0.5 + (cy - 0.5) * 0.5; px, py = px * 0.5, py * 0.5
    if o.get("snap"): z *= 0.70 + 0.30 * ease_out(lt / 0.24)
    cx += px * u; cy += py * u
    I = 0.0 if o.get("freeze") else inten(t)
    if o.get("slow"): I = 0.15
    ph = np.random.default_rng(i * 31 + 7).uniform(0, 6.3, 6)
    tt = t * (0.45 if o.get("slow") else 1.0)
    nx = np.sin(2 * np.pi * 0.8 * tt + ph[0]) + 0.55 * np.sin(2 * np.pi * 2.1 * tt + ph[1]) + 0.3 * np.sin(2 * np.pi * 5.3 * tt + ph[2])
    ny = np.sin(2 * np.pi * 0.7 * tt + ph[3]) + 0.55 * np.sin(2 * np.pi * 1.9 * tt + ph[4]) + 0.3 * np.sin(2 * np.pi * 4.7 * tt + ph[5])
    amp = 1.5 + 13 * I; k = kick(t) * I; z *= 1 + 0.05 * k
    dx = nx * amp + extra_dx; dy = ny * amp * 0.8 + 7 * k
    rot = o.get("tilt", 0) + (0.3 + 2.2 * I) * np.sin(2 * np.pi * 0.5 * tt + ph[2])
    z = max(z, 1.06)
    hw = 0.5 / z; cx = min(max(cx, hw), 1 - hw); cy = min(max(cy, hw), 1 - hw)
    s = W0 / sw_ * z; a = np.deg2rad(rot); ca, sa = np.cos(a) * s, np.sin(a) * s; X, Y = cx * sw_, cy * sh_
    M = np.float32([[ca, -sa, W0 / 2 + dx - (ca * X - sa * Y)], [sa, ca, H0 / 2 + dy - (sa * X + ca * Y)]])
    return cv2.warpAffine(src, M, (W0, H0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101), lt

def photo_frame(i, t):
    """une photo du café, telle qu'on la feuillette dans l'appareil (et le zoom de lecture sur le casque)."""
    n, _ = PHOTO[i]; fr = flash_img(n); lt = t - E[i][0]
    if i == PZOOM:                                                                   # loupe de lecture : x1 → x2,5 en deux crans
        z = 1 + 0.6 * ease_out(lt / 0.12) + 0.9 * ease_out((lt - 0.30) / 0.12); cx, cy = .47, .26
        hw = 0.5 / z; cx = min(max(cx, hw), 1 - hw); cy = min(max(cy, hw), 1 - hw)
        M = np.float32([[z, 0, W0 / 2 - z * cx * W0], [0, z, H0 / 2 - z * cy * H0]])
        fr = cv2.warpAffine(fr, M, (W0, H0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    return fr, lt

# ------------------------------------------------------------------------------------------- l'appareil, plan par plan
CAMS = {}
def camera(i, kind="std"):
    key = (i, kind)
    if key not in CAMS:
        for old in [k_ for k_ in CAMS if k_[0] < i - 2 or k_[0] > i + 2]: del CAMS[old]       # les appareils des plans finis
        n = E[i][1]
        if i in PHOTO: pre, over, ae, af = "flash", {}, 0.0, 0.0
        elif i in POWER: pre, over, ae, af = "nuit", {}, 0.22, 1.0
        elif i in REW: pre, over, ae, af = "soir", dict(q=30, fps=25), 0.0, 0.0
        elif i in SLOW: pre, over, ae, af = "soir", dict(q=40), 0.05, 0.0
        elif i == GADIN: pre, over, ae, af = "flash", {}, 0.0, 0.3
        else: pre, over, ae, af = PRE.get(n, PD.auto_preset(img(n))), {}, 0.22, 1.0
        c = PD.Digicam(pre, out_wh=(W, H), seed=i * 7 + 11, **over); c.cut(ae=ae, af=af); CAMS[key] = c
    return CAMS[key]

def shoot(i, t, extra_dx=0.0):
    """le plan i au temps t, passé dans son appareil (image 1440 x 1080)."""
    o = E[i][2]; n = E[i][1]
    if i in PHOTO:
        fr, lt = photo_frame(i, t); return camera(i)(fr, t, date=DATE.get(PHOTO[i][0], "'04 12 17"))
    if i in REW:                                                                     # retour arrière : la vidéo défile à l'envers par saccades
        lt = t - E[i][0]; k = int(lt / 0.08); alt = 22 if k % 2 == 0 else 21
        fr, _ = frame_cam(i, t, n=alt, extra_dx=float(np.random.default_rng(k).normal(0, 18)))
        return camera(i)(fr, t, date="'04 12 17")
    fr, lt = frame_cam(i, t, extra_dx=extra_dx)
    if extra_dx != 0.0:                                                              # filé : un vrai flou de bougé, image par image
        kk = int(5 + 150 * abs(extra_dx) / (W0 * 0.9)) | 1; fr = cv2.blur(fr, (kk, 1))
    expo, dz = 1.0, 1.0
    if o.get("flash") and lt < 0.10: expo = 1 + 1.4 * (1 - lt / 0.10)               # l'expo crame un instant sur le coup
    if i in POWER:                                                                   # le disjoncteur saute : étincelle, puis le noir
        expo = 3.5 if lt < 0.06 else 0.12 + 0.05 * np.sin(lt * 9)
    if i == GADIN:
        fr = PD.flash_photo(fr, 0.9 * np.exp(-max(lt, 0) / 0.5) + 0.25)
    if i in COUNT[3:]: dz = 1.0 + (ZDISP[3] / 3.0 - 1) * ease_out(lt / 0.15)       # « quatre ! » : on passe en zoom numérique
    if i == DZ_SHOT: dz = 1.0 + (0.35 if RU.has(n) else 1.6) * ease_out(lt / 0.9)   # moins de zoom numérique sur une vidéo
    return camera(i)(fr, t, dz=dz, date=DATE.get(n, "'04 12 17"), expo_mul=expo, hold=extra_dx == 0.0)

# ------------------------------------------------------------------------------------------- la carte mémoire qui vrille
def corrupt(img_, s, rng, prev=None):
    """une vidéo Motion-JPEG abîmée : une tranche qui glisse, des blocs de mauvaise couleur ou restés de l'image d'avant,
    une ligne qui coule vers le bas."""
    out = img_.copy(); B = 32; nr, nc = H // B, W // B
    r0 = int(rng.integers(0, nr))
    if rng.random() < 0.85 * s: out[r0 * B:] = np.roll(out[r0 * B:], int(rng.integers(1, nc)) * B, axis=1)
    for _ in range(int(rng.integers(2, 6 + 28 * s))):
        r, c = int(rng.integers(0, nr)), int(rng.integers(0, nc)); hh, ww = int(rng.integers(1, 4)), int(rng.integers(1, 10))
        blk = out[r * B:(r + hh) * B, c * B:(c + ww) * B]
        if blk.size == 0: continue
        u = rng.random()
        if u < 0.35: blk[:] = np.clip(blk.reshape(-1, 3).mean(0) * rng.uniform(0.6, 1.35, 3) + rng.uniform(-25, 25), 0, 255).astype(np.uint8)
        elif u < 0.80 and prev is not None: blk[:] = prev[r * B:r * B + blk.shape[0], c * B:c * B + blk.shape[1]]
        else: blk[:] = np.clip(blk.astype(np.int16) + np.array([0, int(rng.integers(20, 70)), 0]) * rng.choice([-1, 1]), 0, 255).astype(np.uint8)   # vert / magenta
    if rng.random() < 0.55 * s:
        r1 = int(rng.integers(r0, nr)); k = int(rng.integers(1, 6)); out[r1 * B:(r1 + k) * B] = out[min(r1 * B, H - 1)][None]
    return out

# ------------------------------------------------------------------------------------------- l'image du programme
WHIP = 0.08
def program(t, prev, rng):
    i = shot_at(t); o = E[i][2]
    extra = 0.0
    if i + 1 < len(E) and E[i + 1][2].get("whip") and CUTS[i + 1] - t < WHIP:        # filé vers le plan suivant
        sg = -1 if E[i + 1][2]["whip"] == "l" else 1; p = ease_in(1 - (CUTS[i + 1] - t) / WHIP); extra = sg * W0 * 0.9 * p
    elif o.get("whip") and t - CUTS[i] < WHIP:
        sg = -1 if o["whip"] == "l" else 1; p = 1 - ease_out((t - CUTS[i]) / WHIP); extra = -sg * W0 * 0.9 * p
    out = shoot(i, t, extra)
    for j, (kind, d, pre) in TRANS.items():                                          # une transition en cours ?
        c = CUTS[j]
        if c - pre <= t < c - pre + d:
            A = shoot(j - 1, t) if i == j else out; B = out if i == j else shoot(j, t)
            out = getattr(TR, kind)(A, B, (t - (c - pre)) / d)
    for g0, gd, gs in GLITCH:                                                         # la vidéo qui vrille
        if g0 <= t < g0 + gd:
            s = gs * (1.0 if gd < 0.5 else 0.45 + 0.55 * abs(np.sin((t - g0) * 7)))
            if gd > 1.0 and prev is not None and rng.random() < 0.35: out = prev.copy()
            out = corrupt(out, s, rng, prev)
    return out, i

# ------------------------------------------------------------------------------------------- l'écran de l'appareil
def movie_ui(lcd, mode, speed, pos):
    """lecture d'une vidéo dans l'appareil : ◀◀ / ▶ / ❚❚, numéro du fichier, vitesse, barre de lecture."""
    if mode == "rew":
        for x in (14, 27): lcd.shape("polygon", [(x + 12, 12), (x + 12, 26), (x, 19)])
    elif mode == "play": lcd.shape("polygon", [(14, 12), (14, 26), (26, 19)])
    else:
        lcd.rect(14, 12, 18, 26, fill=True); lcd.rect(23, 12, 27, 26, fill=True)
    lcd.text(46, 11, "100-0042"); lcd.text(132, 11, "MOV", UI.YELLOW, lcd.fs)
    if speed: lcd.text(14, 31, speed, UI.ORANGE)
    x0, x1, y = 70, 410, 336
    lcd.rect(x0, y - 2, x1, y + 2); p = int(x0 + (x1 - x0) * pos); lcd.rect(p - 2, y - 7, p + 2, y + 7, fill=True)
    s = int(pos * 14); lcd.text(14, y - 8, f"0:{s:02d}", UI.WHITE, lcd.fs); lcd.text(x1 + 8, y - 8, "0:14", UI.WHITE, lcd.fs)

def lcd_layer(out, t, i):
    lcd = UI.LCD(W, H).begin(); on = False
    for a, b, p in REC:                                                               # un enregistrement démarre
        if a <= t < b:
            lcd.rec(t - a, remaining=600 - int(a / 3)); lcd.battery(p["batt"], blink=p["batt"] <= 1, t=t)
            lcd.icons(p.get("fps", 30)); lcd.af(t - a); on = True
    if COUNT[0] <= i <= COUNT[3] and t >= CUTS[COUNT[0]]:                             # « un, deux, trois, quatre ! » : la barre de zoom
        k = COUNT.index(i); lt = t - CUTS[i]
        z = ZDISP[k - 1] + (ZDISP[k] - ZDISP[k - 1]) * ease_out(lt / 0.15) if k > 0 else ZDISP[0]
        lcd.zoom(z); on = True
    if i == DZ_SHOT: lcd.zoom(3.0 * (1.0 + 1.6 * ease_out((t - CUTS[i]) / 0.9))); on = True
    if i in POWER and t - CUTS[i] > 0.06:                                             # dans le noir, l'autofocus cherche sans trouver
        a = REC[1][0]; lcd.rec(t - a, remaining=600 - int(a / 3)); lcd.battery(3); lcd.af(t - CUTS[i], locked_at=99); on = True
    if i in PHOTO:                                                                    # le café, en mode lecture
        n, num = PHOTO[i]; fr = flash_img(n)
        lcd.playback(num, 127, fr, info="1/30   F2.8   ISO400   FLASH" if t > CUTS[i] + 0.3 else None); on = True
        if i == PZOOM and t - CUTS[i] > 0.02:
            z = 1 + 0.6 * ease_out((t - CUTS[i]) / 0.12) + 0.9 * ease_out((t - CUTS[i] - 0.30) / 0.12)
            lcd.text(240, 11, f"x{z:.1f}", UI.ORANGE, anchor="ma"); lcd.rect(398, 270, 466, 320)
            cx_, cy_ = 398 + 68 * 0.47, 270 + 50 * 0.26                                      # la mini-carte : où on est dans la photo
            lcd.rect(int(cx_ - 34 / z), int(max(cy_ - 25 / z, 270)), int(cx_ + 34 / z), int(cy_ + 25 / z), UI.ORANGE)
    if LOWBAT[0] <= t < LOWBAT[1]:                                                    # il reste cinq minutes, la pile clignote
        a = REC[2][0]; lcd.rec(t - a, remaining=300 + int(LOWBAT[0] - a)); lcd.battery(1, blink=True, t=t); on = True
    if FULL[0] <= t < FULL[1]:
        lcd.message("MÉMOIRE PLEINE", t=t - FULL[0]); on = True
    if i in REW:
        u = (t - CUTS[i]) / (shot_end(i) - CUTS[i]); movie_ui(lcd, "rew", "x8", 0.86 - 0.62 * u); on = True
    if i in SLOW:
        k = SLOW.index(i); u = (t - CUTS[i]) / (shot_end(i) - CUTS[i])
        paused = k == len(SLOW) - 1 and u > 0.45
        movie_ui(lcd, "pause" if paused else "play", None if paused else "x1/4", 0.24 + 0.10 * k + (0.06 * min(u, 0.45) if paused else 0.08 * u)); on = True
    return lcd.compose(out) if on else out

# ------------------------------------------------------------------------------------------- l'habillage de la chaîne
def channel(out, t, bg=None):
    v = m2v(t); a, b, tit, art, men = CRED
    if a <= t <= b: AE.titre_musique(out, v, m2v(a), m2v(b), tit, art, men, style="casa")        # le titre de la musique, en grand, une fois
    if t >= LOGO_IN: LG.bug(out, v, t_in=m2v(LOGO_IN))
    return out

# ------------------------------------------------------------------------------------------- la bande-son
def load_music():
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", MUSIQUE, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"])
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)

def soundtrack():
    mus = load_music()
    def rms_w(x, w=int(0.4 * SR)):
        m = x if x.ndim == 1 else x.mean(1); n = len(m) // w; return np.sqrt((m[:n * w].reshape(n, w) ** 2).mean(1))
    lvl = np.median(rms_w(mus[int(10 * SR):int(200 * SR)]))
    mix = np.zeros((int((INTRO + len(mus) / SR) * SR) + SR, 2))
    def put(v, y, gdb=0.0):
        y = np.asarray(y, np.float64); y = y[:, None] * np.ones((1, 2)) if y.ndim == 1 else y
        i = int(v * SR); m_ = min(len(y), len(mix) - i); mix[i:i + m_] += y[:m_] * 10 ** (gdb / 20)
    jin = YI.build_audio(); put(0, jin * lvl / rms_w(jin).max())                     # le jingle au niveau de la musique
    put(INTRO, mus)
    a = CRED[0]                                                                       # le générique
    fx = [(a + 0.08, SFX.whoosh(0.15, 500, 9000, 0.4), -16), (a + 0.15, SFX.boom(0.55), -13), (a + 0.43, SFX.boom(0.55), -13), (a + 1.05, SFX.whoosh(0.58, 3500, 9800, 0.13), -12)]   # titre Casa : deux impacts
    for a, b, p in REC: fx += [(a - 0.08, SFX.rec_beep(), -10), (a + 0.45, SFX.af_beep(), -8)]
    for i in COUNT[1:]: fx.append((CUTS[i] - 0.02, SFX.zoom_motor(0.16), -17))
    for j, (kind, d, pre) in TRANS.items():
        c = CUTS[j] - pre
        fx += {"declic": [(c, SFX.shutter(), -4)], "lecture": [(c, SFX.af_beep(), -12)], "swoosh": [(c - 0.03, SFX.whoosh(0.45, 300, 8000, 0.5), -10)],
               "zoom_num": [(c, SFX.zoom_motor(0.55), -8)], "bulle": [(c, SFX.bloop(), -6), (c + 0.07, SFX.sparkle(5, 2), -10)],
               "etoile": [(c, SFX.sparkle(7, 5), -8)]}[kind]
    fx += [(LOWBAT[0] + 0.20, SFX.battery_beeps(3), -10), (CUTS[GADIN], SFX.shutter(), -6), (FULL[0], SFX.battery_beeps(2), -12),
           (CUTS[REW[0]] - 0.02, SFX.af_beep(), -12), (CUTS[DZ_SHOT] + 0.02, SFX.zoom_motor(0.9), -12)]
    for m, y, g in fx:
        if m < G_M - 0.1: put(m2v(m), y, g)
    out = FIN.end_audio(mix, SR, G)                                                   # la dernière photo, la perte de signal, le CD qui saute
    return np.clip(out / max(np.abs(out).max(), 1e-6) * 0.92, -1, 1)

def write_sound(wav):
    au = soundtrack()
    with wave.open(wav, "w") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((au * 32767).astype(np.int16).tobytes())
    print("son", wav, round(len(au) / SR, 2), "s")

# ------------------------------------------------------------------------------------------- le rendu
def frame_at(v, state):
    """une image de la vidéo (v en secondes de vidéo). state garde l'image précédente, la dernière photo, la fin."""
    if v < INTRO:
        if "intro" not in state: state["intro"] = YI.build_intro(W, H, FPS)[1]
        return state["intro"](v)
    if v < G:
        t = v - INTRO
        out, i = program(t, state.get("prev"), state["rng"]); state["prev"] = out; state["last"] = out
        out = channel(lcd_layer(out, t, i).copy(), t)
        if t < 0.40:                                                                  # l'émission sort du blanc du flash de l'intro
            w = 0.55 * (1 - t / 0.40) ** 2; out = cv2.addWeighted(out, 1 - w, np.full_like(out, 255), w, 0)
        return out
    if "fins" not in state:
        last = state.get("last")
        if last is None or state.get("last_t", 0) < G - INTRO - 0.5: last, _ = program(G_M - 0.001, None, state["rng"])
        state["fins"] = FIN.fin_frames(last, W, H, FPS)
    out = state["fins"][min(int(round((v - G) * FPS)), len(state["fins"]) - 1)]
    if v < G + FIN.FREEZE: out = channel(out.copy(), v - INTRO)
    return out

def render(path, va, vb):
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-an", "-c:v", "libx264", "-preset", "veryfast", "-b:v", "9000k", "-maxrate", "12000k", "-bufsize", "18000k",
                            "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    state = {"rng": np.random.default_rng(int(va * 100) + 5)}
    f0, f1 = int(round(va * FPS)), int(round(min(vb, TOTAL) * FPS))
    for fi in range(f0, f1):
        v = fi / FPS; out = frame_at(v, state); state["last_t"] = v - INTRO
        enc.stdin.write(np.ascontiguousarray(out).tobytes())
        if fi % 500 == 0: print(f"{v:7.2f} / {TOTAL:.2f}", flush=True)
    enc.stdin.close(); enc.wait(); print("DONE", path, f0, f1)

def stills(prefix, ts):
    for t in ts:
        state = {"rng": np.random.default_rng(7)}
        v = m2v(t) if t >= 0 else -t                                                  # un temps négatif = un temps de vidéo
        if INTRO <= v < G:                                                            # on « chauffe » l'appareil du plan sur 0,3 s
            for k in range(15, 0, -1): frame_at(max(v - k / FPS, INTRO), state)
        cv2.imwrite(f"{prefix}_{t:07.2f}.jpg", frame_at(v, state)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])

if __name__ == "__main__":
    if sys.argv[1] == "son": write_sound(sys.argv[2])
    elif sys.argv[1] == "rendu": render(sys.argv[2], float(sys.argv[3]), float(sys.argv[4]))
    elif sys.argv[1] == "images": stills(sys.argv[2], [float(x) for x in sys.argv[3:]])
    elif sys.argv[1] == "info":
        print("total", round(TOTAL, 2), "plans", len(E), "G", round(G, 2))
        for k, v_ in [("COUNT", COUNT), ("POWER", POWER), ("REW", REW), ("SLOW", SLOW), ("GADIN", GADIN), ("PZOOM", PZOOM), ("DZ", DZ_SHOT)]: print(k, v_)
        for j, tr in TRANS.items(): print("trans", j, round(CUTS[j], 2), E[j][1], tr[0])
        for i, (n, num) in PHOTO.items(): print("photo", i, round(CUTS[i], 2), E[i][1], n)

