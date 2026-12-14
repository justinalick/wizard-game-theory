#!/usr/bin/env python3
"""make_srcx.py -- builds srcx/ (the extended engine) from src/ (the unmodified copy of full/) by exact string
replacements.  Every replacement must match exactly once, otherwise the script stops.  `diff -u src srcx` shows the result
(saved as srcx.diff).  The extension adds, and changes nothing else:
  * table sets: up to 4 sets of H1-form tables in one process; a player spec may end in @k (H1@2, MCI:10@2, ...);
    set 1 is tables/h1_n<n>.tbl as before, set k is loaded from the file given by --t<k> FILE;
  * play --g0 G0: play games G0 .. G0+games-1 of a seed (a game depends on the seed and its index only);
  * h1_play_x(..., forced): the H1 recorder with the card actually played supplied from outside;
  * modes poplog (rounds among any players, actions logged) and fit (H1 calibration update from such a log)
    in ladder.h.
"""
import os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, DST = os.path.join(HERE, "src"), os.path.join(HERE, "srcx")
os.makedirs(DST, exist_ok=True)
def patch(name, reps):
    s = open(os.path.join(SRC, name)).read()
    for old, new in reps:
        if s.count(old) != 1:
            sys.exit("%s: pattern occurs %d times: %r" % (name, s.count(old), old[:70]))
        s = s.replace(old, new)
    open(os.path.join(DST, name), "w").write(s)
for f in ("engine.h", "mc.h", "tests.h", "hook.h", "hook_default.c"):
    shutil.copyfile(os.path.join(SRC, f), os.path.join(DST, f))

patch("h1.h", [
 ("static Tables TB[MAXN+1];",
  "#define NSET 4                                   /* table sets: set k (1-based) for n players is TB[(k-1)*(MAXN+1)+n] */\n"
  "static Tables TB[NSET*(MAXN+1)];"),
 ("static float SIGF[MAXN+1][2][NRB][NTYPE*NAUX*NWZ][NLF];",
  "static float SIGF[NSET*(MAXN+1)][2][NRB][NTYPE*NAUX*NWZ][NLF];"),
 ("SIGF[T->n][ro][rb][(ty*NAUX+a)*NWZ+z][g]=", "SIGF[T-TB][ro][rb][(ty*NAUX+a)*NWZ+z][g]="),
 ("static int h1_play(const Tables *T,const Pub *p,int seat,wiz_set hand,Recorder *rec,CalAcc *acc){",
  "/* forced>=0: do not choose; record as if card `forced` had been chosen (replay of logged play) */\n"
  "static int h1_play_x(const Tables *T,const Pub *p,int seat,wiz_set hand,Recorder *rec,CalAcc *acc,int forced){"),
 ("const float (*SW)[NLF]=SIGF[n][1][rbu], (*SL)[NLF]=SIGF[n][0][rbu];",
  "const float (*SW)[NLF]=SIGF[T-TB][1][rbu], (*SL)[NLF]=SIGF[T-TB][0][rbu];"),
 ("    if (single) choice=lowbit(legal);\n    else {\n        H1Eval e;",
  "    if (single) choice=lowbit(legal);\n    else if (forced>=0) choice=forced;\n    else {\n        H1Eval e;"),
 ("/* ---------- calibration update: tables <- smoothed self-play frequencies ---------- */",
  "static inline int h1_play(const Tables *T,const Pub *p,int seat,wiz_set hand,Recorder *rec,CalAcc *acc){\n"
  "    return h1_play_x(T,p,seat,hand,rec,acc,-1);\n}\n\n"
  "/* ---------- calibration update: tables <- smoothed self-play frequencies ---------- */"),
])

patch("players.h", [
 ("typedef struct { int bidder, rule, player; MCParams mc; char name[48]; } PCfg;",
  "typedef struct { int bidder, rule, player; MCParams mc; char name[48]; int tset; } PCfg;   /* tset: table set, 0-based */"),
 ("    snprintf(head,sizeof head,\"%s\",spec);\n    char *q=strchr(head,':');",
  "    snprintf(head,sizeof head,\"%s\",spec);\n"
  "    { char *at=strchr(head,'@'); if (at){ c->tset=atoi(at+1)-1; *at=0; if (c->tset<0 || c->tset>=NSET) return -1; } }\n"
  "    char *q=strchr(head,':');"),
 ("static int do_bid(const PCfg *c,const Pub *p,int seat,wiz_set hand,Rng *rng){\n    const Tables *T=&TB[p->n];",
  "static int do_bid(const PCfg *c,const Pub *p,int seat,wiz_set hand,Rng *rng){\n    const Tables *T=&TB[c->tset*(MAXN+1)+p->n];"),
 ("static int do_play(const PCfg *c,const Pub *p,int seat,wiz_set hand,Rng *rng,Recorder *rec,CalAcc *acc){\n    const Tables *T=&TB[p->n];",
  "static int do_play(const PCfg *c,const Pub *p,int seat,wiz_set hand,Rng *rng,Recorder *rec,CalAcc *acc){\n    const Tables *T=&TB[c->tset*(MAXN+1)+p->n];"),
])

