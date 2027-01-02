# Which way does the lag between sperm whales and climate run in Posdaljian and others 2024 (doi 10.1371/journal.pone.0285068)? See plan.md
#   Rscript lag.R IN pairs      question 1: the cells of their Table S3 with the climate later, earlier, and by the calendar
#   Rscript lag.R IN points     question 1: the points of a panel of their Figure S10 among the pairs
#   Rscript lag.R IN right      question 2: all cells with the climate before the whales, by the calendar. Writes table-s3-climate-first.csv
#   Rscript lag.R IN years      question 3: the PDO of other years. Planned were the same month and eight months before. Writes other-years.csv
#   Rscript lag.R IN ways       not planned: the PDO and all sperm whales with other ways to treat the months and the seasons
#   Rscript lag.R IN groups     not planned: hours with Social Groups at each site of the Gulf of Alaska, by year
#   Rscript lag.R IN picture    writes lag.svg
# IN holds AllSites_HourlyBinaryData.csv (doi 10.5061/dryad.4tmpg4fg2) and the indices as they stood when the paper was made: pdo.txt, npgo.txt, nino34.txt, see README.md. Only base R
a <- commandArgs(TRUE)
options(width = 200)
at <- function(f) file.path(a[1], f)
CLASSES <- c(Inclusive = "PreAbs", "Social Groups" = "PreAbsF", "Mid-Size" = "PreAbsJ", "Adult Males" = "PreAbsM")
INDICES <- c("PDO", "ONI", "NPGO")
# these months are in the hourly table and not in their figures S6 to S8. The seasons were taken out with them, the climate joined without them: so all cells without a lag come out
DROPPED <- c("2010-09", "2011-11", "2012-11", "2013-02", "2013-03", "2013-04", "2013-10", "2013-11", "2014-03", "2014-04")

month <- function(year, m) sprintf("%d-%02d", as.integer(year), as.integer(m))
later <- function(m, k) { n <- as.integer(substr(m, 1, 4)) * 12 + as.integer(substr(m, 6, 7)) - 1 + k; month(n %/% 12, n %% 12 + 1) }
pdo <- read.table(text = grep("^ *[0-9]{4}( +-?[0-9.]+){12} *$", readLines(at("pdo.txt")), value = TRUE))
npgo <- read.table(at("npgo.txt"), comment.char = "#")
nino <- read.table(at("nino34.txt"), header = TRUE)
climate <- list(
  PDO = setNames(c(t(as.matrix(pdo[, -1]))), month(rep(pdo[[1]], each = 12), 1:12)),
  ONI = setNames(as.numeric(stats::filter(nino$ANOM, rep(1 / 3, 3))), month(nino$YR, nino$MON)), # as in the package rsoi
  NPGO = setNames(npgo[[3]], month(npgo[[1]], npgo[[2]]))
)
climate$PDO[climate$PDO < -9] <- NA # -9.90 stands for a missing month

hours <- subset(read.csv(at("AllSites_HourlyBinaryData.csv")), Julian < 366) # their numbers come out without 31 December 2012
hours$month <- format(as.Date(sub(" .*", "", hours$tbin), "%m/%d/%Y"), "%Y-%m")
season <- function(y) { # their stl and seasadj: on the logarithm, with 0.001 added so that zeros have one
  l <- ts(log(y + 0.001), frequency = 12)
  exp(as.numeric(l - stl(l, s.window = "periodic")$time.series[, "seasonal"]))
}
presence <- lapply(list(CB = hours$Site == "CB", GOA = hours$Region == "GOA", "All-Site" = TRUE), function(use) { # hours with the class for each hour recorded, by month
  h <- hours[use, ]
  recorded <- tapply(pmin(h$Effort_Sec, 3600), h$month, sum) / 3600
  s <- sapply(CLASSES, function(k) tapply(h[[k]], h$month, sum) / recorded)
  rownames(s) <- names(recorded)
  s
})
whales <- lapply(presence, function(s) { y <- apply(s, 2, season); rownames(y) <- rownames(s); y[!rownames(s) %in% DROPPED, ] })

