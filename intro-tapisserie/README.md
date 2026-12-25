# REPRISE : intro Porkonia pour le film de Sofiane Douzi (etat au 23 decembre 2026)

## Demande et regles
- Intro d'environ 2 min, 16:9, style tapisserie de Bayeux brodee qui prend vie, voix ElevenLabs.
- Elle presente Porkonia a quelqu'un qui n'y connait rien et finit sur Kenny convoque devant le Conseil des Trois.
- NE JAMAIS dire ni montrer la raison de la convocation.
- Bruitages toujours sous la voix. Aucun personnage qui apparait ou disparait d'un coup.
- Version validee par Kenny le 25 decembre 2026 : V5 en 30 i/s, sans le reflet qui balayait l'ecran et avec les rayons a 30 %. Code : `cine30.py` (`BALAYAGE=False`, `RAYONS=.30`), meme usage que `cine.py`, 144 segments de 30 images dans seg60/.

## Remonter l'atelier
1. Poser tous les fichiers dans un dossier, puis `bash reprise.sh` (Linux, gcc, ffmpeg, python3). Il installe tout dans /home/claude/tap, compile et refait mix.wav.
2. Essai : `python3 cine.py img /tmp 59.6` donne /tmp/0059.6.png.
3. V4 : `OMP_NUM_THREADS=1 python3 rendu.py` et, en parallele, `OMP_NUM_THREADS=1 python3 rendu.py r` (45 a 60 min), puis `ffmpeg -f concat -safe 0 -i liste.txt -c copy corps.mkv` et `bash enc.sh`.
4. V5 : il faut d'abord les segments seg/060 a 071 de la V4 (la salle). Puis `python3 cine.py a` et `python3 cine.py r` en parallele (environ 1 h), `ffmpeg -f concat -safe 0 -i l60.txt -c copy corps60.mkv`, `bash enc60.sh`.
- Changement de la tapisserie : supprimer tex.npz et les segments touches. Rendu interrompu : supprimer les .lock restants, puis relancer.
- pl.sh, pc.sh et planche.py sont des outils de controle ; planche.py attend aussi les anciens rendus (seg_v2), non fournis.

## Reglages V5 (cine.py)
Camera 60 i/s, poses 12/s, flou de mouvement x0,50, lampes x0,80, grain 0,040 (salle 0,046), vignette 0,52, aberration 1,6 (salle 2,2), nettete 0,35, contraste 0,62 (salle 0,38), saturation 1,16 (salle 1,12), bandes noires 138 px au tribunal. Secousses : force(t). Lumieres : SC et lampes(t). Poussieres : particules.

## Prochaine etape proposee
Apres l'avis de Kenny : lumieres colorees baissees d'environ un tiers (gobelins, morts trop verts), garder secousses, or et bandes noires, puis impacts sonores cales sur les secousses, sous la voix.

## Voix
Modele eleven_v4, voice_id t2969wgUwHbBoVCZNHRU, flow 0zRTJJOBOXQmfC5ZAH7T. Texte exact :

