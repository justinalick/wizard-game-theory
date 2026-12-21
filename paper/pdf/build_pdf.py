#!/usr/bin/env python3
"""Typeset the paper (Markdown export of the document, main tab and appendix) as an academic PDF.

Pipeline: Markdown -> (math and table preparation) -> pandoc -> LaTeX -> pdflatex.
The document is the source of truth for the words; this script only changes typography:
plain-text mathematics becomes typeset mathematics, the two charts become vector figures,
and tables get column widths.
"""
import re, subprocess, os, sys, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
def find(name):
    """paper.md and appendix.md sit one directory up (in the bundle) or in ../paper (in the working tree)."""
    for d in (os.path.join(HERE, ".."), os.path.join(HERE, "..", "paper")):
        f = os.path.join(d, name)
        if os.path.exists(f):
            return os.path.abspath(f)
    sys.exit(f"cannot find {name}")
PAPER = find("paper.md")
APPX = find("appendix.md")
OUT = os.path.join(HERE, "build")
os.makedirs(OUT, exist_ok=True)

paper = open(PAPER, encoding="utf-8").read()
appx = open(APPX, encoding="utf-8").read()

# ------------------------------------------------------------------ front matter
lines = paper.split("\n")
assert lines[0].startswith("# "), lines[0]
TITLE = lines[0][2:].strip()
byline = lines[2].strip()
m = re.match(r"^(\w+ \d+, \d{4}) · @?(.+)$", byline)
assert m, byline
AUTHOR = m.group(2).strip()
DATE = "December 14, 2026 (first version December 13, 2026)"
assert m.group(1) == "Dec 14, 2026", m.group(1)
i_abs = next(i for i, l in enumerate(lines) if l.startswith("**Abstract.** "))
ABSTRACT = lines[i_abs][len("**Abstract.** "):]
i_body = next(i for i, l in enumerate(lines) if l.startswith("## 1. "))
body = "\n".join(lines[i_body:])

alines = appx.split("\n")
assert alines[0].startswith("# Appendix"), alines[0]
i_a = next(i for i, l in enumerate(alines) if l.startswith("## A. "))
abody = "\n".join(alines[i_a:])

