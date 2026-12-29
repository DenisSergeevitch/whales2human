# Independent check of chronological transfer via midpoint quadrature on
# the union of all distinct waiting-time steps. Requires no R packages.
args=commandArgs(trailingOnly=TRUE)
stopifnot(length(args)==1)
df=read.csv(args[1],stringsAsFactors=FALSE,colClasses="character")
x=lapply(strsplit(df$ticks," ",fixed=TRUE),function(r) as.numeric(r)/1e22)
dates=as.Date(df$day)
pool=function(v) {
  clicks=lengths(v)+1
  ends=tabulate(pmin(9L,clicks),nbins=9)
  k=pmin(sequence(clicks-1L),9L)
  all=unlist(v,use.names=FALSE)
  list(ends=ends, tails=split(all, factor(k,levels=1:9)), n=length(v))
}
survive=function(data, age){
  sapply(data$tails,function(g) length(g)-findInterval(age,sort(g)))
}
predict=function(last, later) {
  pooled=sum(last)/(sum(last)+rowSums(later))
  den=1+sweep(later,2,last,"+")
  (matrix(last,nrow=length(pooled),ncol=9,byrow=TRUE)+pooled)/den
}
sourcePool=pool(x[df$domain=="S19A"])
cat("domain,day,n,source,lengths,local,own_oracle\n")
for(tag in c("S02","S03")) {
  keep=df$domain==tag & df$edge=="0"
  for(d in sort(unique(dates[keep]))) {
    older=keep & as.numeric(dates)<=d-4
    if(!any(older)) next
    target=x[keep & as.numeric(dates)==d & lengths(x)>=2]
    if(!length(target)) next
    train=pool(x[older])
    test=pool(target)
    test$tails[1:2]=list(numeric(),numeric())
    bins=unique(c(0,1,unlist(sourcePool$tails),unlist(train$tails),unlist(test$tails)))
    bins=sort(bins[bins>=0 & bins<=1])
    age=(bins[-1]+head(bins,-1))/2
    S=survive(sourcePool,age)
    P=survive(train,age)
    # From lengths alone, a rank k<9 has a continuation iff n>k.
    sizes=lengths(x[older])+1L
    alive=c(sapply(1:8,function(k) sum(sizes>k)),sum(pmax(0,sizes-9)))
    stopifnot(all(alive==lengths(train$tails)))
    changed=sweep(S,2,alive/lengths(sourcePool$tails),"*")
    C=survive(test,age)
    loss=function(p) {
      early=rowSums(C*(p^2))
      late=as.numeric(((1-p)^2)%*%test$ends)
      sum((early+late)*diff(bins))*1000/test$n
    }
    best=test$n/(test$n+rowSums(C))
    v=c(loss(predict(sourcePool$ends,S)),loss(predict(train$ends,changed)),
        loss(predict(train$ends,P)),sum((1-best)*diff(bins))*1000)
    cat(paste(c(tag,as.character(as.Date(d,origin="1970-01-01")),test$n,sprintf("%.12f",v)),
              collapse=","),"\n",sep="")
  }
}