[solemn, ancient storyteller telling a legend by the fire, completely serious] Au commencement, personne ne savait où s'asseoir. [pause] On mangeait le porc debout, dans les escaliers, et l'on se battait pour une marche.
[long pause]
[grave] Il y eut douze guerres. [pause] L'une dura douze secondes. [pause] Une autre s'acheva avec trente-deux morts de moins qu'au début.
[long pause]
[reverent] Puis vint Sofiane Douzi. Dans une salle prévue pour quarante, ils étaient des centaines. On lui conseilla de fermer la porte. [pause] Il rallongea la table.
[long pause]
[proudly] Ainsi naquit la République de Porkonia. Elle repose sur trois piliers : le Porc, [pause] la Bière, [pause] et Toujours Plus. [pause] Personne n'a osé demander ce que voulait dire le troisième.
[long pause]
[warm, contemplative] Au centre du pays, Douzi City, la capitale. Plus au nord, la forteresse de Hamelot, et ses corbeaux. [pause] Dans une vallée se dresse un cube de porc salé, haut de cent vingt mètres, que les pèlerins viennent toucher en pleurant. [pause] Sous les caves de Brassefort dort un dragon, qui crache de la mousse. [pause] Et partout travaillent des gobelins, dont l'État nie l'existence.
[long pause]
[deadpan] Une terre pareille ne pouvait pas donner des gens normaux.
[long pause]
[serious] Stanley Ferret prit la mairie de Hamelot en enfermant le maire aux toilettes. [pause] Le maire y est encore.
[long pause]
Kevin Ranga bâtit une intelligence artificielle pour surveiller son curry. Lui-même ne retrouve plus sa maison.
[long pause]
John Pork emmène des touristes au sommet des montagnes. [pause] Il en ramène certains.
[long pause]
Le général Bernis Mano a cinq étoiles, cinq réacteurs, et roule à la bière.
[long pause]
Fat Bass donna un concert dans un sous-marin. Le sous-marin n'a pas supporté les basses.
[long pause]
Et quand Mickaël Jox saute, il faut attendre qu'il redescende.
[long pause]
[ominous] Retenez bien leurs visages.
[long pause]
[softly] Et puis, il y a Kenny.
[long pause]
[serious] Kenny de Saint-Fuscien, technicien informatique. Un milliard de tickets fermés par jour. Un milliard de bières. [pause] Le jour où il prend un congé, le pays s'arrête.
[long pause]
[low, ominous] Ce matin, on a frappé à sa porte.
[long pause]
[grave, slow] Il existe à Porkonia un tribunal qu'on ne dérange pas pour les petites affaires. Trois juges y siègent. [pause] Le Conseil des Trois. [pause] Le peuple, lui, dit : le Triporcat.
[long pause]
[whispers] Ils n'ont jamais convoqué quelqu'un deux fois.
[long pause]
[commanding, cold, judge delivering a summons] Kenny de Saint-Fuscien. [pause] Vous êtes convoqué.

## Musiques et bruitages (memes flow)

### mus_principale.mp3
eleven_music_v2_5 {'duration_seconds': 122, 'instrumental': True, 'lyrics_type': 'instrumental'}

Instrumental medieval epic underscore for a solemn spoken legend, played on real period instruments with a small orchestra. D minor, Dorian mode, 6/8 time. Dry, close, wooden, handmade sound with audible bow and breath. Wide dynamic range. Melodies stay simple and in the low and middle register, leaving room for a deep male narrator. No vocals, no choir words, no modern synths, no trailer braams.

Structure, one continuous piece without stopping:
0:00 to 0:13, almost nothing: a lone hurdy-gurdy drone on D, a single vielle playing a slow, bare phrase, long silences.
0:13 to 0:21, big frame drums and war horn calls rise, rough and menacing, fiddles sawing on two notes, then a sudden drop back to the drone.
0:21 to 0:42, noble and warm: the main theme enters on vielle and low recorder over plucked harp, strings join underneath, growing step by step to a proud full statement with brass and timpani at 0:36.
0:42 to 1:07, a travelling march: steady frame drum and tambourine, bagpipe and shawm trading the theme, bright and grand, getting bigger.
1:07 to 1:39, faster and mischievous: driving hurdy-gurdy riff, hand drums, stamping rhythm, nyckelharpa and shawm in short cheeky phrases, still epic, each eight bars one step higher in intensity, ending on a huge full-orchestra peak at 1:38.
1:39 to 1:53, everything falls away: solo lute playing the main theme softly, tender and a little clumsy, with a soft low recorder.
1:53 to 2:02, unease: the lute stops, a low cello and double bass tremolo swells under a single high vielle harmonic, tension climbing and climbing, never resolving, no final chord.

### mus_kenny.mp3
eleven_music_v2_5 {'duration_seconds': 26, 'instrumental': True, 'lyrics_type': 'instrumental'}

Instrumental medieval cue, D minor, very quiet and sparse, 26 seconds. 0:00 to 0:13: one solo Renaissance lute alone, close and dry, a simple tender and slightly clumsy melody, single notes, slow, small pauses, nothing else playing. 0:13 to 0:26: the lute stops on an unanswered note, a low cello and double bass tremolo creeps in under one high thin bowed vielle note, dissonant, swelling slowly louder and louder to the very last second, never resolving, no final chord, no drums, no vocals.

