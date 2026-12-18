set -eu
opts="-O3 -march=native -ffast-math -fopenmp"
g++ $opts "$(dirname "$0")/cloud7.cpp" -o bake7
g++ $opts -fPIC -shared "$(dirname "$0")/cloud7.cpp" -o cloud7.so
./bake7 > mist7.bin