# ------------------------------------------------------------------ mathematics written as plain text in the document
EXACT = [
 # Section 2
 (r"who bids b and takes x tricks is", r"who bids $b$ and takes $x$ tricks is"),
 (r"Fix n and r. Chance", r"Fix $n$ and $r$. Chance"),
 (r"by the dealer, n public bids, and r tricks of n plays", r"by the dealer, $n$ public bids, and $r$ tricks of $n$ plays"),
 (r"Bids are b\_1, ..., b\_n in seat order and x\_i is the number of tricks seat i takes, so the x\_i sum to r. The *bid surplus* is D = b\_1 + ... + b\_n − r. A table is overbid when D > 0, underbid when D < 0 and even when D = 0.",
  r"Bids are $b_1, \dots, b_n$ in seat order and $x_i$ is the number of tricks seat $i$ takes, so the $x_i$ sum to $r$. The *bid surplus* is $D = b_1 + \dots + b_n - r$. A table is overbid when $D > 0$, underbid when $D < 0$ and even when $D = 0$."),
 (r"in round r is 60! / ((r!)^n (60 − nr − 1)!) while a card is turned up, and 60! / (r!)^n in the last round",
  r"in round $r$ is $60! \,/\, \bigl((r!)^n\,(60 - nr - 1)!\bigr)$ while a card is turned up, and $60! \,/\, (r!)^n$ in the last round"),
 (r"up to (r+1)^n bid sequences and up to (r!)^n lines of play", r"up to $(r+1)^n$ bid sequences and up to $(r!)^n$ lines of play"),
 (r"60/n rounds (20, 15, 12, 10); round r deals r cards", r"$60/n$ rounds (20, 15, 12, 10); round $r$ deals $r$ cards"),
 (r"seat n is the dealer and bids last", r"seat $n$ is the dealer and bids last"),
 (r"A bid is an integer from 0 to r.", r"A bid is an integer from 0 to $r$."),
 (r"a selection of the 60/n deals", r"a selection of the $60/n$ deals"),
 # Section 3
 (r"max^n (Luckhardt", r"max$^n$ (Luckhardt"),
 # Section 4.1
 (r"a penalty for distance: s(b, x) = (20 + 10b) · 1{x = b} − 10 |x − b|.", "a penalty for distance:\n$$s(b, x) = (20 + 10b)\\cdot \\mathbf{1}\\{x = b\\} - 10\\,|x - b| .$$"),
 (r"Let X be a player's trick count, with p\_k = P(X = k) and F(k) = P(X ≤ k). Then",
  r"Let $X$ be a player's trick count, with $p_k = P(X = k)$ and $F(k) = P(X \le k)$. Then"),
 (r"Raising the bid from b to b + 1 pays exactly when Δ(b) > 0. EV(b) need not be single-peaked, so the best bid is the one with the highest EV over all b, not the first b at which Δ(b) turns negative. For p = (0.45, 0.05, 0.50), EV is",
  r"Raising the bid from $b$ to $b + 1$ pays exactly when $\Delta(b) > 0$. $\mathrm{EV}(b)$ need not be single-peaked, so the best bid is the one with the highest EV over all $b$, not the first $b$ at which $\Delta(b)$ turns negative. For $p = (0.45, 0.05, 0.50)$, EV is"),
 (r"*Proof.* E|X − (b+1)| − E|X − b| = P(X ≤ b) − P(X > b) = 2F(b) − 1. Substitute.",
  r"*Proof.* $\mathbb{E}|X - (b+1)| - \mathbb{E}|X - b| = P(X \le b) - P(X > b) = 2F(b) - 1$. Substitute."),
 (r"With k certain tricks and one doubtful card that wins with probability q, count the doubtful card exactly when q > (3 + k) / (7 + 2k). The threshold is 3/7 = 42.9% for k = 0, then",
  r"With $k$ certain tricks and one doubtful card that wins with probability $q$, count the doubtful card exactly when $q > (3 + k) / (7 + 2k)$. The threshold is $3/7 = 42.9\%$ for $k = 0$, then"),
 (r"(p\_{b+1} ≥ p\_b) and at most half of the distribution lies at or below b (F(b) ≤ 1/2), then Δ(b) ≥ 10 p\_b + 10(1 − 2F(b)) ≥ 0 and",
  r"($p_{b+1} \ge p_b$) and at most half of the distribution lies at or below $b$ ($F(b) \le 1/2$), then $\Delta(b) \ge 10\,p_b + 10\,(1 - 2F(b)) \ge 0$ and"),
 (r"for p = (0.2, 0.2, 0.3, 0.3) the counts", r"for $p = (0.2, 0.2, 0.3, 0.3)$ the counts"),
 (r"EV(b) = (30 + 10b) h\_b − 10, where h\_b is the probability of making bid b. A bid of b + 1 beats b when h\_{b+1} / h\_b > (3 + b) / (4 + b): 0.75",
  r"$\mathrm{EV}(b) = (30 + 10b)\,h_b - 10$, where $h_b$ is the probability of making bid $b$. A bid of $b + 1$ beats $b$ when $h_{b+1} / h_b > (3 + b) / (4 + b)$: 0.75"),
 (r"The break-even hit rate of a bid is 1 / (3 + b).", r"The break-even hit rate of a bid is $1 / (3 + b)$."),
 (r"The distribution of X depends on the bid", r"The distribution of $X$ depends on the bid"),
 (r"Since playing for b + 1 is at least as good for that target as any other line, Δ(b) computed under the b-targeted distribution",
  r"Since playing for $b + 1$ is at least as good for that target as any other line, $\Delta(b)$ computed under the $b$-targeted distribution"),
 # Section 4.2
 (r"The value V(p) = max\_b Σ\_k p\_k s(b, k) is convex and piecewise linear in the trick distribution p.",
  r"The value $V(p) = \max_b \sum_k p_k\, s(b, k)$ is convex and piecewise linear in the trick distribution $p$."),
 (r"*Proof.* V is a maximum of functions linear in p.", r"*Proof.* $V$ is a maximum of functions linear in $p$."),
 # Section 4.3
 (r"Let D be the bid surplus. Then Σ\_i |x\_i − b\_i| ≥ |D|. If D ≠ 0 at least one player misses his bid. The total score of the table is at most 20n + 10r, with equality exactly when every player makes his bid, which requires D = 0.",
  r"Let $D$ be the bid surplus. Then $\sum_i |x_i - b_i| \ge |D|$. If $D \ne 0$ at least one player misses his bid. The total score of the table is at most $20n + 10r$, with equality exactly when every player makes his bid, which requires $D = 0$."),
 (r"*Proof.* The x\_i sum to r, so Σ (x\_i − b\_i) = −D, and the triangle inequality gives the first claim. Each player who makes his bid scores 20 + 10 x\_i and each",
  r"*Proof.* The $x_i$ sum to $r$, so $\sum_i (x_i - b_i) = -D$, and the triangle inequality gives the first claim. Each player who makes his bid scores $20 + 10\,x_i$ and each"),
 # Section 4.4
 (r"names the suit that maximizes E\[V(q)\], where q is his posterior", r"names the suit that maximizes $\mathbb{E}[V(q)]$, where $q$ is his posterior"),
 (r"The dealer's value is the expectation of V at his posterior, so he ranks suits by E\[V(q)\].",
  r"The dealer's value is the expectation of $V$ at his posterior, so he ranks suits by $\mathbb{E}[V(q)]$."),
 # Section 4.6
 (r"Suppose the gain g that a player needs", r"Suppose the gain $g$ that a player needs"),
 (r"A bid of b then wins with probability P(X = b, 20 + 10b > g) + P(X ≠ b, −10 |X − b| > g). If g ≥ 0 the second term vanishes: he wins only by making his bid exactly with 20 + 10b > g, so his best bid is the one with the highest hit probability among bids b > (g − 20) / 10. If g < 0 he also wins after missing by fewer than |g| / 10 tricks.",
  r"A bid of $b$ then wins with probability $P(X = b,\ 20 + 10b > g) + P(X \ne b,\ -10\,|X - b| > g)$. If $g \ge 0$ the second term vanishes: he wins only by making his bid exactly with $20 + 10b > g$, so his best bid is the one with the highest hit probability among bids $b > (g - 20) / 10$. If $g < 0$ he also wins after missing by fewer than $|g| / 10$ tricks."),
 (r"a made bid scores 20 + 10b.", r"a made bid scores $20 + 10b$."),
 (r"In a real final round g is not known", r"In a real final round $g$ is not known"),
 # Section 5
 (r"exactly one fixed point for each n, under", r"exactly one fixed point for each $n$, under"),
 (r"every statistic for all n within", r"every statistic for all $n$ within"),
 (r"Let H be the number of unseen cards", r"Let $H$ be the number of unseen cards"),
 (r"Those H cards and the four Wizards beat you, and the other players hold n − 1 of the 58 unseen cards",
  r"Those $H$ cards and the four Wizards beat you, and the other players hold $n - 1$ of the 58 unseen cards"),
 # Section 5.3, Proposition 7
 (r"every suit is named by at least n of the dealer's possible cards", r"every suit is named by at least $n$ of the dealer's possible cards"),
 # Section 7
 (r"tried in 4K sampled deals", r"tried in $4K$ sampled deals"),
 (r"tried in K sampled deals", r"tried in $K$ sampled deals"),
 (r"Doubling K from 5 to 10", r"Doubling $K$ from 5 to 10"),
 (r"uniform on 0 to r", r"uniform on 0 to $r$"),
 # Section 12, wording for a single file
 (r"Supporting tables are in Appendix:", r"Supporting tables are in the appendix:"),
]
EXACT_APPX = [
 (r"write x for the dealer's naming rule", r"write $x$ for the dealer's naming rule"),
 (r"Fix the bids of the seats before seat i. For seat i holding a given card after given earlier bids, let N be the number of ordered deals consistent with what he knows, each weighted by the entry of x for the dealer's card, and W the weighted number of those in which he wins the trick. Both are linear in x, and bidding one is strictly better exactly when 7W − 3N > 0.",
  r"Fix the bids of the seats before seat $i$. For seat $i$ holding a given card after given earlier bids, let $N$ be the number of ordered deals consistent with what he knows, each weighted by the entry of $x$ for the dealer's card, and $W$ the weighted number of those in which he wins the trick. Both are linear in $x$, and bidding one is strictly better exactly when $7W - 3N > 0$."),
 (r"are best responses at two rules x and y, each with at least n positive entries.", r"are best responses at two rules $x$ and $y$, each with at least $n$ positive entries."),
 (r"They hold strictly at x and at y, so", r"They hold strictly at $x$ and at $y$, so"),
 (r"If the seats before i bid the same way along the whole segment, seat i's linear forms", r"If the seats before $i$ bid the same way along the whole segment, seat $i$'s linear forms"),
 (r"With at least n positive entries, an information set", r"With at least $n$ positive entries, an information set"),
]
EXACT_BOTH = [
 (r'"Top k" counts your own card: at most k − 1 trumps', r'"Top $k$" counts your own card: at most $k - 1$ trumps'),
]
REGEX = [
 (r"(\d(?:\.\d+)?) × 10\^(-?\d+)", r"$\1 \\times 10^{\2}$"),
 (r"\(r = (\d+)\)", r"($r = \1$)"),
 (r"\bK = (\d+)", r"$K = \1$"),
 (r"\bn = (\d)\b", r"$n = \1$"),
]

