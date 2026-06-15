"""
2x2 Scatterplots: Inversion Base Height vs PBL Height (Black & White)
 - Coastal stations: Kolkata, Kochi, Mumbai, Chennai
 - Each subplot = 1 station
 - Seasons distinguished by marker shapes (all black/white, no colors)
 - Morning = "0" (0Z), Evening = "12" (12Z)
"""

import os
import pandas as pd
import matplotlib.pyplot as plt

# ---------------- USER CONFIG ----------------
stations = ["Nagpur", "Jodhpur", "delhi", "Bangalore"]   # coastal
base_inv = r"C:\Users\study\OneDrive\Desktop\inversion_metrices"
base_pbl = r"C:\Users\study\OneDrive\Desktop\boundary_layer_metrices"

time_tag = "0"   # "0" for morning, "12" for evening

output_plot = fr"C:\Users\study\OneDrive\Desktop\Figures\Figure 5\figure_5_inland_{time_tag}Z_bw.png"
# ----------------------------------------------------------

def get_season(month):
    if month in [12, 1, 2]:
        return "Winter"
    elif month in [3, 4, 5]:
        return "Pre-monsoon"
    elif month in [6, 7, 8, 9]:
        return "Monsoon"
    else:
        return "Post-monsoon"

# Marker styles for each season (black & white only)
season_markers = {
    "Winter": "o",        # circle
    "Pre-monsoon": "s",   # square
    "Monsoon": "^",       # triangle
    "Post-monsoon": "D"   # diamond
}

# ---------------- PLOTTING ----------------
fig, axes = plt.subplots(2, 2, figsize=(14, 10), sharex=True, sharey=True)
axes = axes.flatten()

for i, station in enumerate(stations):
    ax = axes[i]

    inv_path = os.path.join(base_inv, f"{station}_{time_tag}_inversion_metrics.csv")
    pbl_path = os.path.join(base_pbl, f"{station}_{time_tag}_boundary_metrics.csv")

    if not os.path.exists(inv_path) or not os.path.exists(pbl_path):
        ax.text(0.5, 0.5, f"Missing data:\n{station}", ha="center", va="center", fontsize=10)
        ax.set_title(station, fontsize=12, fontweight="bold")
        ax.axis("off")
        continue

    inv_df = pd.read_csv(inv_path)
    pbl_df = pd.read_csv(pbl_path)

    # Merge on file_name
    df = pd.merge(
        inv_df[["file_name", "year", "month", "day", "inv_base_m"]],
        pbl_df[["file_name", "PBL_height_m"]],
        on="file_name", how="inner"
    )

    df = df.dropna(subset=["inv_base_m", "PBL_height_m"])
    df["season"] = df["month"].apply(get_season)

    # Scatter plot by season (black markers with shapes)
    for season, marker in season_markers.items():
        sub = df[df["season"] == season]
        ax.scatter(
            sub["inv_base_m"], sub["PBL_height_m"],
            label=season, marker=marker, color="black", alpha=0.7, edgecolor="k"
        )

    ax.set_title(station, fontsize=12, fontweight="bold")
    ax.set_xlabel("Inversion Base Height (m)")
    if i % 2 == 0:
        ax.set_ylabel("PBL Height (m)")
    ax.grid(alpha=0.3, linestyle=":")

# Shared legend
handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, ncol=4, loc="upper center", fontsize=9)

# Main title
fig.suptitle(
    f"Inland Stations {'Morning' if time_tag=='0' else 'Evening'} ({time_tag}Z)\n"
    "Inversion Base Height vs PBL Height (Black & White)",
    fontsize=15, fontweight="bold", y=0.97
)

plt.tight_layout(rect=[0, 0, 1, 0.93])

# Save
out_dir = os.path.dirname(output_plot)
if out_dir and not os.path.isdir(out_dir):
    os.makedirs(out_dir, exist_ok=True)

plt.savefig(output_plot, dpi=300)
plt.show()

print(f"Figure saved to {output_plot}")

# ---------------- INSTRUCTIONS ----------------
# To change time:
#   time_tag = "0"   # for morning (0Z)
#   time_tag = "12"  # for evening (12Z)
#
# To switch to inland stations:
#   replace stations list with e.g. ["Delhi", "Nagpur", "Bhopal", "Lucknow"]
#   (make sure matching inversion + PBL CSVs exist in base_inv and base_pbl).
