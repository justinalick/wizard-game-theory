#!/usr/bin/env python3
"""Vector versions of the paper's two charts for the PDF edition.
Data: the same rows the document's charts use (data/chart_r1_rows.txt, taken from r1exact/chart_n4.csv,
and data/chart_cards_code.txt, taken from the H1 rows of full/card_values_n4.csv; both checked against those files). Colors validated with the dataviz skill's
validate_palette.js (figure 1: categorical slots 1 to 3; figure 2: two ordinal ramps)."""
import re, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__))
TH = next(d for d in (os.path.join(HERE, "data"), os.path.join(HERE, "..", "theory"))
          if os.path.exists(os.path.join(d, "chart_r1_rows.txt")))
OUT = os.path.join(HERE, "build")

fam = "Inter" if any(f.name == "Inter" for f in font_manager.fontManager.ttflist) else "DejaVu Sans"
plt.rcParams.update({
    "font.family": fam, "font.size": 8.5, "pdf.fonttype": 3, "axes.linewidth": 0.6,
    "svg.fonttype": "none",
})
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"

def style(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)
    ax.tick_params(axis="both", length=0, colors=INK2, labelsize=8)
    ax.yaxis.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)

def line(ax, x, y, color, lw=1.5):
    ax.plot(x, y, color=color, linewidth=lw, solid_capstyle="round", solid_joinstyle="round", zorder=3)
    ax.plot([x[-1]], [y[-1]], marker="o", markersize=6.5, markerfacecolor=color, markeredgecolor="white",
            markeredgewidth=1.4, zorder=4, clip_on=False)

# ---------------------------------------------------------------- figure 1
rows = re.findall(r"\{rank:'([^']+)', series:'([^']+)', slug:'([^']+)', q:([0-9.]+)\}", open(f"{TH}/chart_r1_rows.txt").read())
ranks = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
ser = {}
for rank, name, slug, q in rows:
    ser.setdefault(slug, {})[rank] = float(q)
assert all(len(ser[s]) == 13 for s in ("trump", "lead", "follow")), {k: len(v) for k, v in ser.items()}
x = list(range(13))
fig, ax = plt.subplots(figsize=(6.4, 3.25))
style(ax)
col = {"trump": "#257de0", "lead": "#f47230", "follow": "#00b894"}
lab = {"trump": "Trump, any seat: {:.1f}% with the Ace", "lead": "Side suit, on lead: {:.1f}% with the Ace",
       "follow": "Side suit, seat 2: {:.1f}% with the Ace"}
for s in ("follow", "lead", "trump"):
    y = [100 * ser[s][r] for r in ranks]
    line(ax, x, y, col[s])
    ax.annotate(lab[s].format(y[-1]), (x[-1], y[-1]), xytext=(8, 0), textcoords="offset points", va="center", ha="left",
                color=INK, fontsize=8.5, annotation_clip=False)
thr = 100 * 3 / 7
ax.plot([-0.3, 12.3], [thr, thr], color=INK2, linewidth=1.1, dashes=(4.5, 3), zorder=2)
ax.annotate("Bid 1 above 3/7 = 42.9%", (12.3, thr), xytext=(-2, 4), textcoords="offset points", ha="right", va="bottom",
            color=INK2, fontsize=8)
# the first trump rank above the line
y4 = 100 * ser["trump"]["4"]
ax.plot([2], [y4], marker="o", markersize=6.5, markerfacecolor=col["trump"], markeredgecolor="white", markeredgewidth=1.4, zorder=4)
ax.annotate(f"4 of trumps: {y4:.1f}%", (2, y4), xytext=(-4, 9), textcoords="offset points", ha="center", va="bottom", color=INK, fontsize=8.5)
ax.set_xlim(-0.3, 12.3); ax.set_ylim(0, 100)
ax.set_xticks(x); ax.set_xticklabels(ranks)
ax.set_yticks([0, 20, 40, 60, 80, 100]); ax.set_yticklabels([f"{v}%" for v in (0, 20, 40, 60, 80, 100)])
ax.set_xlabel("Rank of the card held", color=INK2, fontsize=8.5, labelpad=6)
ax.text(-0.075, 1.04, "Probability of winning the round-1 trick", transform=ax.transAxes, color=INK2, fontsize=8.5, ha="left", va="bottom")
fig.subplots_adjust(left=0.07, right=0.66, top=0.90, bottom=0.15)
fig.savefig(os.path.join(OUT, "fig1_round1.pdf")); fig.savefig(os.path.join(OUT, "fig1_round1.png"), dpi=170)
plt.close(fig)

