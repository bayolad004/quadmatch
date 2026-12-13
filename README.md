# quadmatch

[![PyPI version](https://img.shields.io/pypi/v/quadmatch.svg)](https://pypi.org/project/quadmatch/)
[![Python versions](https://img.shields.io/pypi/pyversions/quadmatch.svg)](https://pypi.org/project/quadmatch/)
[![License](https://img.shields.io/pypi/l/quadmatch.svg)](https://github.com/bayolad004/quadmatch/blob/main/LICENSE)
[![Downloads](https://img.shields.io/pypi/dm/quadmatch.svg)](https://pypi.org/project/quadmatch/)


Quadratic-match temporal disaggregation in Python. It converts low-frequency data (annual, quarterly or monthly) into higher-frequency data (quarterly, monthly or weekly) using quadratic-match interpolation.

## Installation

Install from PyPI:

```bash
python -m pip install quadmatch
```

To install the latest development version directly from GitHub (no Git required):

```bash
python -m pip install https://github.com/bayolad004/quadmatch/archive/refs/heads/main.zip
```

To upgrade an existing installation:

```bash
python -m pip install --upgrade quadmatch
```

**Requirements:** Python 3.8 or higher. Dependencies include NumPy, pandas and openpyxl, which are installed automatically.

## Usage

### 1. Annual data to higher frequencies

For annual data, specify the target frequency using `to_freq`:

```python
import pandas as pd
from quadmatch import disaggregate

# Your data needs a "year" column and one column for each series
data = pd.read_excel("my_data.xlsx")

quarterly = disaggregate(data, to_freq="quarterly", method="sum", date_col="year")
monthly   = disaggregate(data, to_freq="monthly",   method="sum", date_col="year")
weekly    = disaggregate(data, to_freq="weekly",    method="sum", date_col="year")
```

### 2. Quarterly or monthly data to higher frequencies

For data that are already quarterly or monthly, specify the original frequency using `from_freq`:

```python
# Your date column can contain "2000Q1" or actual dates such as 2000-03-31
qdata = pd.read_excel("my_quarterly_data.xlsx")

monthly = disaggregate(qdata, from_freq="quarterly", to_freq="monthly", date_col="date")
weekly  = disaggregate(qdata, from_freq="quarterly", to_freq="weekly",  date_col="date")

# Your date column can contain "2000-01" or actual dates such as 2000-01-31
mdata = pd.read_excel("my_monthly_data.xlsx")

weekly = disaggregate(mdata, from_freq="monthly", to_freq="weekly", date_col="date")
```

### 3. Single-series disaggregation

For a single numerical series, use `quadratic_match` directly:

```python
from quadmatch import quadratic_match

y_quarterly = quadratic_match(data["fdi"].values, k=4, method="sum")
```

The `k` argument specifies the number of higher-frequency observations generated per lower-frequency observation. For annual data, `k=4` produces quarterly data, `k=12` produces monthly data, and `k=52` produces weekly data.

## Options

### Supported frequency conversions

| Original frequency (`from_freq`) | Target frequency (`to_freq`) |
|---|---|
| `"annual"` (default) | `"quarterly"` |
| `"annual"` | `"monthly"` |
| `"annual"` | `"weekly"` |
| `"quarterly"` | `"monthly"` |
| `"quarterly"` | `"weekly"` |
| `"monthly"` | `"weekly"` |

### Aggregation methods

| Method | Description | Typical application |
|---|---|---|
| `"sum"` | Higher-frequency values sum to the corresponding lower-frequency value. | Flow variables, such as expenditure and investment. |
| `"average"` | Higher-frequency values average to the corresponding lower-frequency value. | Rates, ratios and index levels. |

## Additional Notes

- `date_col` specifies the name of the date column. For annual data, this is typically the year column.
- The first row must represent the first observation in the series.
- Observations must be consecutive, with no missing periods.
- At least three observations are required.
- Weekly dates represent a consistent weekday within each period. The number of weeks varies across periods.
- By default, the weekday is determined by the weekday of the first day of the initial period. You can specify a different weekday using the `weekday` argument.

For example, to generate weekly observations dated on Sundays:

```python
weekly = disaggregate(
    data,
    to_freq="weekly",
    method="sum",
    date_col="year",
    weekday="SUN"
)
```

## License

This project is distributed under the MIT License.

## Author

**Muili Hamid Adebayo**

GitHub: [bayolad004](https://github.com/bayolad004)

## Issues and Contributions

Bug reports, suggestions and contributions are welcome through the project's GitHub repository.
