# finit chaque plan des que toutes ses images sont la, et fait une planche de controle c/<plan>.jpg
cd /home/user/work/trailer/film; mkdir -p s c; for n in boule salle sel oeil route tunnel sommet tempete ecran dessus jambons repas ble eclate coupe gobelin orbite pack; do
 [ -f s/$n.mp4 ] && continue; L=$(python3 -c "from image import LON;print(LON['$n'])"); [ $(ls x/$n/ 2>/dev/null | grep -c '[0-9]\.exr$') -ge $L ] || continue
 nice -n 5 python3 image.py $n && ffmpeg -v error -y -i s/$n.mp4 -vf "select='not(mod(n,$((L/8))))',scale=480:-1,tile=4x2" -frames:v 1 -q:v 3 c/$n.jpg; done
