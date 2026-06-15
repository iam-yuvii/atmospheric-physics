# probability_inversion_pbl_multi.py
"""
Plots probability of inversion occurrence vs PBL height bins
for multiple stations (2x2 layout, e.g., coastal or inland).
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from tqdm import tqdm

# ---------------- USER CONFIG ----------------
boundary_root = r"C:\Users\study\OneDrive\Desktop\boundary_layer_metrices"
inversion_root = r"C:\Users\study\OneDrive\Desktop\inversion_metrices"

# Coastal example (change to inland easily)
stations = ["Bangalore", "delhi", "Jodhpur", "Nagpur"]
time_label = "0"  # "0" for 00 UTC, "12" for 12 UTC

bin_width = 200  # meters for PBL binning

output_folder = r"C:\Users\study\OneDrive\Desktop\Figures\PBL inversion"
output_fname = f"pbl_inversion_{'_'.join(stations)}_{time_label}.png"
output_path = os.path.join(output_folder, output_fname)
# ------------------------------------------------

os.makedirs(output_folder, exist_ok=True)

def prepare_station_pbl_df(station, time_label, bin_width=200):
    """Prepare probability of inversion occurrence by PBL bins for one station."""
    # File paths
    pbl_file = os.path.join(boundary_root, f"{station}_{time_label}_boundary_metrics.csv")
    inv_file = os.path.join(inversion_root, f"{station}_{time_label}_inversion_metrics.csv")

    if not os.path.exists(pbl_file):
        raise FileNotFoundError(f"PBL file not found: {pbl_file}")
    if not os.path.exists(inv_file):
        raise FileNotFoundError(f"Inversion file not found: {inv_file}")

    # Load
    df_pbl = pd.read_csv(pbl_file)
    df_inv = pd.read_csv(inv_file)

    # Merge on file_name
    df = pd.merge(df_pbl, df_inv[['file_name','has_inversion']], on='file_name', how='inner')

    if df.empty:
        return pd.DataFrame(columns=['PBL_bin','probability','station'])

    # Define bins
    max_pbl = int(np.nanmax(df['PBL_height_m']))
    bins = np.arange(0, max_pbl + bin_width, bin_width)
    labels = [f"{bins[i]}–{bins[i+1]}" for i in range(len(bins)-1)]
    df['PBL_bin'] = pd.cut(df['PBL_height_m'], bins=bins, labels=labels, include_lowest=True)

    # Group and compute probability
    prob_df = df.groupby('PBL_bin').agg(
        total=('has_inversion','count'),
        inversions=('has_inversion','sum')
    ).reset_index()
    prob_df['probability'] = prob_df['inversions'] / prob_df['total']
    prob_df['station'] = station

    return prob_df

# ---------------- PLOTTING ----------------
sns.set_style("whitegrid")
fig, axes = plt.subplots(2, 2, figsize=(15, 10))
axes = axes.flatten()

for i, station in enumerate(tqdm(stations, desc="Stations")):
    ax = axes[i]
    try:
        prob_df = prepare_station_pbl_df(station, time_label, bin_width)
    except FileNotFoundError as e:
        ax.text(0.5, 0.5, str(e), ha='center', va='center', fontsize=10)
        ax.set_axis_off()
        continue

    if prob_df.empty:
        ax.text(0.5, 0.5, f"No valid data for {station}", ha='center', va='center', fontsize=11)
        ax.set_axis_off()
        continue

    # Bar plot (BW style)
    sns.barplot(x='PBL_bin', y='probability', data=prob_df,
                color='gray', edgecolor='black', ax=ax)

    ax.set_title(f"{station} — {time_label} UTC", fontsize=12)
    ax.set_xlabel("PBL Height Bin (m)")
    ax.set_ylabel("Probability of Inversion")
    ax.set_ylim(0, 1)
    ax.set_xticklabels(ax.get_xticklabels(), rotation=45)

    # Annotate bars with probability
    for j, row in prob_df.iterrows():
        if not np.isnan(row['probability']):
            ax.text(j, row['probability'] + 0.02,
                    f"{row['probability']:.2f}",
                    ha='center', va='bottom', fontsize=8)

# Hide extra subplots if fewer than 4 stations
for k in range(len(stations), 4):
    axes[k].set_axis_off()

plt.suptitle(f"Probability of Inversion Occurrence by PBL Height Bins\nStations: {', '.join(stations)} ({time_label} UTC)",
             fontsize=15)
plt.tight_layout(rect=[0, 0.03, 1, 0.95])

# Save figure
plt.savefig(output_path, dpi=300, bbox_inches='tight')
plt.show()

print("Saved figure to:", output_path)
