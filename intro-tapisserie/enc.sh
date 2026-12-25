set -e
VF="eq=gamma=1.13:enable='between(t,125.945,132.885)+between(t,136.31,140.1)',tpad=stop_mode=add:stop_duration=1.3:color=black,format=yuv420p"
C="-c:v libx264 -preset medium -b:v 9000k -maxrate 18000k -bufsize 24000k -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
ffmpeg -v error -y -i corps.mkv -vf "$VF" -t 143.54 $C -pass 1 -an -f null /dev/null
ffmpeg -v error -y -i corps.mkv -i mix.wav -vf "$VF" -t 143.54 -map 0:v -map 1:a $C -pass 2 -c:a aac -b:a 256k -movflags +faststart /home/claude/envoi/intro-porkonia-kenny-v4.mp4
echo fini
