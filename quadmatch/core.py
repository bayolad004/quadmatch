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


# Names that can be used instead of numbers
_FREQ_NAMES = {
    "annual": "annual", "yearly": "annual", "year": "annual", "a": "annual", "y": "annual",
    "quarterly": "quarterly", "quarter": "quarterly", "q": "quarterly",
    "monthly": "monthly", "month": "monthly", "m": "monthly",
    "weekly": "weekly", "week": "weekly", "w": "weekly",
}
_K_NAMES = {4: "quarterly", 12: "monthly", 52: "weekly"}
_PERIOD_CODE = {"annual": "Y", "quarterly": "Q", "monthly": "M"}
# fixed number of high-frequency points inside one low-frequency period
_FIXED_K = {("annual", "quarterly"): 4, ("annual", "monthly"): 12, ("quarterly", "monthly"): 3}
# weekly is different: a period has 52/53 (year), 13/14 (quarter) or 4/5 (month) Sundays
_WEEKLY_FROM = ("annual", "quarterly", "monthly")


def _clean_freq(name, what):
    key = str(name).strip().lower()
    if key not in _FREQ_NAMES:
        raise ValueError(
            f"{what}='{name}' is not known. Use 'annual', 'quarterly', 'monthly' or 'weekly'."
        )
    return _FREQ_NAMES[key]


_DAYS = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]


def _clean_weekday(name):
    key = str(name).strip().upper()[:3]
    if key not in _DAYS:
        raise ValueError(f"weekday='{name}' is not known. Use for example 'MON', 'WED' or 'SUN'.")
    return key


def _low_periods(values, low_freq, n):
    """Turn the date column into a PeriodIndex and check it has no gaps."""
    code = _PERIOD_CODE[low_freq]
    try:
        if low_freq == "annual" and np.issubdtype(np.asarray(values).dtype, np.number):
            low = pd.PeriodIndex([str(int(v)) for v in values], freq=code)
        else:
            low = pd.PeriodIndex(values, freq=code)
    except Exception as err:
        raise ValueError(
            f"Could not read the dates as {low_freq} data. For quarterly use dates like "
            f"'2000Q1' or 2000-03-31; for monthly use '2000-01' or 2000-01-31; "
            f"for annual use years like 2000. ({err})"
        )
    if n > 1 and not np.all(np.diff(low.asi8) == 1):
        raise ValueError("The dates must be in order, one after the other, with no gaps.")
    return low


def disaggregate(
    data: Union[pd.Series, pd.DataFrame],
    k: int = 4,
    method: Literal["average", "sum"] = "sum",
    date_col: str = None,
    from_freq: str = "annual",
    to_freq: str = None,
    weekday: str = None,
) -> pd.DataFrame:
    """
    Quadratic-match disaggregation.

    to_freq   : "quarterly", "monthly" or "weekly"  (use this instead of k)
    from_freq : "annual" (default), "quarterly" or "monthly"
    k         : old way, still works for annual data: 4, 12 or 52
    weekday   : only for weekly output. Day of the week used for the weekly dates,
                for example "WED" or "SUN". If not given, it is the weekday of the
                first day of your first period (this is what EViews does: if your
                data starts on 1 Jan 2020, a Wednesday, the weeks are Wednesdays).

    Possible conversions:
        annual    -> quarterly, monthly, weekly
        quarterly -> monthly, weekly
        monthly   -> weekly
    """
    df = data.copy() if isinstance(data, pd.DataFrame) else data.to_frame()

    if date_col is not None:
        years = df[date_col].values
        series_cols = [c for c in df.columns if c != date_col]
    else:
        years = df.index.values
        series_cols = df.columns.tolist()

    low_freq = _clean_freq(from_freq, "from_freq")

    # Old way: only k was given (annual data)
    if to_freq is None:
        if low_freq != "annual":
            raise ValueError("Please give to_freq, for example to_freq='monthly'.")
        if k in _K_NAMES:
            high_freq = _K_NAMES[k]
        else:
            high_freq = None   # any other k: plain numbers 0, 1, 2, ... as before
    else:
        high_freq = _clean_freq(to_freq, "to_freq")

    block_sizes = None
    n = len(years)

    if high_freq is None:
        k_use = k
        dates = np.arange(n * k_use)
    elif high_freq == "weekly":
        if low_freq not in _WEEKLY_FROM:
            raise ValueError("Weekly output needs annual, quarterly or monthly input.")
        low = _low_periods(years, low_freq, n)
        # real weeks: every chosen weekday that falls inside each period, as in EViews.
        # Default weekday = weekday of the first day of the first period (EViews workfile start).
        if weekday is None:
            wd = low[0].start_time.day_name()[:3].upper()
        else:
            wd = _clean_weekday(weekday)
        week_dates = [
            pd.date_range(p.start_time.normalize(), p.end_time.normalize(), freq=f"W-{wd}")
            for p in low
        ]
        block_sizes = [len(w) for w in week_dates]
        dates = week_dates[0].append(week_dates[1:]) if n > 1 else week_dates[0]
        k_use = 52 if low_freq == "annual" else (13 if low_freq == "quarterly" else 4)
    else:
        if (low_freq, high_freq) not in _FIXED_K:
            raise ValueError(
                f"Cannot go from {low_freq} to {high_freq}. Possible: annual to quarterly, "
                "monthly or weekly; quarterly to monthly or weekly; monthly to weekly."
            )
        k_use = _FIXED_K[(low_freq, high_freq)]
        low = _low_periods(years, low_freq, n)
        code = _PERIOD_CODE[high_freq]
        dates = pd.period_range(start=low[0].asfreq(code, "S"), periods=n * k_use, freq=code)

    result = pd.DataFrame(index=dates)

    for col in series_cols:
        if block_sizes is not None:
            result[col] = quadratic_match(df[col].values, k=k_use, method=method, block_sizes=block_sizes)
        else:
            result[col] = quadratic_match(df[col].values, k=k_use, method=method)

    return result
