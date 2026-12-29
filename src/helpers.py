# Reads: dataset/2026/*_tel.json, corners.json, or cached Parquet partitions under data/processed/telemetry/.
# Does: provides shared team/compound colors and on-demand telemetry loading and feature helpers for the dashboard.
# Writes: partitioned Parquet telemetry cache files only when an uncached lap is requested interactively.

import json
from pathlib import Path
from urllib.parse import quote
import numpy as np
import pandas as pd
import requests

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPO_DATA_DIR = PROJECT_ROOT / "dataset" / "2026"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
TELEMETRY_PARQUET_DIR = PROCESSED_DIR / "telemetry"
RAW_GITHUB_BASE = "https://raw.githubusercontent.com/TracingInsights/2026/main"

NUMERIC_CHANNELS = [
    "time", "rpm", "speed", "gear", "throttle", "brake", "drs",
    "distance", "rel_distance", "acc_x", "acc_y", "acc_z", "x", "y", "z",
]

TEAM_COLORS = {
    "Mercedes": "#00D7B6",
    "Red Bull Racing": "#3671C6",
    "Ferrari": "#E80020",
    "McLaren": "#FF8000",
    "Alpine": "#0093CC",
    "Racing Bulls": "#6692FF",
    "Aston Martin": "#229971",
    "Williams": "#64C4FF",
    "Haas F1 Team": "#B6BABD",
    "Audi": "#C92D4B",
    "Cadillac": "#4A5568",
}

COMPOUND_COLORS = {
    "SOFT": "#E80020",
    "MEDIUM": "#FFD12E",
    "HARD": "#7A8288",
    "INTERMEDIATE": "#39B54A",
}


def get_partition_path(event_name, session_name, driver):
    """Return the Parquet partition Path for one (Event, Session, Driver)."""
    safe_ev = event_name.replace("/", "_")
    safe_sess = session_name.replace("/", "_")
    return TELEMETRY_PARQUET_DIR / f"Event={safe_ev}" / f"Session={safe_sess}" / f"Driver={driver}" / "telemetry.parquet"


def fetch_raw_lap_json(event_name, session_name, driver, lap_num, http_session=None):
    """Return (parsed_json_or_None, source_status) from local repo or GitHub raw fallback."""
    local_file = REPO_DATA_DIR / event_name / session_name / driver / f"{int(lap_num)}_tel.json"
    if local_file.exists():
        return json.loads(local_file.read_text(encoding="utf-8")), "local"

    url = f"{RAW_GITHUB_BASE}/{quote(event_name)}/{quote(session_name)}/{quote(driver)}/{int(lap_num)}_tel.json"
    getter = http_session.get if http_session is not None else requests.get
    for _ in range(3):
        try:
            resp = getter(url, timeout=20)
            if resp.status_code == 404:
                return None, "missing_404"
            if resp.ok:
                return resp.json(), "remote"
        except requests.RequestException:
            continue
    return None, "fetch_error"


