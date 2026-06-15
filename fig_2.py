import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

# ---------------- USER CONFIG ----------------
# List of stations you want to plot
# Example:
#   For coastal stations:
#       stations = ["Kolkata", "Kochi", "Mumbai", "Chennai"]
#   For inland stations:
#       stations = ["Delhi", "Nagpur", "Bhopal", "Lucknow"]   # <-- replace with inland station names
stations = ["Kolkata", "Kochi", "Mumbai", "Chennai"]

# Base folder where inversion metrics CSVs are stored
base_path = r"C:\Users\study\OneDrive\Desktop\inversion_metrices"

# Time tag for the CSV file names
#   Use "12" for 12Z (Evening) data → filenames like "Delhi_12_inversion_metrics.csv"
#   Use "00" for 0Z (Morning) data → filenames like "Delhi_00_inversion_metrics.csv"
time_tag = "12"
# ----------------------------------------------------------

# Setup subplots: 2x2 grid (one for each station)
fig, axes = plt.subplots(2, 2, figsize=(14, 8), sharex=True, sharey=True)
axes = axes.flatten()

for i, station in enumerate(stations):
    ax = axes[i]

    # Build file path for each station (uses time_tag defined above)
    file_path = os.path.join(base_path, f"{station}_{time_tag}_inversion_metrics.csv")

    # Read data
    df = pd.read_csv(file_path)

    # Ensure has_inversion is boolean
    df["has_inversion"] = df["has_inversion"].astype(bool)

    # Extract month if not in CSV
    if "month" not in df.columns:
        df["month"] = df["file_name"].apply(
            lambda x: int(x.split("_")[2]) if isinstance(x, str) and len(x.split("_")) > 2 else None
        )

    # Group by month and calculate inversion frequency (%)
    monthly_stats = df.groupby("month")["has_inversion"].mean() * 100
    monthly_stats = monthly_stats.sort_index()

    # Bar plot (light gray)
    ax.bar(
        monthly_stats.index,
        monthly_stats.values,
        alpha=0.5,
        color="gray",
        label="Inversion Frequency (%)"
    )

    # Line plot overlay (black)
    ax.plot(
        monthly_stats.index,
        monthly_stats.values,
        marker="o",
        color="black",
        linewidth=2,
        label="Trend"
    )

    # Formatting
    ax.set_title(f"{station}", fontsize=12, fontweight="bold", color="black")
    ax.set_xticks(np.arange(1, 13))
    ax.grid(alpha=0.3, linestyle="--", color="lightgray")

    if i % 2 == 0:
        ax.set_ylabel("Inversion Frequency (%)")
    if i >= 2:
        ax.set_xlabel("Month")

# Main title (shows which time was selected)
fig.suptitle(f"{'Evening' if time_tag=='12' else 'Morning'} ({time_tag}Z) Monthly Inversion Frequency - Coastal Stations",
             fontsize=14, fontweight="bold", color="black")

# Adjust layout
plt.tight_layout(rect=[0, 0, 1, 0.95])

# Save and show
output_plot = rf"C:\Users\study\OneDrive\Desktop\Figures\Figure 2\Coastal_Stations_{time_tag}Z_monthly_inversion_frequency_black.png"
plt.savefig(output_plot, dpi=300)
plt.show()

print(f"Plot saved to: {output_plot}")
