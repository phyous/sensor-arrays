# Does a longer array actually separate two nearby sources?

**Sometimes.** In a computer experiment we switched off one receiver and tried to localize two radio sources less than half a degree apart near broadside. In a fresh sample, our original 72-spacing layout resolved both in 93.75% of trials. The 2025 reference managed 43.19%. A much stronger 66-spacing comparison reached 65.54%. The trial setup matters enormously. Doubling the separation in the initial experiment made everyone succeed. With 10° of unmodeled phase error the original 72-spacing design fell to 25.39% at the close separation.

All results are for simulations or analytical calculations. We did not measure an antenna, use a real signal or test all estimators. The 9.1% aperture gain is geometric. It does not guarantee a particular change in accuracy.

## What we compared

Each layout has 20 receivers. Both endpoints stay active. Delete just one of the 18 interior receivers, trying every possibility. The label 66 or 72 is the span in half-wavelengths. Unit spacing denotes half a wavelength.

| Label | Choice | Grid |
|---|---|---|
| J66 | [Kunchala and Patwari, Table 6](https://arxiv.org/abs/2507.10706) | Unit |
| N72 | First feasible 72 layout in the pilot search | Unit |
| N66 | N72 compressed to span 66 | 66/72 |
| B66 | Lowest worst-failure root Cramér–Rao bound among all feasible 66 layouts at the specified test point | Unit |
| B72 | Corresponding choice at 72 | Unit |
| B66s | B72 compressed to span 66 | 66/72 |

Positions for J66 and N72 are in [experiment.py](experiment.py). The selected B66 and B72 are in [best66.txt](best66.txt) and [best72.txt](best72.txt). Compression is a physical footprint control. It changes the grid and can increase mutual coupling in actual devices. The compressed layouts are outside the original integer-grid optimization.

## Information test

Write u = sin θ for an angle θ measured from broadside. For active coordinates x in half-wavelengths, use steering vector a(u)ⱼ = exp(iπxⱼu). Each snapshot is the sum of two complex steering vectors times independent circular complex Gaussian signals, plus independent circular complex Gaussian receiver noise. The default signal power is one for each emitter and the noise variance is one per receiver. This gives 0 dB per source. There are T = 128 independent snapshots.

For each geometry the covariance is R = p₁a₁a₁ᴴ + p₂a₂a₂ᴴ + νI. Evaluate the Fisher matrix for (u₁, u₂, p₁, p₂, ν), retaining both powers and the noise variance as unknowns. For derivatives Rᵢ we use Fᵢⱼ = T Re tr(R⁻¹RᵢR⁻¹Rⱼ), the proper complex Gaussian rule in [Wang and Nehorai, Eq. 15](https://arxiv.org/pdf/1605.03620#page=4). The root bound is the square root of half the trace of the leading 2 by 2 block of F⁻¹. It bounds root mean square error for locally unbiased estimation of the two spatial frequencies. It does not predict a probability of resolving both.

For separation 0.008, take the maximum root bound over the 18 failures. Minimize that number separately at each length. A common shift in u only conjugates the covariance and derivatives by a fixed diagonal unitary matrix, so the midpoint can be zero. Reflection permutes receivers and reverses the direction coordinates, leaving the score unchanged.

| Span L | Classes up to reflection | Minimum on original grid × 10⁶ | Minimum after scaling all designs to span 66 × 10⁶ |
|---:|---:|---:|---:|
| 66 | 122,098 | 781.30 | 781.30 |
| 67 | 27,323 | 761.60 | 785.74 |
| 68 | 5,496 | 740.59 | 787.96 |
| 69 | 927 | 723.13 | 792.69 |
| 70 | 130 | 705.00 | 795.97 |
| 71 | 23 | 699.70 | 813.78 |
| 72 | 4 | 691.18 | 827.14 |

The best bound improved by 11.53% going from 66 to 72 on the original grid. At equal physical span, the best 72 layout's bound was **5.87% higher** than B66. Longer arms largely explain the advantage in this particular metric. J66 had the largest worst-failure bound (994.12 × 10⁻⁶) within the 66 catalog. Comparing only against J66 would exaggerate the gain. The enumeration is discrete, while the ranking of the resulting designs uses floating-point arithmetic. [catalog.csv](catalog.csv) includes runner-up values, medians and optimizer positions.

For speed, [rankall.py](rankall.py) forms a 4-column matrix U of steering vectors and their derivatives. Write G = UᴴU. At unit signal and noise powers Woodbury gives W = UᴴR⁻¹U = G − G[:,0:2] · (I+G[0:2,0:2])⁻¹G[0:2,:]. Likewise UᴴR⁻²U = W − W[:,0:2]W[0:2,:]. This suffices for all trace products because the covariance derivatives are outer products of columns of U, apart from the identity noise derivative. We verified this against full sensor-space calculations.

## Resolution test

The array sees two far-field narrowband emitters with spatial frequencies m ± Δu/2, where m is uniform on [−0.35,0.35]. The estimator knows there are exactly two sources. It does not know their midpoint, spacing, powers or the noise level. For each scenario and failure rank we generate 128 data sets. Trials are independent across ranks and cases. Within a trial the same signal samples, midpoint, receiver noise and optional phase offsets apply across designs, pairing surviving sensors by their order. Each reported proportion pools 2,304 tests with equal weight for every failure rank.

**Method.** Estimate the physical covariance by averaging outer products. Average its entries separately for each signed difference. Form the Hermitian Toeplitz matrix whose (i,j) entry is the average at lag i−j. Use the two eigenvectors with largest absolute eigenvalues. This is the spatially smoothed coarray MUSIC signal subspace since the smoothed matrix is proportional to the square of the Toeplitz matrix ([Wang and Nehorai, Eqs. 5–7](https://arxiv.org/pdf/1605.03620#page=2), [Liu and Vaidyanathan](https://doi.org/10.1109/LSP.2015.2409153)). For the physical MUSIC control take the two leading eigenvectors of the raw sample covariance instead. Scan the whole visible u range by zero-padded FFT, masking bins outside [−1,1]. The squared norm of projection onto the two signal vectors ranks directions equivalently to the MUSIC spectrum. Choose the two highest strict local maxima. Score success only when both sorted estimates are within Δu/4 of their corresponding true values. A missing second peak is a failure.

**Initial sweep.** The primary 0.016 case, chosen before running the comparison, saturated both estimators at 2,304 of 2,304 successes for each of J66, N72 and N66. The sweep used 2,048 FFT bins. We also tried 0.008, 0.012, 0.020, 0.024 and two perturbations at 0.016. At 0.008 coarray MUSIC succeeded 41.54%, 92.97% and 80.69% respectively. Physical MUSIC gave 0.22%, 2.17% and 0.35%. This striking method dependence is one reason not to convert the aperture gain into a general resolution claim. See [trials.csv](trials.csv).

**Fresh data at a harder separation.** After observing the initial sweep, we retained Δu=0.008 (about 0.458° at broadside), added B66 and B72 and their footprint control, changed the seed, and increased the coarray grid to 8,192 FFT bins. The close separation is exploratory and selected for discrimination. No holdout outcomes entered the geometry selection. The phase case multiplies the signal at each receiver by an independent zero-mean Gaussian phase offset with 10° standard deviation, fixed within each trial. The unequal case reduces the higher-u source to −6 dB without phase errors.

| Design | Clean | 10° phase error | Weaker second emitter |
|---|---:|---:|---:|
| J66 | 43.19% | 2.52% | 2.47% |
| N72 | 93.75% | 25.39% | 17.27% |
| N66 | 83.94% | 10.03% | 5.95% |
| B66 | 65.54% | 4.08% | 3.04% |
| B72 | 84.33% | 12.46% | 10.46% |
| B66s | 66.80% | 3.73% | 3.47% |

Clean paired differences in percentage points with approximate pointwise 95% Monte Carlo intervals were N72 minus J66 +50.56 ± 2.17, N72 minus B66 +28.21 ± 2.10, B72 minus B66 +18.79 ± 2.34, and B66s minus B66 +1.26 ± 2.55. The latter is inconclusive. Despite the better Fisher bound, B72 underperformed N72 by 9.42 ± 1.65 points. A lower local error bound is not equivalent to fewer failures of a nonlinear peak-finding algorithm.

For paired success indicator differences D, [summarize.py](summarize.py) uses the variance of the average across 18 strata, Σᵣ s²(Dᵣ)/(128 × 18²) with unbiased within-rank sample variances. The displayed widths are 1.96 standard errors. They do not account for selecting a scenario, testing multiple conditions, or model uncertainty. A zero empirical standard error at saturation carries no guarantee of perfect performance. [holdout.csv](holdout.csv) records maximum absolute matched errors in u. [summary.txt](summary.txt) also reports sensitivity to tolerances of 0.001 and 0.003.

## Checks and reproduction

Run in a disposable copy with Python 3.12, uv, and a C++17 compiler supporting 128-bit unsigned integers. Numerical scripts pin NumPy 2.3.4. The supplied results can be checked without regenerating raw simulations.

~~~sh
uv run --python 3.12 summarize.py
uv run --python 3.12 validate.py
uv run --python 3.12 catalog.py
~~~

The catalog step reads the adjacent census folder. For the full experiment, regenerate the alternate candidate lists, rank and simulate as follows.

~~~sh
c++ -std=c++17 -O3 candidates.cpp -o candidates
./candidates 20 66 66 0 > all66.txt
./candidates 20 72 72 0 > max-layouts.txt
uv run --python 3.12 rankall.py > all-rank.txt
uv run --python 3.12 catalog.py > catalog.txt
uv run --python 3.12 experiment.py > run.txt
uv run --python 3.12 holdout.py
uv run --python 3.12 summarize.py > summary.txt
uv run --python 3.12 validate.py > validation.txt
~~~

The two generation runs each use roughly 30–45 CPU seconds locally. The last argument zero disables early stopping. The alternative search and main census share an outside-in pruning observation. Their complete canonical sets agree at 66 and 72. The two simulations each took under a minute locally. Rounding of eigenvectors and FFT scores can vary.

The [verification script](validate.py) recovered both directions from population covariances in all 108 layout/deletion combinations using physical and coarray estimators. Finite-difference derivatives gave relative discrepancies below 1.5 × 10⁻⁹ in root bounds. Explicitly smoothing overlapping lag windows matched the alternative projector to within 8.5 × 10⁻¹⁴ in Frobenius norm for 18 noisy cases. Direct steering scans recovered the same peaks as FFT scoring.

Mutual coupling, multipath, coherent emitters, uncertain source count, source bandwidth, varying arrival directions, calibration estimation, intermittent failures and other hardware effects remain untested. No experimental result establishes an engineering optimum across arrays or estimators.