pairs <- function(place, class, index, lag, way) { # the climate and the whales of each pair
  y <- whales[[place]][, class]
  n <- length(y)
  x <- climate[[index]][names(y)]
  if (way == "later") data.frame(whales = names(y)[1:(n - lag)], climate = names(y)[(1 + lag):n], x = x[(1 + lag):n], y = y[1:(n - lag)])
  else if (way == "earlier") data.frame(whales = names(y)[(1 + lag):n], climate = names(y)[1:(n - lag)], x = x[1:(n - lag)], y = y[(1 + lag):n])
  else data.frame(whales = names(y), climate = later(names(y), -lag), x = climate[[index]][later(names(y), -lag)], y = y)
}
test <- function(...) { p <- pairs(...); t <- cor.test(p$x, p$y); c(r = unname(t$estimate), p = t$p.value, n = nrow(p)) }
others <- function(y, lag) { # r with the PDO, and how many of the other years are as far from zero. y has the months as names
  r <- sapply(setNames(nm = -70:10), function(s) cor(climate$PDO[later(names(y), 12 * s - lag)], y))
  r <- r[!is.na(r)]
  o <- r[abs(as.integer(names(r))) >= 2]
  c(r = r[["0"]], as_far = sum(abs(o) >= abs(r[["0"]])), of = length(o))
}
each <- function(d, way) as.data.frame(t(mapply(test, d$place, d$class, d$index, d$lag, way)))

