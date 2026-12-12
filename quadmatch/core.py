import numpy as np
from numpy.linalg import solve
from typing import Literal, Union
import pandas as pd


def quadratic_match(
    y_low: np.ndarray,
    k: int,
    method: Literal["average", "sum"] = "average",
    block_sizes=None,
) -> np.ndarray:
    """
    EViews Quadratic-match average / sum

    method="average" -> average of high-freq points = low-freq value
    method="sum"     -> sum of high-freq points     = low-freq value
                        (i.e. low series is divided by k first)
    """
    y_low = np.asarray(y_low, dtype=float)
    n = len(y_low)
    if n < 3:
        raise ValueError("Need at least 3 observations.")

    # block_sizes: number of high-freq points in each low-freq period.
    # Default is k for every period (the original behaviour).
    # For weekly data it is 52 or 53 (see disaggregate).
    if block_sizes is None:
        sizes = np.full(n, k, dtype=int)
    else:
        sizes = np.asarray(block_sizes, dtype=int)
        if len(sizes) != n:
            raise ValueError("block_sizes must have one value per low-frequency observation.")

    if np.all(sizes == k):
        # Critical line: for "sum" we work with y_low / k and never multiply back
        targets = y_low / k if method == "sum" else y_low.copy()
    else:
        targets = y_low.copy()   # unequal blocks: sums / means are handled below

    y_high = np.empty(int(sizes.sum()))
    starts = np.concatenate(([0], np.cumsum(sizes)))

    for i in range(n):
        if i == 0:
            idx, block = [0, 1, 2], 0
        elif i == n - 1:
            idx, block = [n-3, n-2, n-1], 2
        else:
            idx, block = [i-1, i, i+1], 1

        L = targets[idx]

        if np.all(sizes == k):
            # original equal-block calculation (unchanged)
            A_mat = np.zeros((3, 3))
            for j in range(3):
                t = np.arange(j * k, (j + 1) * k)
                A_mat[j, 0] = np.mean(t ** 2)
                A_mat[j, 1] = np.mean(t)
                A_mat[j, 2] = 1.0

            A, B, C = solve(A_mat, L)
            t_block = np.arange(block * k, (block + 1) * k)
        else:
            # unequal blocks (e.g. 52 or 53 weeks in a year)
            t0 = starts[idx[0]]
            A_mat = np.zeros((3, 3))
            for j, ii in enumerate(idx):
                t = np.arange(starts[ii], starts[ii + 1]) - t0
                m = len(t)
                if method == "sum":
                    A_mat[j, 0] = np.sum(t ** 2)
                    A_mat[j, 1] = np.sum(t)
                    A_mat[j, 2] = m
                else:
                    A_mat[j, 0] = np.mean(t ** 2)
                    A_mat[j, 1] = np.mean(t)
                    A_mat[j, 2] = 1.0

            A, B, C = solve(A_mat, L)
            t_block = np.arange(starts[i], starts[i + 1]) - t0

        vals = A * t_block**2 + B * t_block + C

        y_high[starts[i] : starts[i + 1]] = vals

    return y_high


def disaggregate(
    data: Union[pd.Series, pd.DataFrame],
    k: int = 4,
    method: Literal["average", "sum"] = "sum",
    date_col: str = None,
) -> pd.DataFrame:
    df = data.copy() if isinstance(data, pd.DataFrame) else data.to_frame()

    if date_col is not None:
        years = df[date_col].values
        series_cols = [c for c in df.columns if c != date_col]
    else:
        years = df.index.values
        series_cols = df.columns.tolist()

    if k == 4:
        dates = pd.period_range(start=f"{int(years[0])}Q1", periods=len(years)*k, freq="Q")
    elif k == 12:
        dates = pd.period_range(start=f"{int(years[0])}-01", periods=len(years)*k, freq="M")
    elif k == 52:
        # real weeks: every Sunday that falls in the year (52 or 53 per year), as in EViews
        week_dates = [
            pd.date_range(f"{int(y)}-01-01", f"{int(y)}-12-31", freq="W-SUN")
            for y in years
        ]
        block_sizes = [len(w) for w in week_dates]
        dates = week_dates[0].append(week_dates[1:]) if len(week_dates) > 1 else week_dates[0]
    else:
        dates = np.arange(len(years) * k)

    result = pd.DataFrame(index=dates)

    for col in series_cols:
        if k == 52:
            result[col] = quadratic_match(df[col].values, k=k, method=method, block_sizes=block_sizes)
        else:
            result[col] = quadratic_match(df[col].values, k=k, method=method)

    return result
