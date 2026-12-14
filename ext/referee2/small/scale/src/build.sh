#!/bin/sh
# build.sh NAME NS NR NW NJ  -> bin/NAME (modified solver wz2.c) ; hand size 2, three players
cd "$(dirname "$0")"; mkdir -p bin
gcc -O3 -march=native -Wall -Wextra -Wno-misleading-indentation -Wno-unused-function -Wno-maybe-uninitialized -I. -DWIZ_NS=$2 -DWIZ_NR=$3 -DWIZ_NW=$4 -DWIZ_NJ=$5 -DNP=3 -DR=2 wz2.c -o bin/$1.new -lm && mv bin/$1.new bin/$1
