# wizsimx -- the engine of full/ plus the extension described in ../make_srcx.py
CC      = gcc
CFLAGS  = -O3 -march=native -std=gnu11 -Wall -Wextra -Wno-unused-function -Wno-misleading-indentation -Wno-parentheses
SRC     = main.c engine.h h1.h mc.h players.h tests.h hook.h ladder.h ../shared/wizard.h

wizsimx: $(SRC) hook_default.c
	$(CC) $(CFLAGS) -o $@ main.c hook_default.c -lm

clean:
	rm -f wizsimx
