import pandas as pd
from quadmatch import disaggregate

# ---------- Annual data ----------
data = pd.read_excel(r"C:/Users/yourname/mydata.xlsx")  # needs a "year" column

# Annual to quarterly
quarterly = disaggregate(data, to_freq="quarterly", method="sum", date_col="year")
print(quarterly.head(20))
quarterly.to_excel(r"C:/Users/yourname/final_quarterly.xlsx", index=False)

# Annual to monthly
monthly = disaggregate(data, to_freq="monthly", method="sum", date_col="year")
monthly.to_excel(r"C:/Users/yourname/final_monthly.xlsx", index=False)

# Annual to weekly
weekly = disaggregate(data, to_freq="weekly", method="sum", date_col="year")
weekly.to_excel(r"C:/Users/yourname/final_weekly.xlsx", index=False)

# ---------- Quarterly data ----------
qdata = pd.read_excel(r"C:/Users/yourname/myquarterly.xlsx")  # date column, e.g. 2000Q1

# Quarterly to monthly
q_to_m = disaggregate(
    qdata,
    from_freq="quarterly",
    to_freq="monthly",
    method="sum",
    date_col="date"
)

# Quarterly to weekly
q_to_w = disaggregate(
    qdata,
    from_freq="quarterly",
    to_freq="weekly",
    method="sum",
    date_col="date"
)

# ---------- Monthly data ----------
mdata = pd.read_excel(r"C:/Users/yourname/mymonthly.xlsx")  # date column, e.g. 2000-01

# Monthly to weekly
m_to_w = disaggregate(
    mdata,
    from_freq="monthly",
    to_freq="weekly",
    method="sum",
    date_col="date"
)
