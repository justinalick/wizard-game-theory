#!/bin/sh
# builds every binary used in this directory (run from ext/mini)
set -e
CF="-O3 -march=native -std=gnu11 -Wall -Wextra -Wno-misleading-indentation -Wno-unused-parameter"
M9="-DWIZ_NS=3 -DWIZ_NR=2 -DWIZ_NW=2 -DWIZ_NJ=1"
M12="-DWIZ_NS=3 -DWIZ_NR=3 -DWIZ_NW=2 -DWIZ_NJ=1"
M15="-DWIZ_NS=3 -DWIZ_NR=4 -DWIZ_NW=2 -DWIZ_NJ=1"
W11="-DWIZ_NS=3 -DWIZ_NR=3 -DWIZ_NW=1 -DWIZ_NJ=1"
mkdir -p bin out
for r in 1 2 3; do gcc $CF $M9 -DR=$r mz.c -o bin/m9r$r -lm; done
for r in 1 2 3 4; do gcc $CF $M12 -DR=$r mz.c -o bin/m12r$r -lm; done
for r in 1 2; do gcc $CF $W11 -DR=$r mz.c -o bin/w11r$r -lm; done
D10="-DWIZ_NS=2 -DWIZ_NR=4 -DWIZ_NW=1 -DWIZ_NJ=1"
for r in 1 2 3; do gcc $CF $D10 -DR=$r mz.c -o bin/d10r$r -lm; done
gcc $CF $D10 -DR=2 naive.c -o bin/naive_d10r2 -lm
gcc $CF $M15 -DR=1 mz.c -o bin/m15r1 -lm
gcc $CF $M15 -DR=2 mz.c -o bin/m15r2 -lm
if [ -f naive.c ]; then
  for r in 1 2 3; do gcc $CF $M9 -DR=$r naive.c -o bin/naive_m9r$r -lm; done
  gcc $CF $M12 -DR=1 naive.c -o bin/naive_m12r1 -lm
  gcc $CF $M12 -DR=2 naive.c -o bin/naive_m12r2 -lm
  gcc $CF $W11 -DR=2 naive.c -o bin/naive_w11r2 -lm
fi
