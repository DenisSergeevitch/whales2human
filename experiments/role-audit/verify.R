# Refit with penalized iteratively reweighted least squares. Reconstruct both
# days' margins by matrix addition, replacing within-file pairs explicitly.
arg <- commandArgs(TRUE)
stopifnot(length(arg)==1)
read <- function(name, header=TRUE) read.csv(file.path(arg[1], name), header=header)
train <- as.matrix(read("train.csv", FALSE))
pred <- as.matrix(read("predictions.csv", FALSE))
cases <- read("cases.csv")
windows <- read("windows.csv")
want <- read("fail.csv")
x <- train[,-1]
y <- train[,1]
stopifnot(length(y)==780, sum(y)==305, nrow(pred)==2980, nrow(cases)==7754)

fit <- function(cols) {
    a <- x[,cols]
    mu <- colMeans(a)
    sd <- sqrt(colMeans(sweep(a,2,mu)^2))
    sd[sd <= 1e-10] <- Inf
    transform <- function(z) {
        h <- scale(z,center=mu,scale=sd)
        h[h>4] <- 4
        h[h< -4] <- -4
        cbind(1,h)
    }
    design <- transform(a)
    penalty <- diag(c(0,rep(10,length(cols))))
    beta <- rep(0,ncol(design))
    for (step in 1:80) {
        eta <- c(design %*% beta)
        p <- plogis(eta)
        w <- p*(1-p)
        old <- beta
        beta <- solve(crossprod(design,w*design)+penalty,
                      crossprod(design,y-p+eta*w))
        if(max(abs(beta-old)) < 1e-12) break
    }
    stopifnot(max(abs(beta-old)) < 1e-11)
    c(plogis(transform(pred[,2+cols]) %*% beta))
}
prob <- cbind(fit(c(1:3,6,8:11)),fit(1:11))
stopifnot(all(round(1e8*prob)==pred[,1:2]))
z <- round(1e8*prob)/1e8
v <- z[windows$feature,,drop=FALSE]
delta <- (v[,1]-windows$y)^2 - (v[,2]-windows$y)^2 - 1/200

n <- 399
one <- which(cases$a>=0 & cases$b<0)
stopifnot(identical(sort(cases$a[one]),0:398))
bad <- matrix(FALSE,n,n)
distance <- Inf
for (end in list(windows$listed,windows$file_end)) {
    sums <- rowsum(delta*end,windows$case_id)
    m <- rep(0,nrow(cases))
    m[as.integer(rownames(sums))] <- sums[,1]
    base <- which(cases$a<0)
    relative <- m-m[base][match(cases$file,cases$file[base])]
    for (date in c("May20","May23")) {
        start <- sum(m[base][cases$day[base]==date])
        stopifnot(start>0)
        single <- one[cases$day[one]==date]
        change <- rep(0,n)
        change[cases$a[single]+1] <- relative[single]
        day <- start+outer(change,change,"+")
        diag(day) <- start+change
        two <- which(cases$day==date & cases$b>=0)
        day[cbind(cases$a[two]+1,cases$b[two]+1)] <- start+relative[two]
        distance <- min(distance,abs(day[upper.tri(day,diag=TRUE)]))
        bad <- bad | (day<0)
    }
}
found <- which(bad & upper.tri(bad,diag=TRUE),arr.ind=TRUE)-1
stopifnot(distance>1e-12,nrow(found)==4923,nrow(want)==nrow(found),
          all(sort(400*found[,1]+found[,2])==sort(400*want$a+want$b)))
cat("IRLS probabilities",length(prob),"largest rounding gap",max(abs(prob-z)),"\n")
cat("Assignments",1+n*(n+1)/2,"failures",nrow(found),"least absolute margin",distance,"\n")
