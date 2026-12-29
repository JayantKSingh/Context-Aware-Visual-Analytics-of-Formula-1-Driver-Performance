# Reads: processed research CSVs from data/processed/ and reports/, plus partitioned Parquet telemetry on demand.
# Does: serves 7 interactive Streamlit pages covering coverage, pace, consistency, qualifying-vs-race, context, CADPI, and telemetry.
# Writes: nothing to processed CSVs; renders interactive Plotly charts and optionally caches requested telemetry laps.

from pathlib import Path
import sys
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import helpers

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"
TEAM_COLORS = helpers.TEAM_COLORS
COMPOUND_COLORS = helpers.COMPOUND_COLORS

st.set_page_config(
    page_title="F1 2026 Context-Aware Driver Visual Analytics",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data
def load_dashboard_data():
    """Return a dict containing all precomputed CSV tables required across dashboard pages."""
    return {
        "event_cov": pd.read_csv(REPORTS_DIR / "event_coverage.csv"),
        "driver_cov": pd.read_csv(REPORTS_DIR / "driver_coverage.csv"),
        "overall": pd.read_csv(PROCESSED_DIR / "driver_ranking_overall.csv"),
        "excluded": pd.read_csv(PROCESSED_DIR / "driver_ranking_excluded.csv"),
        "mc": pd.read_csv(PROCESSED_DIR / "driver_ranking_sensitivity_montecarlo.csv"),
        "scenarios": pd.read_csv(PROCESSED_DIR / "driver_ranking_sensitivity_scenarios.csv"),
        "team_season": pd.read_csv(PROCESSED_DIR / "pace_team_season.csv"),
        "ev_team": pd.read_csv(PROCESSED_DIR / "pace_event_team.csv"),
        "ev_drv_pace": pd.read_csv(PROCESSED_DIR / "pace_event_driver.csv"),
        "stints": pd.read_csv(PROCESSED_DIR / "pace_stint_summary.csv"),
        "tyre_curve": pd.read_csv(PROCESSED_DIR / "pace_tyre_age_curve.csv"),
        "cond_sum": pd.read_csv(PROCESSED_DIR / "pace_track_condition_summary.csv"),
        "cons_drv": pd.read_csv(PROCESSED_DIR / "consistency_driver_season.csv"),
        "cons_stint": pd.read_csv(PROCESSED_DIR / "consistency_stint.csv"),
        "qr_ev": pd.read_csv(PROCESSED_DIR / "qual_race_event_driver.csv"),
        "qr_drv": pd.read_csv(PROCESSED_DIR / "qual_race_driver_season.csv"),
        "tm_tests": pd.read_csv(PROCESSED_DIR / "stats_paired_teammate_tests.csv"),
        "weather": pd.read_csv(PROCESSED_DIR / "weather_summary.csv"),
        "clean_laps": pd.read_csv(PROCESSED_DIR / "race_clean_laps_with_pace.csv", low_memory=False),
        "flagged_laps": pd.read_csv(PROCESSED_DIR / "race_laps_flagged.csv", low_memory=False),
    }


def render_season_overview(data, overall):
    """Render Module 1: 2026 season coverage KPIs, constructor pace boxplots, and Top-10 CADPI bars."""
    st.title("2026 Formula 1 Season Overview & Coverage")
    st.markdown(
        "This overview summarizes actual 2026 championship data coverage from **TracingInsights/2026** "
        "and official classifications from **Jolpica-F1**, alongside team pace hierarchy and the proposed "
        "**Context-Aware Driver Performance Index (CADPI)**."
    )

    ev_cov = data["event_cov"]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Grand Prix Events", f"{len(ev_cov)} / 23")
    c2.metric("Clean Green Race Laps", f"{int(ev_cov['RaceCleanGreenLaps'].sum()):,}", f"{100*ev_cov['RaceCleanGreenLaps'].sum()/ev_cov['RaceRawLaps'].sum():.1f}% retained")
    c3.metric("Eligible Drivers (>=10 Starts)", f"{len(overall)} / 25", "3 substitutes <10 starts")
    c4.metric("Top CADPI Overall Driver", f"{overall.iloc[0]['Driver']}", f"Score {overall.iloc[0]['CADPI_Score']:.1f} (WDC #{int(overall.iloc[0]['OfficialWDC_Rank'])})")

    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Constructor Clean Race Pace Hierarchy")
        fig_team = px.box(
            data["ev_team"], x="TeamMedianFieldDeltaPct", y="Team", color="Team",
            color_discrete_map=TEAM_COLORS, category_orders={"Team": data["team_season"]["Team"].tolist()},
            labels={"TeamMedianFieldDeltaPct": "Clean Pace Delta vs Field (%) [Negative = Faster]"},
        )
        fig_team.update_layout(showlegend=False, height=440)
        fig_team.add_vline(x=0, line_dash="dash", line_color="gray")
        st.plotly_chart(fig_team, width="stretch")

    with col_b:
        st.subheader("Top-10 Proposed CADPI Leaderboard")
        fig_lb = px.bar(
            overall.head(10).sort_values("CADPI_Score"), x="CADPI_Score", y="Driver", color="PrimaryTeam",
            color_discrete_map=TEAM_COLORS, orientation="h",
            hover_data=["OfficialWDC_Rank", "Score_RacePace", "Score_Consistency", "Score_Qualifying", "Score_RaceExecution"],
            labels={"CADPI_Score": "CADPI Composite Score (0-100)"},
        )
        fig_lb.update_layout(height=440)
        st.plotly_chart(fig_lb, width="stretch")

    st.subheader("Event-by-Event Clean vs Excluded Laps")
    ev_plot = ev_cov.copy()
    ev_plot["ExcludedLaps"] = ev_plot["RaceRawLaps"] - ev_plot["RaceCleanGreenLaps"]
    fig_cov = go.Figure()
    fig_cov.add_trace(go.Bar(x=ev_plot["EventName"], y=ev_plot["RaceCleanGreenLaps"], name="Clean Green Laps", marker_color="#2B6CB0"))
    fig_cov.add_trace(go.Bar(x=ev_plot["EventName"], y=ev_plot["ExcludedLaps"], name="Excluded (Pit/Lap1/SC/VSC/Outlier)", marker_color="#CBD5E0"))
    fig_cov.update_layout(barmode="stack", height=360, xaxis_tickangle=-35, yaxis_title="Lap Count")
    st.plotly_chart(fig_cov, width="stretch")


def render_race_pace(data, overall, elig_drivers, drv_colors):
    """Render Module 2: filterable clean lap distributions, stint deltas, and season pace trajectories."""
    st.title("Context-Aware Race Pace Analysis")
    st.markdown(
        "**Metric Explanation:** `LapMatchedDeltaPct` measures each driver's clean green-flag lap time relative "
        "to the field median on that exact same lap (`(time - field_median) / field_median * 100`). "
        "Negative percentages indicate faster-than-median pace."
    )

    f1, f2, f3 = st.columns(3)
    selected_drivers = f1.multiselect("Select Drivers", elig_drivers, default=overall.head(6)["Driver"].tolist())
    events_list = ["All 23 Events"] + data["event_cov"]["EventName"].tolist()
    selected_event = f2.selectbox("Filter by Grand Prix", events_list)
    selected_compounds = f3.multiselect("Filter Tyre Compounds", ["SOFT", "MEDIUM", "HARD", "INTERMEDIATE"], default=["SOFT", "MEDIUM", "HARD"])

    clean = data["clean_laps"].copy()
    if selected_drivers:
        clean = clean[clean["drv"].isin(selected_drivers)]
    if selected_event != "All 23 Events":
        clean = clean[clean["EventName"] == selected_event]
    if selected_compounds:
        clean = clean[clean["compound_clean"].isin(selected_compounds)]

    if clean.empty:
        st.warning("No clean green-flag laps match the selected filters.")
        return

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Filtered Pace Distribution")
        y_col = "time" if selected_event != "All 23 Events" else "LapMatchedDeltaPct"
        y_lbl = "Clean Lap Time (s)" if selected_event != "All 23 Events" else "Lap-Matched Pace Delta vs Field (%)"
        fig_p = px.box(clean, x="drv", y=y_col, color="drv", color_discrete_map=drv_colors, labels={"drv": "Driver", y_col: y_lbl})
        fig_p.update_layout(showlegend=False, height=430)
        st.plotly_chart(fig_p, width="stretch")

    with col2:
        st.subheader("Stint-Level Median Pace Across Events")
        st_sub = data["stints"].copy()
        if selected_drivers:
            st_sub = st_sub[st_sub["Driver"].isin(selected_drivers)]
        if selected_event != "All 23 Events":
            st_sub = st_sub[st_sub["EventName"] == selected_event]
        if selected_compounds:
            st_sub = st_sub[st_sub["Compound"].isin(selected_compounds)]
        fig_st = px.strip(
            st_sub, x="Driver", y="MedianDeltaPct", color="Compound", color_discrete_map=COMPOUND_COLORS,
            hover_data=["EventName", "Stint", "StintCleanLaps", "DegradationSlopePctPerLap"],
            labels={"MedianDeltaPct": "Stint Median Pace Delta (%)"},
        )
        fig_st.add_hline(y=0, line_dash="dash", line_color="gray")
        fig_st.update_layout(height=430)
        st.plotly_chart(fig_st, width="stretch")

    st.subheader("Season Event-by-Event Pace Trajectory")
    ev_sub = data["ev_drv_pace"][(data["ev_drv_pace"]["Driver"].isin(selected_drivers)) & (data["ev_drv_pace"]["CleanGreenLaps"] >= 5)]
    fig_tr = px.line(
        ev_sub, x="Round", y="MedianFieldDeltaPct", color="Driver", color_discrete_map=drv_colors,
        markers=True, hover_data=["EventName", "CleanGreenLaps"],
        labels={"MedianFieldDeltaPct": "Event Median Pace Delta vs Field (%) [Negative = Faster]"},
    )
    fig_tr.add_hline(y=0, line_dash="dash", line_color="gray")
    fig_tr.update_layout(height=360)
    st.plotly_chart(fig_tr, width="stretch")


def render_driver_consistency(data, overall, elig_drivers):
    """Render Module 3: consistency metric selector, ranking chart, pace-vs-consistency quadrant, and compound boxplots."""
    st.title("Driver Consistency Analysis (Speed vs. Execution Smoothness)")
    st.markdown(
        "**Metric Explanation:** Within-stint **Detrended Scaled MAD** removes linear fuel-burn and tyre-wear "
        "drift inside each stint (>=6 clean laps) and measures the robust spread (`1.4826 * MAD`) of lap-to-lap residuals in seconds. "
        "Lower values indicate smoother execution."
    )

    cons_el = data["cons_drv"][data["cons_drv"]["Driver"].isin(elig_drivers)].merge(
        overall[["Driver", "PrimaryTeam", "MedianEventFieldDeltaPct"]], on="Driver"
    )
    metric_choice = st.selectbox(
        "Select Consistency Metric",
        [
            ("MedianDetrendedMAD_Sec", "Within-Stint Detrended MAD (seconds)"),
            ("MedianDeltaScaledMAD_Pct", "Within-Stint Field-Delta MAD (%)"),
            ("MedianStintCV_Pct", "Within-Stint Coefficient of Variation (%)"),
            ("CrossEventPaceSD_Pct", "Cross-Event Pace Standard Deviation (%)"),
        ],
        format_func=lambda x: x[1],
    )
    m_col, m_label = metric_choice

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Consistency Ranking")
        fig_cr = px.bar(
            cons_el.sort_values(m_col), x=m_col, y="Driver", color="PrimaryTeam",
            color_discrete_map=TEAM_COLORS, orientation="h", labels={m_col: m_label},
        )
        fig_cr.update_layout(yaxis={"categoryorder": "total ascending"}, height=520)
        st.plotly_chart(fig_cr, width="stretch")

    with c2:
        st.subheader("Pace vs. Consistency Quadrant")
        fig_q = px.scatter(
            cons_el, x="MedianEventFieldDeltaPct", y=m_col, color="PrimaryTeam", color_discrete_map=TEAM_COLORS,
            text="Driver", hover_data=["TotalStintsAnalyzed", "MeanTmConsistencyDiffPct"],
            labels={
                "MedianEventFieldDeltaPct": "Clean Race Pace Delta vs Field (%) [Left = Faster]",
                m_col: m_label + " [Down = More Consistent]",
            },
        )
        fig_q.update_traces(textposition="top center")
        fig_q.update_layout(height=520)
        st.plotly_chart(fig_q, width="stretch")

    st.subheader("Within-Stint Variability by Tyre Compound")
    st_c = data["cons_stint"][data["cons_stint"]["Compound"].isin(["SOFT", "MEDIUM", "HARD", "INTERMEDIATE"])]
    fig_sc = px.box(
        st_c, x="Compound", y="StintDetrendedMAD_Sec", color="Compound",
        color_discrete_map=COMPOUND_COLORS, labels={"StintDetrendedMAD_Sec": "Stint Detrended MAD (seconds)"},
    )
    fig_sc.update_layout(showlegend=False, height=340)
    st.plotly_chart(fig_sc, width="stretch")


def render_qualifying_vs_race(data, overall):
    """Render Module 4: qualifying vs finishing rank, teammate quadrant, and Wilcoxon signed-rank table."""
    st.title("Qualifying-to-Race Performance Analysis")
    st.markdown(
        "Compares Saturday qualifying speed (`QualFieldDeltaPct`, normalized vs event median) and grid placement "
        "against Sunday race pace, positions gained, and paired teammate head-to-head outcomes."
    )

    only_classified = st.checkbox("Show Classified Race Finishes Only (exclude DNFs)", value=True)
    qr_ev = data["qr_ev"][~data["qr_ev"]["DidNotStart"]].copy()
    if only_classified:
        qr_ev = qr_ev[qr_ev["IsClassifiedFinish"]]

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Qualifying Position vs. Race Finish")
        fig_qf = px.scatter(
            qr_ev.dropna(subset=["QualPosition"]), x="QualPosition", y="FinishPosition",
            color="Team", color_discrete_map=TEAM_COLORS, hover_data=["EventName", "Driver", "Status", "PositionsGained"],
            labels={"QualPosition": "Official Qualifying Position", "FinishPosition": "Official Finishing Position"},
        )
        fig_qf.add_shape(type="line", x0=1, y0=1, x1=22, y1=22, line=dict(dash="dash", color="gray"))
        fig_qf.update_layout(height=440)
        st.plotly_chart(fig_qf, width="stretch")

    with c2:
        st.subheader("Teammate-Relative Qualifying vs. Race Quadrant")
        fig_tq = px.scatter(
            overall, x="MedianTmQualDeltaPct", y="MedianEventTmDeltaPct", color="PrimaryTeam",
            color_discrete_map=TEAM_COLORS, text="Driver",
            hover_data=["QualHeadToHeadWins", "QualHeadToHeadPairs", "MeanPositionsGained_Classified"],
            labels={
                "MedianTmQualDeltaPct": "Median Teammate Qualifying Delta (%) [Left = Faster]",
                "MedianEventTmDeltaPct": "Median Teammate Race Pace Delta (%) [Down = Faster]",
            },
        )
        fig_tq.add_vline(x=0, line_dash="dash", line_color="gray")
        fig_tq.add_hline(y=0, line_dash="dash", line_color="gray")
        fig_tq.update_traces(textposition="top center")
        fig_tq.update_layout(height=440)
        st.plotly_chart(fig_tq, width="stretch")

    st.subheader("Paired Teammate Statistical Summary (Wilcoxon Signed-Rank Tests)")
    st.dataframe(data["tm_tests"], width="stretch", hide_index=True)


def render_contextual_analysis(data, elig_drivers, drv_colors):
    """Render Module 5: tyre-age degradation curves, track status slowdowns, and single-GP lap trace + weather."""
    st.title("Contextual Racing Conditions: Tyres, Track Status & Weather")
    ev_list = data["event_cov"]["EventName"].tolist()
    sel_ev = st.selectbox("Inspect Specific Grand Prix Race Trace & Weather", ev_list, index=15)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Tyre-Age Pace Profile (Season-Wide Dry Stints)")
        tc = data["tyre_curve"][data["tyre_curve"]["TyreLife"] <= 38]
        fig_tc = px.line(
            tc, x="TyreLife", y="MedianFieldDeltaPct", color="Compound", color_discrete_map=COMPOUND_COLORS,
            markers=True, labels={"TyreLife": "Tyre Age (laps)", "MedianFieldDeltaPct": "Median Pace Delta vs Field (%)"},
        )
        fig_tc.add_hline(y=0, line_dash="dash", line_color="gray")
        fig_tc.update_layout(height=400)
        st.plotly_chart(fig_tc, width="stretch")

    with col2:
        st.subheader("Track Status Pace Impact (Green vs VSC vs Safety Car)")
        cs = data["cond_sum"][data["cond_sum"]["TrackCondition"].isin(["Green", "Yellow", "VSC", "Safety Car"])]
        fig_cs = px.bar(
            cs, x="TrackCondition", y="MedianPctSlowerThanGreen", color="TrackCondition",
            text="LapCount", labels={"MedianPctSlowerThanGreen": "Median % Slower Than Event Green Pace"},
        )
        fig_cs.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig_cs, width="stretch")

    st.subheader(f"Lap-by-Lap Race Trace & Strategy Context — {sel_ev}")
    ev_laps = data["flagged_laps"][
        (data["flagged_laps"]["EventName"] == sel_ev)
        & (data["flagged_laps"]["is_valid_time"])
        & (data["flagged_laps"]["drv"].isin(elig_drivers))
    ].copy()
    default_drvs = []
    avail_ev_drvs = set(ev_laps["drv"].unique())
    for d in ["ANT", "VER", "RUS", "NOR", "LEC"]:
        if d in avail_ev_drvs:
            default_drvs.append(d)
    top_ev_drvs = st.multiselect("Drivers in Race Trace", sorted(avail_ev_drvs), default=default_drvs)
    fig_rt = px.line(
        ev_laps[ev_laps["drv"].isin(top_ev_drvs)], x="lap", y="time", color="drv", color_discrete_map=drv_colors,
        markers=True, hover_data=["compound", "life", "stint", "TrackCondition", "wTT", "wR"],
        labels={"lap": "Lap Number", "time": "Lap Time (s)", "drv": "Driver"},
    )
    fig_rt.update_layout(height=420)
    st.plotly_chart(fig_rt, width="stretch")

    w_row = data["weather"][(data["weather"]["EventName"] == sel_ev) & (data["weather"]["Session"] == "Race")]
    if not w_row.empty:
        wr = w_row.iloc[0]
        wc1, wc2, wc3, wc4 = st.columns(4)
        wc1.metric("Mean Air Temp", f"{wr['AirTempMeanC']:.1f} °C")
        wc2.metric("Mean Track Temp", f"{wr['TrackTempMeanC']:.1f} °C")
        wc3.metric("Mean Wind Speed", f"{wr['WindSpeedMeanMs']:.1f} m/s")
        wc4.metric("Rainfall Recorded", "Yes" if wr["RainfallAny"] else "No")


