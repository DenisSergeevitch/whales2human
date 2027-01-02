# The models of Ziegenhorn and others 2023 (doi:10.1038/s43247-023-01088-7), with the steps of their masterModellingScript.R
# (M. A. Ziegenhorn, MIT licence, doi:10.5281/zenodo.10011944), without its figures and, as the paper says, without NPGO.
suppressMessages({library(mgcv); library(MuMIn)})
CLASSES <- c(Sb = "class4", St = "class7_8", Tt_Pe = "class9", Gm = "class5_6", Md = "class1", Zc = "class2", Ko = "class10", Pc = "class3")
VARS <- c("enso", "pdo", "ssht_dep0", "salt_dep0", "tempt_dep0")
smooths <- function(v) as.formula(paste("pres ~", paste0("s(", v, ", k = 4, bs = 'cr')", collapse = " + ")))

model <- function(d, class) {
  d$pres <- round(d[[class]])
  presence <- sum(d$pres > 0, na.rm = TRUE)
  if (presence < 100) return(NULL)
  d <- d[order(d$day), ]
  v <- VARS
  m <- gam(smooths(v), family = "nb", data = d)
  repeat { # the variable that the others tell best goes, until none is above 0.6
    told <- concurvity(m)[2, ]
    if (!any(told > 0.6)) break
    v <- v[!grepl(gsub("s\\(|\\)", "", names(which.max(told))), v)]
    m <- gam(smooths(v), family = "nb", data = d)
  }
  r <- acf(residuals(m), lag.max = 1000, plot = FALSE)$acf
  bin <- NA
  for (limit in c(0.05, 0.1, 0.2)) if (is.na(bin)) bin <- Position(function(x) x < limit, r)
  d$id <- 0 # days averaged together. By the rounding some groups join two recorders, as in their script
  first <- 1
  for (k in unique(d$dep)) {
    rows <- grep(k, d$dep)
    last <- first - 1 + length(rows) / bin
    d$id[rows] <- round(seq(first, last, length.out = length(rows)))
    first <- last + 1
  }
  a <- aggregate(d[, c("pres", "day", VARS)], list(id = d$id), mean)
  full <- gam(smooths(v), family = "nb", data = a, na.action = "na.fail")
  all <- as.data.frame(suppressMessages(dredge(full, rank = "AICc")))
  terms <- names(all)[2:(which(names(all) == "df") - 1)]
  saved <- sapply(terms, function(x) min(all$AICc[is.na(all[[x]])]) - min(all$AICc)) # what each variable is worth to the best model
  terms <- terms[!is.na(unlist(all[1, terms]))]
  final <- if (length(terms)) gam(as.formula(paste("pres ~", paste(terms, collapse = " + "))), family = "nb", data = a) else gam(pres ~ 1, family = "nb", data = a)
  s <- summary(final)
  list(presence = presence, days = nrow(d), bin = bin, deviance = 100 * s$dev.expl, saved = saved, table = s$s.table, final = final, means = a)
}

# What is an index worth? The model with all five variables against the one without the index, in units of AICc. No variable is screened out, the days are averaged by the lengths of the paper, in blocks
# that join neither two recorders nor two sides of a gap, and the counts are summed with the number of days as an offset.
# places: a level of its own for each of the two places of Manawai
worth <- function(d, class, days, index, places = FALSE) {
  d$pres <- round(d[[class]])
  d <- d[order(d$day), ]
  run <- cumsum(c(TRUE, diff(d$day) != 1 | diff(d$recorder) != 0))
  id <- list(id = paste(run, ave(d$day, run, FUN = function(x) (seq_along(x) - 1) %/% days)))
  a <- cbind(aggregate(d[, c(VARS, "recorder")], id, mean), pres = aggregate(d$pres, id, sum)$x, n = aggregate(d$pres, id, length)$x)
  a$second <- a$recorder >= 8
  fit <- function(v) AICc(gam(update(smooths(v), if (places) . ~ . + second + offset(log(n)) else . ~ . + offset(log(n))), family = "nb", data = a))
  fit(setdiff(VARS, index)) - fit(VARS)
}
