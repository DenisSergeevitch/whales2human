"""The studies of @kviz781 that take a number, or a pair, from each coda: rows, filter, measures and score of each, written down from the text of its plan and scorer.

SPEC[number] = list of (table, rows, clicks or filter, score, measure a, measure b, scale)
rows   whose row rules: "" those of the batch (one per table), or a letter for an older set, see rows() in reproduce.py
score  rho: rank correlation inside a date, mean over dates. level: mean inside a date. gap: mean of group a minus mean of group b. ratio: ln of the two medians
sign   -1 if the pull request takes the ratio the other way round than the cell"""

S = {}


def add(table, rows, score, lines):
    """lines: 'number clicks a [~ b]; ...'"""
    for x in filter(None, (y.strip() for y in lines.replace("\n", " ").split(";"))):
        n, f, rest = x.split(" ", 2); a, _, b = rest.partition(" ~ "); S.setdefault(int(n), []).append((table, rows, f, score, a.strip(), b.strip(), 1))


SHORT = {"L/1": "last gap / first gap", "E/I": "edge gaps / inner gaps", "CV": "unevenness", "D": "duration", **{f"{k + 1}/{k}": f"gap {k + 1} / gap {k}" for k in range(1, 9)}}
add("S02", "", "level", """4461 6 E/I; 4462 6 L/1; 4463 4 L/1; 4700 7 E/I; 4701 7 L/1; 4702 5 2/1; 4703 5 3/2; 4704 5 4/3; 4705 6 2/1; 4706 6 5/4; 4769 6 3/2; 4770 6 4/3; 4772 4 2/1; 4773 4 3/2;
  4802 7 2/1; 4803 7 3/2; 4804 7 4/3; 4805 7 5/4; 4806 7 6/5; 4820 8 L/1; 4821 8 E/I; 4184 5 E/I; 4186 5 L/1""")
add("S02", "", "rho", """4707 5 D ~ CV; 4771 6 D ~ CV; 4817 4 D ~ CV; 4819 7 D ~ CV; 4822 8 D ~ CV; 4837 4 D ~ L/1; 4838 5 D ~ L/1; 4839 6 D ~ L/1; 4844 7 D ~ L/1; 4848 8 D ~ L/1; 4876 4 D ~ 2/1; 4877 4 D ~ 3/2;
  4878 5 D ~ 2/1; 4879 5 D ~ 3/2; 4880 5 D ~ 4/3; 4892 6 D ~ 2/1; 4893 6 D ~ 3/2; 4894 6 D ~ 4/3; 4895 6 D ~ 5/4; 4897 7 D ~ 6/5; 4465 4+ D ~ part of first gap; 4466 4+ D ~ part of last gap;
  4185 4+ clicks ~ mean gap; 4187 5+ clicks ~ CV; 4188 5+ D ~ last gap / gap before""")
add("S01", "", "level", "4727 5R1 3/2; 4728 4 L/1; 4729 4 2/1; 4730 6 L/1; 4780 1+1+3 2/1; 4781 1+1+3 4/3; 4782 5R1 2/1; 4783 5R1 4/3; 4825 1+1+3 L/1; 4826 5R1 L/1"); add("S01", "", "level", "4726 1+1+3 3/2")
S[4726] = [S[4726][0][:6] + (-1,)]
add("S01", "", "rho", """4732 5 D ~ CV; 4785 4 D ~ CV; 4823 1+1+3 D ~ CV; 4824 5R1 D ~ CV; 4827 6 D ~ CV; 4861 1+1+3 D ~ 2/1; 4862 1+1+3 D ~ 3/2; 4863 1+1+3 D ~ 4/3; 4864 5R1 D ~ 2/1; 4865 5R1 D ~ 3/2; 4881 5R1 D ~ 4/3;
  4882 1+1+3 D ~ L/1; 4883 5R1 D ~ L/1; 4884 4 D ~ L/1; 4885 4 D ~ 2/1""")
