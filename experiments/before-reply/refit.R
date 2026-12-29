# Independent, base-R IRLS from the exported feature matrix.
args <- commandArgs(TRUE)
w <- read.csv(file.path(args[1],"primary.design.csv"), check.names=FALSE)
d <- read.csv(file.path(args[1],"primary.day.csv"), check.names=FALSE)
days <- as.character(read.csv(file.path(args[1],"dates.csv"))$date)
stopifnot(length(days)==nrow(w),nrow(w)==80811)
training <- w$train==1
test <- !training
stopifnot(all(training==(days<"20191024")),all(test==(days>="20191118")))
base <- as.matrix(w[,match("A_n0",names(w)):match("cos",names(w))])
mu <- colMeans(base[training,])
sd <- apply(base[training,],2,sd)*sqrt((sum(training)-1)/sum(training))
sd[sd<=1e-10] <- Inf
z <- scale(base,center=mu,scale=sd)
z[z>4] <- 4
z[z< -4] <- -4
own <- z[,!grepl("^A_|^angle$",colnames(z))]
fit <- function(x) {
    X <- cbind(1,x)
    p <- X[training,]
    y <- w$y[training]
    b <- rep(0,ncol(p))
    K <- diag(c(0,rep(10,ncol(p)-1)))
    for(i in 1:90) {
       old <- b
       eta <- c(p%*%b)
       u <- plogis(eta)
       v <- u*(1-u)
       b <- solve(crossprod(p,v*p)+K,crossprod(p,y-u+v*eta))
       if (max(abs(old-b)) < 1e-11) break
    }
    stopifnot(i<90)
    c(plogis(X%*%b))
}
pred <- list(own=fit(own),base=fit(z),cue=fit(cbind(z,w$fast)),placebo=fit(cbind(z,w$old)))
gap <- max(sapply(names(pred),function(k)max(abs(pred[[k]]-w[[k]]))))
stopifnot(gap<1e-8)
exposed <- test & w$fast==1
gan <- (w$y-pred$base)^2-(w$y-pred$cue)^2
gain <- tapply(gan[exposed],days[exposed],mean)
total <- tapply(gan[test],days[test],mean)
stopifnot(max(abs(total-d$overall))<1e-8,max(abs(gain-na.omit(d$cue)))<1e-8)
cat("rows",nrow(w),"probabilities",4*nrow(w),"max difference",gap,"\n")
cat("test days",length(total),"triggers",sum(exposed),"events",sum(w$y[exposed]),"gain by date",mean(gain),"pooled",mean(gan[exposed]),"\n")
