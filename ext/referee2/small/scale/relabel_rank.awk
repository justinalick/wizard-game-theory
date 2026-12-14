# relabel_rank.awk -- referee's own version of the rank relabelling of REPORT.md Section 2.1 (not the agent's relabel_csv.py).
# Rewrites the dump of the suited root with turned-up rank 0 as the profile of the root with turned-up rank Q:
# trump-suit ranks 1..NRK-1 are mapped in order onto {0..NRK-1} minus {Q}; nothing else changes.
# usage: awk -F, -v OFS=, -v NRK=5 -v Q=2 -f relabel_rank.awk in.csv > out.csv
function f(t,   r){ t=t+0; if(t<0||t>=NRK) return t; if(t==0){ bad++; return t } r=t-1; return (r<Q)?r:r+1 }
NR==1 { print; next }
{ if($3+0!=0||$4+0!=0){ print "not the rank-0 suited root" > "/dev/stderr"; exit 1 }
  $3=Q; $5=f($5); $6=f($6); $10=f($10); $11=f($11); print }
END { if(bad) { print "turned-up type found in a hand or a play: " bad > "/dev/stderr"; exit 1 } }
