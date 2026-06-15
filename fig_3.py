"""
2x2 Annual Mean Inversion Frequency Plots (Coastal Stations, Black & White)
 - Each subplot: annual mean inversion frequency (%) + regression line + 95% CI
 - Coastal stations fixed: Kolkata, Kochi, Mumbai, Chennai
 - Output is fully black-and-white (solid black line, dashed gray trend, shaded CI)
 - Change time_tag = "12" (evening) or "00" (morning)
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.api as sm

# ---------------- USER CONFIG ----------------
stations = ["Kolkata", "Kochi", "Mumbai", "Chennai"]   # coastal stations
base_path = r"C:\Users\study\OneDrive\Desktop\inversion_metrices"

time_tag = "12"   # "12" for evening (12Z), "0" for morning (0Z)

output_plot = fr"C:\Users\study\OneDrive\Desktop\Figures\Figure 3\figure_3_coastal_{time_tag}Z_bw.png"
# ----------------------------------------------------------

def load_and_process(file_path):
    """Load CSV, extract year, compute annual inversion frequency (%)"""
    df = pd.read_csv(file_path)
    if "has_inversion" not in df.columns:
        raise KeyError(f"No 'has_inversion' column in {file_path}")
    df["has_inversion"] = df["has_inversion"].astype(bool)

    # If no year column, parse from file_name
    if "year" not in df.columns:
        if "file_name" in df.columns:
            df["year"] = df["file_name"].apply(
                lambda x: int(x.split("_")[1]) if isinstance(x, str) and len(x.split("_")) > 1 else None
            )
        else:
            raise KeyError(f"No 'year' or 'file_name' column in {file_path}")

    annual_stats = df.groupby("year")["has_inversion"].mean() * 100
    return annual_stats.sort_index()

# ---------------- PLOTTING ----------------
plt.style.use("default")
fig, axes = plt.subplots(2, 2, figsize=(14, 10), sharex=False, sharey=True)
axes = axes.flatten()

for i, station in enumerate(stations):
    ax = axes[i]
    file_path = os.path.join(base_path, f"{station}_{time_tag}_inversion_metrics.csv")

    if not os.path.exists(file_path):
        ax.text(0.5, 0.5, f"Missing file:\n{os.path.basename(file_path)}",
                ha="center", va="center", fontsize=10)
        ax.set_title(station, fontsize=12, fontweight="bold")
        ax.axis("off")
        continue

    # Load data
    annual_stats = load_and_process(file_path)
    years = annual_stats.index.values
    freq = annual_stats.values

    # Regression
    X = sm.add_constant(years)
    model = sm.OLS(freq, X).fit()
    pred = model.get_prediction(X)
    ci = pred.conf_int(alpha=0.05)
    trend = pred.predicted_mean
    slope = model.params[1]

    # Plot observed (black solid line + markers)
    ax.plot(years, freq, marker="o", linestyle="-", color="black",
            linewidth=1.5, label="Annual Mean")

    # Regression line (black dashed)
    ax.plot(years, trend, linestyle="--", color="black", linewidth=1.5,
            label=f"Trend (slope={slope:.2f}%/yr)")

    # Confidence interval (light gray fill)
    ax.fill_between(years, ci[:, 0], ci[:, 1], color="gray", alpha=0.3,
                    label="95% CI")

    # Formatting
    ax.set_title(station, fontsize=12, fontweight="bold")
    ax.set_xlabel("Year")
    if i % 2 == 0:
        ax.set_ylabel("Inversion Frequency (%)")
    ax.grid(alpha=0.3, linestyle=":")
    ax.legend(fontsize=8, loc="upper left")

    # X ticks (years, every 2nd for readability)
    ax.set_xticks(np.arange(years.min(), years.max() + 1, 2))

# Main title
fig.suptitle(
    f"Coastal Stations {'Evening' if time_tag=='12' else 'Morning'} ({time_tag}Z)\n"
    "Annual Mean Inversion Frequency with Regression ",
    fontsize=15, fontweight="bold", y=0.97
)

plt.tight_layout(rect=[0, 0, 1, 0.94])

# Save
out_dir = os.path.dirname(output_plot)
if out_dir and not os.path.isdir(out_dir):
    os.makedirs(out_dir, exist_ok=True)

plt.savefig(output_plot, dpi=300)
plt.show()

print(f"Plot saved to: {output_plot}")