def apply_math(text, name, exact):
    for old, new in exact:
        c = text.count(old)
        if c < 1:
            sys.exit(f"[{name}] replacement source not found: {old[:70]!r}")
        text = text.replace(old, new)
    for pat, rep in REGEX:
        text = re.sub(pat, rep, text)
    return text

body = apply_math(body, "paper", EXACT + EXACT_BOTH)
abody = apply_math(abody, "appendix", EXACT_APPX + EXACT_BOTH)
ABSTRACT = apply_math(ABSTRACT, "abstract", [])

# ------------------------------------------------------------------ display formulas (latex blocks of the document)
DISPLAY = {
 r"s(b,x)=\begin{cases}": r"s(b,x)=\begin{cases}20+10\,b & \text{if } x=b,\\[2pt] -10\,|x-b| & \text{if } x\neq b.\end{cases}",
 r"\mathrm{EV}(b)=(20+10b)": r"\begin{aligned}\mathrm{EV}(b)&=(20+10b)\,p_b-10\,\mathbb{E}|X-b|,\\[3pt] \Delta(b)&=\mathrm{EV}(b+1)-\mathrm{EV}(b)=(30+10b)\,p_{b+1}-(20+10b)\,p_b+10\,\bigl(1-2F(b)\bigr).\end{aligned}",
 r"V(q)=\max\{": r"V(q)=\max\{\,20-30q,\;40q-10\,\},\qquad V(0)=20,\quad V(1)=30,\quad \min_q V(q)=V(3/7)=50/7\approx 7.1 .",
 r"\binom{54-H}{n-1}": r"\binom{54-H}{n-1}\bigg/\binom{58}{n-1}>\frac{3}{7},\qquad\text{that is}\qquad H\le 10,\ 6,\ 4\quad\text{for}\quad n=4,\ 5,\ 6 ,",
}
def display_math(text):
    blocks = re.findall(r"\n\n```latex\n(.*?)\n```\n\n", text, flags=re.S)
    assert len(blocks) == 4, len(blocks)
    used = set()
    def rep(mo):
        src = mo.group(1)
        key = next((k for k in DISPLAY if src.strip().startswith(k)), None)
        assert key, src[:60]
        used.add(key)
        # the formula belongs to the sentence before it; a following line that starts in lower case continues it
        return "\n$$" + DISPLAY[key] + "$$\n" + ("" if mo.group(2)[:1].islower() else "\n") + mo.group(2)
    text = re.sub(r"\n\n```latex\n(.*?)\n```\n\n(.)", rep, text, flags=re.S)
    assert len(used) == 4
    return text
