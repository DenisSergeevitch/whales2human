# Second integral on the same selected rows. No packages needed.
args <- commandArgs(trailingOnly=TRUE)
stopifnot(length(args)==1L)
raw <- read.csv(args[1],stringsAsFactors=FALSE,colClasses="character")
gaps <- lapply(strsplit(raw$ticks," ",fixed=TRUE),function(x) as.numeric(x)/1e22)

profile <- function(rows, first) {
  lengths0 <- lengths(rows)
  rank <- sequence(lengths0)
  ends <- pmin(lengths0+1L,9L)
  x <- unlist(rows,use.names=FALSE)
  nexts <- lapply(1:9,function(k) sort(x[rank>=first & pmin(rank,9L)==k]))
  list(final=tabulate(ends,nbins=9),more=nexts,n=length(rows))
}

train <- profile(gaps[raw$id=="train"],1L)
stopifnot(train$n==2341)
cat("panel,count,oracle\n")
for(key in setdiff(unique(raw$id),"train")) {
  first <- if(key=="rapid_from_nine") 9L else 3L
  group <- gaps[raw$id==key & lengths(gaps)>=first-1]
  test <- profile(group,first)
  v <- unique(c(0,1,unlist(test$more),unlist(train$more)))
  knots <- sort(v[v<=1])
  age <- head(knots,-1)+diff(knots)/2
  more <- function(g) length(g)-findInterval(age,g)
  all <- Reduce("+",lapply(train$more,more))
  q <- train$n/(train$n+all)
  loss <- numeric(length(age))
  continues <- numeric(length(age))
  for(j in first:9) {
    L <- train$final[j]
    p <- (L+q)/(1+L+more(train$more[[j]]))
    waiting <- more(test$more[[j]])
    loss <- loss + waiting*p*p + test$final[j]*(1-p)^2
    continues <- continues+waiting
  }
  floor <- continues/(test$n+continues)
  cat(sprintf("%s,%.13f,%.13f\n",key,
    sum(diff(knots)*loss)*1000/test$n,sum(diff(knots)*floor)*1000))
}
