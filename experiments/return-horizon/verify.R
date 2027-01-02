# Fit all interval states again by penalized iteratively reweighted least squares.
args <- commandArgs(trailingOnly=TRUE)
stopifnot(length(args)==1)
load_local <- function(file) read.csv(file.path(args[1],file),check.names=FALSE)
state <- load_local("states.csv")
X <- as.matrix(state[,6:ncol(state)])
days <- unique(state$day)
grid <- read.csv(file.path(args[1],"calendar.csv"),header=FALSE)
N <- nrow(grid)
stopifnot(length(days)==15,nrow(state)==968,N==1935)
n <- nrow(state)
delta <- 0
checks <- 0
nfit <- 0
cache <- list()
fit <- function(A,b,y) {
  if(length(unique(y))==1L) return(rep((sum(y)+.5)/(length(y)+1),nrow(b)))
  centers <- colMeans(A)
  std <- apply(A,2,sd)*sqrt((nrow(A)-1)/nrow(A))
  std[std<=1e-10] <- Inf
  transform <- function(v) {
    txt <- scale(v,center=centers,scale=std)
    txt[txt>4] <- 4
    txt[txt< -4] <- -4
    cbind(1,txt)
  }
  Z <- transform(A)
  B <- transform(b)
  reg <- diag(c(0,rep(10,ncol(A))))
  beta <- numeric(ncol(Z))
  for(i in 1:100) {
    eta <- c(Z%*%beta)
    p <- plogis(eta)
    v <- p*(1-p)
    target <- v*eta+y-p
    nextBeta <- solve(crossprod(Z,v*Z)+reg,crossprod(Z,target))
    err <- max(abs(beta-nextBeta))
    beta <- nextBeta
    if(err<1e-11) break
  }
  stopifnot(err<1e-10)
  c(plogis(B%*%beta))
}
for(model in c("prefix","shape","timing","self","activity")) {
  cols <- switch(model,prefix=1:16,shape=1:19,timing=1:13,
                 self=c(2,4,5,8,10,11,12,13),activity=c(2,4,5,6,7,8,9,10,11,12,13))
  buf <- readBin(file.path(args[1],paste0(model,".bin")),integer(),n=n*N+1,size=4,endian="little")
  stopifnot(length(buf)==n*N)
  mat <- matrix(buf,nrow=n,byrow=TRUE)/1e8
  refit <- matrix(NA_real_,nrow=n,ncol=N)
  for(i in 4:14) {
    prior <- state$day %in% days[seq_len(i-1)]
    test <- if(i==14) state$population>=2 else state$day==days[i]
    # Train states are equivalent until an arrival or a loss of coverage.
    edge <- sort(unique(c(0,state$arrive[prior],1+state$cover[prior],N)))
    edge <- edge[edge>=0 & edge<=N]
    for(k in seq_len(length(edge)-1)) {
      t <- edge[k]
      rr <- prior & state$cover>=t
      y <- as.integer(state$arrive[rr]<=t)
      pred <- fit(X[rr,cols],X[test,cols,drop=FALSE],y)
      ans <- mat[test,(t+1):edge[k+1],drop=FALSE]
      delta <- max(delta,abs(ans-pred))
      refit[test,(t+1):edge[k+1]] <- round(pred*1e8)/1e8
      checks <- checks+length(ans)
      nfit <- nfit+1
    }
  }
  stopifnot(!anyNA(refit[state$population>=0,]))
  cache[[model]] <- refit
}
stopifnot(delta<2e-7,checks==sum(state$population>=0)*N*5)

# A different computation of the decision that fails on restoring clip seven.
st <- c(456L,1330L)
w <- 110139584936399981/188941391896625013
contrast <- function(j, exclude=FALSE) {
  v <- numeric(2)
  for (i in 1:2) {
    k <- st[i]
    idx <- state$population==j & state$cover>=k
    if(exclude) idx <- idx & state$drop7==0
    y <- state$arrive[idx]<=k
    v[i] <- mean((cache$prefix[idx,k+1]-y)^2 - (cache$shape[idx,k+1]-y)^2)
  }
  sum(c(w,1-w)*v)
}
v <- c(contrast(2),contrast(3),contrast(3,TRUE))
stopifnot(max(abs(v-c(.0050986965,.0023735356,.0050986965)))<1e-9)
cat("IRLS refits",nfit,"forecast cells",checks,"maximum discrepancy",delta,"\n")
cat("May20, May23, May23 without 7:",sprintf("%.8f",v),"\n")

# Score deletions for the four-group Self question. Keep the prediction
# matrices above, including the years used to train later forecasts.
# The two off-grid actions are inside open intervals, not at their left ends.
at <- c(701L,613L)
check_mass <- c(48543529687,1456470313)/50000000000
issued <- state$population>=0
excluded <- state$drop7==1
stopifnot(sum(issued)==923, sum(excluded)==24,
          all(state$population[excluded]==3),sum(!excluded & state$population==3)==19)
check_mix <- function(omit) {
  gains <- numeric(4)
  for(i in 1:2) {
    k <- at[i]
    score <- issued & !omit & state$cover>=k
    y <- state$arrive<=k
    z <- k+1L
    blend <- if(i==1) {
      .836179885*cache$timing[,z]+.163820115*cache$shape[,z]
    } else {
      .559802911*cache$activity[,z]+.440197089*cache$timing[,z]
    }
    loss <- (cache$self[,z]-y)^2-(blend-y)^2
    if(any(omit)) {
      may <- score & state$population==3
      stopifnot(sum(may)==18,sum(y[may])==1)
    }
    gains <- gains+check_mass[i]*sapply(0:3,function(g) mean(loss[score & state$population==g]))
  }
  gains
}
without <- check_mix(excluded)
restored <- check_mix(rep(FALSE,n))
stopifnot(max(abs(without-c(.00908517827,.00908517827,.01590789566,.02099469495)))<1e-10,
          identical(restored[1:3],without[1:3]), abs(restored[4]+.00134910163)<1e-10)
cat("Four-group Self without 7", sprintf("%.9f",without),
    "with 7 on May23",sprintf("%.9f",restored[4]),"\n")
