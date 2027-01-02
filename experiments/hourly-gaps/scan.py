"""Check an arbitrary single mark series, expressed in seconds, against a blind schedule."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from periodic import SEC, MS, Schedule, ticks
from check import targeted, classify, describe


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("marks", type=str,
                     help="one decimal time per line, or - for stdin")
    cli.add_argument("left",type=ticks,help="start of queried window")
    cli.add_argument("right",type=ticks,help="end of queried window")
    cli.add_argument("--period",type=ticks,default=3600*SEC)
    cli.add_argument("--variation",type=ticks,default=180*MS)
    cli.add_argument("--step",type=ticks,default=10*MS)
    cli.add_argument("--width",type=ticks,default=10*SEC)
    cli.add_argument("--jitter",type=ticks,default=SEC)
    cli.add_argument("--error",type=ticks,default=MS)
    cli.add_argument("--offset",type=ticks,default=0,help="absolute bound on table clock difference")
    cli.add_argument("--guard",type=ticks,default=1800*SEC,help="exclude this many seconds around query")
    cli.add_argument("--false",type=int,default=1,help="allowed spurious marks in each blind interval")
    args = cli.parse_args()
    if (args.width%2 or args.width<=2*args.error or args.period-args.variation<=args.width+2*args.jitter
            or min(args.variation,args.jitter,args.error,args.offset,args.guard,args.false)<0
            or args.step<=0 or args.step%2 or 2*args.variation%args.step):
        cli.error("Invalid times or period grid. Need positive even tick step dividing twice variation.")
    if args.left>args.right:
        cli.error("Reversed query")
    stream = sys.stdin if args.marks=="-" else Path(args.marks).open(encoding="utf8")
    with stream:
        times = sorted({ticks(s.strip()) for s in stream if s.strip()})
    if len(times)<2:
        cli.error("Need at least two distinct times")
    model = Schedule(period=args.period,variation=args.variation,step=args.step,
                     half=args.width//2,jitter=args.jitter,error=args.error,false=args.false)
    w = args.left,args.right
    center,ks = targeted(w,model,(times[0],times[-1]),args.offset,args.guard)
    status,cases = classify(times,center,ks,model,True)
    print("Complete other cycles",*ks)
    for label,verdict,example in zip(("Main","Lose-one"),status,cases):
        print(label,{"A":"insufficient cycles","E":"excluded","?":"unresolved","F":"example"}[verdict])
        if example:
            describe(label,example,times,model,sum(w)//2,w,args.offset)


if __name__ == "__main__":
    main()
