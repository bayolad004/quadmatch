# quadmatch

**Quadratic-match temporal disaggregation in Python.**

`quadmatch` converts low-frequency data (annual) into higher-frequency observations (quarterly, monthly, or weekly) using the same method as EViews **Quadratic-match Average** and **Quadratic-match Sum**.

## Installation

Install directly from GitHub using pip:

```bash
python -m pip install https://github.com/bayolad004/quadmatch/archive/refs/heads/main.zip
```

Alternatively, if Git is installed on your system:

```bash
python -m pip install git+https://github.com/bayolad004/quadmatch.git
```

To update to the latest version later, run:

```bash
python -m pip install --upgrade --no-deps https://github.com/bayolad004/quadmatch/archive/refs/heads/main.zip
```

This updates `quadmatch` without upgrading or reinstalling its other dependencies.

**Requirements:** Python 3.8 or higher, NumPy, pandas, and openpyxl. Dependencies are installed automatically.

## Usage

Import the package and load your dataset. Your data must contain a `year` column and one column for each series to be disaggregated.

```python
import pandas as pd
from quadmatch import disaggregate

# Load your annual data
data = pd.read_excel("my_data.xlsx")

# Annual to quarterly
quarterly = disaggregate(data, k=4, method="sum", date_col="year")

# Annual to monthly
monthly = disaggregate(data, k=12, method="sum", date_col="year")

# Annual to weekly
weekly = disaggregate(data, k=52, method="sum", date_col="year")

# Save the resulting datasets to Excel
quarterly.to_excel("final_quarterly.xlsx", index=False)
monthly.to_excel("final_monthly.xlsx", index=False)
weekly.to_excel("final_weekly.xlsx", index=False)
```

For a single series, use `quadratic_match` directly:

```python
from quadmatch import quadratic_match

# Convert annual FDI data into quarterly observations
y_quarterly = quadratic_match(
    data["fdi"].values,
    k=4,
    method="sum"
)
```

## Options

| Option | Value | Meaning |
|---|---|---|
| `k` | `4` | Annual to quarterly |
| `k` | `12` | Annual to monthly |
| `k` | `52` | Annual to weekly (52 or 53 weeks per year, as in EViews) |
| `method` | `"sum"` | High-frequency values add up to the corresponding low-frequency value. Use for flow variables. |
| `method` | `"average"` | High-frequency values average to the corresponding low-frequency value. Use for rates or index levels. |

**Data requirements and notes:**

- `date_col` specifies the name of the column containing the annual observations. Its default usage in the examples is `"year"`.
- The first row must correspond to the first year, and subsequent years must follow consecutively without gaps.
- At least three low-frequency observations are required.
- Use `method="sum"` for flow variables such as investment, exports, expenditure, and financial flows.
- Use `method="average"` for rates, ratios, and index levels such as inflation rates, interest rates, and price indices.
- Select the disaggregation method according to the measurement properties of the variable.

## Citation

If you use `quadmatch` in your research or academic work, please cite the software as follows:

```bibtex
@software{muili2026quadmatch,
  author  = {Muili, Hamid Adebayo},
  title   = {quadmatch: Quadratic-Match Temporal Disaggregation in Python},
  year    = {2026},
  url     = {https://github.com/bayolad004/quadmatch}
}
```

Please also cite the original methodological reference underlying quadratic-match temporal disaggregation when using the package. The implementation is designed to reproduce the quadratic-match average and sum procedures available in EViews.

## Related software

- **EViews:** Provides quadratic-match temporal disaggregation through its Quadratic-match Average and Quadratic-match Sum procedures.
- **Python:** `quadmatch` provides a Python implementation of quadratic-match temporal disaggregation for annual-to-higher-frequency data conversion.

## Author and licence

**Hamid Adebayo Muili** · [GitHub](https://github.com/bayolad004)

MIT Licence © 2026 Hamid Adebayo Muili.
