import pandas as pd
from quadmatch import disaggregate

data = pd.read_excel(r"C:/User/mydata.xlsx")   # needs a "year" column

# Annual to quarterly (4 per year)
quarterly = disaggregate(data, k=4, method="sum", date_col="year")
print(quarterly[["x1", "x2", "x3", "x4"]].head(20))
quarterly.to_excel(r"C:/Users/final_quarterly_rev.xlsx")
print("Saved -> final_quarterly_rev.xlsx")

# Annual to monthly (12 per year)
monthly = disaggregate(data, k=12, method="sum", date_col="year")
print(monthly[["x1", "x2", "x3", "x4"]].head(20))
monthly.to_excel(r"C:/Users/final_monthly_rev.xlsx")
print("Saved -> final_monthly_rev.xlsx")

# Annual to weekly (52 or 53 per year, as in EViews)
weekly = disaggregate(data, k=52, method="sum", date_col="year")
print(weekly[["x1", "x2", "x3", "x4"]].head(20))
weekly.to_excel(r"C:/Users/final_weekly_rev.xlsx")
print("Saved -> final_weekly_rev.xlsx")
