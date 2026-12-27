# A second count of the birth table in another language, from the words of plan.md. awk -F, -f recount.awk Haifa_annotations.csv
NR == 1 { for (i = 1; i <= NF; i++) { gsub(/[\r"]/, "", $i); if ($i ~ /^ICI/) { if (!first) first = i; last = i } }; next }
{
    gsub(/[\r"]/, ""); name = substr($1, 8) + 0; n = 0; stop = 0; bad = 0; sum = 0; lo = 9; hi = 0; four = 0
    for (i = first; i <= last; i++) {
        if ($i == "NaN" || $i + 0 <= 0) { stop = 1; if ($i != "NaN" && $i + 0 < 0) bad = 1; continue }
        if (stop) { bad = 1; break }
        n++; sum += $i; if ($i + 0 < lo) lo = $i + 0; if ($i + 0 > hi) hi = $i + 0; if (n == 4) four = sum
    }
    if (bad) { broken++; next }
    if (n < 4) next
    part = (name <= 286) ? "before" : (name >= 290) ? "after" : "between"
    calls[part]++; if (four < .5) quick[part]++; if (n == 4 && sum < .5 && hi <= 2.5 * lo) five[part]++
}
END { print broken " broken rows"; k = split("before between after", order, " "); for (j = 1; j <= k; j++) { p = order[j]; print p ": " calls[p] " calls, " quick[p] " quick starts, " five[p] " quick even fives" } }
