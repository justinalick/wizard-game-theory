#!/usr/bin/env python3
"""mk_width_variants.py : two edited copies of src/wz2.c for Part B item 7 (the card-set width).

Finding that makes this necessary: wz2.c does not CHOOSE a width.  mkwz2.py replaces every `uint32_t` of the original
by `cmask`, every `1u<<` by `MB1<<`, and adds `typedef uint64_t cmask;` unconditionally.  Every wz2 binary, at any deck
size, runs the same 64-bit code; above 32 cards the only new thing is that bits 32..63 of the masks are populated.

  src/wz2_w32.c   the 32-bit build: cmask = uint32_t and CTZ = __builtin_ctz (the original solver's mask arithmetic).
                  Two lines changed.  Valid for decks of at most 32 cards.
  src/wz2_hi.c    the 64-bit build with every card set moved to the HIGH bits: card c is bit c+SH, SH = 64-NC by default
                  (bits 40..63 for a 24-card deck).  This exercises the upper half of every mask operation on a deck small
                  enough for the brute force.  Changed: MB1 and ALLC carry the shift; card indices read from a mask use
                  CTZC (count trailing zeros minus SH); bit tests on masks add SH; masks passed to wizard.h's wiz_legal
                  (which works on unshifted sets) are shifted back; the nibble lookup of the mask-based leaf shifts back.
                  Nothing else is touched.
  src/wz2_hi_trunc.c  negative control: wz2_hi.c with one card set truncated to 32 bits in leaf_eval; its numbers must differ.
Every replacement is exact text with an asserted occurrence count."""
import os
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'src', 'wz2.c')).read()

def rep(s, a, b, n):
    assert s.count(a) == n, (s.count(a), n, a)
    return s.replace(a, b)

# ---- 32-bit variant
s = src
s = rep(s, 'typedef uint64_t cmask;', 'typedef uint32_t cmask;   /* REFEREE: 32-bit card sets */', 1)
s = rep(s, '#define CTZ(x) __builtin_ctzll(x)', '#define CTZ(x) __builtin_ctz(x)   /* REFEREE: 32-bit */', 1)
open(os.path.join(here, 'src', 'wz2_w32.c'), 'w').write(s)

# ---- high-bit variant
s = src
s = rep(s, '#define MB1 ((cmask)1)',
        '#ifndef SH\n#define SH (64-WIZ_NC)   /* REFEREE: card c is bit c+SH */\n#endif\n#define MB1 (((cmask)1)<<SH)\n#define CTZC(x) (__builtin_ctzll(x)-SH)', 1)
s = rep(s, '#define ALLC ((cmask)((1ull<<NC)-1))', '#define ALLC (((cmask)((1ull<<NC)-1))<<SH)', 1)
s = rep(s, 'int x=CTZ(mx)', 'int x=CTZC(mx)', 3)
s = rep(s, 'int y=CTZ(my)', 'int y=CTZC(my)', 1)
s = rep(s, 'A+=qj[CTZ(m)]', 'A+=qj[CTZC(m)]', 1)
s = rep(s, 'for(cmask m=live;m;m&=m-1){ int c=CTZ(m);', 'for(cmask m=live;m;m&=m-1){ int c=CTZC(m);', 2)
s = rep(s, 'int o=CTZ(m2)', 'int o=CTZC(m2)', 2)
s = rep(s, 'if((pm>>i)&1){ int j=i; while(j<NC && ((pm>>j)&1)) j++;', 'if((pm>>(i+SH))&1){ int j=i; while(j<NC && ((pm>>(j+SH))&1)) j++;', 1)
s = rep(s, 'if((live>>c)&1){ qj[c]=q[j][c]', 'if((live>>(c+SH))&1){ qj[c]=q[j][c]', 1)
s = rep(s, 'qj[c]=((live>>c)&1)?q[j][c]:0;', 'qj[c]=((live>>(c+SH))&1)?q[j][c]:0;', 1)
s = rep(s, 's+=tab[n][(m>>(4*n))&15];', 's+=tab[n][((m>>SH)>>(4*n))&15];', 1)
s = rep(s, 'wiz_legal(HM[hh],t.led)', 'wiz_legal(HM[hh]>>SH,t.led)', 1)
s = rep(s, 'wiz_legal(HM[h],t.led)', 'wiz_legal(HM[h]>>SH,t.led)', 3)
s = rep(s, 'wiz_legal(HM[h[p]],t.led)', 'wiz_legal(HM[h[p]]>>SH,t.led)', 1)
# no other CTZ on a card mask and no other wiz_legal call may remain
import re
left = [m.group(0) for m in re.finditer(r'CTZ\([a-z0-9]+\)', s)]
assert sorted(left) == ['CTZ(legal)', 'CTZ(m)', 'CTZ(x)'], left      # the #define itself, an int action mask, an int nibble index
assert s.count('wiz_legal(') == 5 and s.count('>>SH,t.led)') == 5
open(os.path.join(here, 'src', 'wz2_hi.c'), 'w').write(s)
# ---- negative control for the high-bit test: the high-bit source with ONE deliberate 32-bit truncation of a card set
t = rep(s, '    int pos=(i-leader+NP)%NP; cmask live=ALLC&~pub;',
        '    int pos=(i-leader+NP)%NP; cmask live=(uint32_t)(ALLC&~pub);   /* REFEREE NEGATIVE CONTROL: truncated to 32 bits */', 1)
open(os.path.join(here, 'src', 'wz2_hi_trunc.c'), 'w').write(t)
print("src/wz2_w32.c, src/wz2_hi.c and src/wz2_hi_trunc.c written")
