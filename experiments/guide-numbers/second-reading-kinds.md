# Kinds of a number that the lookup did not find

The lookup (`tools/check_guide_numbers.py`) takes each line of a guide and looks for the
line's numbers on the repository files that the same line links with a relative link.
A number it does not find there is sorted by a reader into exactly one kind.
Take the first kind in this order that holds.

| Kind | When |
| --- | --- |
| `label` | The digits are no quantity of a study: the version of a model or a program, a name. |
| `outside` | The line cites a web address (a run, a pull request, a page at a fixed commit, also a page of this repository written as a full address), and the number stands there. The tool opens no address. Say whether you opened the address and what it says. If a copy is in the repository, name it. |
| `elsewhere` | The number stands, as written or as a longer number that rounds to it, on a file that the guide links with a relative link on another line. Name the file. |
| `further` | The number stands on a file of the repository that the guide links nowhere, for example an output that the linked page links. Name the file. |
| `word` | A file linked on the line gives the same quantity in words ("nineteen", "a quarter"). |
| `computed` | The number follows by arithmetic from numbers on files that the guide links: a sum, a difference, a ratio, a fraction written as percent, a count of the rows of a linked table, a number rounded to a whole number or to a round figure. Give the arithmetic. |
| `own` | The guide's own count or choice. It stands nowhere else, and the guide does not say that it comes from a page. |
| `unsupported` | None of the above, and the pages the line links say something else or nothing about it. A possible stale or miscopied number. Say what the page says now, and check with `git log` on the page whether it was corrected after the guide was written. |
| `unsettled` | You could not settle it. Say what is missing. |

A kind says where the digits come from. If the digits are there but the guide's sentence
says something else about them than the source does (other unit, other group, other
direction), sort the number by where the digits come from and add a remark `MEANING:` with
what differs.
