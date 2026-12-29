# How far can 20 receivers reach if one breaks?

[Read the eight-page paper](paper/paper.pdf) · [Source](paper/paper.tex) · [Signal experiment](experiment/README.md) · [Four optimal layouts](census/reliability.csv)

**Research draft, 29 December 2026.** The searches and simulations are internal. A specialist should verify both the results and priority.

A pair of receivers gives a measurement at a distance equal to the gap between them. On a line, we want a pair for every distance from one unit to the entire span. An important complication is that losing a single receiver can eliminate several pairs at once.

The [2025 comparison paper, Table 6](https://arxiv.org/pdf/2507.10706) has a 20-receiver layout spanning 66 units. We found four ways to reach **72 units**, identifying left-right reflections. All retain every spacing after any single interior receiver fails. Both endpoints must stay active. Our search excluded longer spans on an integer grid. A second search found the same maximum. With 21 receivers the limit rises to **79**.

Try the first 20-receiver solution, in half-wavelengths.

    0 1 2 3 4 10 12 14 21 29 36 43 48 51 56 61 66 67 71 72

The geometric result and the engineering results have different scopes.

* In a calibrated simulation with one failed receiver and two nearby sources, this example resolved both in 2,160 of 2,304 trials. The published example managed 995. A stronger span-66 comparator selected using an information bound managed 1,510. These trials use fresh data at a close spacing chosen after an easier pilot saturated. With 10° root mean square phase errors, our example's rate fell to 25.39%.
* We ranked all 156,001 robust integer layouts across spans 66–72 up to reflection. For this model, increasing the available physical length reduced the best worst-failure root error bound by 11.53%. Compressing the span-72 layouts into the span-66 footprint made their best bound 5.87% worse. The bound applies to locally unbiased estimators. It cannot predict a particular algorithm's success rate.
* The four maximizers differ under multiple failures. [Exact counts](census/reliability.csv) show a switch in the best layout at interior failure probability (7−√33)/4 under independent failures. Layout C wins below the switch and A above it for probabilities strictly between zero and one. This comparison covers the four maximizers. It does not optimize reliability over shorter arrays.

## Audit trail

1. [Census program](census/census.cpp) counts both orientations and handles the last two open receivers together. [Raw results](census/results) cover all apertures from the maximum to the pair bound for 6–20 receivers, plus smaller comparison apertures for 20. For 21 receivers we computed 76–90 and excluded 91–105 using an [integer Fourier inequality](census/bound.py). There are 179 case files. The field “double” counts finalists passing a multiplicity test after robustness-related pruning. It cannot be interpreted as a count of all twofold bases.
2. [Second search](crosscheck/fast.cpp) uses a different final-site rule, orientation reduction and an exact test of shared middle receivers. It checks optimal lengths, stopping at the first solution. [Earlier code](crosscheck/ruler.cpp) handles 11–17. [Experiment search](experiment/candidates.cpp) checks the complete sets at 66 and 72. All share an outer-distance observation and may share a conceptual error.
3. [Verification](verify.py) checks coverage, the full stored solutions by intersecting endpoint sets, both orientations, the independent comparisons and a direct brute-force reference at 6–9. [Failure calculation](census/reliability.py) counts surviving subsets. [Experiment guide](experiment/README.md) describes the model, trials and controls. No hardware measurements or formal proof-assistant claims are involved.

## Reproduce

Use a disposable copy. From this directory run the following with assertions enabled. The first two commands use only Python 3.10+. The paper and numerical checks need uv with Python 3.12 and Tectonic. Building enumerators requires C++17 with unsigned 128-bit integers and GCC or Clang bit-counting intrinsics.

~~~sh
python3 verify.py
(cd census && python3 reliability.py)
bash rebuild.sh
~~~

The default rebuild rechecks saved results and reruns the information ranking, summaries, figure generation and typesetting. It does not prove empty search branches from logs alone. For a full regeneration use the command below. Allow several CPU hours on a single core. Existing result tables will be replaced. Timing fields vary.

~~~sh
bash rebuild.sh full
~~~

Alternatively, from census run e.g. `bash run.sh 20 72 75` to run four apertures at once, with one process per aperture. The independent command in crosscheck is `bash cross.sh 79 90` for the twelve 21-receiver searches.

## Earlier work and what remains

[Liu and Vaidyanathan](https://doi.org/10.1109/ACSSC.2018.8645482) already posed robust minimum-redundancy arrays. [Kunchala and Patwari](https://arxiv.org/abs/2507.10706) reported optima through 15 and explicitly left 16 unresolved. [Patwari et al.](https://arxiv.org/abs/2512.24155) gave another table. A [2026 fixed-aperture paper](https://doi.org/10.1109/SPACE70111.2026.11741546) covers spans through 45 according to its indexed abstract. We could not verify its full text. A [single-failure verification tool](https://arxiv.org/abs/2604.23262) and [work on two failures](https://arxiv.org/abs/2509.07442) also precede this study.

The search covered robust arrays, restricted difference bases, twofold redundancy and sparse rulers. Some citation queries were rate limited. The candidate contribution is the finite classification and its controlled comparisons. The literature check cannot establish priority. The most decisive next checks would be an independently encoded proof of the exclusions and a hardware test with coupling and calibration errors.
