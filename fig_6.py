"""
Final script: 2x2 black-and-white subplots for coastal stations (Kolkata, Kochi, Mumbai, Chennai).
- Solid black lines + markers = Inversion frequency (left axis)
- Dashed gray lines + markers = Near-surface RH (right axis)
- Data for each season is REINDEXED to the global years list and LINEARLY INTERPOLATED
  so the lines appear continuous (no gaps or zero-spikes).
- Progress bars: outer (stations) and inner (reading radiosonde files).
- Change `time_tag = "12"` -> `"00"` for 0Z files.
- Replace `stations` list to plot inland stations instead.

Update the three top path variables to match your environment.
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator
from tqdm import tqdm

# ---------------- USER CONFIG - EDIT THESE ----------------
base_inv_folder = r"C:\Users\study\OneDrive\Desktop\inversion_metrices"
base_data_folder = r"C:\Users\study\OneDrive\Desktop\csv_data"
out_path = r"C:\Users\study\OneDrive\Desktop\Figures\Figure 6\figure6_inland_0_.png"

# Set to "12" for 12Z files, "00" for 0Z files.
time_tag = "0"


# Four stations for the 2x2 grid (replace with inland station names if desired)
stations = ["Kolkata", "Kochi", "Mumbai", "Chennai"]
# ---------------------------------------------------------

# Filename / folder templates (adjust if your file naming differs)
inv_filename_template = "{station}_{time}_inversion_metrics.csv"
data_folder_templates = [
    "{station}_{time}Z_csv_data",
    "{station}_{time}_csv_data",
    "{station}_{time}Z_csv",
    "{station}_{time}_csv"
]

season_order = ["Winter", "Pre-monsoon", "Monsoon", "Post-monsoon"]
# Distinct BW markers & styles for seasons
season_markers = {"Winter": "o", "Pre-monsoon": "s", "Monsoon": "^", "Post-monsoon": "D"}
season_styles = {"Winter": "-", "Pre-monsoon": "--", "Monsoon": "-.", "Post-monsoon": ":"}

# ---------------- Helper functions ----------------
def get_season(month):
    if month in [12, 1, 2]:
        return "Winter"
    if month in [3, 4, 5]:
        return "Pre-monsoon"
    if month in [6, 7, 8, 9]:
        return "Monsoon"
    return "Post-monsoon"

def find_data_folder(station, time_tag):
    """Try common folder patterns under base_data_folder, fallback to station folder."""
    for t in data_folder_templates:
        cand = os.path.join(base_data_folder, t.format(station=station, time=time_tag))
        if os.path.isdir(cand):
            return cand
    alt = os.path.join(base_data_folder, station)
    if os.path.isdir(alt):
        return alt
    return None

def load_seasonal_inversion(inv_path):
    """
    Load inversion CSV and compute seasonal mean inversion frequency (%) per year.
    Expected columns: 'year', 'month', 'has_inversion'
    Returns: DataFrame with columns ['year','season','inversion_pct'] (may be empty).
    """
    if not os.path.exists(inv_path):
        # missing file -> return empty DF
        return pd.DataFrame(columns=["year","season","inversion_pct"])
    df = pd.read_csv(inv_path)
    if not {"year","month","has_inversion"}.issubset(df.columns):
        return pd.DataFrame(columns=["year","season","inversion_pct"])
    df = df.copy()
    df["year"] = df["year"].astype(int)
    df["season"] = df["month"].apply(get_season)
    grouped = (
        df.groupby(["year","season"])["has_inversion"]
          .apply(lambda x: (x == True).mean() * 100)
          .reset_index()
          .rename(columns={"has_inversion": "inversion_pct"})
    )
    return grouped

def load_seasonal_rh(data_folder):
    """
    Scan CSVs in data_folder, parse year & month from filename (common patterns),
    extract first valid RELH from each file, compute seasonal mean RH per year.
    Returns DataFrame with columns ['year','season','RH'] (may be empty).
    """
    if data_folder is None or not os.path.isdir(data_folder):
        return pd.DataFrame(columns=["year","season","RH"])
    records = []
    files = [f for f in os.listdir(data_folder) if f.lower().endswith(".csv")]
    # inner progress bar for files
    for f in tqdm(files, desc=f"Reading RH in {os.path.basename(data_folder)}", leave=False):
        p = os.path.join(data_folder, f)
        try:
            df = pd.read_csv(p, nrows=200)
        except Exception:
            continue
        # parse year & month from filename parts (robust attempts)
        parts = os.path.splitext(f)[0].split("_")
        year = None; month = None
        for part in parts:
            if len(part) == 4 and part.isdigit():
                year = int(part)
            if len(part) == 2 and part.isdigit():
                month = int(part)
        if year is None or month is None:
            try:
                year = int(parts[1]); month = int(parts[2])
            except Exception:
                continue
        if "RELH" in df.columns:
            df["RELH"] = pd.to_numeric(df["RELH"], errors="coerce")
            rh_vals = df["RELH"].dropna()
            if len(rh_vals) > 0:
                records.append({"year": year, "season": get_season(month), "RH": float(rh_vals.iloc[0])})
    if not records:
        return pd.DataFrame(columns=["year","season","RH"])
    rh_df = pd.DataFrame(records)
    grouped = rh_df.groupby(["year","season"])["RH"].mean().reset_index()
    return grouped

# ---------------- Collect data for all stations with progress bar ----------------
all_station_data = {}
years_all = set()

print("\nCollecting station data:")
for station in tqdm(stations, desc="Stations"):
    inv_path = os.path.join(base_inv_folder, inv_filename_template.format(station=station, time=time_tag))
    inv_df = load_seasonal_inversion(inv_path)
    rh_df = load_seasonal_rh(find_data_folder(station, time_tag))

    # outer merge keeps seasons/years present in either dataset
    merged = pd.merge(inv_df, rh_df, on=["year","season"], how="outer")
    # normalize column names (may contain NaNs)
    if "inversion_pct" not in merged.columns:
        merged["inversion_pct"] = np.nan
    if "RH" not in merged.columns:
        merged["RH"] = np.nan

    all_station_data[station] = merged
    years_all.update(merged["year"].dropna().astype(int).unique())

# Ensure we have a sorted list of years to use for reindex/interpolation
if len(years_all) == 0:
    raise SystemExit("No year data found for any station. Check file paths & CSV columns.")
years = sorted(years_all)

# ---------------- Plotting (2x2, black & white, interpolated) ----------------
plt.style.use("default")
fig, axes = plt.subplots(2, 2, figsize=(16, 11), sharex=True, sharey=True)
axes = axes.flatten()

for ax, station in zip(axes, stations):
    df = all_station_data.get(station, pd.DataFrame(columns=["year","season","inversion_pct","RH"]))
    ax2 = ax.twinx()
    ax.set_title(station, fontsize=14, fontweight="bold")

    # For each season: reindex to full years and interpolate to create continuous lines
    for season in season_order:
        sub = df[df["season"] == season].copy()
        if sub.empty:
            # Nothing to plot for this season at this station
            continue

        # set index to 'year' and reindex to include all years in the global range
        sub = sub.set_index("year").reindex(years)

        # Ensure columns exist
        if "inversion_pct" not in sub.columns:
            sub["inversion_pct"] = np.nan
        if "RH" not in sub.columns:
            sub["RH"] = np.nan

        # Convert to numeric and interpolate linearly; limit_direction='both' fills ends
        sub["inversion_pct"] = pd.to_numeric(sub["inversion_pct"], errors="coerce").interpolate(method="linear", limit_direction="both")
        sub["RH"] = pd.to_numeric(sub["RH"], errors="coerce").interpolate(method="linear", limit_direction="both")

        years_plot = np.array(years)

        # plot inversion: solid black line with marker
        ax.plot(years_plot, sub["inversion_pct"].values,
                linestyle=season_styles[season],
                marker=season_markers[season],
                color="black",
                linewidth=1.6,
                markersize=5,
                label=f"{season} Inversion")

        # plot RH: dashed gray line with same marker
        ax2.plot(years_plot, sub["RH"].values,
                 linestyle=season_styles[season],
                 marker=season_markers[season],
                 color="gray",
                 linewidth=1.2,
                 markersize=4,
                 alpha=0.7,
                 label=f"{season} RH")

    # Formatting axes
    ax.set_xticks(years)
    ax.xaxis.set_major_locator(FixedLocator(years))
    ax.set_xticklabels([str(y)[-2:] for y in years], fontsize=9)
    ax.set_xlabel("Year")

    # Force both y-axes to 0-100 with equal ticks to keep spacing identical visually
    ax.set_ylim(0, 100)
    ax2.set_ylim(0, 100)
    y_ticks = np.arange(0, 101, 20)
    ax.set_yticks(y_ticks)
    ax2.set_yticks(y_ticks)
    ax.set_ylabel("Inversion (%)", fontsize=10)
    ax2.set_ylabel("RH (%)", fontsize=10)

    ax.grid(True, which="both", axis="y", linestyle=":", alpha=0.6)

# Shared legend (compact) — take handles from first axis that has plotted items
# Build a unique-ordered legend by label
legend_handles = []
legend_labels = []
for ax0 in axes:
    h, l = ax0.get_legend_handles_labels()
    for hh, ll in zip(h, l):
        if ll not in legend_labels:
            legend_handles.append(hh)
            legend_labels.append(ll)

if legend_handles:
    fig.legend(legend_handles, legend_labels, ncol=4, loc="upper center", fontsize=9)

plt.suptitle(f"Coastal Stations ({time_tag}Z): Seasonal Mean Inversion & RH (interpolated)", fontsize=15, y=0.96)
plt.tight_layout(rect=[0, 0, 1, 0.93])

# ensure output directory exists
out_dir = os.path.dirname(out_path)
if out_dir and not os.path.isdir(out_dir):
    os.makedirs(out_dir, exist_ok=True)

plt.savefig(out_path, dpi=300)
plt.show()

print("\nSaved figure to:", out_path)
