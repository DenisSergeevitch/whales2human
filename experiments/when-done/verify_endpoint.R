# Independent integration. Sweep the union of every training and test
# breakpoint and count continuing prefixes directly at each rank.
args <- commandArgs(trailingOnly=TRUE)
stopifnot(length(args)==1L)
allrows <- read.csv(args[1], stringsAsFactors=FALSE, colClasses="character")
seqs <- lapply(strsplit(allrows$ticks," ", fixed=TRUE),function(y) as.numeric(y)/1e22)
stopifnot(all(lengths(seqs)>0), all(unlist(seqs)>0))
make_counts <- function(seqs, start) {
  n <- lengths(seqs)+1L
  ok <- n>=start
  n <- n[ok]
  seqs <- seqs[ok]
  continuing <- unlist(seqs,use.names=FALSE)
  ranks <- sequence(n-1L)
  gap <- lapply(1:9,function(j) sort(continuing[pmin(ranks,9L)==j & ranks>=start]))
  list(ends=tabulate(pmin(n,9),nbins=9),gaps=gap,n=length(n))
}
train <- make_counts(seqs[allrows$domain=="S19A"],1L)
stopifnot(train$n==2341)
alive <- function(x,age) sapply(x$gaps,function(s) length(s)-findInterval(age,s))
test <- function(seqs,first,h) {
  obs <- make_counts(seqs,first)
  knots <- sort(unique(c(0,0.25,h,unlist(obs$gaps),unlist(train$gaps))))
  knots <- knots[knots<=h]
  age <- head(knots,-1)
  scale <- diff(knots)*1000/obs$n
  A <- alive(train,age)
  X <- alive(obs,age)
  q <- train$n/(train$n+rowSums(A))
  p <- sapply(1:9,function(j) (train$ends[j]+q)/(1+train$ends[j]+A[,j]))
  truth <- obs$n/(obs$n+rowSums(X))
  risk <- function(pred) {
    if (is.vector(pred)) pred <- matrix(pred,nrow=length(age),ncol=9)
    a <- sum(scale*rowSums((pred^2)*X))
    b <- sum(scale*as.vector((1-pred)^2 %*% obs$ends))
    c(a+b,a,b)
  }
  ans <- c(risk(p),risk(q),risk(as.numeric(age>=.25)),risk(truth))
  stopifnot(abs(ans[10]-sum(scale*obs$n*(1-truth)))<1e-8)
  c(obs$n,ans)
}
cat("scenario,domain,n,count,count_early,count_late,pooled,pooled_early,pooled_late,hard,hard_early,hard_late,oracle,oracle_early,oracle_late\n")
for (variant in c("main","short","all_ranks","edges")){
  first <- if(variant=="all_ranks") 1L else 3L
  h <- if(variant=="short") 0.5 else 1
  for (domain in sort(unique(allrows$domain[allrows$domain!="S19A"]))) {
    use <- allrows$domain==domain & (allrows$edge=="0" | variant=="edges")
    values <- test(seqs[use],first,h)
    cat(paste(c(variant,domain,sprintf("%.13f",values)),collapse=","),"\n",sep="")
  }
}
