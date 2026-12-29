# Research Gap Analysis and Proposed Contributions

## 1. Synthesis of Existing Literature

A systematic review of **18 verified publications** across Formula 1 statistical modeling, tyre/strategy analytics, qualifying-to-race modeling, composite indicator theory, and sports visual analytics reveals four well-established yet **disconnected** research streams:

1. **Driver vs. Constructor Variance Decomposition (Bell et al., 2016; van Kesteren & Bergkamp, 2023; Fry et al., 2026):**
   Multilevel and Bayesian rank-ordered models rigorously demonstrate that constructor machinery explains roughly 86%–88% of variance in race results, proving that raw points and finishing positions severely confound car speed with driver execution. However, these studies rely strictly on **race-end finishing classifications** and omit lap-by-lap pace, tyre compounds, stint consistency, and qualifying-to-race transitions.

2. **Tyre Degradation, Consistency, and Strategy Modeling (Cappello & Hoegh, 2025; Todd et al., 2025; Heilmeier et al., 2020; Carrasco Heine & Thraves, 2023; Sasikumar et al., 2025; Fieni et al., 2025; Brennand et al., 2026):**
   State-space and ML strategy papers model lap-time evolution, fuel-burn, track temperature, and track status (SC/VSC) at the stint or single-race level, and Cappello & Hoegh (2025) specifically reveal heavy-tailed driver error distributions. Yet these studies target **predictive strategy optimization** rather than cross-season comparative driver evaluation or interactive visual analytics.

3. **Qualifying-to-Race Relationships (Weissbock & Mills, 2025; Grover, 2022):**
   Ordinal logistic regression and correlation studies confirm that qualifying position strongly predicts race finishing order, but evaluate **rank positions** rather than combining normalized qualifying pace, teammate-relative gaps, and green-flag race pace across circuits.

4. **Sports Visual Analytics & Alternative Driver Rankings (Lampprecht et al., 2019; Perin et al., 2018; Du & Yuan, 2021; Bastin & Healey, 2025; Rigotti de Faria & Ferreira, 2024; Nardo et al., 2008):**
   Lampprecht et al. (2019) built an interactive F1 visual analytics tool on pre-telemetry Ergast lap times, while Bastin & Healey (2025) integrated race-control/radio context for NASCAR. Network-based F1 rankings (Rigotti de Faria & Ferreira, 2024) rank drivers without points, yet omit lap pace, tyre age, weather, and qualifying context. None of the reviewed F1 visual analytics systems integrate context-filtered lap pace, robust intra-stint consistency, qualifying-to-race translation, teammate-relative normalization, and sensitivity-tested composite driver ranking (following OECD Nardo et al., 2008) across a complete modern season.

---

## 2. Explicit Research Gap

No existing peer-reviewed study or open visual analytics system simultaneously combines:
1. **Context-aware green-flag race pace** (separating Safety Car, VSC, Yellow/Red flags, pit-in/out laps, Lap 1, and wet/dry compound transitions across all 23 Grands Prix);
2. **Multi-scale driver consistency** (SD, MAD, IQR, CV, and intra-stint dispersion separated from absolute speed);
3. **Normalized qualifying-to-race translation** (linking Q1/Q2/Q3 pace and teammate-relative qualifying deltas to effective-grid-to-finish execution and race pace);
4. **A transparent, sensitivity-validated multi-dimensional driver performance index** incorporating teammate-relative metrics and explicit eligibility thresholds; and
5. **Coordinated interactive visual analytics** allowing users to inspect how contextual variables reshape observed rankings.

---

## 3. Distinction of Contributions

To maintain academic rigor and avoid overclaiming, our contribution is partitioned transparently into three distinct categories:

| Contribution Type | Specific Contribution in This Research | Boundaries / What We Do NOT Claim |
|---|---|---|
| **Methodological Contribution** | A transparent, reproducible context-aware evaluation pipeline integrating compound/lap-matched race pace, dual parametric/robust consistency metrics, teammate-relative normalization, and an OECD-aligned composite driver index tested under systematic weight-perturbation sensitivity analysis. | We do **not** claim to completely isolate pure "driver skill" from car performance or claim our composite weights are universal ground truth. |
| **Applied Analytical Contribution** | First complete 23-round empirical audit and context-aware performance study of the **2026 Formula 1 season** (26,909 Race laps, 7,672 Qualifying laps, 25 drivers across 11 teams, including mid-season substitutions and wet-to-dry races). | We do **not** treat correlated laps as independent experimental samples or make unsupported causal claims about fuel mass or undisclosed car upgrades. |
| **Visualization Contribution** | A 24-figure publication visual suite and a 6-page coordinated Streamlit visual analytics dashboard connecting Season Overview, Race Pace, Consistency, Qualifying-vs-Race, Contextual Analysis, and Ranking Sensitivity. | Dashboard acts as an explanatory analytical instrument supporting the research questions, not a predictive black-box ML simulator. |
