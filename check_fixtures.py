import json
with open("problem_fixtures_extended.json") as f:
    data = json.load(f)
problems = [x for x in data if x["model"] == "judge.problem"]
cases    = [x for x in data if x["model"] == "judge.testcases"]
print("Problems :", len(problems))
print("Test cases:", len(cases))
for p in problems:
    pk = p["pk"]
    pc = [c for c in cases if c["fields"]["problem"] == pk]
    vis = len([c for c in pc if not c["fields"]["is_hidden"]])
    hid = len([c for c in pc if c["fields"]["is_hidden"]])
    title = p["fields"]["title"]
    diff  = p["fields"]["difficulty"]
    itype = p["fields"]["input_type"]
    print("[%d] %-42s diff=%s  type=%-15s total=%d (vis=%d hid=%d)" % (pk, title, diff, itype, len(pc), vis, hid))