def render_overall_driver_ranking(data, overall):
    """Render Module 6: interactive weight-sensitivity CADPI sliders, live stacked bars, and WDC rank comparison."""
    st.title("Proposed 2026 Context-Aware Driver Performance Index (CADPI)")
    st.markdown(
        "Adjust the dimension weights below to verify how stable the overall ranking is under alternative "
        "analytical priorities. **Note:** Weights are automatically normalized to sum to 100%. "
        "This index is a transparent analytical construct, not an official F1 championship table."
    )

    w_col1, w_col2, w_col3, w_col4, w_col5 = st.columns(5)
    w_pace = w_col1.slider("Race Pace Weight", 0, 70, 35, 5)
    w_cons = w_col2.slider("Consistency Weight", 0, 70, 25, 5)
    w_qual = w_col3.slider("Qualifying Weight", 0, 70, 20, 5)
    w_exec = w_col4.slider("Execution Weight", 0, 70, 20, 5)
    tm_share_pct = w_col5.slider("Teammate Share in Pace/Qual (%)", 0, 100, 50, 10)

    w_sum = max(1, w_pace + w_cons + w_qual + w_exec)
    nw_pace, nw_cons, nw_qual, nw_exec = w_pace / w_sum, w_cons / w_sum, w_qual / w_sum, w_exec / w_sum
    tm_share = tm_share_pct / 100.0
    fld_share = 1.0 - tm_share

    live = overall.copy()
    live["Live_RacePace"] = fld_share * live["Norm_FieldRacePace"] + tm_share * live["Norm_TmRacePace"]
    live["Live_Qualifying"] = (0.80 * fld_share) * live["Norm_FieldQualPace"] + (0.80 * tm_share) * live["Norm_TmQualPace"] + 0.20 * live["Norm_QualH2H"]
    live["Live_CADPI_Score"] = (
        nw_pace * live["Live_RacePace"]
        + nw_cons * live["Score_Consistency"]
        + nw_qual * live["Live_Qualifying"]
        + nw_exec * live["Score_RaceExecution"]
    )
    live["Live_Rank"] = live["Live_CADPI_Score"].rank(ascending=False, method="min").astype(int)
    live["WDC_Minus_Live"] = live["OfficialWDC_Rank"] - live["Live_Rank"]
    live = live.sort_values("Live_Rank").reset_index(drop=True)

    st.caption(
        f"Normalized Active Weights -> Race Pace: **{nw_pace:.1%}**, Consistency: **{nw_cons:.1%}**, "
        f"Qualifying: **{nw_qual:.1%}**, Race Execution: **{nw_exec:.1%}** | Teammate Weighting: **{tm_share:.0%}**"
    )

    col_l, col_r = st.columns(2)
    with col_l:
        st.subheader("Interactive CADPI Component Leaderboard")
        fig_live = go.Figure()
        fig_live.add_trace(go.Bar(y=live["Driver"], x=nw_pace * live["Live_RacePace"], name="Race Pace", orientation="h", marker_color="#2B6CB0"))
        fig_live.add_trace(go.Bar(y=live["Driver"], x=nw_cons * live["Score_Consistency"], name="Consistency", orientation="h", marker_color="#2F855A"))
        fig_live.add_trace(go.Bar(y=live["Driver"], x=nw_qual * live["Live_Qualifying"], name="Qualifying", orientation="h", marker_color="#D69E2E"))
        fig_live.add_trace(go.Bar(y=live["Driver"], x=nw_exec * live["Score_RaceExecution"], name="Execution", orientation="h", marker_color="#9B2C2C"))
        fig_live.update_layout(barmode="stack", yaxis={"autorange": "reversed"}, xaxis_title="Composite Score (0-100)", height=560)
        st.plotly_chart(fig_live, width="stretch")

    with col_r:
        st.subheader("Live CADPI Rank vs. Official WDC Standing")
        fig_cmp = px.scatter(
            live, x="OfficialWDC_Rank", y="Live_Rank", color="PrimaryTeam", color_discrete_map=TEAM_COLORS,
            text="Driver", hover_data=["Live_CADPI_Score", "WDC_Minus_Live"],
            labels={"OfficialWDC_Rank": "Official 2026 WDC Rank", "Live_Rank": "Live CADPI Rank"},
        )
        fig_cmp.add_shape(type="line", x0=1, y0=1, x1=22, y1=22, line=dict(dash="dash", color="gray"))
        fig_cmp.update_traces(textposition="top center")
        fig_cmp.update_layout(height=560)
        st.plotly_chart(fig_cmp, width="stretch")

    st.subheader("Complete Ranking & Sensitivity Table (22 Eligible Drivers)")
    show_cols = [
        "Live_Rank", "Driver", "DriverFullName", "PrimaryTeam", "Live_CADPI_Score",
        "Live_RacePace", "Score_Consistency", "Live_Qualifying", "Score_RaceExecution",
        "RacePerf_Rank", "QualPerf_Rank", "OfficialWDC_Rank", "WDC_Minus_Live",
    ]
    st.dataframe(live[show_cols].round(2), width="stretch", hide_index=True)

    with st.expander("Monte Carlo (+/-10% Weights, 1,000 Runs) & Excluded Drivers (<10 Starts)"):
        st.write("**Monte Carlo Stability Summary:**")
        st.dataframe(data["mc"], width="stretch", hide_index=True)
        st.write("**Excluded Partial-Season Drivers (<10 Race Starts):**")
        st.dataframe(data["excluded"][["Driver", "DriverFullName", "RaceStarts", "OfficialWDC_Rank", "ChampionshipPoints"]], width="stretch", hide_index=True)