def parse_and_validate_lap(raw_json, round_num, event_name, session_name, driver, lap_num):
    """Return (validated_lap_df, quality_stats_dict) for one telemetry lap JSON payload."""
    base_err = {
        "Round": int(round_num), "EventName": event_name, "Session": session_name,
        "Driver": driver, "Lap": int(lap_num), "RawSamples": 0, "ValidSamples": 0,
    }
    if not raw_json or "tel" not in raw_json:
        return pd.DataFrame(), {**base_err, "Status": "InvalidSchema"}

    tel = raw_json["tel"]
    n_samples = len(tel.get("time", []))
    if n_samples == 0:
        return pd.DataFrame(), {**base_err, "Status": "EmptySamples"}

    df_dict = {}
    missing_channels = []
    for ch in NUMERIC_CHANNELS:
        arr = tel.get(ch)
        if arr is None or len(arr) != n_samples:
            missing_channels.append(ch)
            df_dict[ch] = np.full(n_samples, np.nan)
        else:
            df_dict[ch] = pd.to_numeric(pd.Series(arr), errors="coerce").to_numpy(dtype=float)

    df = pd.DataFrame(df_dict)
    df["Round"] = int(round_num)
    df["EventName"] = event_name
    df["Session"] = session_name
    df["Driver"] = driver
    df["Lap"] = int(lap_num)

    time_diffs = df["time"].diff()
    n_non_mono = int((time_diffs.dropna() < 0).sum())
    n_dup_time = int((time_diffs.dropna() == 0).sum())
    if n_non_mono > 0:
        df = df.sort_values("time").reset_index(drop=True)
    if n_dup_time > 0:
        df = df.drop_duplicates(subset=["time"], keep="first").reset_index(drop=True)

    dt_clean = df["time"].diff().dropna()
    dt_pos = dt_clean[dt_clean > 0]
    dt_med = float(dt_pos.median()) if len(dt_pos) > 0 else np.nan
    freq_hz = round(1.0 / dt_med, 2) if pd.notna(dt_med) and dt_med > 0 else np.nan
    n_gaps = int((dt_pos > 0.5).sum()) if len(dt_pos) > 0 else 0

    n_throttle_over_100 = int((df["throttle"] > 100.0).sum())
    df["throttle_clipped"] = df["throttle"].clip(lower=0.0, upper=100.0)
    df["is_brake_binary"] = df["brake"].isin([0.0, 1.0])
    df["has_time_gap"] = (df["time"].diff() > 0.5).fillna(False)

    cardata_cols = ["time", "speed", "throttle", "brake", "rpm", "gear", "distance"]
    pos_cols = ["x", "y"]
    cardata_miss_pct = float(100.0 * df[cardata_cols].isna().sum().sum() / (len(df) * len(cardata_cols)))
    pos_miss_pct = float(100.0 * df[pos_cols].isna().sum().sum() / (len(df) * len(pos_cols)))
    all_core_cols = cardata_cols + pos_cols
    miss_pct = float(100.0 * df[all_core_cols].isna().sum().sum() / (len(df) * len(all_core_cols)))

    is_cardata_valid = (len(df) >= 50) and (n_non_mono == 0) and (cardata_miss_pct < 5.0)
    is_pos_valid = pos_miss_pct < 5.0
    df["is_position_valid"] = is_pos_valid
    df["is_telemetry_valid"] = is_cardata_valid

    status_label = "IncompleteOrAnomalous"
    if is_cardata_valid and is_pos_valid:
        status_label = "Success"
    elif is_cardata_valid:
        status_label = "CarDataOnly_NoGPS"

    q_stats = {
        "Round": int(round_num),
        "EventName": event_name,
        "Session": session_name,
        "Driver": driver,
        "Lap": int(lap_num),
        "Status": status_label,
        "RawSamples": n_samples,
        "ValidSamples": len(df),
        "SamplingFreqHz": freq_hz,
        "DuplicateTimestamps": n_dup_time,
        "NonMonotonicSteps": n_non_mono,
        "TimeGapsOver0_5s": n_gaps,
        "ThrottleOver100Samples": n_throttle_over_100,
        "MaxSpeedKmh": round(float(df["speed"].max()), 1) if df["speed"].notna().any() else np.nan,
        "MinSpeedKmh": round(float(df["speed"].min()), 1) if df["speed"].notna().any() else np.nan,
        "MissingPct": round(miss_pct, 4),
        "CarDataMissingPct": round(cardata_miss_pct, 4),
        "PositionMissingPct": round(pos_miss_pct, 4),
        "MissingChannels": ",".join(missing_channels) if missing_channels else "None",
    }
    return df, q_stats


