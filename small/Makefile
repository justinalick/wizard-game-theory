# Reduced-deck Wizard solver builds.  Usage: make all
CC=gcc
CFLAGS=-O3 -march=native -Wall -Wextra -Wno-misleading-indentation -I../shared
W11=-DWIZ_NS=3 -DWIZ_NR=3 -DWIZ_NW=1 -DWIZ_NJ=1
W16=-DWIZ_NS=3 -DWIZ_NR=4 -DWIZ_NW=2 -DWIZ_NJ=2
W10=-DWIZ_NS=2 -DWIZ_NR=3 -DWIZ_NW=2 -DWIZ_NJ=2
T5=-DWIZ_NS=1 -DWIZ_NR=3 -DWIZ_NW=1 -DWIZ_NJ=1
W20=-DWIZ_NS=4 -DWIZ_NR=4 -DWIZ_NW=2 -DWIZ_NJ=2
BINS=bin/w11r1 bin/w11r2 bin/w16r1 bin/w16r2 bin/w10r2 bin/w11r1_zs bin/w11r2_zs bin/t5r1 bin/naive_w11r1 bin/naive_w11r2 bin/naive_w10r2 bin/naive_w16r2 bin/naive_t5r1 bin/naive_w16r1 bin/w20r2
all: $(BINS)
bin/w11r1: wz.c ; @mkdir -p bin; $(CC) $(CFLAGS) $(W11) -DNP=3 -DR=1 wz.c -o $@ -lm
bin/w11r2: wz.c ; @mkdir -p bin; $(CC) $(CFLAGS) $(W11) -DNP=3 -DR=2 wz.c -o $@ -lm
bin/w16r1: wz.c ; @mkdir -p bin; $(CC) $(CFLAGS) $(W16) -DNP=3 -DR=1 wz.c -o $@ -lm
bin/w16r2: wz.c ; @mkdir -p bin; $(CC) $(CFLAGS) $(W16) -DNP=3 -DR=2 wz.c -o $@ -lm
bin/w10r2: wz.c ; @mkdir -p bin; $(CC) $(CFLAGS) $(W10) -DNP=3 -DR=2 wz.c -o $@ -lm
bin/t5r1:  wz.c ; @mkdir -p bin; $(CC) $(CFLAGS) $(T5)  -DNP=3 -DR=1 wz.c -o $@ -lm
bin/w20r2: wz.c ; @mkdir -p bin; $(CC) $(CFLAGS) $(W20) -DNP=3 -DR=2 wz.c -o $@ -lm
bin/w11r1_zs: wz.c ; @mkdir -p bin; $(CC) $(CFLAGS) $(W11) -DNP=2 -DR=1 -DZS=1 wz.c -o $@ -lm
bin/w11r2_zs: wz.c ; @mkdir -p bin; $(CC) $(CFLAGS) $(W11) -DNP=2 -DR=2 -DZS=1 wz.c -o $@ -lm
bin/naive_w11r1: naive.c ; @mkdir -p bin; $(CC) $(CFLAGS) $(W11) -DR=1 naive.c -o $@ -lm
bin/naive_w11r2: naive.c ; @mkdir -p bin; $(CC) $(CFLAGS) $(W11) -DR=2 naive.c -o $@ -lm
bin/naive_w10r2: naive.c ; @mkdir -p bin; $(CC) $(CFLAGS) $(W10) -DR=2 naive.c -o $@ -lm
bin/naive_w16r2: naive.c ; @mkdir -p bin; $(CC) $(CFLAGS) $(W16) -DR=2 naive.c -o $@ -lm
bin/naive_w16r1: naive.c ; @mkdir -p bin; $(CC) $(CFLAGS) $(W16) -DR=1 naive.c -o $@ -lm
bin/naive_t5r1:  naive.c ; @mkdir -p bin; $(CC) $(CFLAGS) $(T5)  -DR=1 naive.c -o $@ -lm
clean: ; rm -rf bin