if (a[2] == "pairs") {
  d <- read.csv("printed.csv")
  exact <- each(d, "later")
  digits <- function(x) formatC(x, digits = 2, format = "g")
  exact <- digits(exact$r) == digits(d$r) & digits(exact$p) == digits(d$p)
  for (w in c("later", "earlier", "calendar")) { e <- each(d, w); d[[w]] <- round(e$r, 3); d[[paste0("p_", w)]] <- signif(e$p, 2) }
  print(d, row.names = FALSE)
  l <- d$lag > 0
  cat("\n", sum(!l), " cells without a lag: r within 0.005 of the printed in ", sum(abs(d$later - d$r)[!l] <= 0.005 + 1e-9), ", largest difference ", max(abs(d$later - d$r)[!l]), "\n", sep = "")
  cat("r and p to the last printed digit with the climate later: ", sum(exact[!l]), " of ", sum(!l), " without a lag, ", sum(exact[l]), " of ", sum(l), " with one. Not: ", paste(d$place, d$class, d$index, d$lag)[!exact] |> paste(collapse = ", "), "\n", sep = "")
  for (w in c("later", "earlier", "calendar")) cat(sprintf("%-8s of %d cells with a lag r within 0.02 of the printed in %d (%.0f%%), mean difference %.3f\n", w, sum(l), sum(abs(d[[w]] - d$r)[l] <= 0.02 + 1e-9), 100 * mean(abs(d[[w]] - d$r)[l] <= 0.02 + 1e-9), mean(abs(d[[w]] - d$r)[l])))
  g <- expand.grid(lag = c(0, 8:12), index = INDICES, class = names(CLASSES), place = names(whales), stringsAsFactors = FALSE)
  p <- each(g, "later")$p < 0.05
  key <- function(x) paste(x$place, x$class, x$index, x$lag)
  cat(sum(p), "of", nrow(g), "cells have p < 0.05 with the climate later, the paper prints", nrow(d), "\n   not printed:", paste(key(g)[p & !key(g) %in% key(d)], collapse = ", "), "\n   printed, and p is not below 0.05 here:", paste(key(d)[!key(d) %in% key(g)[p]], collapse = ", "), "\n")
}
if (a[2] == "right") {
  g <- expand.grid(lag = c(0, 8:12), index = INDICES, class = names(CLASSES), place = names(whales), stringsAsFactors = FALSE)[, 4:1]
  as_paper <- each(g, "later"); right <- each(g, "calendar")
  d <- read.csv("printed.csv")
  key <- function(x) paste(x$place, x$class, x$index, x$lag)
  out <- cbind(g, printed_r = d$r[match(key(g), key(d))], climate_after_r = round(as_paper$r, 3), climate_after_p = signif(as_paper$p, 2), climate_after_months = as_paper$n, climate_before_r = round(right$r, 3), climate_before_p = signif(right$p, 2), climate_before_months = right$n)
  write.csv(out, "table-s3-climate-first.csv", row.names = FALSE, na = "")
  l <- out$lag > 0; was <- l & !is.na(out$printed_r); now <- l & right$p < 0.05
  cat("cells with a lag:", sum(l), ". Printed as significant:", sum(was), ". With the climate before the whales p < 0.05 in", sum(now), ", of the printed ones in", sum(was & now), ", of these with the printed sign", sum(was & now & sign(right$r) == sign(out$printed_r)), "\n")
  cat("largest r among the printed with a lag:", max(abs(out$printed_r[was])), ", of the same cells with the climate before:", round(max(abs(right$r[was])), 2), ", mean of their size", round(mean(abs(out$printed_r[was])), 2), "and", round(mean(abs(right$r[was])), 2), "\n\n")
  print(out[now, ], row.names = FALSE)
  cat("\nPDO, eight months, all classes\n"); print(out[out$index == "PDO" & out$lag == 8, ], row.names = FALSE)
  cat("\nONI in the Gulf of Alaska\n"); print(out[out$index == "ONI" & out$place == "GOA", ], row.names = FALSE)
}
if (a[2] == "years") {
  out <- NULL
  for (place in names(whales)) for (lag in c(0, 8:12)) { # planned were 0 and 8
    y <- whales[[place]][, "Inclusive"]
    r <- sapply(setNames(nm = -70:10), function(s) cor(climate$PDO[later(names(y), 12 * s - lag)], y))
    r <- r[!is.na(r)]
    out <- rbind(out, data.frame(place, months_before = lag, years_moved = as.integer(names(r)), r = round(r, 4)))
    other <- r[abs(as.integer(names(r))) >= 2]
    cat(sprintf("%-8s PDO %s: r %.2f. Of %d other years %d are as far from zero (%.0f%%), %d as far below it\n", place, if (lag) sprintf("%2d months before", lag) else "of the same month", r[["0"]], length(other), sum(abs(other) >= abs(r[["0"]])), 100 * mean(abs(other) >= abs(r[["0"]])), sum(other <= r[["0"]])))
  }
  write.csv(out, "other-years.csv", row.names = FALSE)
}
if (a[2] == "points") { # the 53 points of the panel "Inclusive, PDO, eight-month lag" of their Figure S10, read off the picture
  q <- read.csv("points-s10.csv")
  for (w in c("later", "earlier")) {
    p <- pairs("GOA", "Inclusive", "PDO", 8, w)
    near <- sapply(seq_len(nrow(q)), function(i) any(abs(p$x - q$pdo[i]) <= 0.05 & abs(p$y - q$presence[i]) <= 0.02))
    cat("climate", w, ":", sum(near), "of", nrow(q), "points have a pair at their place\n")
    if (w == "later") {
      i <- apply(outer(q$pdo, p$x, "-")^2 + (3 * outer(q$presence, p$y, "-"))^2, 1, which.min)
      cat("   each pair has a point of its own:", !anyDuplicated(i), ", differences at most", round(max(abs(q$pdo - p$x[i])), 3), "of the index and", round(max(abs(q$presence - p$y[i])), 4), "of the presence\n")
    }
    m <- function(s) as.integer(substr(s, 1, 4)) * 12 + as.integer(substr(s, 6, 7))
    d <- m(p$climate) - m(p$whales)
    cat("   months from the whales to the climate:", paste(names(table(d)), table(d), sep = " x ", collapse = ", "), "\n   the first pairs:", paste(p$whales[1:3], "with", p$climate[1:3], collapse = ", "), "\n")
  }
}
if (a[2] == "ways") {
  seasons <- list( # out of the presence y of the months m
    "by the list of months, stl" = function(y, m) season(y), # as in the paper
    "by calendar month, logarithm" = function(y, m) { l <- log(y + 0.001); q <- substr(m, 6, 7); exp(l - ave(l, q) + mean(l)) },
    "by calendar month, plain" = function(y, m) { q <- substr(m, 6, 7); y - ave(y, q) + mean(y) },
    "left in" = function(y, m) y
  )
  lost <- c("lost after that step", "lost before it", "kept") # the months that the figures of the paper lack
  all <- NULL
  for (lag in c(0, 8)) {
    cat(if (lag) "\nPDO eight months before the whales\n" else "PDO of the same month\n")
    for (s in names(seasons)) for (w in lost) {
      cat(sprintf("  seasons %-29s months %-21s", s, w))
      for (place in names(presence)) {
        y <- presence[[place]][, "Inclusive"]; m <- names(y); gone <- m %in% DROPPED; f <- seasons[[s]]
        z <- if (w == "kept") setNames(f(y, m), m) else if (w == "lost before it") setNames(f(y[!gone], m[!gone]), m[!gone]) else setNames(f(y, m), m)[!gone]
        o <- others(z, lag)
        all <- rbind(all, data.frame(place, lag, t(o)))
        cat(sprintf("  %s %.2f, %d of %d", place, o[["r"]], o[["as_far"]], o[["of"]]))
      }
      cat("\n")
    }
  }
  cat("\nfrom to, r and the number of other years as far from zero\n")
  for (lag in c(0, 8)) for (place in names(presence)) { q <- all[all$place == place & all$lag == lag, ]; cat(sprintf("  %-8s %d months before: %.2f to %.2f, %d to %d of %d\n", place, lag, max(q$r), min(q$r), min(q$as_far), max(q$as_far), q$of[1])) }
  for (place in names(presence)) { m <- rownames(presence[[place]]); n <- as.integer(substr(m, 1, 4)) * 12 + as.integer(substr(m, 6, 7)); cat(place, ": in the list of months", sum((n - n[1]) %% 12 != (seq_along(m) - 1) %% 12), "of", length(m), "are out of step with the calendar\n") }
  for (k in 9:10) { # two published results that do not come out with the seasons taken out
    y <- presence$GOA[names(whales$GOA[, 1]), "Adult Males"]; n <- length(y)
    t <- cor.test(climate$ONI[names(y)][(1 + k):n], y[1:(n - k)])
    b <- cor.test(climate$ONI[later(names(y), -k)], y)
    cat("GOA, Adult Males, ONI", k, "rows later, seasons left in: r squared", signif(t$estimate^2, 4), "p", signif(t$p.value, 3), ", r", round(t$estimate, 3), ". The same", k, "months before the whales: r", round(b$estimate, 3), "p", signif(b$p.value, 2), "\n")
  }
}
if (a[2] == "groups") {
  h <- hours[hours$Region == "GOA", ]
  h$year <- substr(h$month, 1, 4)
  cat("hours recorded\n"); print(tapply(h$PreAbsF, list(h$Site, h$year), length))
  cat("hours with Social Groups\n"); print(tapply(h$PreAbsF, list(h$Site, h$year), sum))
  g <- h[h$PreAbsF > 0 & h$year %in% c("2014", "2015"), ]
  day <- paste(g$Site, sub(" .*", "", g$tbin))
  cat("2014 and 2015:", nrow(g), "hours on", length(unique(day)), "days of a site. The richest:", names(which.max(tapply(g$SocialGroup_Bin, day, sum))), max(tapply(g$SocialGroup_Bin, day, sum)), "pieces of five minutes\n")
}
if (a[2] == "picture") {
  W <- 400; H <- 230; X <- function(x, at) at + (x + 2.6) / 5.4 * W; Y <- function(y) 62 + H * (1 - y / 1.15)
  panel <- function(p, at, title, more, colour) {
    f <- coef(lm(y ~ x, p)); e <- range(p$x)
    grid <- c(sprintf('<path d="M%.1f %.1fH%.1f" class="g"/><text x="%.1f" y="%.1f" class="n" text-anchor="end">%.0f%%</text>', at, Y(c(0, 0.25, 0.5, 0.75, 1)), at + W, at - 6, Y(c(0, 0.25, 0.5, 0.75, 1)) + 4, 100 * c(0, 0.25, 0.5, 0.75, 1)),
      sprintf('<path d="M%.1f 62V%.1f" class="g"/><text x="%.1f" y="%.1f" class="n" text-anchor="middle">%s</text>', X(-2:2, at), 62 + H, X(-2:2, at), 62 + H + 16, sub("-", "\u2212", -2:2)))
    c(sprintf('<text x="%.1f" y="24" class="t">%s</text><text x="%.1f" y="44" class="n">%s</text>', at, title, at, more), grid,
      sprintf('<circle cx="%.1f" cy="%.1f" r="4" fill="%s" fill-opacity="0.75"/>', X(p$x, at), Y(p$y), colour),
      sprintf('<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="2.5"/>', X(e[1], at), Y(f[1] + f[2] * e[1]), X(e[2], at), Y(f[1] + f[2] * e[2]), colour),
      sprintf('<text x="%.1f" y="%.1f" class="n" text-anchor="middle">PDO index</text>', at + W / 2, 62 + H + 34))
  }
  A <- pairs("GOA", "Inclusive", "PDO", 8, "later"); B <- pairs("GOA", "Inclusive", "PDO", 8, "calendar")
  head <- 'Sperm whales in the Gulf of Alaska and the PDO: as published the climate comes 8 to 26 months after the whales, r -0.55. With the climate eight months before the whales r is -0.18'
  writeLines(c(sprintf('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 930 340" font-family="Helvetica, Arial, sans-serif" role="img"><title>%s</title><style>.t{font-size:14px;font-weight:600;fill:#1f2933}.n{font-size:12px;fill:#52606d}.g{stroke:#d9e2ec}</style><rect width="930" height="340" fill="#fff"/>', head),
    panel(A, 46, "As published: r = \u22120.55", "The climate comes 8 to 26 months after the whales", "#c2410c"), panel(B, 510, "The climate 8 months before the whales: r = \u22120.18", "A point is a month: share of hours with whales, seasons taken out", "#1f5fa8"), "</svg>"), "lag.svg", useBytes = TRUE)
}