def get_or_fetch_driver_session_telemetry(round_num, event_name, session_name, driver, target_laps, http_sess=None):
    """Return (telemetry_df, quality_logs) from Parquet cache first, fetching only uncached laps."""
    part_path = get_partition_path(event_name, session_name, driver)
    existing_df = pd.DataFrame()
    cached_laps = set()
    if part_path.exists():
        existing_df = pd.read_parquet(part_path)
        if not existing_df.empty:
            cached_laps = set(existing_df["Lap"].astype(int).unique())

    missing_laps = [int(lp) for lp in target_laps if int(lp) not in cached_laps]
    if not missing_laps:
        return existing_df[existing_df["Lap"].isin(target_laps)].copy(), []

    new_frames, q_logs = [], []
    owns_sess = http_sess is None
    sess_to_use = http_sess if http_sess is not None else requests.Session()
    try:
        for lp in missing_laps:
            raw_js, src_status = fetch_raw_lap_json(event_name, session_name, driver, lp, sess_to_use)
            if raw_js is None:
                q_logs.append({
                    "Round": int(round_num), "EventName": event_name, "Session": session_name,
                    "Driver": driver, "Lap": int(lp), "Status": src_status, "RawSamples": 0, "ValidSamples": 0,
                })
                continue
            lap_df, q_st = parse_and_validate_lap(raw_js, round_num, event_name, session_name, driver, lp)
            q_logs.append(q_st)
            if not lap_df.empty:
                new_frames.append(lap_df)
    finally:
        if owns_sess:
            sess_to_use.close()

    if new_frames:
        parts = ([existing_df] if not existing_df.empty else []) + new_frames
        combined = pd.concat(parts, ignore_index=True)
        part_path.parent.mkdir(parents=True, exist_ok=True)
        combined.to_parquet(part_path, index=False)
        existing_df = combined

    if existing_df.empty:
        return existing_df, q_logs
    return existing_df[existing_df["Lap"].isin(target_laps)].copy(), q_logs


def load_corners_metadata(event_name, session_name="Race"):
    """Return a DataFrame of corner distances and speed regimes, or empty DataFrame if unavailable."""
    c_path = REPO_DATA_DIR / event_name / session_name / "corners.json"
    if not c_path.exists():
        c_path = REPO_DATA_DIR / event_name / "Race" / "corners.json"
    if not c_path.exists():
        return pd.DataFrame()

    c = json.loads(c_path.read_text(encoding="utf-8"))
    nums = c.get("CornerNumber", [])
    dists = c.get("Distance", [])
    if not nums or not dists or len(nums) != len(dists):
        return pd.DataFrame()

    labels = c.get("CornerLabel", [])
    secs = c.get("Section", [])
    df = pd.DataFrame(
        {
            "CornerNumber": nums,
            "CornerLabel": labels if len(labels) == len(nums) else [str(n) for n in nums],
            "CornerDistanceM": pd.to_numeric(dists, errors="coerce"),
            "Section": secs if len(secs) == len(nums) else [None] * len(nums),
        }
    ).dropna(subset=["CornerDistanceM"])
    return df.sort_values("CornerDistanceM").reset_index(drop=True)


