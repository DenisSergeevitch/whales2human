# The authors' models of the months, on any list of days: Rscript paper.R DATA presence.csv [another.csv ...]
# DATA is the folder data of github.com/woestreich/cachalot_seasonal, commit 3b83f194c4. The formulas are those of their acoustics_analysis.R
library(mgcv)
a <- commandArgs(TRUE)
front <- read.csv(file.path(a[1], "NPTZ_monthly_new.csv"), fileEncoding = "UTF-8-BOM")
names(front) <- c("year", "month", "lat")
for (f in a[-1]) {
  p <- read.csv(f)
  p$year <- as.integer(substr(p$date, 1, 4))
  p$month <- as.integer(substr(p$date, 6, 7))
  m <- aggregate(yn ~ year + month, p, function(x) 100 * mean(x))
  m$y <- factor(m$year)
  g <- gam(yn ~ s(month, bs = "cc", k = 12) + s(y, bs = "re"), data = m, method = "REML")
  s <- summary(g)
  year <- predict(g, data.frame(month = 6, y = levels(m$y)), type = "terms")[, "s(y)"]
  curve <- predict(g, data.frame(month = seq(1, 12, 0.1), y = levels(m$y)[1]), type = "terms")[, "s(month)"]
  x <- merge(m, front)
  l <- summary(lm(yn ~ lat, x))
  cat(sprintf("%s: %d months. Deviance explained %.1f%%, season p %.1e, years p %.3f. Highest month %.1f, lowest %.1f, %.1f points between them\n", f, nrow(m), 100 * s$dev.expl, s$s.table[1, 4], s$s.table[2, 4],
    seq(1, 12, 0.1)[which.max(curve)], seq(1, 12, 0.1)[which.min(curve)], diff(range(curve))))
  cat("  years, points above or below the mean:", paste(levels(m$y), sprintf("%+.1f", year), collapse = ", "), "\n")
  cat(sprintf("  front: r %.2f, p %.1e, %.2f points for a degree\n", cor(x$yn, x$lat), l$coefficients[2, 4], l$coefficients[2, 1]))
}
