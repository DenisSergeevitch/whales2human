"""straight line with a 95% t interval"""
import numpy as np
from scipy.stats import t as tt
def ols(y,v):
    y=np.asarray(y,float);v=np.asarray(v,float);b,a=np.polyfit(y,v,1);r=v-a-b*y;n=len(y);se=np.sqrt((r**2).sum()/(n-2)/((y-y.mean())**2).sum());h=tt.ppf(.975,n-2)*se;return b,b-h,b+h
s=lambda q:'%+.3f (%+.3f to %+.3f)'%q