add("S01", "", "gap", "4733 5 type 1+1+3 against 5R1 ~ D")
add("S01", "date as written", "level", "4181 1+1+3 4/3; 4183 5R1 L/1"); add("S01", "every row", "level", "4180 1+1+3 2/1; 4182 5R1 E/I"); add("S01", "every row", "rho", "4179 1+1+3 D ~ second half / first half")
S[4179] = [S[4179][0][:6] + (-1,)]
add("S782M", "", "level", """4709 5 L/1; 4711 5 E/I; 4712 4 2/1; 4713 4 3/2; 4717 4+ mean step; 4774 5 2/1; 4775 5 3/2; 4777 5 4/3; 4849 6 L/1; 4851 6 E/I; 4468 4 L/1; 4469 3 2/1; 4189 4 2/1; 4191 4 3/2""")
add("S782M", "", "rho", """4714 4 D ~ CV; 4715 4+ D ~ longest gap / shortest gap; 4778 5 D ~ CV; 4779 3 D ~ 2/1; 4807 4 D ~ 2/1; 4808 4 D ~ 3/2; 4809 4 D ~ L/1; 4810 5 D ~ L/1; 4811 4+ clicks ~ CV; 4852 6 D ~ CV; 4853 5 D ~ 2/1;
  4854 5 D ~ 4/3; 4898 5 D ~ 3/2; 4899 6 D ~ 2/1; 4900 6 D ~ L/1; 4901 6 D ~ 5/4; 4902 4+ D ~ mean step; 4467 4 D ~ share of first gap; 4470 4+ D ~ last minus first share; 4471 4+ clicks ~ middle spread / median gap;
  4190 4 D ~ share of last gap; 4192 4+ clicks ~ mean gap; 4193 4+ D ~ CV""")
add("S03", "", "rho", """4742 any clicks ~ second peak; 4743 any D ~ spread of second peak; 4744 any gap 2 ~ first peak; 4748 any mean gap ~ first peak; 4749 any clicks ~ second minus first peak; 4796 any first gap ~ second peak; 4797 any gap 2 ~ second peak;
  4798 any mean gap ~ second peak; 4799 any clicks ~ first peak; 4800 any mean gap ~ second minus first peak""")
add("S03", "", "gap", "4750 any vowel ~ first gap; 4751 any vowel ~ mean gap")
add("S03", "older", "rho", """4104 any first peak ~ second peak; 4106 any clicks ~ first peak; 4107 any clicks ~ share of other vowel; 4108 any D ~ spread of first peak; 4148 any D ~ drift of first peak; 4149 any D ~ second minus first peak;
  4150 any first gap ~ first peak; 4151 any last gap ~ first peak""")
add("S03", "older", "ratio", "4109 any vowel ~ D; 4152 any vowel ~ spread of first peak")
add("S19A", "", "rho", """4734 any clicks ~ SD of IPI; 4735 any clicks ~ SD / mean of IPI; 4736 any D ~ last minus first IPI; 4737 any first gap ~ mean IPI; 4738 any last gap ~ mean IPI; 4795 any D ~ range of IPI; 4869 any D ~ mean IPI; 4870 any clicks ~ mean IPI;
  4791 5 D ~ 2/1; 4792 5 D ~ 3/2; 4793 5 D ~ 4/3; 4794 5 D ~ CV; 4866 5 D ~ L/1; 4867 5 D ~ E/I; 4868 4 D ~ CV""")
add("S19A", "", "gap", "4739 any label of the wearer ~ D; 4740 any label of the wearer ~ clicks; 4741 any label of the wearer ~ mean gap")
add("S19A", "older", "rho", "4197 any D ~ median IPI; 4198 any mean gap ~ median IPI"); add("S19A", "older", "level", "4199 any ln last / first IPI")
for t in ("S02", "S782M", "S01", "S03"):
    add(t, "four seas", "rho", "4126 4+ clicks ~ share of last gap; 4127 4+ clicks ~ share of first gap; 4128 5+ D ~ unevenness of inner gaps"); add(t, "four seas", "level", "4129 5+ second half / first half")
SPEC = {n: [(t, r, f, s, SHORT.get(a, a), SHORT.get(b, b), g) for t, r, f, s, a, b, g in v] for n, v in S.items()}
