# quadmatch

Quadratic-match temporal disaggregation in Python. It turns low-frequency data (annual) into higher-frequency data (quarterly, monthly or weekly), using the same method as EViews "Quadratic-match average / sum".

## Installation

Install directly from GitHub:

```
python -m pip install https://github.com/bayolad004/quadmatch/archive/refs/heads/main.zip
```

If you have Git installed, you can also use:

```
python -m pip install git+https://github.com/bayolad004/quadmatch.git
```

To update to the newest version later (this does not touch your other packages):

```
python -m pip install --upgrade --no-deps https://github.com/bayolad004/quadmatch/archive/refs/heads/main.zip
```

Requirements: Python 3.8 or higher, numpy, pandas and openpyxl (they are installed automatically).

## Usage

```python
import pandas as pd
from quadmatch import disaggregate

# your data needs a "year" column and one column for each series
data = pd.read_excel("my_data.xlsx")

quarterly = disaggregate(data, k=4,  method="sum", date_col="year")   # annual to quarterly
monthly   = disaggregate(data, k=12, method="sum", date_col="year")   # annual to monthly
weekly    = disaggregate(data, k=52, method="sum", date_col="year")   # annual to weekly
```

For a single series, you can use `quadratic_match`:

```python
from quadmatch import quadratic_match

y_quarterly = quadratic_match(data["fdi"].values, k=4, method="sum")
```

## Options

| Option | Value | Meaning |
|---|---|---|
| `k` | `4` | Annual to quarterly |
| `k` | `12` | Annual to monthly |
| `k` | `52` | Annual to weekly (52 or 53 weeks per year, as in EViews) |
| `method` | `"sum"` | The high-frequency values add up to the low-frequency value (use for flows) |
| `method` | `"average"` | The high-frequency values average to the low-frequency value (use for rates or index levels) |

Notes:
- `date_col` is the name of your year column. The first row must be the first year, and the years must follow each other with no gaps.
- You need at least 3 observations.
- Weekly dates are the Sundays of each year.
