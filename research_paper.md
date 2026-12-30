# A Context-Aware Visual Analytics of Formula 1 Driver Performance: Race Pace, Consistency and Qualifying-to-Race Differences Across the 2026 Season

| **Jayant Kumar Singh** | **Sonu Kumar Singh** | **Dr. Mallikharjuna Rao K** |
|:---:|:---:|:---:|
| *M.Tech Scholar*<br>Dept. of CSE<br>IIIT Naya Raipur<br>Chhattisgarh, India | *M.Tech Scholar*<br>Dept. of CSE<br>IIIT Naya Raipur<br>Chhattisgarh, India | *Assistant Professor*<br>Dept. of Data Science & AI<br>IIIT Naya Raipur<br>Chhattisgarh, India<br>`mallikharjuna@iiitnr.edu.in` |

---

## Abstract

Conventional Formula 1 comparisons rely mainly on World Drivers' Championship (WDC) points, race finishing positions, qualifying ranks, and single fastest laps. These metrics are easy to read, but they mix driver execution with car performance, tyre strategy, weather shifts, and race interruptions such as Safety Cars. This study builds a reproducible, context-aware visual analytics framework for the 2026 Formula 1 season (23 Grands Prix, 26,909 raw Race laps, 7,672 raw Qualifying laps, 25 drivers, and 11 constructors), combining lap timing, weather, and race-control records from `TracingInsights/2026` with official classifications from Jolpica-F1.

Transparent boolean filtering retains 21,401 clean green-flag Race laps (79.53%). From these clean laps, we calculate lap-matched field pace deltas, strict compound-and-tyre-age-matched pace deltas, `(Round, Team, lap)` teammate comparisons, fuel-and-wear-detrended intra-stint consistency (scaled MAD, IQR, and CV), and normalized qualifying-to-race metrics. As an extension, we also process a selective high-frequency telemetry archive (`7,470` laps, `4,872,698` samples, ~410 MB Parquet) covering all 23 Qualifying sessions (`493` push laps) and eight benchmark Race events (`6,977` clean laps).