def _render_telemetry_lap_plots(df1, df2, cmp_df, corners_df, d1, d2, sel_ev, drv_colors):
    """Render speed/delta, throttle/binary brake, gear/summary table, and corner comparison plots for two laps."""
    f1_stats = helpers.extract_single_lap_features(df1)
    f2_stats = helpers.extract_single_lap_features(df2)

    st.subheader("2. Speed-versus-Distance & Cumulative Time Delta")
    if cmp_df.empty or cmp_df["speed_D1"].isna().all():
        st.warning("Speed channel unavailable for distance comparison.")
    else:
        fig_spd = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.68, 0.32], vertical_spacing=0.06)
        fig_spd.add_trace(go.Scatter(x=cmp_df["DistanceM"], y=cmp_df["speed_D1"], name=f"{d1} Speed", line=dict(color=drv_colors.get(d1, "#00A19C"), width=2)), row=1, col=1)
        fig_spd.add_trace(go.Scatter(x=cmp_df["DistanceM"], y=cmp_df["speed_D2"], name=f"{d2} Speed", line=dict(color="#1A202C", width=1.8, dash="dash")), row=1, col=1)
        fig_spd.add_trace(go.Scatter(x=cmp_df["DistanceM"], y=cmp_df["TimeDelta_D1minusD2_Sec"], name=f"Delta ({d1}-{d2})", line=dict(color="#2B6CB0", width=2)), row=2, col=1)
        fig_spd.add_hline(y=0, line_dash="dash", line_color="gray", row=2, col=1)
        if not corners_df.empty:
            for _, cr in corners_df.iterrows():
                fig_spd.add_vline(x=cr["CornerDistanceM"], line_dash="dot", line_color="#CBD5E0", row=1, col=1)
        fig_spd.update_yaxes(title_text="Speed (km/h)", row=1, col=1)
        fig_spd.update_yaxes(title_text="Time Delta (s)", row=2, col=1)
        fig_spd.update_xaxes(title_text="Track Distance (meters)", row=2, col=1)
        fig_spd.update_layout(height=500, hovermode="x unified")
        st.plotly_chart(fig_spd, width="stretch")
        st.caption(
            f"**Interpretation:** Top panel compares instantaneous speed (km/h) along track distance (`n1={len(df1)}`, `n2={len(df2)}` samples). "
            f"Bottom panel tracks cumulative time delta (`{d1} - {d2}` in seconds; negative means `{d1}` is ahead). "
            "Cannot isolate engine power vs. downforce wing levels without aerodynamic setup data."
        )

    st.subheader("3. Throttle & Binary Brake Application Traces")
    fig_tb = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.6, 0.4], vertical_spacing=0.07)
    fig_tb.add_trace(go.Scatter(x=cmp_df["DistanceM"], y=cmp_df["throttle_clipped_D1"], name=f"{d1} Throttle (%)", line=dict(color=drv_colors.get(d1, "#2F855A"), width=1.8)), row=1, col=1)
    fig_tb.add_trace(go.Scatter(x=cmp_df["DistanceM"], y=cmp_df["throttle_clipped_D2"], name=f"{d2} Throttle (%)", line=dict(color="#4A5568", width=1.5, dash="dash")), row=1, col=1)
    fig_tb.add_trace(go.Scatter(x=cmp_df["DistanceM"], y=cmp_df["brake_D1"], name=f"{d1} Brake (0/1)", line=dict(color=drv_colors.get(d1, "#2B6CB0"), shape="hv", width=1.8)), row=2, col=1)
    fig_tb.add_trace(go.Scatter(x=cmp_df["DistanceM"], y=cmp_df["brake_D2"], name=f"{d2} Brake (0/1)", line=dict(color="#E53E3E", shape="hv", width=1.4, dash="dot")), row=2, col=1)
    fig_tb.update_yaxes(title_text="Throttle (%)", range=[-5, 108], row=1, col=1)
    fig_tb.update_yaxes(title_text="Brake State (0/1)", tickvals=[0, 1], row=2, col=1)
    fig_tb.update_xaxes(title_text="Track Distance (meters)", row=2, col=1)
    fig_tb.update_layout(height=420, hovermode="x unified")
    st.plotly_chart(fig_tb, width="stretch")
    st.caption(
        "**Note on Schema:** In 2026 `TracingInsights` data, `brake` is strictly binary (`0` = off, `1` = on), "
        "not hydraulic brake pressure. Earlier throttle pickup does not automatically mean better driving unless paired with higher corner exit speed."
    )

    st.subheader("4. Gear & RPM Distribution Comparison")
    g_col1, g_col2 = st.columns(2)
    with g_col1:
        fig_g = go.Figure()
        fig_g.add_trace(go.Scatter(x=cmp_df["DistanceM"], y=cmp_df["gear_D1"], name=f"{d1} Gear", line=dict(shape="hv", color=drv_colors.get(d1, "#2B6CB0"))))
        fig_g.add_trace(go.Scatter(x=cmp_df["DistanceM"], y=cmp_df["gear_D2"], name=f"{d2} Gear", line=dict(shape="hv", color="#1A202C", dash="dash")))
        fig_g.update_layout(height=320, yaxis_title="Gear (0-8)", xaxis_title="Distance (m)", title="Gear Selection Trace")
        st.plotly_chart(fig_g, width="stretch")
    with g_col2:
        if f1_stats and f2_stats:
            comp_table = pd.DataFrame([f1_stats, f2_stats])[
                ["Driver", "Lap", "MaxSpeedKmh", "MeanSpeedKmh", "FullThrottleSharePct", "BrakeSharePct", "BrakeZonesCount", "GearChangesCount", "MeanRPM", "MaxRPM"]
            ]
            st.dataframe(comp_table, width="stretch", hide_index=True)
            st.caption("Summary telemetry metrics extracted directly from validated lap samples. Gear/RPM differences reflect both driving shifts and team gear-ratio/PU mappings.")

    st.subheader("5. Corner-by-Corner Speed & Braking Comparison")
    if corners_df.empty:
        st.info(f"Corner geometry (`corners.json`) is unavailable in `TracingInsights/2026` for **{sel_ev}**. Corner-level metrics are omitted rather than fabricated.")
        return

    c_d1 = helpers.extract_corner_metrics_for_lap(df1, corners_df)
    c_d2 = helpers.extract_corner_metrics_for_lap(df2, corners_df)
    if c_d1.empty or c_d2.empty:
        return

    c_cmp = c_d1.merge(c_d2[["CornerNumber", "EntrySpeedKmh", "MinSpeedKmh", "ExitSpeedKmh", "BrakeDistBeforeCornerM"]], on="CornerNumber", suffixes=(f"_{d1}", f"_{d2}"))
    c_cmp["MinSpeedDiff_kmh"] = (c_cmp[f"MinSpeedKmh_{d1}"] - c_cmp[f"MinSpeedKmh_{d2}"]).round(2)
    bar_colors = []
    for val in c_cmp["MinSpeedDiff_kmh"]:
        bar_colors.append("#2F855A" if val >= 0 else "#C53030")
    fig_cb = go.Figure()
    fig_cb.add_trace(go.Bar(x=c_cmp["CornerLabel"], y=c_cmp["MinSpeedDiff_kmh"], marker_color=bar_colors))
    fig_cb.update_layout(height=320, xaxis_title="Corner Label", yaxis_title=f"Min Speed Diff: {d1} - {d2} (km/h)", title="Corner Apex Minimum Speed Difference")
    st.plotly_chart(fig_cb, width="stretch")
    show_c = ["CornerLabel", "Section", f"EntrySpeedKmh_{d1}", f"EntrySpeedKmh_{d2}", f"MinSpeedKmh_{d1}", f"MinSpeedKmh_{d2}", "MinSpeedDiff_kmh", f"ExitSpeedKmh_{d1}", f"ExitSpeedKmh_{d2}"]
    st.dataframe(c_cmp[show_c], width="stretch", hide_index=True)


