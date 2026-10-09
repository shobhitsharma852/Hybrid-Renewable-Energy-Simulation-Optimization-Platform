from __future__ import annotations

import pandas as pd
import numpy as np


def resample_interval_averages(df: pd.DataFrame, target_minutes: int) -> pd.DataFrame:
    """Resample interval-start, interval-average numeric data conserving integrals.

    Each final source sample covers one full source interval. Incomplete target
    intervals are rejected rather than padded or silently assigned a full duration.
    """
    if target_minutes <= 0 or df.empty:
        raise ValueError("Resampling requires nonempty data and a positive timestep")
    frame = df.copy().sort_values("timestamp").set_index("timestamp")   # we are making the copy of the dataframe not invloving the original dataframe and then sorting the values based on timestamp and setting the index to timestamp.
    index = pd.DatetimeIndex(frame.index)

    # check for duplicates and NaNs in the index, which would make resampling ambiguous.
    if index.hasnans or index.has_duplicates:
        raise ValueError("Timestamps must be valid and unique")
    source_minutes = infer_step_minutes(index)

    # Check that source timestamps are uniformly spaced like 15 min , then all data should be at 15 min intervals.
    if source_minutes <= 0 or (len(index) > 1 and not np.allclose(
        index.to_series().diff().dropna().dt.total_seconds().to_numpy() / 60., source_minutes, rtol=0, atol=1e-9
    )):
        raise ValueError("Source timestamps must be uniformly spaced")
    duration = len(frame) * source_minutes
    count = round(duration / target_minutes)

    # rtol=0 means no relative tolerance, atol=1e-8 means absolute tolerance of 1e-8. This is to avoid floating point errors.
    if count < 1 or not np.isclose(count * target_minutes, duration, rtol=0, atol=1e-8):
        raise ValueError("Source duration must contain complete target intervals")
    values = frame.apply(pd.to_numeric, errors="raise").to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("Resampling requires finite numeric values")
    source_edges = np.arange(len(frame) + 1) * source_minutes
    target_edges = np.arange(count + 1) * target_minutes
    integral = np.vstack([np.zeros(values.shape[1]), np.cumsum(values * source_minutes, axis=0)])
    output = np.column_stack([
        np.diff(np.interp(target_edges, source_edges, integral[:, j])) / target_minutes
        for j in range(values.shape[1])
    ])
    result = pd.DataFrame(output, columns=frame.columns)
    result.insert(0, "timestamp", pd.date_range(index[0], periods=count, freq=f"{target_minutes}min"))
    return result


def infer_step_minutes(index: pd.DatetimeIndex) -> float:
    """Return the uniform timestep in minutes from a DatetimeIndex."""
    diffs = index.to_series().diff().dropna()
    if diffs.empty:
        return 60.0
    return diffs.iloc[0].total_seconds() / 60.0


def resampled_end(
    source_last: pd.Timestamp,
    source_step_minutes: float,
    target_step_minutes: int,
) -> pd.Timestamp:
    """
    Compute the correct end timestamp for an upsampled date_range so the
    last source interval is fully covered.

    When upsampling (target < source), the last source timestamp marks only
    the START of its interval. Without extension pd.date_range stops there,
    dropping the remaining sub-steps — e.g. hourly 23:00 resampled to 15-min
    loses 23:15, 23:30, 23:45 (3 rows short per year of data).

    For downsampling or same-resolution, the original end is returned unchanged.
    """
    if target_step_minutes < source_step_minutes:
        return (
            source_last
            + pd.Timedelta(minutes=source_step_minutes)
            - pd.Timedelta(minutes=target_step_minutes)
        )
    return source_last