Kruskal-Wallis tests confirm that constructor differences explain most clean race pace variance ($\eta^2_H = 0.857$, $p = 5.50 \times 10^{-41}$), while Safety Car periods slow running by a median $+42.4\%$ relative to green-flag medians. Qualifying position strongly predicts classified finishes ($\rho = 0.8248$, $p = 1.35 \times 10^{-101}$). However, paired teammate tests expose strong Saturday-to-Sunday shifts: Andrea Kimi Antonelli (`ANT`) outpaced Mercedes teammate George Russell (`RUS`) by $-0.289\%$ in race pace ($p = 0.00015$) despite a near-even qualifying record ($p = 0.656$). Combining race pace, consistency, qualifying, and race execution into the proposed *2026 Context-Aware Driver Performance Index (CADPI)* for the 22 drivers with $\ge 10$ starts, Max Verstappen (`VER`, Red Bull Racing) ranks first overall (84.63) ahead of 2026 champion `ANT` (#2, 73.96) and Lando Norris (`NOR`, #3, 67.24). This top-two ordering remains invariant across seven weighting scenarios, three execution variants, exploratory telemetry-augmented `CADPI-T` ($\rho = 0.9661$), and 100% of 1,000 Monte Carlo $\pm 10\%$ weight perturbations. All outputs connect to eight core publication figures, two interactive HTML plots, and a seven-page interactive Streamlit dashboard.

---

## Keywords

Formula 1, Visual Analytics, Context-Aware Evaluation, Race Pace, Driver Consistency, Qualifying-to-Race Analysis, Teammate Comparison, Telemetry Analytics, Sensitivity Analysis, 2026 Season

---

## 1. Introduction

Formula 1 is a multivariate sport in which 22 cars compete across 23 circuits that vary in lap length, corner layout, surface grip, and weather. Public standings usually evaluate drivers using World Drivers' Championship (WDC) points, finishing positions, qualifying results, or fastest lap times. Yet those summary metrics compress an entire race weekend into a single value and treat all laps as directly comparable.

In practice, every lap time reflects surrounding race context. A slow lap can result from a pit-lane entry, a Safety Car queue, worn tyres, or wet asphalt rather than driver mistakes. Meanwhile, a midfield driver finishing P14 every Sunday may outperform their teammate consistently while earning zero championship points. Across the 2026 season (featuring 23 Grands Prix, two Spanish events (`Barcelona Grand Prix` and `Spanish Grand Prix` at Madring), a wet-to-dry Sepang-hosted `Bahrain Grand Prix in Malaysia`, and mid-season driver substitutions), comparing raw outcomes without context can mislead analysts.

This study develops an explainable, reproducible visual analytics pipeline to evaluate 2026 Formula 1 driver performance across four dimensions: context-aware race pace, intra-stint consistency, qualifying-to-race translation, and a multi-dimensional composite ranking (`CADPI`). The research addresses four specific problems in conventional motorsport evaluation:
1. Points and finishing positions conflate driver skill with chassis speed, as constructor differences explain roughly 86%–88% of result variance [1, 2].
2. Unfiltered lap averages mix clean green laps with pit stops, Lap 1 traffic, Yellow flags, Virtual Safety Cars (VSC), and Safety Cars.
3. Raw lap times in seconds cannot be compared across circuits (~81 s at Monza vs. >105 s at Spa), tyre compounds, or fuel loads.
4. Single metrics miss trade-offs between Saturday qualifying speed, Sunday race smoothness, and position recovery.

Accordingly, this paper evaluates five core research questions:
- **RQ1:** How does clean green-flag race pace vary across drivers and teams once circuit length, interruptions, and tyre conditions are controlled?
- **RQ2:** How consistent are drivers within stints, across compounds, and across events when fuel burn and tyre wear trends are removed?
- **RQ3:** How strongly do qualifying pace and starting grid position translate into Sunday race pace and finishing outcomes, especially relative to teammates?
- **RQ4:** To what extent do track conditions, weather, and tyre wear alter observed pace comparisons?
- **RQ5:** How robustly does a multi-dimensional index (`CADPI`) rank drivers compared with official WDC points under alternative weightings and exploratory high-frequency telemetry?

Rather than building black-box predictive machine learning models, the project prioritizes transparent formulas, statistical tests at proper aggregation units, and interactive visual exploration across a seven-page dashboard.

---

## 2. Background and Related Work

A standard Formula 1 Grand Prix weekend includes Practice sessions, three-part Qualifying (`Q1`, `Q2`, `Q3`), Sprint events on six weekends, and the main Sunday Grand Prix. Qualifying measures single-lap peak speed on minimal fuel and fresh soft tyres, while the Grand Prix evaluates sustained pace, tyre preservation, and racecraft over ~305 km. FastF1 timing records label track states (`'1'` Green, `'2'` Yellow, `'4'` Safety Car, `'5'` Red Flag, `'6'/'7'` VSC) alongside tyre compound (`SOFT`, `MEDIUM`, `HARD`, `INTERMEDIATE`) and tyre age (`life`). Because teammates share essentially the same car and power unit on a given weekend, within-team baselines offer practical control against constructor differences, though asymmetric upgrades and split pit strategies still occur.

We reviewed **18 peer-reviewed publications (2008–2026)** spanning driver-constructor modeling, tyre strategy, qualifying translation, visual analytics, and composite ranking theory [1–18], plus the primary data repository [19]. Table 1 summarizes the four main research streams.

| Thematic Stream | Representative Papers | Main Methods | Key Takeaways | Gaps Relative to This Study |
|---|---|---|---|---|
| **Driver vs. Constructor Modeling** | Bell et al. (2016) [1]; van Kesteren & Bergkamp (2023) [2]; Fry et al. (2026) [3] | Multilevel models; Bayesian rank-ordered logit; Normal benchmarks | Car tier accounts for ~86%–88% of result variance; teammate links are key | Uses race-end positions only; lacks lap pace, tyre wear, and consistency context |
| **Tyre Degradation & Strategy** | Cappello & Hoegh (2025) [4]; Todd et al. (2025) [5]; Heilmeier et al. (2020) [6]; Carrasco Heine & Thraves (2023) [7]; Sasikumar et al. (2025) [8]; Fieni et al. (2025) [9]; Brennand et al. (2026) [10] | State-space models with skewed-$t$ errors; Explainable ML; DP/MINLP/GA | Lap errors are heavy-tailed (supporting MAD); temperature and SC shift wear | Focuses on pit-stop optimization rather than cross-season driver comparison |
| **Qualifying-to-Race Translation** | Weissbock & Mills (2025) [11]; Grover (2022) [12] | Ordinal regression; Spearman rank correlation | Qualifying grid strongly predicts finishes and varies by track | Rank-focused; does not compare normalized qualifying pace vs. green race pace |
| **Rankings & Visual Analytics** | Rigotti de Faria & Ferreira (2024) [13]; Lampprecht et al. (2019) [14]; Perin et al. (2018) [15]; Nardo et al. (2008, OECD) [16]; Du & Yuan (2021) [17]; Bastin & Healey (2025) [18] | PageRank networks; Linked dashboards; Composite indicator sensitivity | Linked views expose hidden patterns; composite indices need sensitivity checks | Prior F1 tools relied on pre-telemetry Ergast data without tyre, SC, or MCDA sensitivity testing |

Earlier work examined these elements separately. Multilevel ranking models analyze final classifications without lap-level tyres or track conditions [1, 2], while tyre studies optimize single-race pit calls [4, 5, 8]. Interactive visualization tools like Lampprecht et al. [14] explored historical lap timing without modern tyre, weather, telemetry, or sensitivity checks. This research addresses that integration gap: combining 23-round clean pace matching, detrended stint consistency, teammate normalization, selective high-frequency telemetry, OECD-style weight sensitivity, and a seven-page dashboard inside one reproducible open workflow.

---

## 3. Dataset and Preprocessing

### 3.1 Sources and Season Coverage
Timing, weather, corner geometry, and race-control files come from a sparse clone of `TracingInsights/2026` (`dataset/2026/`, Apache-2.0 License) [19]. Official post-penalty starting grids (`grid == 0` marking pit-lane starts), classified race finishes, Q1/Q2/Q3 times, and final championship points were fetched from the Jolpica-F1 API (`data/raw/jolpica_2026/`).

Coverage audits confirm **23 / 23 Grands Prix** from March 8, 2026 (Australia) to December 6, 2026 (Abu Dhabi), with **0 missing Qualifying or Race sessions**. Pre-Season Testing and six Sprint sessions are excluded from the primary pipeline. The season includes **25 unique drivers** across **11 constructors** (`506` Race entries, `501` Qualifying entries), totaling **26,909** raw Race laps and **7,672** raw Qualifying laps (`2,241` valid push laps within `107%` of session best). Mid-season seat changes occurred at Red Bull/Racing Bulls (`LAW` drove Rounds 12–14 at Red Bull replacing `HAD`, while `TSU` drove Rounds 12–14 at Racing Bulls) and Haas (`OCO` Rounds 1–18, `HIR` Round 19, `CAM` Rounds 20–23). Team and event naming differences (`Alpine F1 Team`, `Cadillac F1 Team`, `RB F1 Team`, `Red Bull`, `São Paulo`, and `Bahrain`) were standardized across both sources, with `0` Qualifying best-lap mismatches $>0.01\text{ s}$ across 501 paired entries.

### 3.2 Transparent Race Lap Filtering
No lap observations are silently discarded (`notebooks/01_data_loading_and_cleaning.ipynb`). Every raw Race lap carries explicit boolean flags splitting all `26,909` laps into 11 mutually exclusive categories (Table 2).

| Classification Category | Lap Count | Share (%) | Analytical Role |
|---|---:|---:|---|
| **Clean Green-Flag Laps (Retained)** | **21,401** | **79.53%** | Primary Race Pace & Consistency dataset |
| Safety Car Periods (`status` contains `'4'`) | 1,333 | 4.95% | Track-condition context analysis |
| Pit-In / Pit-Out Laps (`pin`/`pout` non-null) | 1,117 | 4.15% | Excluded (pit speed limit) |
| Virtual Safety Car (`status` `'6'`/`'7'`) | 1,038 | 3.86% | Track-condition context analysis |
| Yellow Flag Sectors (`status` contains `'2'`) | 897 | 3.33% | Track-condition context analysis |
| Lap 1 Standing Start (`lap == 1`) | 409 | 1.52% | Excluded (launch congestion) |
| Steward Deleted (`del == True`) | 391 | 1.45% | Excluded (track-limit infringement) |
| Invalid / Null Timing (`time` null) | 179 | 0.67% | Incomplete crash/retirement laps |
| Red Flag Affected (`status` contains `'5'`) | 76 | 0.28% | Excluded (session neutralized) |
| Statistical Pace Outliers (`0.93x`–`1.07x`) | 44 | 0.16% | Isolated excursions within `(Round, Driver, Compound)` |
| Timing Sync Anomaly (`iacc == False`) | 24 | 0.09% | Unsynced sector anomalies (e.g., Monza Lap 5) |
| **Total Raw Race Laps** | **26,909** | **100.00%** | All raw laps |

Screening outliers inside `(Round, Driver, Compound)` avoids falsely dropping wet `INTERMEDIATE` laps against slick tyres across the four wet/mixed events. Comparing the `0.93x`–`1.07x` threshold against a **Robust Modified Z-Score** (`|time - median| > 4.5 * max(1.4826 * MAD, 0.01 * median)` outside `+/-3%`, flagging 76 laps) changed driver median deltas by at most `0.00554%` with Spearman $\rho = 1.000000$.

---

## 4. Methodology

### 4.1 System Pipeline and Dashboard Architecture
The modular Python workflow runs across seven sequential Jupyter notebooks (`01_data_loading_and_cleaning.ipynb` through `07_figures.ipynb`), separating immutable raw data (`dataset/2026/`), cleaned CSV and partitioned Parquet caches (`data/processed/`), shared dashboard telemetry helpers (`src/helpers.py`), eight core static 300-DPI figures plus two interactive HTML plots (`figures/`), and a seven-page Streamlit dashboard (`dashboard/app.py`). All code, notebooks, processed tables, and the dashboard are available at https://github.com/JayantKSingh/Context-Aware-Visual-Analytics-of-Formula-1-Driver-Performance.

**Figure 1** (`fig26_methodology_architecture_diagram.png`) answers how raw timing, classification, and high-frequency sensor files are integrated without contaminating primary metrics. A multi-stage directed flowchart was chosen so data provenance, exclusion checks, and the parallel telemetry branch can be traced sequentially across Notebooks `01–07`. It shows six stages running from multi-source ingestion and 11-category filtering down to CADPI sensitivity verification, statistical tests, and the seven-page dashboard.

![End-to-End Context-Aware Formula 1 Visual Analytics Pipeline](figures/fig26_methodology_architecture_diagram.png)
*Figure 1: Six-stage visual analytics workflow across Notebooks `01–07`, linking raw 2026 JSON datasets, boolean cleaning, pace/consistency metrics, CADPI sensitivity checks, statistical tests, and the seven-page Streamlit app.*

### 4.2 Performance Metrics and Statistical Controls
1. **Lap-Matched Field Pace Delta:** To control circuit length, race fuel burn, and drying track evolution simultaneously, each clean green lap $l$ in Round $r$ with $\ge 5$ clean cars is expressed relative to the same-lap field median:
$$\Delta^{\text{field}}_{r,d,l} = 100 \times \frac{t_{r,d,l} - \text{median}_{j}(t_{r,j,l})}{\text{median}_{j}(t_{r,j,l})}$$
Negative percentages represent faster pace. To verify whether compound or tyre wear biases this field baseline, we also test a stricter **Compound + Tyre-Age Matched Delta**, matching peers on identical `(Round, lap, compound)` within $\pm 5$ laps of tyre age (`life`).
2. **Detrended Stint Consistency:** Steady fuel burn and tyre wear drift lap times monotonically within a stint. Therefore, inside every clean stint ($\ge 6$ clean laps), we fit a linear regression (`time ~ lap`) and compute the **Detrended Stint Scaled MAD** ($1.4826 \times \text{median}(|r_i - \text{median}(r)|)$ in seconds) alongside IQR, CV (`%`), and cross-event pace standard deviation.
3. **Qualifying-to-Race and Teammate Normalization:** Best qualifying times are normalized per round as percentage deltas against the event qualifying median (`QualFieldDeltaPct`). Pit-lane starts (`grid == 0`) are assigned `max_grid + 1` to calculate `PositionsGained` on classified finishes (`N = 408`, of which `404` carry official Qualifying times). For teammate control (`(Round, Team)`), drivers are paired on identical green Race laps (`TeammateDeltaPct`) and shared Qualifying rounds (`TmQualDeltaPct`).
4. **Statistical Testing Units:** To avoid pseudoreplication across `21,401` laps or `4.87 million` telemetry samples, inferential tests (`notebooks/05_driver_ranking_cadpi.ipynb`) run strictly at aggregated units: event ($N = 23$), event-team ($N = 252$), dry stint ($N = 1,017$), event-driver pairs (`Wilcoxon signed-rank`), or eligible season drivers ($N = 22$, bootstrap 95% Spearman CIs over 2,000 resamples).

Algorithm 1 summarizes how the clean laps, the pace delta, and the stint consistency are computed.

```text
Algorithm 1: Context-aware race pace and stint consistency
Require: Race laps L with time, lap number, status, tyre compound, tyre age, pit and timing flags
Ensure:  Pace delta Delta^field per clean lap and detrended scaled MAD per stint
 1: Flag every lap in L with Boolean columns; no row is deleted
 2: C <- laps with valid time, not steward-deleted, not FastF1-generated (ff1G = False),
         not Lap 1, not a pit lap, accurate timing (iacc = True), and green status
 3: for each group (r, d, c) of Round, Driver, Compound in C do
 4:     m <- median(t) of the group
 5:     Flag and exclude pace outliers with t < 0.93 * m or t > 1.07 * m
 6: end for
 7: for each Round r and lap number l with at least 5 clean cars do
 8:     M_{r,l} <- median_j(t_{r,j,l})
 9:     Delta^field_{r,d,l} <- 100 * (t_{r,d,l} - M_{r,l}) / M_{r,l} for every driver d
10: end for
11: for each stint in (Round, Driver, Team, Stint, Compound) with at least 6 clean laps do
12:     Fit a linear regression t ~ lap and take the residuals e_i
13:     MAD_stint <- 1.4826 * median(|e_i - median(e)|)
14: end for
15: Aggregate to median per event (requiring >= 5 clean laps per event for pace),
    then median per driver across events
```

### 4.3 Context-Aware Driver Performance Index (CADPI)
To guard against small-sample extremes, CADPI includes the **22 drivers with $\ge 10$ race starts** (excluding substitutes `CAM`: 4, `TSU`: 3, `HIR`: 1; verified identical across `8`, `10`, and `12`-start cutoffs). Each sub-metric is oriented so higher values indicate stronger performance and scaled linearly onto `[0, 100]` using Min-Max normalization (validated against Z-score standardization at $\rho = 0.9774$):
- **Race Pace (35%):** 50% Field-Relative Clean Pace + 50% Teammate-Relative Clean Pace.
- **Race Consistency (25%):** 50% Detrended Stint MAD + 25% Field-Delta MAD + 25% Cross-Event Pace SD.
- **Qualifying Performance (20%):** 40% Field-Relative Qualifying Pace + 40% Teammate Qualifying Delta + 20% Qualifying H2H Win Rate.
- **Race Execution (20%):** 40% Classified Positions Gained + 40% Teammate Classified Race Win Rate + 20% Mean Net Overtakes.

CADPI is proposed as a transparent analytical indicator rather than an official championship ranking. Stability is evaluated across **7 structured weight scenarios**, **3 alternative Race Execution definitions**, and **1,000 Monte Carlo random perturbations** ($\pm 10\%$ around baseline weights).

Algorithm 2 lists the full ranking and sensitivity procedure.

```text
Algorithm 2: CADPI computation and sensitivity testing
Require: Driver-level metrics from Algorithm 1, qualifying deltas, teammate results,
         positions gained, net overtakes
Ensure:  CADPI score and rank per eligible driver, with rank stability under changed weights
 1: Keep drivers with at least 10 race starts (N = 22)
 2: w <- (0.35, 0.25, 0.20, 0.20) for Race Pace, Consistency, Qualifying, Race Execution
 3: for each sub-metric x of the four dimensions do
 4:     if lower values are better (pace delta, MAD, SD) then
 5:         x <- -x
 6:     end if
 7:     s <- 100 * (x - min x) / (max x - min x)
 8: end for
 9: for each dimension k do
10:     S_k <- weighted sum of its scaled sub-metrics (weights as listed in this section)
11: end for
12: CADPI_d <- sum_k w_k * S_{k,d}; rank drivers in descending order
13: Repeat across 7 weight/teammate scenarios and 3 alternative Race Execution definitions
14: for i = 1 to 1000 do
15:     Draw w_tilde <- clip(w + U(-0.10, 0.10), 0.05, 0.70)
16:     Normalize w' <- w_tilde / sum_k w_tilde_k
17:     Rank drivers by sum_k w'_k * S_{k,d} and store the ranks
18: end for
19: Report Spearman rho (with Kendall's tau and max shift) for scenarios/variants,
    plus min-max/P05-P95 rank bands and top-1/top-3 share across Monte Carlo runs
```

### 4.4 Interactive Visual Analytics Dashboard
A seven-page Streamlit dashboard (`dashboard/app.py`) reads processed CSVs and lazy-loads Parquet telemetry partitions across: (1) *Season Overview*, (2) *Race Pace*, (3) *Driver Consistency*, (4) *Qualifying vs. Race*, (5) *Contextual Analysis*, (6) *Overall Driver Ranking* (interactive live weight and teammate-share sliders), and (7) *Driver Telemetry Analysis*.

---

## 5. Results

### 5.1 Context-Aware Race Pace and Cross-Event Trends (RQ1, RQ4)
Constructor differences account for the vast majority of clean pace variance across the 23 Grands Prix (Kruskal-Wallis $H = 216.60$, $p = 5.50 \times 10^{-41}$, $\eta^2_H = 0.857$, $N = 252$ event-team medians). **Figure 2** (`fig02_team_performance_comparison.png`) answers how strongly car tier shapes lap times across constructors. Horizontal boxplots sorted by season median were chosen to display both central team pace and race-to-race dispersion cleanly against the zero-percent field baseline. It shows a clear four-team front group led by **Mercedes** (`-1.470%`) and **Ferrari** (`-1.329%`), followed by **Red Bull Racing** (`-1.101%`) and **McLaren** (`-1.028%`), cleanly separated from **Racing Bulls** (`+0.090%`), **Alpine** (`+0.110%`), **Audi** (`+0.156%`), and the lower midfield down to **Cadillac** (`+1.893%`).

![2026 Constructor Clean Race Pace Distribution](figures/fig02_team_performance_comparison.png)
*Figure 2: Event-level clean green-flag race pace distributions across all 11 constructors and 23 Grands Prix (negative = faster than field median).*

To inspect individual evolution across all 23 rounds, **Figure 3** (`fig03_event_pace_heatmap.png`) answers whether driver pace remains steady across different circuit types over the season. A diverging green-to-red matrix heatmap (`Driver x Round`, ordered by overall CADPI rank) was chosen because 22 drivers across 23 events create 506 cells that would overlap in line charts. It highlights Mercedes' strength across high-speed tracks, Red Bull's consistency with `VER` across varying layouts, and isolated midfield spikes such as `GAS` and `HUL` on low-downforce or mixed-weather weekends.

![Cross-Season Context-Adjusted Race Pace Heatmap](figures/fig03_event_pace_heatmap.png)
*Figure 3: Driver-by-event median clean green-flag pace delta (%) across Rounds 1–23 (green = faster than field; blank = DNF or <5 clean green laps).*

On raw field pace medians across events, `ANT` (`-1.619%`) edges `VER` (`-1.311%`) and `LEC` (`-1.301%`). Under strict `(Round, lap, compound)` and `+/-5` lap tyre-age matching, driver ordering correlates at **$\rho = 0.9819$** ($p = 6.21 \times 10^{-16}$), yet **`VER` rises to #1 (`-1.393%`, 762 matched laps)** ahead of **`ANT` (#2, `-1.301%`, 1,034 laps)** and **`NOR` (#3, `-0.958%`)**. Contextual checks also confirm strong positive degradation across 1,017 dry stints (`+0.0336%/lap` median slope, Wilcoxon $p = 2.21 \times 10^{-81}$; HARD `+0.0390%`, MEDIUM `+0.0344%`, SOFT `+0.0266%`), while Yellow (`+1.35%`), VSC (`+17.02%`), and Safety Car (`+42.41%`) running confirm why neutralized laps must be filtered before pace scoring. At the event level ($N = 23$), OLS regression links Safety Car count, rainfall, and track temperature to position volatility ($R^2 = 0.432$, $p = 0.0117$, $\beta_{\text{SC}} = +0.583$, $p = 0.0088$), whereas track temperature alone correlates weakly with median wear slope ($\rho = 0.163$, $p = 0.457$).

### 5.2 Driver Consistency (RQ2)
After removing linear within-stint trends, **Max Verstappen (`VER`, `0.273 s`, CV `0.465%`)** and **George Russell (`RUS`, `0.283 s`)** record the tightest lap-to-lap execution, followed by **`LAW` (`0.297 s`)**, **`NOR` (`0.315 s`)**, and **`LEC` (`0.316 s`)** (Kruskal-Wallis across 22 drivers: $H = 61.68$, $p = 7.09 \times 10^{-6}$, $\eta^2_H = 0.091$, $N = 471$ event-driver medians). Wet `INTERMEDIATE` stints ($n = 41$) more than double dispersion (`0.737 s`) relative to dry slicks (`0.344 s`, $n = 1,090$).

**Figure 4** (`fig13_pace_vs_consistency_quadrant.png`) answers whether the fastest drivers are automatically the most consistent, and whether midfield drivers can show elite smoothness despite slower cars. A four-quadrant scatter plot divided at the sample medians was chosen to evaluate pace and variability jointly without collapsing them into one number. Although the two correlate moderately across eligible drivers ($\rho = 0.720$, $p = 0.0002$), Figure 4 reveals clear separation: `VER` anchors the fast-and-consistent bottom-left corner, `RUS` holds #2 consistency despite trailing `ANT` in Sunday pace, and `LAW` sits in the bottom-left boundary inside a midfield Racing Bulls chassis.

![Race Pace vs Execution Consistency Quadrant](figures/fig13_pace_vs_consistency_quadrant.png)
*Figure 4: Clean green race pace delta (%) versus within-stint detrended scaled MAD (seconds) across all 22 eligible drivers (bottom-left = faster and smoother).*

### 5.3 Qualifying-to-Race Translation and Teammate Comparison (RQ3)
Across all 492 valid race starts, qualifying position correlates strongly with race finish ($\rho = 0.7206$), strengthening to **$\rho = 0.8248$** (95% CI [0.781, 0.861], $p = 1.35 \times 10^{-101}$) among classified finishes ($N = 404$). Normalized qualifying pace tracks clean green race pace closely ($\rho = 0.8995$, 95% CI [0.876, 0.918]). On classified finishes, `VER` (`+3.05` positions/race) and `LIN` (`+1.94`) achieve the highest mean gains, whereas `RUS` loses `-0.45` positions per race.

**Figure 5** (`fig20_qual_to_race_quadrant.png`) answers which drivers extract more relative pace on Saturdays versus Sundays once shared team machinery is controlled. A zero-centered teammate scatter plot (`MedianTmQualDeltaPct` vs. `MedianEventTmDeltaPct`) was chosen so drivers outperforming their teammate in both sessions fall clearly in the bottom-left quadrant. It shows all-round teammate dominance by `VER` (`-0.447%` race, `16–0` head-to-head, $p = 0.00027$), `ANT` (`-0.289%` race over `RUS`, `19–3`, $p = 0.00015$ despite `p = 0.656` in qualifying), `GAS` (`-0.520%` Q, `-0.222%` R over `COL`), `ALO` (`-0.355%` Q, `-0.204%` R over `STR`), and `PER` (`-0.740%` season teammate race median; `-0.760%` paired median over `BOT`, $p = 0.00051$), whereas Ferrari teammates `HAM` and `LEC` stay statistically balanced ($p = 0.899$ race, $p = 0.545$ qualifying).

![Teammate-Relative Qualifying vs Race Quadrant](figures/fig20_qual_to_race_quadrant.png)
*Figure 5: Teammate-relative qualifying pace delta (%) versus teammate-relative clean race pace delta (%), highlighting all-round leaders, Sunday risers, and Saturday specialists.*

### 5.4 Overall Driver Performance Ranking (`CADPI`) and Sensitivity (RQ5)
Table 3 lists the Top 12 eligible drivers on the proposed `CADPI` index alongside component scores, Race Performance (`60% Pace + 40% Consistency`), Qualifying Performance, and official WDC standings.

| CADPI Rank | Driver | Team | CADPI Score | Race Pace | Consistency | Qualifying | Execution | Race Perf Rank | Qual Rank | Official WDC | WDC $-$ CADPI |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **1** | **VER** | Red Bull Racing | **84.63** | 85.96 | 84.19 | 77.50 | 89.99 | 1 | 3 | 2 | $+1$ |
| **2** | **ANT** | Mercedes | **73.96** | 84.75 | 67.78 | 79.38 | 57.38 | 2 | 2 | 1 | $-1$ |
| **3** | **NOR** | McLaren | **67.24** | 73.27 | 67.45 | 76.69 | 46.99 | 3 | 4 | 4 | $+1$ |
| **4** | **GAS** | Alpine | **64.36** | 60.88 | 76.14 | 82.38 | 37.72 | 7 | 1 | 10 | $+6$ |
| **5** | **LAW** | Racing Bulls | **62.91** | 56.21 | 86.21 | 52.46 | 55.93 | 4 | 15 | 9 | $+4$ |
| **6** | **HAM** | Ferrari | **62.19** | 69.76 | 62.98 | 64.96 | 45.17 | 6 | 8 | 5 | $-1$ |
| **7** | **LEC** | Ferrari | **61.54** | 69.76 | 64.42 | 69.37 | 35.72 | 5 | 6 | 6 | $-1$ |
| **8** | **HUL** | Audi | **60.04** | 54.65 | 74.93 | 65.45 | 45.42 | 9 | 7 | 15 | $+7$ |
| **9** | **BEA** | Haas F1 Team | **59.96** | 55.92 | 58.09 | 73.26 | 56.09 | 12 | 5 | 13 | $+4$ |
| **10** | **PIA** | McLaren | **55.69** | 58.20 | 65.27 | 54.75 | 40.28 | 10 | 14 | 7 | $-3$ |
| **11** | **LIN** | Racing Bulls | **55.23** | 47.36 | 74.42 | 59.30 | 40.92 | 11 | 12 | 11 | $0$ |
| **12** | **RUS** | Mercedes | **55.02** | 59.50 | 72.84 | 58.90 | 21.02 | 8 | 13 | 3 | $-9$ |

**Figure 6** (`fig04_overall_cadpi_leaderboard.png`) answers which dimensions drive each driver's overall score. A horizontal stacked bar chart was chosen so readers can compare total composite length and individual dimension contributions simultaneously across all 22 eligible drivers. It shows `VER` (84.63) leading `ANT` (73.96) mainly via consistency (84.19 vs. 67.78) and execution (89.99 vs. 57.38), while `GAS` (#4, 64.36) and `LAW` (#5, 62.91) climb into the top five through qualifying (#1) and consistency (#2 in consistency score), respectively.

![Overall CADPI Driver Ranking Leaderboard](figures/fig04_overall_cadpi_leaderboard.png)
*Figure 6: Proposed 2026 Context-Aware Driver Performance Index (CADPI) stacked across Race Pace (35%), Consistency (25%), Qualifying (20%), and Execution (20%).*

**Figure 7** (`fig05_wdc_vs_cadpi_comparison.png`) answers how closely analytical CADPI ranks align with official championship points. A paired dumbbell chart was chosen so the exact gap and direction (`WDC - CADPI`) between points order and analytical rank are immediately legible per driver. While overall alignment is strong ($\rho = 0.8080$, 95% CI [0.570, 0.931]), `RUS` (`-9`), `HAD` (`-6`), and `COL` (`-6`) drop due to teammate deficits, whereas `HUL` (`+7`), `PER` (`+7`), `GAS` (`+6`), `LAW` (`+4`), and `BEA` (`+4`) rise substantially.

![Official WDC Standings vs CADPI Rank](figures/fig05_wdc_vs_cadpi_comparison.png)
*Figure 7: Official 2026 World Drivers' Championship standing (red circles) versus proposed CADPI rank (blue diamonds) across all 22 eligible drivers.*

**Figure 8** (`fig25_ranking_sensitivity_uncertainty.png`) answers whether CADPI's ordering is an artifact of hand-picked `35/25/20/20` weights. A side-by-side quantile interval plot (panel a) and rank bump chart (panel b) were chosen to display both continuous Monte Carlo uncertainty ($\pm 10\%$, $N = 1,000$) and discrete weighting scenarios (`S1`–`S7`). It proves that `VER` (#1) and `ANT` (#2) stay completely invariant across **100.0% of Monte Carlo trials**, all **7 weighting scenarios** ($\rho \ge 0.9074$), and all **3 Race Execution variants** ($\rho \ge 0.9661$), with `NOR` holding #3 in 98.4% of simulations while midfield positions #4–#12 shift by 1–4 ranks.

![CADPI Weighting Sensitivity and Monte Carlo Rank Bands](figures/fig25_ranking_sensitivity_uncertainty.png)
*Figure 8: (a) 1,000-trial Monte Carlo (`+/-10%` weights) min–max and 5th–95th percentile rank intervals; (b) Top-10 rank stability across seven weighting scenarios.*

### 5.5 Extension: Selective High-Frequency Telemetry and Exploratory `CADPI-T`
Auditing `TracingInsights/2026` confirms `78,550` raw `*_tel.json` files (`13.836 GB` total), with `26,904` Race and `7,667` Qualifying files (~99.89% presence). To avoid loading raw archives into RAM, Notebook `06_telemetry.ipynb` (using `src/helpers.py`) selectively caches **7,470 audited laps (`4,872,698` samples, ~410 MB across 663 Parquet partitions)**: **493 fastest Qualifying laps across all 23 GPs** plus **6,977 clean green Race laps across eight benchmark circuits** (`Rounds 1, 6, 9, 10, 13, 16, 17, 23`), while Dashboard Page 7 loads any user-chosen lap on demand.

Schema validation in `06_telemetry.ipynb` documents a median **7.69 Hz** sampling rate (3.57–9.01 Hz), strictly binary `[0, 1]` `brake` flags (no brake pressure data), `throttle` reaching `104.0%` on `14,768` samples (clipped for analysis as `throttle_clipped`), static `drs = 0`, missing GPS coordinates (`x`, `y`, `z`) across `1,042` Monaco Race laps (`CarDataOnly_NoGPS`, CarData 100% intact), and populated `corners.json` geometry on **21 / 23 circuits** (R14 and R16 lack corner distances).

Across the 21 mapped Qualifying sessions, corner minimum speeds separate cleanly into `Low` (~100 km/h), `Medium` (~150 km/h), and `High` (~210 km/h) regimes, while distance-aligned traces explain within-lap micro-deltas (for instance, `ANT` braking later into Turn 13 vs. `RUS` in Round 1 Qualifying). Across the eight benchmark Race events, `LIN` (`3.45 km/h`), `PIA` (`3.47 km/h`), and `LAW` (`3.68 km/h`) show the smallest corner minimum-speed SD, while `VER` records the tightest post-apex throttle pickup SD (`9.16 m`) and brake-share SD (`1.00%`). Importantly, corner minimum-speed SD correlates only weakly with lap-time consistency `Score_Consistency` ($\rho = -0.322$, $p = 0.143$), confirming that fuel burn, traffic lines, and energy deployment cause apex variation even when lap times are steady.

Finally, blending 50% telemetry repeatability with 50% baseline Consistency inside the 25% weight yields an exploratory telemetry index (**`CADPI-T`**) covering 22 drivers on the 8 benchmark circuits. `CADPI-T` agrees closely with baseline CADPI ($\rho = 0.9661$, $p = 3.13 \times 10^{-13}$), keeping `VER` #1 (`82.95`) and `ANT` #2 (`74.49`) while placing `GAS` #3 (`64.92`) just ahead of `NOR` (`64.89`). Because Race telemetry covers eight circuits rather than all 23 events, `CADPI-T` is retained strictly as an exploratory extension rather than replacing baseline CADPI.

---

## 6. Discussion

Comparing `VER` (#1 CADPI) against 2026 champion `ANT` (#2 CADPI, #1 WDC) clarifies the distinction between points-based standings and multi-dimensional analytics. Official Formula 1 points strongly reward winning in the fastest overall car (`Mercedes`, `-1.470%` team pace), enabling `ANT` to secure 10 victories and 442 points. Yet when strict compound-and-tyre-age pace (`VER` `-1.393%` vs. `ANT` `-1.301%`), detrended consistency (`0.273 s` vs. `0.335 s`), teammate margins, and Sunday position gains (`+3.05` vs. `+1.14`) are combined, `VER` holds #1 across every sensitivity check.

Similarly, pairing absolute metrics with teammate baselines reveals patterns points cannot show (`RQ6`). Mercedes teammate `RUS` finished third in WDC points (294 pts) yet dropped nine positions to #12 on CADPI because he trailed rookie `ANT` in 19 of 22 paired races (`-0.289%`, $p = 0.00015$). Conversely, midfield drivers `GAS` (`+6`), `HUL` (`+7`), `LAW` (`+4`), `BEA` (`+4`), and `PER` (`+7`) climb markedly once car-tier ceilings are balanced by within-team comparison.

---

## 7. Limitations and Future Work

Five primary limitations bound these findings:
1. **Incomplete Car-Driver Separation:** Teammate comparisons reduce constructor bias ($\eta^2_H = 0.857$) but cannot remove unequal mid-season upgrades, split strategy calls, or mechanical attrition.
2. **Partial Race Telemetry Coverage:** Pre-processed multi-lap Race telemetry covers eight benchmark circuits (~410 MB Parquet) rather than all 23 Races (13.84 GB raw), keeping `CADPI-T` exploratory.
3. **Public Sensor Constraints:** `brake` is binary `[0, 1]`, `drs` is constant `0`, fuel load and setup specs are unavailable, Monaco Race omits GPS on `1,042` laps, and Rounds 14 and 16 lack `corners.json`.
4. **Excluded Scope:** Six Sprint sessions and three partial-season substitutes (`CAM`, `TSU`, `HIR` with $<10$ starts) are omitted from overall season rankings.
5. **Normative Composite Choices:** Baseline `35/25/20/20` weights and linear Min-Max scaling represent justified analytical choices where midfield ranks (#4–#12) remain sensitive within 1–4 positions.

Future work should expand local Parquet Race telemetry across all 23 Grands Prix, evaluate the six 2026 Sprint sessions separately, and integrate multi-year Bayesian teammate networks [2] for formal uncertainty intervals across team transfers.

---

## 8. Conclusion

This study establishes a reproducible, context-aware visual analytics framework for the 2026 Formula 1 season across 23 Grands Prix, 21,401 clean green-flag laps, 4.87 million selective telemetry samples, eight core publication figures, two interactive plots, and a seven-page Streamlit dashboard. Transparent lap filtering, strict compound-and-tyre-age pace verification ($\rho = 0.9819$), fuel-and-wear-detrended stint consistency, teammate Wilcoxon tests, and 1,000-trial Monte Carlo sensitivity testing show that Max Verstappen (`VER`, `84.63`) ranks first overall on the proposed `CADPI` index ahead of champion Andrea Kimi Antonelli (`ANT`, `73.96`) and Lando Norris (`NOR`, `67.24`), while exposing standout midfield execution (`GAS`, `LAW`, `HUL`, `PER`) obscured by official championship points.

---

## Appendix A: Supplementary Material and Interactive Visualizations

All project analyses execute sequentially inside **seven standalone Jupyter notebooks (`notebooks/01` through `notebooks/07`)**. The complete reproducible codebase is hosted at https://github.com/JayantKSingh/Context-Aware-Visual-Analytics-of-Formula-1-Driver-Performance. Notebook `07_figures.ipynb` produces the **eight core 300-DPI PNG figures** (`fig26`, `fig02`, `fig03`, `fig13`, `fig20`, `fig04`, `fig05`, `fig25`) alongside two standalone interactive Plotly HTML visualizations and the **seven-page interactive Streamlit dashboard** (`dashboard/app.py`):
- `figures/interactive_pace_consistency_cadpi.html`: Interactive bubble plot mapping driver clean race pace delta (`%`), detrended stint MAD (`s`), and CADPI Execution score with driver-level hover diagnostics.
- `figures/interactive_top6_season_trajectory.html`: Interactive round-by-round trajectory comparing the Top 6 CADPI drivers across all 23 Grands Prix.

All intermediate analytical tables (`data/processed/*.csv` and `reports/*.csv`) and inline exploratory charts are embedded directly within Notebooks `01` through `07` for transparent inspection.

---

## References

[1] A. Bell, J. Smith, C. E. Sabel, and K. Jones, "Formula for success: Multilevel modelling of Formula One Driver and Constructor performance, 1950–2014," *Journal of Quantitative Analysis in Sports*, vol. 12, no. 2, pp. 99–112, 2016, doi: `10.1515/jqas-2015-0050`.  
[2] E.-J. van Kesteren and T. Bergkamp, "Bayesian analysis of Formula One race results: disentangling driver skill and constructor advantage," *Journal of Quantitative Analysis in Sports*, 2023, doi: `10.1515/jqas-2022-0021`.  
[3] J. Fry, S. Fanzon, M. Austin, and T. Brighton, "Benchmarking Formula 1 results using a normal model," *Applied Economics Letters*, 2026, doi: `10.1080/13504851.2026.2706089`.  
[4] C. Cappello and A. Hoegh, "A State-Space Approach to Modeling Tire Degradation in Formula 1 Racing," *arXiv preprint arXiv:2512.00640*, 2025, doi: `10.48550/arXiv.2512.00640`.  
[5] J. Todd, J. Jiang, A. Russo, S. Winkler, S. Sale, J. McMillan, and A. Rago, "Explainable Time Series Prediction of Tyre Energy in Formula One Race Strategy," in *Proceedings of the ACM Symposium on Applied Computing (SAC)*, 2025, doi: `10.1145/3672608.3707765`.  
[6] A. Heilmeier, A. Thomaser, M. Graf, and J. Betz, "Virtual Strategy Engineer: Using Artificial Neural Networks for Making Race Strategy Decisions in Circuit Motorsport," *Applied Sciences*, vol. 10, no. 21, p. 7805, 2020, doi: `10.3390/app10217805`.  
[7] O. F. Carrasco Heine and C. Thraves, "On the optimization of pit stop strategies via dynamic programming," *OR Spectrum*, vol. 45, 2023, doi: `10.1007/s10100-022-00806-4`.  
[8] A. Sasikumar, A. Anny Leema, and P. Balakrishnan, "Data-driven pit stop decision support for Formula 1 using deep learning models," *Frontiers in Artificial Intelligence*, vol. 8, 2025, doi: `10.3389/frai.2025.1673148`.  
[9] G. Fieni et al., "Benchmarking Learning-Based Formula 1 Race Strategies," *arXiv preprint arXiv:2512.21570*, 2025, doi: `10.48550/arXiv.2512.21570`.  
[10] E. de Lira Brennand, E. Silva, and G. R. Machado, "Optimization of Formula 1 Racing Strategies: An Approach Based on Exploratory Analysis and Genetic Algorithms," *Journal of the Brazilian Computer Society*, 2026, doi: `10.5753/jbcs.2026.5833`.  
[11] J. Weissbock and S. Mills, "Evaluating the Predictive Power of Qualifying Performance in Formula One Grand Prix," *arXiv preprint arXiv:2507.10966*, 2025, doi: `10.48550/arXiv.2507.10966`.  
[12] R. Grover, "Analysing The Importance Of Qualifying In Formula 1 Using The FastF1 Library In Python," *International Journal of Advanced Research*, vol. 10, 2022, doi: `10.21474/IJAR01/15280`.  
[13] J. G. Rigotti de Faria and F. G. Ferreira, "Podium and Influence: A Network Analysis of the Most Important Formula One Drivers," *Proceedings of the Brazilian Computer Society (SBC)*, 2024.  
[14] T. Lampprecht, D. Salb, M. Mauser, H. van de Wetering, M. Burch, and U. Kloos, "Visual Analysis of Formula One Races," in *23rd International Conference on Information Visualisation (IV 2019)*, IEEE, 2019, pp. 94–99, doi: `10.1109/IV.2019.00025`.  
[15] C. Perin, R. Vuillemot, C. D. Stolper, J. T. Stasko, J. Wood, and S. Carpendale, "State of the Art of Sports Data Visualization," *Computer Graphics Forum*, vol. 37, no. 3, pp. 663–686, 2018, doi: `10.1111/cgf.13447`.  
[16] M. Nardo, M. Saisana, A. Saltelli, S. Tarantola, A. Hoffmann, and E. Giovannini, *Handbook on Constructing Composite Indicators: Methodology and User Guide*, OECD Publishing / European Commission JRC, 2008, doi: `10.1787/9789264043466-en`.  
[17] M. Du and X.-R. Yuan, "A survey of competitive sports data visualization and visual analysis," *Journal of Visualization*, vol. 24, 2021, doi: `10.1007/s12650-020-00687-2`.  
[18] K. Bastin and C. G. Healey, "Visual Analytics for NASCAR Motorsports," *Journal of Data Science*, vol. 23, no. 1, 2025, doi: `10.6339/24-JDS1141`.  
[19] TracingInsights, *2026: Public F1 Telemetry Data*, GitHub Repository (Apache-2.0 License), 2026. Available: https://github.com/TracingInsights/2026.
