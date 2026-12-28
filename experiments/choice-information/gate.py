"""A read-only count screen. Never consumes form labels. Python stdlib only."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from power import best


def screen(cap):
    if isinstance(cap,bool) or not isinstance(cap,int) or cap<0:
        raise ValueError("Use a nonnegative integer hard cap")
    def decision(n,shortfall_status="rule_out"):
        return {"benchmark_minimum":n, "shortfall":max(0,n-cap),
                "status":shortfall_status if cap<n else "inconclusive"}
    result={
        "maximum_distinct_form_bits":cap,
        "adaptive_conditional_odds_11_over_9":decision(614),
        "independent_match_50_to_55_percent":decision(617),
        "independent_match_with_90_percent_readable":{
            "random_half_of_missing":decision(678,"no_uniform_guarantee"),
            "random_quarter_of_missing":decision(801,"no_uniform_guarantee"),
            "no_recovery":"indistinguishable in the worst case at any count",
        },
        "interpretation":(
            "Use a fixed or pathwise cap on distinct answers. For the adaptive odds bound, "
            "all other conditional observation laws must agree at every identical past. "
            "rule_out excludes 80% power at 5% size in the specified model. "
            "For independent responses with known starts, equally likely cue directions, "
            "90% readability in each direction, perfect independent random rechecks and "
            "retained audit flags, no_uniform_guarantee excludes a single test "
            "meeting both targets over all permitted selection mechanisms. A known pair can "
            "be easier. Reaching a threshold is inconclusive. Leave the batch sealed."
        ),
    }
    if cap<=2500:
        result["independent_match_50_to_55_percent"]["best_power"]=float(best(cap)[2])
    return result


if __name__ == "__main__":
    cli=ArgumentParser(description="Supply only an authorized upper count of distinct answers. "
                      "Requires no identities, times, forms or files. See README.md before use.")
    cli.add_argument("cap",type=int,help="Fixed or pathwise cap, not the mean count")
    args=cli.parse_args()
    if args.cap<0:
        cli.error("cap must be nonnegative")
    print(json.dumps(screen(args.cap),indent=2))
