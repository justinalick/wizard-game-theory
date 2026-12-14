#!/bin/sh
# Convergence diagnostics of the play table in `fit` (built as a separate binary so that running jobs are not disturbed)
cd "$(dirname "$0")/srcx" || exit 1
gcc -O3 -march=native -std=gnu11 -Wall -Wextra -Wno-unused-function -Wno-misleading-indentation -Wno-parentheses -o wizsimx_d main.c hook_default.c -lm || exit 1
G=../gen2; D=../gen2/diag; mkdir -p $D
./wizsimx_d fit --n 4 --log $G/pop_MCI10.bin --init tables/h1_n4.tbl --prior tables/h1_n4.tbl --iters 12 --out $D/h2_d1.tbl > $D/fit_h2_damp1.log 2>&1
./wizsimx_d fit --n 4 --log $G/pop_MCI10.bin --init tables/h1_n4.tbl --prior tables/h1_n4.tbl --iters 13 --out $D/h2_d1_13.tbl > /dev/null 2>&1
./wizsimx_d fit --n 4 --log $G/pop_MCI10.bin --init tables/h1_n4.tbl --prior tables/h1_n4.tbl --iters 30 --damp 0.5 --out $D/h2_d05.tbl > $D/fit_h2_damp05.log 2>&1
./wizsimx_d fit --n 4 --log $G/pop_H1.bin --init tables/h1_n4.tbl --prior tables/h1_n4.tbl --iters 12 --out $D/c_d1.tbl > $D/fit_c_damp1.log 2>&1
cmp $D/h2_d1.tbl $G/h2_n4.tbl && echo "diag binary reproduces gen2/h2_n4.tbl (12 iterations, damp 1)"
