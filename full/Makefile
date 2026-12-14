# wizsim -- full-deck Wizard simulator.  `make` builds it;  `make HOOK=my_hook.c` links another bidder hook.
CC      = gcc
CFLAGS  = -O3 -march=native -std=gnu11 -Wall -Wextra -Wno-unused-function -Wno-misleading-indentation -Wno-parentheses
HOOK   ?= hook_default.c
SRC     = main.c engine.h h1.h mc.h players.h tests.h hook.h ../shared/wizard.h

wizsim: $(SRC) $(HOOK)
	$(CC) $(CFLAGS) -o $@ main.c $(HOOK) -lm

wizsim_hookdemo: $(SRC) hook_example.c
	$(CC) $(CFLAGS) -o $@ main.c hook_example.c -lm

clean:
	rm -f wizsim wizsim_hookdemo
