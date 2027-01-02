# The counts of plan.md. DAILY is the folder with Hawaii_counts_finalData.csv and Manawai_counts_finalData.csv (doi 10.5061/dryad.3n5tb2rq4)
#   Rscript run.R control DAILY                the 14 published models from the files as they are
#   Rscript run.R without DAILY                those of Hawaii without the days of days.csv
#   Rscript run.R draws DAILY 1 200            those of Hawaii without four other stretches of the same lengths, one line for each draw: the five classes with ENSO, detections at -2 over +2
#   Rscript run.R recorders DAILY              without the days of days.csv and without each recorder in turn, the five classes with ENSO
#   Rscript run.R mended DAILY                 all 14 from days-mended.csv, without the days nobody labelled. Then the direction off Hawaii, also without Hawaii 10
#   Rscript run.R local DAILY HOURS            not planned: the same 14 with the counts summed by whole days of Hawaiian time from hawaii-hours.csv.gz of T-4540, the right recorder for each day, and only
#                                              days with an hour listened to
#   Rscript run.R years DAILY Hawaii -30 7     with the ENSO index of other years: how, site, index, years moved, models of seven that keep it, AICc saved in all, class by class
#   Rscript run.R years DAILY Manawai -60 9    the same with PDO. Both need in DAILY meiv2.data (https://psl.noaa.gov/enso/mei/data/meiv2.data) and
#                                              pdo.txt (https://www.ncei.noaa.gov/pub/data/cmb/ersst/v5/index/ersst.v5.pdo.dat)
#                                              The lines are those of other-years.csv. Not planned, with a sixth word: alone, the other index left out. worth, see models.R, the classes are then those with
#                                              more than 2. places, the same with a level of its own for each of the two places of Manawai
source("models.R")
a <- commandArgs(TRUE)
read <- function(site) read.csv(file.path(a[2], paste0(site, "_counts_finalData.csv")))
listed <- function(d) {
  x <- read.csv("days.csv")
  paste(as.integer(gsub("\\D", "", d$dep)), as.Date(d$day - 719529, origin = "1970-01-01")) %in% paste(x$deployment, x$date)
}
mended <- function() subset(read.csv("days-mended.csv"), labels == "ok")
FIVE <- CLASSES[c("Sb", "Gm", "Md", "Zc", "Ko")] # with ENSO in the published models off Hawaii
fit <- function(d, k) suppressWarnings(model(d, k))
has <- function(r, v) !is.null(r) && any(grepl(v, rownames(r$table)))

enso <- function(r, end = 2) { # detections at an ENSO index of -end over those at +end, the other variables at their means, with 95% interval
  if (!has(r, "enso")) return(NULL)
  at <- as.data.frame(t(colMeans(r$means[, VARS])))[c(1, 1), ]
  at$enso <- c(-end, end)
  x <- predict(r$final, at, type = "lpmatrix")
  x <- x[1, ] - x[2, ]
  exp(sum(x * coef(r$final)) + c(0, -1.96, 1.96) * sqrt(drop(t(x) %*% vcov(r$final) %*% x)))
}
text <- function(r) {
  if (is.null(r)) return("fewer than 100 days")
  t <- r$table
  v <- if (length(t)) paste(sprintf("%s %s (%.2f)", sub("t_dep0", "", gsub("s\\(|\\)", "", rownames(t))), format.pval(t[, "p-value"], digits = 2, eps = 0.001), t[, "edf"]), collapse = ", ") else "nothing"
  sprintf("%d of %d days, bin %d, deviance %.1f%%: %s", r$presence, r$days, r$bin, r$deviance, v)
}
say <- function(name, r, end = 2) {
  e <- enso(r, end)
  cat(name, ": ", text(r), if (!is.null(e)) sprintf(" | at ENSO -%d over +%d: %.2f (%.2f to %.2f)", end, end, e[1], e[2], e[3]), "\n", sep = "")
}

