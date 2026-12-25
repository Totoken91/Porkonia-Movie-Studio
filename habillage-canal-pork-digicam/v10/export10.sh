set -eu
for i in $(seq -w 0 479); do test -s "v10/$i.png"; done
ffmpeg -nostdin -v error -y -framerate 50 -i v10/%03d.png -i Canal-Pork-V10-Mix.wav -vf 'scale=out_color_matrix=bt709,format=yuv420p' -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:v libx264 -preset fast -crf 15 -c:a aac -b:a 256k -movflags +faststart -metadata title="Canal Pork 2004 • V10 • Le Matin" Canal-Pork-V10.mp4
ffmpeg -nostdin -v error -y -i Canal-Pork-V10.mp4 -i Canal-Pork-V10-Mix.wav -map 0:v -map 1:a -vf 'fps=25,scale=768:576:flags=lanczos' -c:v libx264 -profile:v baseline -level 3.1 -crf 19 -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 192k Canal-Pork-V10-Mobile.mp4
