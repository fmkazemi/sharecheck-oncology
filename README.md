<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# ShareCheck Oncology · A Ride Without the Reason

*“My sister knows I have cancer. I’d like her to pick me up on Tuesday. I’m not ready to talk to her about fertility.”*

A fictional health assistant removes the clinic name. But the patient's sister has already seen Tuesday on the calendar. Now she sees a pin at the West door. She knows which service uses that door on Tuesdays.

**What would let the patient see that disclosure before pressing Send?**

![Two possible visits produce one atrium pickup. Across six synthetic cases, a route number received later changes what the helper can infer.](example.svg)

## Try the story in one minute

1. Download and extract the repository. Open [demo.html](demo.html) locally in a browser with JavaScript enabled. No server or installation is needed.
2. Move through **The two clues**, **The same message**, and **One message later**. The third scene keeps a previously sent pin fixed and replays it beside a later route number.
3. In the simulator, reduce the allowance from 250 to 200 steps. Switch the helper's prior knowledge to include the route number, then the original door. See when the pickup message can protect every case and when it cannot.

Only the pickup text, pin and specified previous information are visible to the fictional helper. All comparisons and private visit labels belong to the person's own view. No invitation, message or record leaves the demo.

## Reproduce the main results

Use CPython 3.12.16 in a writable directory. There are no third-party packages, device connections, network calls, paid services or patient records. One command generates [evidence.json](evidence.json) and checks it with a second implementation.

```sh
python3 sharecheck.py
```

On Windows use `py -3.12 sharecheck.py`. Expected first line

```text
PASS | 54 audits | 32,040 feasible plans checked by direct enumeration
```

Run `python3 verify.py` to check the saved evidence separately. The verifier imports no generator code. It enumerates all deterministic plans independently, including the secondary objective of minimising total extra steps at the best guess rate. The count of checks includes repeated plans under different budgets and knowledge settings. The verifier also checks what the later route number reveals in both weekday schedules. The HTML contains the same fixed example data for local viewing. It is separate from the numerical evidence.

## Exactly what the recipient knows

* The service is either fertility counselling (F) or nutrition support (N). It is an appointment category, never a diagnosis, pregnancy, fertility status or test result.
* The day is Tuesday or Thursday. On Tuesday, F uses the West door and N the East door. On Thursday, the doors switch. The recipient knows this fictional timetable, the policy, the allowance and the equally weighted six cases for that day. Each purpose has three possible internal route codes. A code is a fictional path, not a health classification.
* The recipient sees the previous day and time, then the same generic pickup text, meeting point and map label. We model these normalised fields together, not a live calendar service. Additional settings disclose the route code or the previously sent original door. The helper does not see the private audit or the selected row. In real use a helper may know more.
* With equally likely days and routes, a day alone or original door alone leaves both purposes equally likely. The pair identifies the purpose. This designed schedule is a counterexample, not an estimate of how often clinics work this way.

## Real utility constraint, fictional numbers

The synthetic watch reports step increments of 820, 480, 1,100, 900 and 450. Against a personal allowance of 4,000 after reserving ordinary onward travel, this leaves 250 extra steps. It is an input preference, never an exercise target. The slider changes the scenario, not anyone's activity. No medical or navigation advice is given.

The table gives extra steps above the ordinary exit. Only listed alternatives are allowed. The direct door costs zero. All listed routes are assumed accessible, feasible by the same pickup time and compatible with the person's stated needs. The experiment never moves an appointment. In a real setting the assumptions would require verification.

| Private case | Main hall | Garden | Atrium |
|---|---:|---:|---:|
| F1 | 100 | 400 | 300 |
| F2 | 150 | 200 | 400 |
| F3 | 350 | 350 | 200 |
| N1 | 300 | 150 | 350 |
| N2 | 150 | 400 | 400 |
| N3 | 400 | 350 | 250 |

## A small proof the person can check