def render_driver_telemetry(data, drv_colors):
    """Render Module 7: lazy single-lap Parquet telemetry comparison, corner deltas, and CADPI-T explorer."""
    st.title("Driver High-Frequency Telemetry Analysis (2026 Season)")
    st.markdown(
        "Analyzes high-frequency per-lap car telemetry (`*_tel.json`, ~7.7 Hz median sampling) "
        "stored in partitioned Parquet format (`data/processed/telemetry/`). "
        "Only one selected `(Event, Session, Driver, Lap)` pair is loaded into memory at a time."
    )

    log_path = PROCESSED_DIR / "telemetry_ingestion_log.csv"
    tel_cons_path = PROCESSED_DIR / "telemetry_driver_consistency.csv"
    if log_path.exists():
        t_log = pd.read_csv(log_path)
        ok_log = t_log[t_log["Status"] == "Success"]
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Validated Telemetry Laps", f"{len(ok_log):,}", f"of {len(t_log):,} target laps")
        c2.metric("Validated Samples", f"{int(ok_log['ValidSamples'].sum()):,}")
        c3.metric("Median Sampling Rate", f"{ok_log['SamplingFreqHz'].median():.2f} Hz")
        c4.metric("Corner-Mapped Circuits", "21 / 23", "R14 & R16 lack corners.json")

    st.subheader("1. Driver, Grand Prix, Session & Lap Selection")
    ev_df = data["event_cov"].sort_values("Round")
    s_col1, s_col2, s_col3, s_col4 = st.columns(4)
    sel_ev = s_col1.selectbox("Grand Prix", ev_df["EventName"].tolist(), index=0, key="tel_ev")
    sel_sess = s_col2.selectbox("Session", ["Qualifying", "Race"], index=0, key="tel_sess")

    sel_round = int(ev_df.loc[ev_df["EventName"] == sel_ev, "Round"].iloc[0])
    lap_pool = pd.read_csv(PROCESSED_DIR / "qual_clean_laps.csv", low_memory=False) if sel_sess == "Qualifying" else data["clean_laps"]
    ev_pool = lap_pool[lap_pool["Round"] == sel_round].copy()
    avail_drvs = sorted(ev_pool["drv"].dropna().unique().tolist())

    if len(avail_drvs) < 2:
        st.warning("Fewer than 2 drivers have representative clean laps for this event/session.")
        return

    def_d1 = avail_drvs.index("ANT") if "ANT" in avail_drvs else 0
    def_d2 = avail_drvs.index("RUS") if "RUS" in avail_drvs else (1 if def_d1 != 1 else 0)
    d1 = s_col3.selectbox("Driver 1", avail_drvs, index=def_d1, key="tel_d1")
    d2 = s_col4.selectbox("Driver 2", avail_drvs, index=def_d2, key="tel_d2")

    d1_laps_df = ev_pool[ev_pool["drv"] == d1].sort_values("time")
    d2_laps_df = ev_pool[ev_pool["drv"] == d2].sort_values("time")
    l_col1, l_col2 = st.columns(2)
    lap1 = l_col1.selectbox(
        f"{d1} Lap (default = fastest clean lap)", d1_laps_df["lap"].astype(int).tolist(), index=0,
        format_func=lambda x: f"Lap {x} ({d1_laps_df.loc[d1_laps_df['lap']==x, 'time'].iloc[0]:.3f} s | {d1_laps_df.loc[d1_laps_df['lap']==x, 'compound'].iloc[0]})",
        key="tel_l1",
    )
    lap2 = l_col2.selectbox(
        f"{d2} Lap (default = fastest clean lap)", d2_laps_df["lap"].astype(int).tolist(), index=0,
        format_func=lambda x: f"Lap {x} ({d2_laps_df.loc[d2_laps_df['lap']==x, 'time'].iloc[0]:.3f} s | {d2_laps_df.loc[d2_laps_df['lap']==x, 'compound'].iloc[0]})",
        key="tel_l2",
    )

    r1_info = d1_laps_df[d1_laps_df["lap"] == lap1].iloc[0]
    r2_info = d2_laps_df[d2_laps_df["lap"] == lap2].iloc[0]
    comp_match = str(r1_info.get("compound")) == str(r2_info.get("compound"))
    life_diff = abs(float(r1_info.get("life", 0) or 0) - float(r2_info.get("life", 0) or 0))
    if comp_match and life_diff <= 5:
        st.success(f"**Comparable Context:** Both laps are on `{r1_info.get('compound')}` tyres (tyre age: {d1} = {r1_info.get('life')} laps, {d2} = {r2_info.get('life')} laps).")
    else:
        st.warning(f"**Context Difference Warning:** {d1} Lap {lap1} (`{r1_info.get('compound')}`, age {r1_info.get('life')}) vs. {d2} Lap {lap2} (`{r2_info.get('compound')}`, age {r2_info.get('life')}). Interpret telemetry deltas with tyre/fuel context in mind.")

    with st.spinner("Loading validated lap telemetry..."):
        df1, _ = helpers.get_or_fetch_driver_session_telemetry(sel_round, sel_ev, sel_sess, d1, [lap1])
        df2, _ = helpers.get_or_fetch_driver_session_telemetry(sel_round, sel_ev, sel_sess, d2, [lap2])

    if df1.empty or df2.empty:
        st.error("Telemetry could not be retrieved for one or both selected laps (missing source file).")
        return

    cmp_df = helpers.compare_two_laps_on_distance(df1, df2, step_m=10.0)
    corners_df = helpers.load_corners_metadata(sel_ev, "Race")
    _render_telemetry_lap_plots(df1, df2, cmp_df, corners_df, d1, d2, sel_ev, drv_colors)

    st.subheader("6. Multi-Lap Race Telemetry Consistency & Experimental CADPI-T")
    if not tel_cons_path.exists():
        st.info("Multi-lap race telemetry consistency summary has not been generated yet.")
        return

    t_cons = pd.read_csv(tel_cons_path).dropna(subset=["MedianCornerMinSpeedSD_Kmh", "MedianDetrendedMAD_Sec"])
    tc1, tc2 = st.columns(2)
    with tc1:
        fig_tcons = px.scatter(
            t_cons, x="MedianDetrendedMAD_Sec", y="MedianCornerMinSpeedSD_Kmh", text="Driver", color="Driver",
            color_discrete_map=drv_colors, hover_data=["BenchmarkEvents", "TotalTelCleanLaps", "MedianBrakeDistSD_M", "MedianThrottlePickupSD_M"],
            labels={
                "MedianDetrendedMAD_Sec": "Lap-Time Consistency: Detrended MAD (s)",
                "MedianCornerMinSpeedSD_Kmh": "Telemetry Repeatability: Corner Min-Speed SD (km/h)",
            },
            title="Lap-Time Smoothness vs. Corner Apex Speed Repeatability (8 Benchmark Circuits)",
        )
        fig_tcons.update_traces(textposition="top center")
        fig_tcons.update_layout(showlegend=False, height=420)
        st.plotly_chart(fig_tcons, width="stretch")

    with tc2:
        cadpi_t_path = PROCESSED_DIR / "driver_ranking_cadpi_t_experimental.csv"
        if cadpi_t_path.exists():
            st.write("**Experimental CADPI-T vs. Baseline CADPI (8-Circuit Telemetry Benchmark):**")
            st.dataframe(pd.read_csv(cadpi_t_path).round(2), width="stretch", hide_index=True)
            st.caption("CADPI-T blends telemetry corner/throttle repeatability into the Consistency dimension for experimental comparison; baseline CADPI remains unchanged.")


