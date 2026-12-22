# Separate recount of the primary score from printed locators and the raw table. No shared code.
# awk -v FPAT='[^,]*|"[^"]*"' -f recount.awk locators.txt retag.csv   (needs gawk)
FNR == NR { cnt = split($0, w, " "); for (i = 1; i <= cnt; i++) { split(w[i], q, ":"); B[++m] = q[1]; A[m] = q[2]; K[m] = q[3] } next }
FNR == 1 { for (i = 1; i <= NF; i++) h[$i] = i; next }
{ t[FNR] = $h["TsTo"]; ty[FNR] = $h["guy_coda_type"]; tag[FNR] = $h["Tag"]; who[FNR] = $h["Whale"]; rec[FNR] = $h["REC"]; nc[FNR] = $h["nClicks"]
  e = t[FNR]; ar[FNR, 1] = e; for (i = 1; i < nc[FNR]; i++) { e += $h["ICI" i]; ar[FNR, i + 1] = e } end[FNR] = e; N = FNR }
END { for (j = 1; j <= m; j++) { b = B[j]; a = A[j]; k = 0
    for (i = 1; i <= nc[a]; i++) if (ar[a, i] <= t[b] - 0.1) k++
    if (k != K[j]) bad++
    p = 0; for (r = 2; r <= N; r++) if (rec[r] == rec[b] && tag[r] == tag[b] && who[r] == who[b] && nc[r] >= 3 && end[r] < t[b] && (!p || t[r] > t[p])) p = r
    if (ty[a] == ty[p]) badcue++
    s = tag[b] "|" ty[a] "|" ty[p]; S[s]; d = (k >= 3); n[s, d]++; y[s, d] += (ty[a] == ty[b]); T[d]++; Y[d] += (ty[a] == ty[b]) }
  for (s in S) { x = n[s, 0]; z = n[s, 1]; if (x && z) { g = x * z / (x + z); num += g * (y[s, 1] / z - y[s, 0] / x); den += g } }
  printf "cases %d dose mismatches %d cue errors %d blind %d/%d informed %d/%d difference %+.3f\n", m, bad, badcue, Y[0], T[0], Y[1], T[1], num / den }
