C="-c:v libx264 -preset medium -b:v 11500k -maxrate 22000k -bufsize 30000k -profile:v high -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
ffmpeg -v error -y -i corps60.mkv -t 143.54 $C -pass 1 -passlogfile p60 -an -f null /dev/null
ffmpeg -v error -y -i corps60.mkv -i mix.wav -t 143.54 -map 0:v -map 1:a $C -pass 2 -passlogfile p60 -c:a aac -b:a 256k -movflags +faststart /home/claude/envoi/intro-porkonia-kenny-v5-cinema.mp4
echo fini