def extract_single_lap_features(lap_df):
    """Return a dict of speed, throttle, binary-brake, and gear/RPM metrics for one telemetry lap."""
    if lap_df.empty or len(lap_df) < 50:
        return None

    df = lap_df.sort_values("time").reset_index(drop=True)
    t = df["time"].to_numpy(dtype=float)
    # Cap isolated telemetry dropout intervals at 0.5s so gaps do not inflate channel durations
    dt = np.clip(np.diff(t, prepend=t[0]), 0.0, 0.5)
    total_dur = float(dt.sum()) if dt.sum() > 0 else float(t[-1] - t[0])

    speed = df["speed"].to_numpy(dtype=float)
    thr = df["throttle_clipped"].to_numpy(dtype=float)
    brk = (df["brake"].to_numpy(dtype=float) > 0.5).astype(int)
    gear = df["gear"].to_numpy(dtype=float)
    rpm = df["rpm"].to_numpy(dtype=float)
    dist = df["distance"].to_numpy(dtype=float)

    full_thr_mask = thr >= 98.0
    partial_thr_mask = (thr >= 5.0) & (thr < 98.0)
    full_thr_share_pct = float(100.0 * dt[full_thr_mask].sum() / total_dur) if total_dur > 0 else np.nan
    partial_thr_share_pct = float(100.0 * dt[partial_thr_mask].sum() / total_dur) if total_dur > 0 else np.nan

    d_thr = np.abs(np.diff(thr, prepend=thr[0]))
    thr_mod = float(np.nanmean(d_thr[partial_thr_mask])) if partial_thr_mask.any() else 0.0

    brk_time_sec = float(dt[brk == 1].sum())
    brk_share_pct = float(100.0 * brk_time_sec / total_dur) if total_dur > 0 else np.nan

    padded = np.concatenate([[0], brk, [0]])
    starts = np.where((padded[:-1] == 0) & (padded[1:] == 1))[0]
    ends = np.where((padded[:-1] == 1) & (padded[1:] == 0))[0]
    zone_durations, pickup_dists_50 = [], []
    for s_idx, e_idx in zip(starts, ends):
        if (e_idx - s_idx) < 2:
            continue
        zone_durations.append(float(dt[s_idx:e_idx].sum()))
        release_dist = dist[min(e_idx, len(dist) - 1)]
        post_window = np.where((np.arange(len(dist)) >= e_idx) & (dist <= release_dist + 250.0) & (thr >= 50.0))[0]
        if len(post_window) > 0:
            pickup_dists_50.append(float(dist[post_window[0]] - release_dist))

    valid_gear = gear[gear > 0]
    gear_changes = int(np.sum(np.diff(gear) != 0))
    upshift_idx = np.where((np.diff(gear) > 0) & (gear[:-1] > 0))[0]
    mean_upshift_rpm = float(np.nanmean(rpm[upshift_idx])) if len(upshift_idx) > 0 else np.nan
    gear8_share = float(100.0 * dt[gear == 8].sum() / total_dur) if total_dur > 0 else 0.0

    return {
        "Round": int(df["Round"].iloc[0]),
        "EventName": df["EventName"].iloc[0],
        "Session": df["Session"].iloc[0],
        "Driver": df["Driver"].iloc[0],
        "Lap": int(df["Lap"].iloc[0]),
        "Samples": len(df),
        "MaxDistanceM": float(np.nanmax(dist)),
        "MaxSpeedKmh": round(float(np.nanmax(speed)), 2),
        "MeanSpeedKmh": round(float(np.nanmean(speed)), 2),
        "MinSpeedKmh": round(float(np.nanmin(speed)), 2),
        "MeanThrottlePct": round(float(np.nanmean(thr)), 2),
        "FullThrottleSharePct": round(full_thr_share_pct, 2),
        "PartialThrottleSharePct": round(partial_thr_share_pct, 2),
        "ThrottleModulationIndex": round(thr_mod, 2),
        "MedianPostBrakePickupDistM": round(float(np.median(pickup_dists_50)), 2) if pickup_dists_50 else np.nan,
        "BrakeSharePct": round(brk_share_pct, 2),
        "BrakeTimeSec": round(brk_time_sec, 3),
        "BrakeZonesCount": len(zone_durations),
        "MeanBrakeZoneDurSec": round(float(np.mean(zone_durations)), 3) if zone_durations else 0.0,
        "MeanRPM": round(float(np.nanmean(rpm)), 1),
        "MaxRPM": round(float(np.nanmax(rpm)), 1),
        "PeakGear": int(np.nanmax(valid_gear)) if len(valid_gear) else 0,
        "Gear8SharePct": round(gear8_share, 2),
        "GearChangesCount": gear_changes,
        "MeanUpshiftRPM": round(mean_upshift_rpm, 1) if pd.notna(mean_upshift_rpm) else np.nan,
    }