With 250 extra steps and the date known, pair F1 with N2 at Main hall, F2 with N1 at Garden and F3 with N3 at Atrium. Each pair gives the helper exactly the same calendar and message, including the pin. Every visible group contains equal numbers from the two categories. At 200, N3 cannot reach any common point. The equal split cannot hold for every output.

If the helper knows the route code, F1 and N1 must be paired with each other. The cheapest common point for this pair is Main hall, requiring a ceiling of 300. If the original door and day are already visible, changing a later pin cannot make that knowledge disappear.

| What the helper knows | Best correct guesses at 250 | Smallest allowance for all groups to balance |
|---|---:|---:|
| Date and time | 3 of 6 | 250 |
| Date, time and route code | 4 of 6 | 300 |
| Date, time and original door | 6 of 6 | Impossible |

With date and time known, a fixed meeting point with direct-door fallback gives 5 of 6 correct guesses at 250. The best single shared point that everyone can reach requires 400 extra steps at most. These bounds are specific to this finite model. An average of 4 of 6 can hide full disclosure for particular visits. The interface reports both the selected case and the average.

## The message that changes an earlier answer

Suppose the sister later receives a route number on a fictional pickup slip. There are three routes in each service. A number alone leaves both services equally likely. Read it next to the pin from the 250-step plan.

| Pin already shared | Which visits still fit that pin? | What if the route number travels later? |
|---|---|---|
| Main hall | F1 or N2 | 1 means F, 2 means N |
| Garden | F2 or N1 | 2 means F, 1 means N |
| Atrium | F3 or N3 | 3 still fits either service |

The later number identifies the service in four cases. The other two remain tied. The best average guess rises from 3/6 to 5/6. This exposed history cannot be recalled. If the twin anticipates that the number will be shared **before** choosing the pin, the best plan at the same limit yields 4/6. With 300 extra steps it can achieve 3/6. This last comparison assumes the pin has not yet been sent.

This replay is distinct from the simulator's plan for a helper who already knows the number. The numerical output keeps both decisions separate. Route numbers, the slip, clinic assignments and remaining step allowance are all fictional.

## How optimality is checked

Group histories by everything visible to the recipient. The best one-guess success rate is the sum of the larger category count in each group, divided by six. Draw an edge between opposite-purpose cases that can produce at least one identical feasible transcript. Within each group, pair off opposite cases. Each disjoint pair takes one correct guess away from a perfect score of six. A maximum matching therefore gives the largest possible reduction, because its pairs can each be assigned a common pin. Remaining cases can use their ordinary doors.

The file records the chosen pairs, a list of all feasible edges and a set of rows covering every edge. No disjoint matching can have more edges than there are rows in that cover. A cover of equal size to the chosen matching proves it is optimal. The verifier also checks every feasible plan directly. A truthful pickup is mandatory. Silence and fictitious pickup points are excluded. Guarantees apply only to these deterministic policies and recorded fields.

## From demonstration to research

This test has one calendar entry and one pickup per case, plus a separate replay of a later route number. The planned work concerns multiple releases, unequal probabilities, incomplete histories, realistic calendar fields, paraphrases and pooled recipients. The current code cannot certify arbitrary text, actual devices, hospital routes or a lifetime of releases. It provides no differential privacy guarantee. Do not upload real records here.

* [Hägglund et al., 2025](https://doi.org/10.3233/SHTI251047) studied cancer patients sharing records with informal caregivers.
* [Aïvodji et al., 2016](https://doi.org/10.1016/j.trc.2016.09.017) studied privacy-preserving meeting points. [Khazbak et al., 2020](https://doi.org/10.26599/TST.2020.9010010) addressed personalised location privacy.
* [RFC 5545](https://datatracker.ietf.org/doc/html/rfc5545) describes calendar fields. The benchmark's simplified fields have no live calendar integration.

OpenAI ChatGPT and Codex assisted with design, implementation, verification and writing. Both programs received AI assistance and use deterministic calculations. There is no claim of independent human replication. Code, including the interactive HTML, uses [MIT](LICENSE). The README, illustration and numerical evidence use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit ShareCheck contributors, link to the licence and indicate any changes.