patch("main.c", [
 ("static const char *arg_s(int argc,char **argv,const char *key,const char *def){\n"
  "    for (int i=2;i+1<argc;i++) if (!strcmp(argv[i],key)) return argv[i+1];\n    return def;\n}\n",
  "static const char *arg_s(int argc,char **argv,const char *key,const char *def){\n"
  "    for (int i=2;i+1<argc;i++) if (!strcmp(argv[i],key)) return argv[i+1];\n    return def;\n}\n"
  "/* extension: table sets 2..NSET for n players from the files given by --t2 .. --t4 */\n"
  "static int load_extra_sets(int argc,char **argv,int n){\n"
  "    for (int k=2;k<=NSET;k++){ char key[8]; snprintf(key,sizeof key,\"--t%d\",k); const char *fn=arg_s(argc,argv,key,NULL);\n"
  "        if (!fn) continue; Tables *T=&TB[(k-1)*(MAXN+1)+n];\n"
  "        if (tables_load(T,fn) || T->n!=n){ fprintf(stderr,\"cannot load table set %d for n=%d from %s\\n\",k,n,fn); return 1; }\n"
  "        tables_finalize(T); }\n"
  "    return 0;\n}\n"
  "static int check_tset(const PCfg *c,int n){\n"
  "    if (TB[c->tset*(MAXN+1)+n].n==n) return 0;\n"
  "    fprintf(stderr,\"player %s: table set %d not loaded (use --t%d FILE)\\n\",c->name,c->tset+1,c->tset+1); return 1;\n}\n"),
 ("    ensure_tables(n);\n    if (fhum && hum_load(fhum)){ fprintf(stderr,\"cannot read %s\\n\",fhum); return 1; }\n    PCfg cfgs[MAXN], basecfg;",
  "    ensure_tables(n);\n    if (load_extra_sets(argc,argv,n)) return 1;\n    const long g0=arg_l(argc,argv,\"--g0\",0);\n"
  "    if (fhum && hum_load(fhum)){ fprintf(stderr,\"cannot read %s\\n\",fhum); return 1; }\n    PCfg cfgs[MAXN], basecfg;"),
 ("    for (int i=0;i<n;i++) if ((cfgs[i].bidder==BID_HUM) && !HUM.loaded){ fprintf(stderr,\"HUM player needs --hum file\\n\"); return 1; }\n",
  "    for (int i=0;i<n;i++) if ((cfgs[i].bidder==BID_HUM) && !HUM.loaded){ fprintf(stderr,\"HUM player needs --hum file\\n\"); return 1; }\n"
  "    for (int i=0;i<n;i++) if (check_tset(&cfgs[i],n)) return 1;\n    if (hasbase && check_tset(&basecfg,n)) return 1;\n"),
 ("    for (long g=0;g<G;g++){\n        double dP[MAXN]={0}", "    for (long g=g0;g<g0+G;g++){\n        double dP[MAXN]={0}"),
 ("int mode_test(int argc,char **argv);\n", "int mode_test(int argc,char **argv);\nint mode_poplog(int argc,char **argv);\nint mode_fit(int argc,char **argv);\n"),
 ("    if (!strcmp(argv[1],\"test\")) return mode_test(argc,argv);\n",
  "    if (!strcmp(argv[1],\"test\")) return mode_test(argc,argv);\n"
  "    if (!strcmp(argv[1],\"poplog\")) return mode_poplog(argc,argv);\n"
  "    if (!strcmp(argv[1],\"fit\")) return mode_fit(argc,argv);\n"),
 ("#include \"tests.h\"", "#include \"tests.h\"\n#include \"ladder.h\""),
])

open(os.path.join(DST, "Makefile"), "w").write(
"# wizsimx -- the engine of full/ plus the extension described in ../make_srcx.py\n"
"CC      = gcc\n"
"CFLAGS  = -O3 -march=native -std=gnu11 -Wall -Wextra -Wno-unused-function -Wno-misleading-indentation -Wno-parentheses\n"
"SRC     = main.c engine.h h1.h mc.h players.h tests.h hook.h ladder.h ../shared/wizard.h\n\n"
"wizsimx: $(SRC) hook_default.c\n\t$(CC) $(CFLAGS) -o $@ main.c hook_default.c -lm\n\nclean:\n\trm -f wizsimx\n")
print("srcx written")