def extract_corner_metrics_for_lap(lap_df, corners_df):
    """Return a DataFrame of entry, apex minimum, exit speed, braking, and pickup distance per corner."""
    if lap_df.empty or corners_df.empty:
        return pd.DataFrame()

    df = lap_df.sort_values("distance").reset_index(drop=True)
    dist = df["distance"].to_numpy(dtype=float)
    speed = df["speed"].to_numpy(dtype=float)
    thr = df["throttle_clipped"].to_numpy(dtype=float)
    brk = (df["brake"].to_numpy(dtype=float) > 0.5).astype(int)

    rows = []
    c_dists = corners_df["CornerDistanceM"].to_numpy(dtype=float)
    for idx, c_row in corners_df.iterrows():
        dc = float(c_row["CornerDistanceM"])
        prev_gap = (dc - c_dists[idx - 1]) if idx > 0 else 250.0
        next_gap = (c_dists[idx + 1] - dc) if idx < len(c_dists) - 1 else 250.0
        pre_win = min(140.0, max(45.0, 0.65 * prev_gap))
        apex_win = min(65.0, max(30.0, 0.45 * min(prev_gap, next_gap)))
        post_win = min(120.0, max(45.0, 0.65 * next_gap))

        apex_mask = (dist >= dc - apex_win) & (dist <= dc + apex_win)
        if not apex_mask.any():
            continue

        apex_indices = np.where(apex_mask)[0]
        min_idx = apex_indices[int(np.argmin(speed[apex_indices]))]
        min_spd = float(speed[min_idx])
        apex_dist = float(dist[min_idx])

        entry_mask = (dist >= apex_dist - pre_win) & (dist <= apex_dist)
        entry_spd = float(np.max(speed[entry_mask])) if entry_mask.any() else np.nan
        exit_mask = (dist >= apex_dist) & (dist <= apex_dist + post_win)
        exit_spd = float(speed[exit_mask][-1]) if exit_mask.any() else np.nan

        brk_mask = (dist >= apex_dist - 220.0) & (dist <= apex_dist) & (brk == 1)
        brk_init_dist = float(dist[brk_mask][0]) if brk_mask.any() else np.nan
        brk_dist_before = (dc - brk_init_dist) if pd.notna(brk_init_dist) else np.nan

        thr_mask = (dist >= apex_dist) & (dist <= apex_dist + 200.0) & (thr >= 90.0)
        thr_pickup_after = float(dist[thr_mask][0] - apex_dist) if thr_mask.any() else np.nan

        rows.append(
            {
                "Round": int(df["Round"].iloc[0]),
                "EventName": df["EventName"].iloc[0],
                "Session": df["Session"].iloc[0],
                "Driver": df["Driver"].iloc[0],
                "Lap": int(df["Lap"].iloc[0]),
                "CornerNumber": c_row["CornerNumber"],
                "CornerLabel": str(c_row["CornerLabel"]),
                "CornerDistanceM": round(dc, 1),
                "Section": c_row["Section"],
                "EntrySpeedKmh": round(entry_spd, 2) if pd.notna(entry_spd) else np.nan,
                "MinSpeedKmh": round(min_spd, 2),
                "ExitSpeedKmh": round(exit_spd, 2) if pd.notna(exit_spd) else np.nan,
                "BrakedBeforeCorner": bool(brk_mask.any()),
                "BrakeInitDistanceM": round(brk_init_dist, 1) if pd.notna(brk_init_dist) else np.nan,
                "BrakeDistBeforeCornerM": round(brk_dist_before, 1) if pd.notna(brk_dist_before) else np.nan,
                "ThrottlePickupAfterApexM": round(thr_pickup_after, 1) if pd.notna(thr_pickup_after) else np.nan,
            }
        )
    return pd.DataFrame(rows)


def compare_two_laps_on_distance(lap1_df, lap2_df, step_m=10.0):
    """Return a distance-aligned DataFrame comparing speed, inputs, and cumulative time delta across two laps."""
    d1 = lap1_df.sort_values("distance").drop_duplicates("distance")
    d2 = lap2_df.sort_values("distance").drop_duplicates("distance")
    max_d = min(float(d1["distance"].max()), float(d2["distance"].max()))
    min_d = max(float(d1["distance"].min()), float(d2["distance"].min()), 0.0)
    if max_d <= min_d + 100.0:
        return pd.DataFrame()

    grid = np.arange(min_d, max_d, step_m)
    out = pd.DataFrame({"DistanceM": grid})
    for col in ["time", "speed", "throttle_clipped", "rpm"]:
        out[f"{col}_D1"] = np.interp(grid, d1["distance"], d1[col])
        out[f"{col}_D2"] = np.interp(grid, d2["distance"], d2[col])

    idx1 = np.searchsorted(d1["distance"].to_numpy(), grid, side="left").clip(0, len(d1) - 1)
    idx2 = np.searchsorted(d2["distance"].to_numpy(), grid, side="left").clip(0, len(d2) - 1)
    for col in ["brake", "gear"]:
        out[f"{col}_D1"] = d1[col].to_numpy()[idx1]
        out[f"{col}_D2"] = d2[col].to_numpy()[idx2]

    out["SpeedDelta_D1minusD2_Kmh"] = out["speed_D1"] - out["speed_D2"]
    out["TimeDelta_D1minusD2_Sec"] = (out["time_D1"] - out["time_D1"].iloc[0]) - (out["time_D2"] - out["time_D2"].iloc[0])
    return out