# ---------------------------------------------------------------- figure 2
rows = re.findall(r"\{r:(\d+), series:'([^']+)', slug:'([^']+)', family:'([^']+)', shade:([0-9.]+), p:([0-9.]+)\}", open(f"{TH}/chart_cards_code.txt").read())
ser = {}
for r, name, slug, family, shade, p in rows:
    ser.setdefault(name, {})[int(r)] = float(p)
order = ["Trump A", "Trump J", "Trump 7", "Side A", "Side K", "Side Q"]
assert sorted(ser) == sorted(order) and all(len(ser[s]) == 14 for s in order), {k: len(v) for k, v in ser.items()}
col = {"Trump A": "#1b64be", "Trump J": "#338ced", "Trump 7": "#84b9f3", "Side A": "#b84a12", "Side K": "#f47230", "Side Q": "#f89e76"}
full = {"Trump A": "Trump Ace", "Trump J": "Trump Jack", "Trump 7": "Trump 7", "Side A": "Side-suit Ace", "Side K": "Side-suit King", "Side Q": "Side-suit Queen"}
x = list(range(1, 15))
fig, ax = plt.subplots(figsize=(6.4, 3.35))
style(ax)
ends = {}
for s in ["Trump 7", "Side Q", "Side K", "Trump J", "Side A", "Trump A"]:
    y = [100 * ser[s][r] for r in x]
    line(ax, x, y, col[s]); ends[s] = y[-1]
# end labels: keep each beside its line end; nudge only the close pair apart with a hairline leader
ypos = dict(ends)
pairs = sorted(ypos, key=lambda k: ypos[k])
MIN = 6.3  # percentage points between label centres (about 10 pt at this size)
for i in range(1, len(pairs)):
    lo, hi = pairs[i - 1], pairs[i]
    if ypos[hi] - ypos[lo] < MIN:
        mid = (ypos[hi] + ypos[lo]) / 2; ypos[lo] = mid - MIN / 2; ypos[hi] = mid + MIN / 2
for s in order:
    moved = abs(ypos[s] - ends[s]) > 0.2
    ax.annotate(f"{full[s]}: {ends[s]:.0f}%", (14, ends[s]), xytext=(14.75 if moved else 14.35, ypos[s]), textcoords="data",
                va="center", ha="left", color=INK, fontsize=8.5, annotation_clip=False,
                arrowprops=dict(arrowstyle="-", color=AXIS, linewidth=0.6, shrinkA=1, shrinkB=4) if moved else None)
ax.set_xlim(0.7, 14.3); ax.set_ylim(0, 100)
ax.set_xticks(x)
ax.set_yticks([0, 20, 40, 60, 80, 100]); ax.set_yticklabels([f"{v}%" for v in (0, 20, 40, 60, 80, 100)])
ax.set_xlabel("Hand size (cards dealt to each player)", color=INK2, fontsize=8.5, labelpad=6)
ax.text(-0.075, 1.04, "Share of such cards that win the trick they are played in", transform=ax.transAxes, color=INK2, fontsize=8.5, ha="left", va="bottom")
fig.subplots_adjust(left=0.07, right=0.77, top=0.90, bottom=0.15)
fig.savefig(os.path.join(OUT, "fig2_cards.pdf")); fig.savefig(os.path.join(OUT, "fig2_cards.png"), dpi=170)
plt.close(fig)
print("font:", fam, "| end values:", {k: round(v) for k, v in ends.items()})