def main():
    """Render sidebar navigation and dispatch the active research dashboard module."""
    data = load_dashboard_data()
    overall = data["overall"]
    elig_drivers = overall["Driver"].tolist()
    drv_colors = {}
    for _, r in overall.iterrows():
        drv_colors[r["Driver"]] = TEAM_COLORS.get(r["PrimaryTeam"], "#555555")

    st.sidebar.title("F1 2026 Visual Analytics")
    st.sidebar.caption("Interactive Research Dashboard")
    page_options = [
        "1. Season Overview",
        "2. Race Pace",
        "3. Driver Consistency",
        "4. Qualifying vs Race",
        "5. Contextual Analysis",
        "6. Overall Driver Ranking",
        "7. Driver Telemetry Analysis",
    ]
    qp_page = st.query_params.get("page")
    default_idx = int(qp_page) - 1 if (qp_page and str(qp_page).isdigit() and 1 <= int(qp_page) <= len(page_options)) else 0
    page = st.sidebar.radio("Navigate Research Module", page_options, index=default_idx)
    st.sidebar.markdown("---")
    st.sidebar.info(
        "**Dataset Scope:** 23/23 Grands Prix (2026), 26,909 raw Race laps, "
        "21,401 clean green laps, 22 eligible full/near-full-season drivers (>=10 starts)."
    )

    if page == "1. Season Overview":
        render_season_overview(data, overall)
    elif page == "2. Race Pace":
        render_race_pace(data, overall, elig_drivers, drv_colors)
    elif page == "3. Driver Consistency":
        render_driver_consistency(data, overall, elig_drivers)
    elif page == "4. Qualifying vs Race":
        render_qualifying_vs_race(data, overall)
    elif page == "5. Contextual Analysis":
        render_contextual_analysis(data, elig_drivers, drv_colors)
    elif page == "6. Overall Driver Ranking":
        render_overall_driver_ranking(data, overall)
    elif page == "7. Driver Telemetry Analysis":
        render_driver_telemetry(data, drv_colors)


if __name__ == "__main__":
    main()