### mus_salle.mp3
eleven_music_v2_5 {'duration_seconds': 30, 'instrumental': True, 'lyrics_type': 'instrumental'}

Instrumental dark cathedral underscore, D minor, very slow, no rhythm, no drums, no melody at first, 30 seconds. 0:00 to 0:08: a nearly inaudible deep pipe organ pedal note on D in a huge stone hall, low double bass drone. 0:08 to 0:20: a wordless low male choir humming one long chord slowly swells in, pipe organ joins, ominous, majestic, judicial. 0:20 to 0:28: the organ and choir grow to one enormous held minor chord, full pipe organ. 0:28 to 0:30: the chord stops and only the long stone reverb remains.

### fil.mp3
eleven_text_to_sound_v3 {'duration_seconds': 6, 'prompt_influence': 0.5}

Extreme close-up foley: a needle pierces thick linen cloth and a wool thread is pulled slowly through the fabric, again and again, soft raspy thread friction, dry, quiet room, no music

### bataille.mp3
eleven_text_to_sound_v3 {'duration_seconds': 6, 'prompt_influence': 0.5}

Medieval battlefield heard from a distance: many men shouting, swords and shields clashing, horses, then it stops suddenly, no music

### corbeaux.mp3
eleven_text_to_sound_v3 {'duration_seconds': 5, 'prompt_influence': 0.5}

Desolate wind over an empty field with two or three crows cawing far away, no music

### toc.mp3
eleven_text_to_sound_v3 {'duration_seconds': 2, 'prompt_influence': 0.6}

One single heavy fist knock on a thick old wooden castle door, deep, close, one hit only

### clac.mp3
eleven_text_to_sound_v3 {'duration_seconds': 1.5, 'prompt_influence': 0.6}

A tight thick thread snaps: one sharp dry string break, close, like a cello string breaking, single event

### projo.mp3
eleven_text_to_sound_v3 {'duration_seconds': 3.5, 'prompt_influence': 0.6}

One giant stadium spotlight switching on with a heavy metallic clunk in a huge empty stone hall, long reverb tail, single event

### marteau.mp3
eleven_text_to_sound_v3 {'duration_seconds': 4, 'prompt_influence': 0.6}

One colossal wooden judge gavel strike in a cathedral, massive deep impact, very long stone echo, single hit

### banquet.mp3
eleven_text_to_sound_v3 {'duration_seconds': 12, 'prompt_influence': 0.5}

Huge medieval banquet hall, hundreds of people feasting, cheerful crowd murmur, laughter, wooden mugs clinking, benches scraping, no music, no clear words

### dragon.mp3
eleven_text_to_sound_v3 {'duration_seconds': 4, 'prompt_influence': 0.5}

Huge sleeping dragon in a cellar lets out a deep rumbling growl that turns into a wet foamy beer belch and hissing foam spray, no music

### wc.mp3
eleven_text_to_sound_v3 {'duration_seconds': 2.5, 'prompt_influence': 0.6}

Someone locked inside a small wooden toilet frantically bangs on the wooden door from the inside, muffled, comedic, no words

### chute.mp3
eleven_text_to_sound_v3 {'duration_seconds': 3, 'prompt_influence': 0.6}

Cartoonish comedic scream of a tourist sliding off a mountain, very far away, fading into the distance with mountain echo, wind

### reacteurs.mp3
eleven_text_to_sound_v3 {'duration_seconds': 4, 'prompt_influence': 0.5}

Five jet engines igniting one after another with roaring flame bursts, then a steady rumble, close

### sousmarin.mp3
eleven_text_to_sound_v3 {'duration_seconds': 4.5, 'prompt_influence': 0.5}

Inside a submarine: deep subwoofer bass throbs, the steel hull groans, rivets pop one by one and water jets burst in under pressure

### panier.mp3
eleven_text_to_sound_v3 {'duration_seconds': 1.5, 'prompt_influence': 0.6}

Powerful basketball slam dunk: rim rattles hard and the net swishes, single event, no crowd

### macon.mp3
eleven_text_to_sound_v3 {'duration_seconds': 4, 'prompt_influence': 0.6}

Stone masons at work: a hammer and chisel tapping on stone, steady rhythm, medieval construction site, outdoors
