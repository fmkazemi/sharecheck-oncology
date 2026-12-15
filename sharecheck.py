# SPDX-License-Identifier: MIT
"""ShareCheck Oncology. Exact, finite disclosure audit on a fictional cancer-centre pickup."""
import json
from itertools import combinations, product
from pathlib import Path
from verify import check

HERE = Path(__file__).resolve().parent
PLACES = ["Main hall", "Garden", "Atrium"]
ROWS = ["F1", "F2", "F3", "N1", "N2", "N3"]
COST = [[100,400,300],[150,200,400],[350,350,200],
        [300,150,350],[150,400,400],[400,350,250]]
DAYS = ["Tuesday", "Thursday"]
TRACE = [820, 480, 1100, 900, 450]  # fictional step increments before pickup
ALLOWANCE = 4000  # chosen in advance after reserving ordinary onward travel
MODES = ["date", "route", "sent"]


def direct(i, day):
    return "West door" if ((i < 3) == (day == "Tuesday")) else "East door"


def packet(i, place, day, mode):
    """Normalised fields. The recipient sees no audit, watch data or route costs."""
    memory = [day, "16:30"]
    if mode == "route":
        memory.append(ROWS[i][-1])
    if mode == "sent":
        memory.append(direct(i, day))
    return tuple(memory + ["Pickup", "Please meet me at the marked point.", place, place])


def performance(policy, mode, day):
    groups = {}
    for i, place in enumerate(policy):
        key = packet(i, place, day, mode)
        group = groups.setdefault(key, [0, 0])
        group[i // 3] += 1
    return sum(max(counts) for counts in groups.values())


def solve(cap, mode, day):
    # Join different purposes only if one feasible instruction yields identical views.
    edges = {}
    for f, n in product(range(3), range(3, 6)):
        options = []
        for j, place in enumerate(PLACES):
            if max(COST[f][j], COST[n][j]) <= cap and packet(f,place,day,mode)==packet(n,place,day,mode):
                options.append((COST[f][j] + COST[n][j], place))
        if options:
            edges[f,n] = min(options)
    possible = [sub for k in range(4) for sub in combinations(edges,k)
                if len({a for a,b in sub}) == k == len({b for a,b in sub})]
    pairs = min(possible, key=lambda sub:(-len(sub),sum(edges[p][0] for p in sub),sub))
    cover = next(sub for k in range(4) for sub in combinations(range(6),k)
                 if all(f in sub or n in sub for f,n in edges))
    raw = [direct(i,day) for i in range(6)]
    policy = raw[:]
    for f,n in pairs:
        policy[f] = policy[n] = edges[f,n][1]
    fixed = [[place if row[j] <= cap else raw[i] for i,row in enumerate(COST)]
             for j, place in enumerate(PLACES)]
    return dict(day=day, mode=mode, cap=cap, feasible_pairs=[[ROWS[a],ROWS[b]] for a,b in edges],
                matching=[[ROWS[a],ROWS[b]] for a,b in pairs], cover=[ROWS[i] for i in cover],
                messages=policy, correct_of_six=performance(policy,mode,day),
                direct=performance(raw,mode,day), best_fixed=min(performance(p,mode,day) for p in fixed),
                cost=sum(0 if p==raw[i] else COST[i][PLACES.index(p)] for i,p in enumerate(policy)))


def replay(day, cap):
    """Keep the original pin fixed. Reveal just the route number later."""
    original = solve(cap, "date", day)["messages"]
    planned = solve(cap, "route", day)["messages"]
    def visible_sizes(pins, mode):
        packets = [packet(i, pin, day, mode) for i, pin in enumerate(pins)]
        return [sum(other == message and (j < 3) != (i < 3)
                    for j, other in enumerate(packets))
                for i, message in enumerate(packets)]
    return {
        "day": day, "cap": cap,
        "original": original, "planned": planned,
        "before_code": performance(original, "date", day),
        "late_code": performance(original, "route", day),
        "anticipated_code": performance(planned, "route", day),
        "before_opposite_cases": visible_sizes(original, "date"),
        "late_opposite_cases": visible_sizes(original, "route"),
        "planned_opposite_cases": visible_sizes(planned, "route"),
        "code_alone": performance(["Same"]*6, "route", day)
    }


def run():
    current = ALLOWANCE - sum(TRACE)
    data = {"SPDX-License-Identifier":"CC-BY-4.0", "worlds":ROWS, "sites":PLACES,
            "extra_steps":COST, "fictional_watch_increments":TRACE, "personal_allowance":ALLOWANCE,
            "remaining":current, "replays":[replay(d,current) for d in DAYS],
            "audits":[solve(k,m,d) for d in DAYS for m in MODES for k in range(0,401,50)]}
    n = check(data)
    content = json.dumps(data,indent=2,ensure_ascii=False)+"\n"
    (HERE/"evidence.json").write_bytes(content.encode("utf-8"))
    print(f"PASS | 54 audits | {n:,} feasible plans checked by direct enumeration")
    for m in MODES:
        candidate = solve(current,m,"Tuesday")
        first = next((x["cap"] for x in data["audits"] if x["mode"]==m and x["correct_of_six"]==3),None)
        print(m, "| best guess at 250 steps:",candidate["correct_of_six"],"/ 6 | first balanced budget:",first)
    case = data["replays"][0]
    print("At 250 steps | pin only: {before_code}/6 | same pin plus later code: "
          "{late_code}/6 | planned for code: {anticipated_code}/6".format(**case))
    print("Open demo.html locally. Recheck the saved evidence with python3 verify.py")


if __name__ == "__main__":
    run()