if (a[1] == "control") for (site in c("Hawaii", "Manawai")) for (k in names(CLASSES)) say(paste(site, k), fit(read(site), CLASSES[[k]]))
if (a[1] == "without") {
  d <- read("Hawaii")
  for (k in names(CLASSES)) say(paste("Hawaii", k), fit(d[!listed(d), ], CLASSES[[k]]))
}
if (a[1] == "draws") {
  d <- read("Hawaii")
  d <- d[order(d$day), ]
  for (i in as.integer(a[3]):as.integer(a[4])) {
    set.seed(i)
    out <- listed(d)
    taken <- integer(0)
    for (n in c(34, 43, 24, 47)) {
      first <- Filter(function(k) d$dep[k] == d$dep[k + n - 1] && !any(out[k:(k + n - 1)]), 1:(nrow(d) - n + 1))
      k <- sample(first, 1)
      taken <- c(taken, k:(k + n - 1))
      out[k:(k + n - 1)] <- TRUE
    }
    r <- lapply(FIVE, function(k) enso(fit(d[-taken, ], k)))
    cat(i, sapply(r, function(e) if (is.null(e)) "-" else sprintf("%.3g", e[1])), "\n")
  }
}
if (a[1] == "recorders") {
  d <- read("Hawaii")
  d <- d[!listed(d), ]
  for (n in unique(d$dep)) {
    r <- lapply(FIVE, function(k) fit(d[d$dep != n, ], k))
    cat("without Hawaii ", gsub("\\D", "", n), " (", sum(d$dep == n), " days): ENSO stays in ", sum(sapply(r, has, "enso")), " of 5\n", sep = "")
    for (k in names(r)) cat("   ", k, ": ", text(r[[k]]), "\n", sep = "")
  }
}
if (a[1] == "mended") {
  d <- mended()
  for (site in c("Hawaii", "Manawai")) for (k in names(CLASSES)) say(paste(site, k), fit(d[d$site == site, ], CLASSES[[k]]))
  for (n in c("all recorders", "without Hawaii 10")) {
    h <- d[d$site == "Hawaii" & (n == "all recorders" | d$dep != "HAWAII10"), ]
    for (k in names(FIVE)) say(paste0("Hawaii, ", n, ", ", k), fit(h, FIVE[[k]]), 1)
  }
}
if (a[1] == "local") {
  h <- read.csv(gzfile(a[3]))
  h$date <- as.character(as.Date(as.POSIXct(h$utc, format = "%Y-%m-%d %H:%M", tz = "UTC") - 36000))
  s <- aggregate(h[names(CLASSES)], list(site = h$site, recorder = h$deployment, date = h$date), sum)
  names(s)[-(1:3)] <- CLASSES
  d <- mended()
  d <- merge(d[d$hours > 0, setdiff(names(d), CLASSES)], s)
  d$dep <- sprintf("r%02d_", d$recorder) # the right recorder also where days are averaged
  for (site in c("Hawaii", "Manawai")) for (k in names(CLASSES)) say(paste(site, k), fit(d[d$site == site, ], CLASSES[[k]]))
}
if (a[1] == "years") {
  how <- if (length(a) > 5) a[6] else "planned"
  v <- if (a[3] == "Hawaii") "enso" else "pdo"
  if (how == "alone") VARS <- setdiff(VARS, setdiff(c("enso", "pdo"), v))
  days <- if (v == "enso") c(14, 39, 14, 31, 38, 3, 15) else c(17, 11, 28, 5, 16, 7, 2) # averaged in the paper, table 3
  x <- read.table(text = grep("^ *[0-9]{4}( +-?[0-9.]+){12} *$", readLines(file.path(a[2], if (v == "enso") "meiv2.data" else "pdo.txt")), value = TRUE))
  s <- replace(as.matrix(x[, -1]), abs(x[, -1]) > 99, NA)
  d <- mended()
  d <- d[d$site == a[3], ]
  date <- as.POSIXlt(d$date)
  if (v == "enso") date <- as.POSIXlt(as.Date(d$date) + ifelse(date$mday >= 16, 20, 0)) # from the 16th on the value of the next month
  for (years in as.integer(a[4]):as.integer(a[5])) {
    d[[v]] <- s[cbind(match(date$year + 1900 + years, x[[1]]), date$mon + 1)]
    stopifnot(!anyNA(d[[v]]))
    if (how %in% c("worth", "places")) {
      w <- mapply(function(k, n) suppressWarnings(worth(d, k, n, v, how == "places")), CLASSES[1:7], days)
      kept <- w > 2
    } else {
      r <- lapply(CLASSES[1:7], function(k) fit(d, k))
      kept <- sapply(r, has, v)
      w <- sapply(r, function(m) sum(m$saved[grepl(v, names(m$saved))]))
    }
    cat(how, a[3], v, years, sum(kept), sprintf("%.1f", sum(w)), paste0(paste(sprintf("%.1f", w), collapse = "/"), "\n"), sep = ",")
  }
}