body = display_math(body)

# ------------------------------------------------------------------ the two charts
FIG = {
 "Exact enumeration of all deals": ("fig1_round1.pdf", "round1",
   r"Four players, round 1: a trump clears the 3/7 line from the 4 up, a side-suit card never. Probability of winning the trick by rank of the card held. Exact enumeration of all deals; suited card turned up, averaged over the rank of the turned-up card."),
 "Heuristic self-play, 100,000 games": ("fig2_cards.pdf", "cards",
   r"Four players: a side-suit Ace gains value as hands grow, a middling trump loses it. Share of cards of each kind that win the trick they are played in. Heuristic self-play, 100,000 games; hand sizes 1 to 14 (the last round has no trump)."),
}
def figures(text):
    n = 0
    out = []
    for l in text.split("\n"):
        if l.startswith("&#91;embedded content:") or re.match(r"^\*\*Figure \d\.\*\* ", l):
            key = next(k for k in FIG if k in l)
            f, lab, cap = FIG[key]
            out.append("\\begin{figure}[htbp]\n\\centering\n\\includegraphics[width=\\textwidth]{%s}\n\\caption{%s}\\label{fig:%s}\n\\end{figure}" % (f, cap, lab))
            n += 1
        else:
            out.append(l)
    assert n == 2, n
    return "\n".join(out)
