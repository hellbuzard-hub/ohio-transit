"""Audit 11: are the words I quote still in the files people read? Run: python -B quotes.py"""
import os, re
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")); rd = lambda p: re.sub(r"\s+", " ", open(os.path.join(R, p), encoding="utf-8").read().replace("’", "'"))
A = "work/auditor/audit11/"; Q = [("report2.txt", ["the line would have to win about one in five of the trucks on I-71", "we would see about 3,090", "About 1,240 boxes a day (340 to 4,200, guess) already move inside Ohio, go far enough, fit a box and pass near the line", "Thirteen of the twenty new sites we found lie within a mile of the line", "With no federal help it wouldn't fit",
  "Only 35 of those still have our track at both ends", "the trip costs $358, and with swap yards that is a tie", "a truck trip costs about what our line does when a truck takes the last miles", "at 26% or less, our target of 25% cheaper fails", "537 million miles a year", "157 people a year", "11,970 in the two together", "10,974 in the two cables together", "Homes to buy, 12 + 3, side tracks", "All five cities joined | 2047 | 2043", "all five cities are joined about 2048, not 2043", "Yes, to each city's edge"]),
  ("pitch2.txt", ["the branches pay their own upkeep in 90 of 100 of our sums", "only 35 of those have our track at both ends"])]
for f, qs in Q:
    t = rd(A + f)
    for q in qs: print("OK  " if q in t else "GONE", f, "|", q)
for f, qs in (("work/lead/public_readme.md", ["The branches pay their own upkeep in 90 of 100 of our sums"]), ("web/index.html", ["All five cities, every cart built", "of them with our track at both ends"]), ("web/data/facts.js", ["1.4 miles from the line", "4 miles south of the line", "Trucks bring the iron to our line, 25 miles"]), ("web/data/china.js", ["a truck trip costs about what our line does when a truck takes the last miles"]), ("web/real/life.js", ["Door to door it took", "Cart works, Jeffersonville"]), ("work/branch-plan/report.md", ["First line only, unchanged"]), ("work/build-planner/report.md", ["a new assembly shop near Springfield", "750 cars a year"]), ("work/route-branches/report.md", ["through a Strongsville housing estate"]), ("work/route-own/build.py", ["end of the line: both tracks leave the middle"])):
    t = rd(f)
    for q in qs: print("OK  " if q in t else "GONE", f, "|", q)
