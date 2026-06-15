import pandas as pd
import matplotlib.pyplot as plt
import os
from tqdm import tqdm   # <-- NEW

# ---- Paths ----
inv_path = r"C:\Users\study\OneDrive\Desktop\inversion_metrices\Chennai_0_inversion_metrics.csv"
data_folder = r"C:\Users\study\OneDrive\Desktop\csv_data\Chennai_00Z_csv_data"
save_path = r"C:\Users\study\OneDrive\Desktop\Figures\Figure 6\figure_6_Chennai_0_seasonal_yearly.png"

# ---- Helper: Map month to season ----
def get_season(month):
    if month in [12, 1, 2]:
        return "Winter"
    elif month in [3, 4, 5]:
        return "Pre-monsoon"
    elif month in [6, 7, 8, 9]:
        return "Monsoon"
    else:
        return "Post-monsoon"

season_order = ["Winter", "Pre-monsoon", "Monsoon", "Post-monsoon"]
season_colors = {
    "Winter": "blue",
    "Pre-monsoon": "red",
    "Monsoon": "green",
    "Post-monsoon": "orange"
}
markers = {"Winter": "o", "Pre-monsoon": "s", "Monsoon": "^", "Post-monsoon": "D"}

# ---- 1. Inversion metrics seasonal frequency ----
inv_df = pd.read_csv(inv_path)
inv_df["season"] = inv_df["month"].apply(get_season)
inv_df["year"] = inv_df["year"].astype(int)
inv_grouped = inv_df.groupby(["year", "season"])["has_inversion"].apply(lambda x: (x == True).mean() * 100).reset_index()

# ---- 2. Radiosonde RH seasonal mean ----
rh_records = []
files = [f for f in os.listdir(data_folder) if f.endswith(".csv")]

# Wrap the loop with tqdm for progress bar
for file in tqdm(files, desc="Processing radiosonde CSVs"):
    fpath = os.path.join(data_folder, file)
    try:
        df = pd.read_csv(fpath, nrows=5)
    except Exception:
        continue

    parts = file.split("_")
    if len(parts) < 5:
        continue
    year, month = int(parts[1]), int(parts[2])
    season = get_season(month)

    if "RELH" in df.columns:
        df["RELH"] = pd.to_numeric(df["RELH"], errors="coerce")
        rh = df["RELH"].dropna()
        if not rh.empty:
            rh_records.append({"year": year, "season": season, "RH": rh.iloc[0]})

rh_df = pd.DataFrame(rh_records)
rh_grouped = rh_df.groupby(["year", "season"])["RH"].mean().reset_index()

# ---- 3. Merge ----
combined = pd.merge(inv_grouped, rh_grouped, on=["year", "season"], how="inner")
combined = combined.sort_values(["year", "season"])

print("\nSeasonal means per year (first 10 rows):")
print(combined.head(10))

# ---- 4. Plot ----
plt.figure(figsize=(14, 6))

ax = plt.gca()
ax2 = ax.twinx()

for season in season_order:
    subset = combined[combined["season"] == season]
    ax.plot(subset["year"], subset["has_inversion"], label=f"{season} Inversion",
            color=season_colors[season], marker=markers[season], linestyle="-")
    ax2.plot(subset["year"], subset["RH"], label=f"{season} RH",
             color=season_colors[season], marker=markers[season], linestyle="--", alpha=0.7)

ax.set_xlabel("Year")
ax.set_ylabel("Inversion Frequency (%)")
ax2.set_ylabel("Near-surface RH (%)")
plt.title("Chennai Morning (00Z): Seasonal Mean Inversion Frequency and RH by Year")

# Legends (combine)
lines, labels = ax.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax.legend(lines + lines2, labels + labels2, loc="upper left", ncol=2)

plt.tight_layout()
plt.savefig(save_path, dpi=300)
plt.show()

print(f"\nFigure saved to: {save_path}")
