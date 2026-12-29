# Academic Literature Review: Formula 1 Performance Analytics and Sports Visual Analytics

## 1. Search Strategy and Selection Scope

Academic literature was systematically searched across Google Scholar, IEEE Xplore, SpringerLink, ScienceDirect, ACM Digital Library, Taylor & Francis, MDPI, Frontiers, De Gruyter / Sciendo (`Journal of Quantitative Analysis in Sports`), and arXiv. Selection focused on four thematic pillars aligned with the research objectives:
1. **Driver vs. Constructor Performance Disentanglement & Driver Ranking**
2. **Race Pace, Tyre Degradation, and Strategy Modeling**
3. **Qualifying-to-Race Performance Relationships**
4. **Sports Visual Analytics, Multivariate Dashboards, and Composite Indicator Sensitivity**

A total of **16 verified publications** (published 2008–2026) met relevance and verifiability criteria.

---

## 2. Structured Review of Selected Publications

### Paper 1: Formula for Success: Multilevel Modelling of Formula One Driver and Constructor Performance, 1950–2014
- **Authors:** Andrew Bell, James Smith, Clive E. Sabel, Kelvyn Jones
- **Year:** 2016
- **Journal/Conference:** *Journal of Quantitative Analysis in Sports*, Vol. 12, Issue 2
- **DOI/URL:** `10.1515/jqas-2015-0050` (https://doi.org/10.1515/jqas-2015-0050)
- **Research Objective:** Partition historical Formula 1 race outcomes into driver-level skill and constructor-level car performance across seven decades.
- **Dataset:** Historical F1 race classifications (1950–2014).
- **Methodology:** Cross-classified multilevel statistical modeling treating drivers and constructors as crossed random effects over time.
- **Analytical Techniques:** Hierarchical linear/multilevel regression, variance partitioning.
- **Visualization Methods:** Caterpillar/coefficient plots of driver and constructor random effects and longitudinal trajectories.
- **Findings:** Constructor effects account for the dominant share of outcome variance, while elite drivers consistently outperform teammate baselines across eras.
- **Limitations:** Uses final finishing positions only; lacks lap-level pace, tyre compound, stint, weather, or qualifying-to-race pace telemetry context.
- **Relevance:** Establishes why car-performance confounding must be addressed via teammate-relative and constructor-aware context rather than raw finishing positions.

### Paper 2: Bayesian Analysis of Formula One Race Results: Disentangling Driver Skill and Constructor Advantage
- **Authors:** Erik-Jan van Kesteren, Tom Bergkamp
- **Year:** 2023
- **Journal/Conference:** *Journal of Quantitative Analysis in Sports* (Preprint: arXiv:2203.08489)
- **DOI/URL:** `10.1515/jqas-2022-0021` (https://doi.org/10.1515/jqas-2022-0021)
- **Research Objective:** Quantify the relative contribution of driver skill versus constructor advantage in modern hybrid-era Formula 1.
- **Dataset:** FIA F1 race finishing orders (2014–2021 hybrid era).
- **Methodology:** Bayesian multilevel rank-ordered logit regression with time-varying driver and constructor random effects.
- **Analytical Techniques:** MCMC Bayesian inference, variance decomposition, posterior rank uncertainty intervals.
- **Visualization Methods:** Posterior distribution intervals, latent skill trajectory plots, constructor tier charts.
- **Findings:** Approximately 86%–88% of race-result variance in the 2014–2021 era is attributable to constructor/car performance, with 12%–14% attributable to driver skill.
- **Limitations:** Analyzes race finishing ranks only; does not incorporate clean green-flag lap pace, intra-stint consistency, tyre context, or interactive visual exploration.
- **Relevance:** Directly supports our analytical stance of including teammate-relative metrics while explicitly acknowledging that no public model completely eliminates car-performance confounding.

### Paper 3: Benchmarking Formula 1 Results Using a Normal Model
- **Authors:** John Fry, Silvio Fanzon, Mark Austin, Tom Brighton
- **Year:** 2026
- **Journal/Conference:** *Applied Economics Letters*
- **DOI/URL:** `10.1080/13504851.2026.2706089` (https://doi.org/10.1080/13504851.2026.2706089)
- **Research Objective:** Quantify performance expectations at both driver and team levels using parametric normal benchmarks.
- **Dataset:** Official F1 driver and constructor race results.
- **Methodology:** Univariate and bivariate normal statistical modeling of expected vs. observed race performance.
- **Analytical Techniques:** Parametric normal distribution estimation, residual expectation benchmarking.
- **Visualization Methods:** Residual comparison plots and driver-team benchmark tables.
- **Findings:** Provides an interpretable statistical baseline distinguishing over-performing and under-performing driver-team pairings relative to expectation.
- **Limitations:** Outcome-level aggregation without lap-level contextual filtering (Safety Car, VSC, tyre compounds, or consistency).
- **Relevance:** Reinforces evaluating driver execution relative to baseline expectations rather than raw points alone.

### Paper 4: A State-Space Approach to Modeling Tire Degradation in Formula 1 Racing
- **Authors:** Cole Cappello, Andrew Hoegh
- **Year:** 2025
- **Journal/Conference:** arXiv Preprint (`arXiv:2512.00640`)
- **DOI/URL:** `10.48550/arXiv.2512.00640` (https://doi.org/10.48550/arXiv.2512.00640)
- **Research Objective:** Model latent tyre degradation and asymmetric driver consistency errors from public lap-timing data.
- **Dataset:** Public Formula 1 lap timing extracted via FastF1.
- **Methodology:** Bayesian state-space time-series model with pit-stop state resets and skewed-*t* error distribution.
- **Analytical Techniques:** State-space filtering, skewed-*t* likelihood for driver mistakes/variability, fuel-burn trend adjustment.
- **Visualization Methods:** Stint degradation curves, posterior residual error plots.
- **Findings:** Outperforms ARIMA and AR(1) baselines; explicitly demonstrates that driver lap-time residuals are heavy-tailed and asymmetric, validating non-parametric/robust dispersion metrics alongside standard deviation.
- **Limitations:** Focused on stint degradation estimation rather than full-season driver ranking, qualifying-to-race differences, or interactive visual analytics.
- **Relevance:** Justifies separating pit/non-green laps, modeling tyre-age effects by compound, and combining robust metrics (MAD, IQR) with SD for driver consistency.

### Paper 5: Explainable Time Series Prediction of Tyre Energy in Formula One Race Strategy
- **Authors:** Jamie Todd, Junqi Jiang, Aaron Russo, Steffen Winkler, Stuart Sale, Joseph McMillan, Antonio Rago
- **Year:** 2025
- **Journal/Conference:** *Proceedings of the ACM Symposium on Applied Computing (SAC 2025)*
- **DOI/URL:** `10.1145/3672608.3707765` (https://doi.org/10.1145/3672608.3707765)
- **Research Objective:** Predict tyre thermal/mechanical stress ("tyre energy") using explainable time-series models incorporating track state and weather covariates.
- **Dataset:** Mercedes-AMG PETRONAS F1 Team race telemetry and timing covariates.
- **Methodology:** Explainable machine learning (XGBoost and deep sequence models) conditioned on track temperature and track status (Green, SC, VSC).
- **Analytical Techniques:** Time-series regression, feature attribution / explainability, track-status conditioning.
- **Visualization Methods:** Feature attribution plots and stint-level energy curves.
- **Findings:** Track temperature and race interruptions (Safety Car / VSC cooling) materially alter tyre degradation and lap-time evolution.
- **Limitations:** Relies on proprietary team telemetry unavailable in public datasets; focuses on predictive strategy rather than season-wide driver evaluation.
- **Relevance:** Justifies incorporating Track Temperature (`wTT`), Rainfall (`wR`), and Track Status (`Green`, `SC`, `VSC`) into our contextual analysis module.

### Paper 6: Virtual Strategy Engineer: Using Artificial Neural Networks for Making Race Strategy Decisions in Circuit Motorsport
- **Authors:** Alexander Heilmeier, André Thomaser, Michael Graf, Johannes Betz
- **Year:** 2020
- **Journal/Conference:** *Applied Sciences*, Vol. 10, Issue 21, 7805
- **DOI/URL:** `10.3390/app10217805` (https://doi.org/10.3390/app10217805)
- **Research Objective:** Automate real-time pit-stop and race strategy decisions using neural networks trained on simulated and historical race scenarios.
- **Dataset:** Circuit motorsport race simulation and historical timing records.
- **Methodology:** Feedforward / sequential Artificial Neural Networks coupled with race simulation.
- **Analytical Techniques:** Supervised classification/regression of pit windows and tyre compound transitions.
- **Visualization Methods:** Race trace diagrams and strategy decision timelines.
- **Findings:** Contextual variables (tyre age, traffic gaps, Safety Car timing) govern strategic race outcomes beyond raw single-lap pace.
- **Limitations:** Strategy optimization focus; does not evaluate individual driver consistency or multi-dimensional driver rankings.
- **Relevance:** Highlights pit-loss context and stint-strategy structure when interpreting race execution.

### Paper 7: On the Optimization of Pit Stop Strategies via Dynamic Programming
- **Authors:** Oscar F. Carrasco Heine, Charles Thraves
- **Year:** 2023
- **Journal/Conference:** *OR Spectrum*, Vol. 45
- **DOI/URL:** `10.1007/s10100-022-00806-4` (https://doi.org/10.1007/s10100-022-00806-4)
- **Research Objective:** Model optimal pit-stop and tyre compound selection under on-track overtaking and traffic interactions.
- **Dataset:** Formula 1 race timing and tyre stint parameters.
- **Methodology:** Game-theoretic dynamic programming with overtaking and pit-loss penalties.
- **Analytical Techniques:** Dynamic programming, equilibrium strategy modeling, traffic-loss estimation.
- **Visualization Methods:** Optimal policy tables and stint-length trade-off plots.
- **Findings:** Pit-stop timing interacts tightly with traffic and overtaking difficulty across circuits.
- **Limitations:** Normative optimization study rather than empirical driver performance ranking or visual analytics.
- **Relevance:** Supports treating pit-in/out laps separately and evaluating overtaking/race execution in circuit context.

### Paper 8: Data-Driven Pit Stop Decision Support for Formula 1 Using Deep Learning Models
- **Authors:** Abhijai Sasikumar, A. Anny Leema, P. Balakrishnan
- **Year:** 2025
- **Journal/Conference:** *Frontiers in Artificial Intelligence*, Vol. 8
- **DOI/URL:** `10.3389/frai.2025.1673148` (https://doi.org/10.3389/frai.2025.1673148)
- **Research Objective:** Predict optimal pit-stop windows using public FastF1 telemetry and timing streams.
- **Dataset:** FastF1 session timing, tyre, and telemetry data.
- **Methodology:** Sequence deep learning (Bi-LSTM, TCN-GRU) trained on lap-by-lap race context.
- **Analytical Techniques:** Sequence classification, feature engineering from FastF1 lap/tyre/weather attributes.
- **Visualization Methods:** Model performance curves and stint pit-window charts.
- **Findings:** Demonstrates viability of FastF1-derived public datasets for capturing stint degradation and weather/track-status context.
- **Limitations:** Predictive black-box ML task; does not address driver ranking, consistency, or explanatory visual analytics.
- **Relevance:** Validates FastF1-based open data schemas (as used in TracingInsights/2026) for academic motorsport research.

### Paper 9: Benchmarking Learning-Based Formula 1 Race Strategies
- **Authors:** Giona Fieni et al.
- **Year:** 2025
- **Journal/Conference:** arXiv Preprint (`arXiv:2512.21570`)
- **DOI/URL:** `10.48550/arXiv.2512.21570` (https://doi.org/10.48550/arXiv.2512.21570)
- **Research Objective:** Benchmark reinforcement learning race-strategy agents against mixed-integer nonlinear programming (MINLP) optimal policies.
- **Dataset:** Simulated F1 race models calibrated to real tyre/energy parameters.
- **Methodology:** Optimal control (MINLP) vs. Reinforcement Learning under stochastic disturbances.
- **Analytical Techniques:** Dynamic tyre wear modeling, energy allocation, stochastic race disturbance testing.
- **Visualization Methods:** Strategy policy comparisons and lap-time gap trajectories.
- **Findings:** Stochastic disturbances (SC/VSC) strongly affect optimal stint execution and final race classification.
- **Limitations:** Simulation-based; does not evaluate real-world season driver rankings or qualifying-to-race differentials.
- **Relevance:** Supports separating green-flag pace from neutralized laps and analyzing Safety Car / VSC impacts on race outcomes.

### Paper 10: Optimization of Formula 1 Racing Strategies: An Approach Based on Exploratory Analysis and Genetic Algorithms
- **Authors:** Eduardo de Lira Brennand, Eugênio Silva, Gabriel Resende Machado
- **Year:** 2026
- **Journal/Conference:** *Journal of the Brazilian Computer Society*
- **DOI/URL:** `10.5753/jbcs.2026.5833` (https://doi.org/10.5753/jbcs.2026.5833)
- **Research Objective:** Combine exploratory lap-time data analysis with genetic algorithms for race strategy planning.
- **Dataset:** Historical Formula 1 lap times, pit stops, and tyre stints.
- **Methodology:** Exploratory data analysis (EDA) paired with evolutionary optimization of stint splits.
- **Analytical Techniques:** Statistical lap-time summarization, genetic optimization of tyre wear vs. pit loss.
- **Visualization Methods:** Stint degradation plots and strategy comparison charts.
- **Findings:** Exploratory analysis of clean stint pace is essential before parameterizing tyre-compound differences.
- **Limitations:** Focuses on prescriptive pit strategy rather than comparative driver evaluation across an entire season.
- **Relevance:** Reinforces pairing transparent EDA with multi-compound stint visualizations.

### Paper 11: Evaluating the Predictive Power of Qualifying Performance in Formula One Grand Prix
- **Authors:** Joshua Weissbock, Shirley Mills
- **Year:** 2025
- **Journal/Conference:** arXiv Preprint (`arXiv:2507.10966`)
- **DOI/URL:** `10.48550/arXiv.2507.10966` (https://doi.org/10.48550/arXiv.2507.10966)
- **Research Objective:** Quantify how strongly qualifying position and starting grid position predict final race finishing position.
- **Dataset:** ~7,800 driver-weekend observations spanning nearly two decades of F1.
- **Methodology:** Contingency analysis, Spearman rank-order correlation, and Ordinal Logistic Regression (OLR).
- **Analytical Techniques:** Rank correlation, ordinal logistic regression, comparison of Qualifying vs. Grid (post-penalty) predictors.
- **Visualization Methods:** Position transition matrices and correlation summaries.
- **Findings:** Qualifying performance is a strong, consistent predictor of race outcome, even stronger than penalized starting grid placement.
- **Limitations:** Examines position-level relationships only; does not compare normalized qualifying lap pace against clean green-flag race pace or teammate-relative differentials.
- **Relevance:** Directly anchors Research Question RQ3 (Qualifying-to-Race analysis) and motivates comparing both position transitions and normalized pace gaps.

### Paper 12: Analysing the Importance of Qualifying in Formula 1 Using the FastF1 Library in Python
- **Authors:** Ranbir Grover
- **Year:** 2022
- **Journal/Conference:** *International Journal of Advanced Research*, Vol. 10
- **DOI/URL:** `10.21474/IJAR01/15280` (https://doi.org/10.21474/IJAR01/15280)
- **Research Objective:** Analyze qualifying-to-race relationships across circuits and weather conditions using FastF1.
- **Dataset:** Multi-season FastF1 session, circuit, and weather data.
- **Methodology:** Exploratory Python analytics and correlation comparisons across circuits.
- **Analytical Techniques:** Descriptive statistics, correlation between qualifying rank and race finish by circuit type.
- **Visualization Methods:** Scatter plots and circuit-level comparison bar charts.
- **Findings:** Qualifying-to-race correlation varies substantially across circuits (e.g., street circuits vs. high-overtaking tracks).
- **Limitations:** Limited statistical rigor, no multi-dimensional driver index, no teammate-relative pace normalization or consistency decomposition.
- **Relevance:** Supports our circuit-level qualifying-to-race heterogeneity analysis and teammate-relative quadrant plots.

### Paper 13: Podium and Influence: A Network Analysis of the Most Important Formula One Drivers
- **Authors:** José Geraldo Rigotti de Faria, Fernando Guimarães Ferreira
- **Year:** 2024
- **Journal/Conference:** *Proceedings of the Brazilian Computer Society (SBC)* (indexed on ResearchGate)
- **DOI/URL:** https://www.researchgate.net/ (Title: *Podium and Influence: A Network Analysis of the Most Important Formula One Drivers*)
- **Research Objective:** Rank F1 drivers beyond raw championship points using directed competition networks and centrality measures.
- **Dataset:** Historical F1 race results (podiums and head-to-head race finishes).
- **Methodology:** Graph/network modeling of pairwise driver dominance and PageRank-style centrality ranking.
- **Analytical Techniques:** Network centrality (PageRank, eigenvector centrality), community detection.
- **Visualization Methods:** Force-directed driver interaction networks and ranked centrality bars.
- **Findings:** Alternative ranking frameworks reveal influential/high-performing drivers undervalued by points systems that reward only top finishes.
- **Limitations:** Built purely on finishing-order graphs; ignores lap pace, consistency, qualifying, weather, and tyre context.
- **Relevance:** Demonstrates the value of alternative analytical rankings beyond championship points while highlighting why lap-level context is missing from graph-only rankings.

### Paper 14: Visual Analysis of Formula One Races
- **Authors:** Tobias Lampprecht, David Salb, Marek Mauser, Huub van de Wetering, Michael Burch, Uwe Kloos
- **Year:** 2019
- **Journal/Conference:** *23rd International Conference on Information Visualisation (IV 2019)*, IEEE, pp. 94–99
- **DOI/URL:** `10.1109/IV.2019.00025` (https://doi.org/10.1109/IV.2019.00025)
- **Research Objective:** Design an interactive visual analytics system for exploring Formula 1 seasons from calendar overview down to individual race lap progressions.
- **Dataset:** Ergast historical F1 race and lap-time records.
- **Methodology:** Visual information-seeking mantra (overview first, zoom and filter, details-on-demand) with linked multi-view web visualizations.
- **Analytical Techniques:** Interactive filtering, brushing and linking, lap-by-lap position and time progression.
- **Visualization Methods:** Season calendar matrix, bump/position progression charts, multi-driver lap-time line charts.
- **Findings:** Coordinated multi-level visual analytics exposes race dynamics (pit underruns, position swings) hidden in static final standings tables.
- **Limitations:** Pre-FastF1 Ergast dataset lacks tyre compound, tyre age, track status (SC/VSC), weather covariates, consistency indices, and sensitivity-tested composite driver rankings.
- **Relevance:** Core visualization precedent for our multi-page Streamlit visual analytics framework; directly shows the context gap we bridge using 2026 FastF1/TracingInsights data.

### Paper 15: State of the Art of Sports Data Visualization
- **Authors:** Charles Perin, Romain Vuillemot, Charles D. Stolper, John T. Stasko, Jo Wood, Sheelagh Carpendale
- **Year:** 2018
- **Journal/Conference:** *Computer Graphics Forum* (EuroVis STAR), Vol. 37, No. 3
- **DOI/URL:** `10.1111/cgf.13447` (https://doi.org/10.1111/cgf.13447)
- **Research Objective:** Establish a comprehensive taxonomy of sports data visualization across box-score, tracking, and meta-data sports analytics.
- **Dataset:** Survey of >100 sports visualization systems across team and individual sports.
- **Methodology:** Systematic literature survey and visual design taxonomy (data types, analytical tasks, visual encodings).
- **Analytical Techniques:** Task-abstraction classification (in-game vs. cross-season evaluation, athlete comparison).
- **Visualization Methods:** Small multiples, glyph-based summaries, temporal progression ribbons, coordinated dashboards.
- **Findings:** Effective sports visual analytics requires linking high-level season summaries with contextual event-level detail and clear uncertainty/fairness framing.
- **Limitations:** Broad multi-sport survey with minimal motorsport-specific treatment.
- **Relevance:** Guides the visual design principles (coordinated views, small multiples, restrained color palettes, context filtering) of our dashboard and figures.

### Paper 16: Handbook on Constructing Composite Indicators: Methodology and User Guide
- **Authors:** Michela Nardo, Michaela Saisana, Andrea Saltelli, Stefano Tarantola, Anders Hoffmann, Enrico Giovannini
- **Year:** 2008
- **Journal/Conference:** OECD Publishing / European Commission Joint Research Centre (JRC)
- **DOI/URL:** `10.1787/9789264043466-en` (https://doi.org/10.1787/9789264043466-en)
- **Research Objective:** Define rigorous mathematical standards for normalization, weighting, aggregation, and sensitivity/uncertainty testing of multi-dimensional performance indices.
- **Dataset:** Methodological standard for composite indicator construction and validation.
- **Methodology:** Multi-step composite indicator pipeline: theoretical framework, metric selection, missing-data/eligibility rules, normalization (z-score / min-max / percentile), weighting, and perturbation sensitivity analysis.
- **Analytical Techniques:** Linear aggregation, rank-shift sensitivity analysis, rank correlation stability under weight perturbations.
- **Visualization Methods:** Rank-shift charts, component-contribution stacked bars, sensitivity uncertainty intervals.
- **Findings:** Composite rankings are only scientifically defensible when normalization direction, aggregation rules, missing-data eligibility, and weight sensitivity are explicitly tested and reported.
- **Limitations:** Domain-agnostic framework requiring motorsport-specific adjustment for car/team confounding.
- **Relevance:** Directly governs the construction and sensitivity validation of our proposed *2026 Context-Aware Driver Performance Index*.

### Paper 17: A Survey of Competitive Sports Data Visualization and Visual Analysis
- **Authors:** Meng Du, Xiao-Ru Yuan
- **Year:** 2021
- **Journal/Conference:** *Journal of Visualization*, Vol. 24 (Published online August 2020)
- **DOI/URL:** `10.1007/s12650-020-00687-2` (https://doi.org/10.1007/s12650-020-00687-2)
- **Research Objective:** Survey competitive sports visual analytics methods across statistical performance comparison, tactical/spatiotemporal views, and interactive dashboards.
- **Dataset:** Survey of competitive sports visualization literature.
- **Methodology:** Systematic taxonomy organizing visual encodings by analytical task, data granularity, and user interactivity.
- **Analytical Techniques:** Multi-attribute visual comparison, glyph/radar/small-multiple design, linked filtering.
- **Visualization Methods:** Heatmaps, scatter quadrants, rank trajectories, linked multi-view dashboards.
- **Findings:** Highlights the need to integrate contextual filtering with comparative ranking visuals to prevent misinterpretation of aggregated scores.
- **Limitations:** Covers general competitive sports with limited Formula 1 lap/tyre specificity.
- **Relevance:** Shapes the multi-page interactive visual analytics architecture and chart selection across our six dashboard views.

### Paper 18: Visual Analytics for NASCAR Motorsports
- **Authors:** Kornelia Bastin, Christopher G. Healey
- **Year:** 2025
- **Journal/Conference:** *Journal of Data Science*, Vol. 23, No. 1 (Published online July 2024)
- **DOI/URL:** `10.6339/24-JDS1141` (https://doi.org/10.6339/24-JDS1141)
- **Research Objective:** Integrate structured race telemetry/timing with unstructured team-radio events inside a coordinated motorsport visual analytics system.
- **Dataset:** NASCAR telemetry, official race feeds, and pit-crew radio transcripts.
- **Methodology:** Automated ingestion pipeline linking race context events with interactive multi-view dashboards.
- **Analytical Techniques:** Event alignment, topic extraction, contextual performance comparison.
- **Visualization Methods:** Sankey diagrams, linked race timelines, interactive performance dashboards.
- **Findings:** Coupling race-control/mechanical context with lap-level telemetry clarifies performance anomalies that raw standings hide.
- **Limitations:** Focused on NASCAR oval racing rather than Formula 1 circuit-tyre-qualifying dynamics.
- **Relevance:** Reinforces integrating race-control/weather context alongside lap-level visual analytics in motorsport dashboards.
