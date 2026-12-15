# SPDX-License-Identifier: MIT
"""Independent finite verifier. Only the Python standard library is required."""
from itertools import product
import json
from pathlib import Path


def require(ok, why):
    if not ok:
        raise ValueError(why)


def check(data):
    labels = ["F1","F2","F3","N1","N2","N3"]
    sites = ["Main hall","Garden","Atrium"]
    steps = [(100,150,350,300,150,400),(400,200,350,150,400,350),(300,400,200,350,400,250)]
    require(data["SPDX-License-Identifier"]=="CC-BY-4.0" and data["sites"]==sites
            and data["worlds"]==labels and data["extra_steps"]==list(map(list,zip(*steps))),"Fixture")
    require(data["fictional_watch_increments"]==[820,480,1100,900,450]
            and data["personal_allowance"]==4000 and data["remaining"]==250,"Watch")
    todo=set(product(["Tuesday","Thursday"],["date","route","sent"],range(0,401,50)))
    evaluated=0
    for row in data["audits"]:
        day,mode,cap = row["day"],row["mode"],row["cap"]
        require((day,mode,cap) in todo,"Unexpected or duplicate experiment")
        todo.remove((day,mode,cap))
        raw = (["West door"]*3+["East door"]*3)[::1 if day=="Tuesday" else -1]
        known = {"date":[""]*6,"route":["1","2","3"]*2,"sent":raw}[mode]
        valid = [{raw[i]:0, **{s:steps[j][i] for j,s in enumerate(sites) if steps[j][i]<=cap}}
                 for i in range(6)]
        def correct(plan):
            counts={}
            for i,spot in enumerate(plan):
                cell=counts.setdefault((known[i],spot),[0,0])
                cell[int(i>=3)]+=1
            return sum(max(pair) for pair in counts.values())
        def score(plan):
            return (correct(plan),sum(v[s] for v,s in zip(valid,plan,strict=True)))
        got = row["messages"]
        require(len(got)==6 and all(got[i] in valid[i] for i in range(6)),"Infeasible pickup")
        best=(7,999999)
        for plan in product(*valid):
            best=min(best,score(plan))
            evaluated+=1
        require(best==score(got)==(row["correct_of_six"],row["cost"]),"Suboptimal or inaccurate report")
        fixed=min(correct([s if s in valid[i] else raw[i] for i in range(6)]) for s in sites)
        require((row["direct"],row["best_fixed"])==(correct(raw),fixed),"Baseline mismatch")
        allowed={(labels[i],labels[j]) for i in range(3) for j in range(3,6)
                 if known[i]==known[j] and set(valid[i]).intersection(valid[j])}
        require(sorted(map(tuple,row["feasible_pairs"]))==sorted(allowed),"Missing or extra edge")
        used=set()
        for a,b in row["matching"]:
            require((a,b) in allowed and not {a,b}.intersection(used),"Invalid matching")
            require(got[labels.index(a)]==got[labels.index(b)],"Witnesses disagree")
            used.update((a,b))
        cover=set(row["cover"])
        require(cover<=set(labels) and all(a in cover or b in cover for a,b in allowed),"Invalid cover")
        require(len(cover)==len(row["cover"])==len(row["matching"])==6-best[0],"Bound not certified")
    require(not todo,"Missing experiment")
    # A receipt for the SAME original pin is re-read alongside a later route
    # number. Do not substitute the plan that knew about the number earlier.
    replay_days = set()
    for demo in data["replays"]:
        day = demo["day"]
        require(day in ("Tuesday", "Thursday") and day not in replay_days, "Replay day")
        replay_days.add(day)
        require(demo["cap"] == 250, "Replay allowance")
        at_cap = {r["mode"]:r["messages"] for r in data["audits"]
                  if r["day"]==day and r["cap"]==250}
        require(demo["original"] == at_cap["date"] and demo["planned"] == at_cap["route"],
                "Pin substituted")
        for measure, expected, pair_key, pins, codes in [
            ("before_code",3,"before_opposite_cases",demo["original"],[0]*6),
            ("late_code",5,"late_opposite_cases",demo["original"],[1,2,3]*2),
            ("anticipated_code",4,"planned_opposite_cases",demo["planned"],[1,2,3]*2),
            ("code_alone",3,None,[""]*6,[1,2,3]*2)]:
            views = list(zip(pins,codes,strict=True))
            accuracy = sum(max(views[:3].count(v),views[3:].count(v)) for v in set(views))
            require(accuracy == demo[measure] == expected, "Replay mismatch")
            if pair_key:
                require(demo[pair_key] == [(views[3:] if i<3 else views[:3]).count(v)
                        for i,v in enumerate(views)],"Missing or extra replay witnesses")
    require(len(replay_days)==2,"Missing day")
    return evaluated


if __name__=="__main__":
    n=check(json.loads(Path(__file__).with_name("evidence.json").read_text(encoding="utf-8")))
    print(f"PASS | independently checked {n:,} feasible plans and 54 certificates")