body = figures(body)
def nb_slashes(text):
    # keep value triples (1 / 2 / 3) and intervals (0.53 ± 0.22) on one line; leave math segments alone
    parts = re.split(r"(\$\$.*?\$\$|\$[^$\n]*\$)", text, flags=re.S)
    for i in range(0, len(parts), 2):
        t = re.sub(r"(?<=[\d%]) / (?=[\d−+])", "\u00a0/\u00a0", parts[i])
        parts[i] = re.sub(r"(?<=\d) ± (?=\d)", "\u00a0±\u00a0", t)
    return "".join(parts)
body = nb_slashes(body); abody = nb_slashes(abody)
assert "embedded content" not in body and "embedded content" not in abody
assert "**Figure " not in body and "**Figure " not in abody

# ------------------------------------------------------------------ tables: relative column widths for pandoc
def plain(cell):
    c = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", cell)
    c = re.sub(r"\$[^$]*\$", lambda m: "x" * max(3, int(len(m.group(0)) * 0.55)), c)
    return c.replace("**", "").replace("\\_", "_").strip()
WIDE_TOTAL = 6000           # pandoc is run with --columns=5000: a separator longer than that asks for proportional columns
def fix_tables(text):
    """Give every pipe table column widths, and ask LaTeX to keep a table together with the paragraph (and heading)
    that introduces it: short tables whole, long ones with their first rows."""
    L = text.split("\n"); out = []; i = 0; ntab = 0
    while i < len(L):
        if L[i].startswith("|") and i + 1 < len(L) and re.match(r"^\|( ?:?-+:? ?\|)+$", L[i + 1]):
            j = i
            while j < len(L) and L[j].startswith("|"): j += 1
            rows = [[plain(c) for c in r.strip().strip("|").split("|")] for r in L[i:j]]
            ncol = len(rows[0]); ntab += 1
            head, data = rows[0], rows[2:]
            assert all(len(r) == ncol for r in data), (L[i], [len(r) for r in data])
            hlen = [len(h) for h in head]
            bmax = [max((len(r[c]) for r in data), default=0) for c in range(ncol)]
            wmax = [max(max((len(w) for w in r[c].split(" ")), default=1) for r in [head] + data) for c in range(ncol)]
            natural = [max(hlen[c], bmax[c]) for c in range(ncol)]
            if sum(natural) + 2.4 * ncol <= 88:
                sep = "|" + "|".join("---" for _ in range(ncol)) + "|"      # every cell on one line
                tlines = len(data) + 1
            else:
                budget = 96.0 - 2.4 * ncol
                hword = [max((len(x) for x in h.split(" ")), default=1) for h in head]
                textcol = [c for c in range(ncol) if bmax[c] > 16]
                def allocate(level):
                    # level 0: short headers on one line, long ones on two or three; level 1: every header may wrap further
                    if level == 0:
                        hneed = [h if h <= 16 else (-(-h // 2) if h <= 36 else -(-h // 3)) for h in hlen]
                    else:
                        hneed = [max(hword[c], -(-hlen[c] // (2 if hlen[c] <= 16 else 3))) for c in range(ncol)]
                    need = [max(wmax[c], min(bmax[c], 16), hneed[c]) for c in range(ncol)]
                    w = [float(n) + 1.0 for n in need]
                    rest = budget - sum(w[c] for c in range(ncol) if c not in textcol)
                    if textcol:
                        wt = [bmax[c] ** 0.6 for c in textcol]
                        for c, t in zip(textcol, wt): w[c] = max(rest * t / sum(wt), wmax[c] + 1.0, 12.0)
                    scale = budget / sum(w)
                    return [x * scale for x in w]
                w = allocate(0)
                if any(w[c] < 0.7 * min(bmax[c], 45) for c in textcol):
                    w = allocate(1)
                sep = "|" + "|".join("-" * max(3, int(round(WIDE_TOTAL * x / budget))) for x in w) + "|"
                est = lambda r: max(-(-len(r[c]) // max(int(w[c]) - 1, 4)) for c in range(ncol))
                tlines = int(1.15 * (sum(max(1, est(r)) for r in data) + max(1, est(head)))) + 1
            # where the block that introduces the table starts
            k = len(out)
            while k > 0 and out[k - 1] == "": k -= 1
            lead = 0
            if k > 0 and not out[k - 1].startswith(("|", "\\end{figure}", "$$")):
                k -= 1
                lead = 2 if out[k].startswith("#") else -(-len(out[k]) // 95)
                kk = k
                while kk > 0 and out[kk - 1] == "": kk -= 1
                if not out[k].startswith("#") and kk > 0 and out[kk - 1].startswith("#"):
                    k = kk - 1; lead += 2
            else:
                k = len(out)
            want = lead + 2 + (tlines if tlines <= 12 else 5)
            out[k:k] = ["\\Needspace{%d\\baselineskip}" % min(want, 34), ""]
            out.append(L[i]); out.append(sep); out.extend(L[i + 2:j])
            i = j
        else:
            out.append(L[i]); i += 1
    return "\n".join(out), ntab
body, nt1 = fix_tables(body)
abody, nt2 = fix_tables(abody)

# ------------------------------------------------------------------ headings: let LaTeX number them, and check that its numbers equal the document's
def headings(text, appendix=False):
    out = []; sec = 0; sub = 0
    for l in text.split("\n"):
        if l.startswith("## "):
            if appendix:
                mo = re.match(r"^## ([A-Z])\. (.*)$", l); assert mo, l
                sec += 1; sub = 0
                assert mo.group(1) == chr(ord("A") + sec - 1), l
            else:
                mo = re.match(r"^## (\d+)\. (.*)$", l); assert mo, l
                sec += 1; sub = 0
                assert int(mo.group(1)) == sec, l
            out.append("# " + mo.group(2))
        elif l.startswith("### "):
            mo = re.match(r"^### (\d+)\.(\d+) (.*)$", l); assert mo, l
            sub += 1
            assert int(mo.group(1)) == sec and int(mo.group(2)) == sub, l
            out.append("## " + mo.group(3))
        else:
            assert not l.startswith("#"), l
            out.append(l)
    return "\n".join(out), sec
body, nsec = headings(body)
abody, nasec = headings(abody, appendix=True)

# ------------------------------------------------------------------ leftovers that would print as raw markup
def check_left(text, name):
    outside = re.sub(r"\$\$.*?\$\$", " ", text, flags=re.S)
    outside = re.sub(r"\$[^$\n]*\$", " ", outside)
    outside = re.sub(r"\]\([^)]*\)", "]", outside)                # link targets
    outside = re.sub(r"\\begin\{figure\}.*?\\end\{figure\}", " ", outside, flags=re.S)
    bad = [l for l in outside.split("\n") if ("\\_" in l or "^" in l)]
    if bad:
        for b in bad: print(f"[{name}] leftover markup: {b[:160]}")
        sys.exit(1)
check_left(body, "paper"); check_left(abody, "appendix"); check_left(ABSTRACT, "abstract")

# ------------------------------------------------------------------ pandoc
def pandoc(md):
    r = subprocess.run(["pandoc", "-f", "markdown", "-t", "latex", "--wrap=none", "--columns=5000"], input=md.encode("utf-8"), capture_output=True)
    if r.returncode != 0:
        sys.exit(r.stderr.decode())
    return r.stdout.decode("utf-8")
tex_body = pandoc(body)
tex_appx = pandoc(abody)
tex_abs = pandoc(ABSTRACT).strip()
tex_title = pandoc(TITLE).strip()

# references and other long lists: allow looser lines instead of overfull ones
PREAMBLE = r"""\documentclass[11pt,letterpaper]{article}
\usepackage[margin=1in]{geometry}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern}
\usepackage{microtype}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{float}
\usepackage{needspace}
\usepackage{longtable,booktabs,array,calc}
\usepackage{etoolbox}
\usepackage[font=small,labelfont=bf]{caption}
\usepackage{xcolor}
\usepackage{newunicodechar}
\usepackage[colorlinks=true,linkcolor=black,urlcolor=blue!45!black,citecolor=black]{hyperref}
\graphicspath{{./}}
\newunicodechar{−}{\ensuremath{-}}
\newunicodechar{±}{\ensuremath{\pm}}
\newunicodechar{×}{\ensuremath{\times}}
\newunicodechar{≥}{\ensuremath{\geq}}
\newunicodechar{≤}{\ensuremath{\leq}}
\newunicodechar{≠}{\ensuremath{\neq}}
\newunicodechar{≈}{\ensuremath{\approx}}
\newunicodechar{Δ}{\ensuremath{\Delta}}
\newunicodechar{Σ}{\ensuremath{\Sigma}}
\newunicodechar{∎}{\ensuremath{\blacksquare}}
\newunicodechar{♠}{\ensuremath{\spadesuit}}
\newunicodechar{♥}{\ensuremath{\heartsuit}}
\newunicodechar{♦}{\ensuremath{\diamondsuit}}
\newunicodechar{♣}{\ensuremath{\clubsuit}}
\providecommand{\tightlist}{\setlength{\itemsep}{2pt}\setlength{\parskip}{0pt}}
\AtBeginEnvironment{longtable}{\small}
\setlength{\tabcolsep}{5pt}
\renewcommand{\arraystretch}{1.18}
\setlength{\LTpre}{8pt plus 2pt minus 2pt}
\setlength{\LTpost}{8pt plus 2pt minus 2pt}
\setlength{\emergencystretch}{2.5em}
\setcounter{secnumdepth}{2}
\widowpenalty=4000 \clubpenalty=4000
\hypersetup{pdftitle={__PDFTITLE__},pdfauthor={__AUTHOR__}}
\title{\Large\bfseries __TITLE__}
\author{__AUTHOR__\thanks{The text, the code and the checks were produced by an AI model (Claude, by Anthropic) coordinating AI agents, at the author's request. No human has checked the proofs or the code; see Section~12.}}
\date{__DATE__}
\begin{document}
\maketitle
\begin{abstract}
\noindent __ABSTRACT__
\end{abstract}
"""
pdftitle = TITLE.replace("{", "").replace("}", "")
pre = (PREAMBLE.replace("__PDFTITLE__", pdftitle).replace("__AUTHOR__", AUTHOR).replace("__DATE__", DATE)
       .replace("__TITLE__", tex_title).replace("__ABSTRACT__", tex_abs))
doc = (pre + "\n" + tex_body + "\n\n\\clearpage\n\\appendix\n\\section*{Appendix: tables and methods}\n"
       "\\addcontentsline{toc}{section}{Appendix: tables and methods}\nSection letters follow the order of the paper.\n\n"
       + tex_appx + "\n\\end{document}\n")
open(os.path.join(OUT, "wizard.tex"), "w", encoding="utf-8").write(doc)
print(f"sections {nsec}, appendix sections {nasec}, tables {nt1}+{nt2}; wrote build/wizard.tex ({len(doc)} chars)")
