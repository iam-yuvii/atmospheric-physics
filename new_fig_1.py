# inland_4panel_near_surface_rh_bw.py
"""
Same as coastal_4panel_near_surface_rh_bw.py but configured for inland stations.
Produces a 2x2 figure (default: Bangalore, Delhi, Jodhpur, Nagpur)
showing near-surface RH (mean 0-500 m) for Inversion vs No-Inversion days,
grouped by season. Black & white (grayscale) style, with sample counts inside each cluster.
Progress bars shown for stations and soundings. Edit top variables to change stations/time.
"""

import os
import glob
import pandas as pd
from tqdm import tqdm
import matplotlib.pyplot as plt
import seaborn as sns

# ---------------- USER CONFIG ----------------
profiles_root  = r"C:\Users\study\OneDrive\Desktop\interpolated_data"   # folder containing <Station>_<time>_interpolated_data folders
inversion_root = r"C:\Users\study\OneDrive\Desktop\inversion_metrices"   # folder containing <Station>_<time>_inversion_metrics.csv files

# --------- CHANGE THIS LIST FOR ANY STATIONS ---------
stations = ["Bangalore", "delhi", "Jodhpur", "Nagpur"]   # inland stations to plot (2x2)
time_label = "12"   # "0" for 00 UTC, "12" for 12 UTC etc.
# ----------------------------------------------------

output_folder = r"C:\Users\study\OneDrive\Desktop\Figures\NEAR RH inversion\INLAND"
output_fname = f"inland_{time_label}.png"
output_path = os.path.join(output_folder, output_fname)
# ----------------------------------------------

os.makedirs(output_folder, exist_ok=True)

season_order = ["Winter", "Pre-monsoon", "Monsoon", "Post-monsoon"]

def get_season(m):
    m = int(m)
    if m in (12, 1, 2): return "Winter"
    if m in (3, 4, 5):  return "Pre-monsoon"
    if m in (6, 7, 8, 9): return "Monsoon"
    return "Post-monsoon"

def prepare_station_df(station, time_label):
    """Return DataFrame with columns: season, condition, RH (mean 0-500m)."""
    inv_file = os.path.join(inversion_root, f"{station}_{time_label}_inversion_metrics.csv")
    profile_folder = os.path.join(profiles_root, f"{station}_{time_label}_interpolated_data")

    if not os.path.exists(inv_file):
        raise FileNotFoundError(f"Inversion CSV not found: {inv_file}")
    if not os.path.isdir(profile_folder):
        raise FileNotFoundError(f"Profile folder not found: {profile_folder}")

    inv = pd.read_csv(inv_file)
    inv['time_utc_str'] = inv['time_utc'].astype(str)

    # filter for requested time label (robust)
    if str(time_label) in ("0", "00"):
        inv = inv[inv['time_utc_str'].str.contains(r'\b00\b|\b00Z\b|^0$|^00$', regex=True)].copy()
    else:
        inv = inv[inv['time_utc_str'].str.contains(str(time_label))].copy()

    if inv.empty:
        return pd.DataFrame(columns=['season','condition','RH','file_name'])

    inv['season'] = inv['month'].apply(get_season)

    records = []
    for _, row in tqdm(inv.iterrows(), total=len(inv), desc=f"Reading {station} ({time_label}Z)", leave=True):
        fname = str(row.get('file_name','')).strip()
        if not fname:
            continue
        profile_path = os.path.join(profile_folder, fname)
        if not os.path.exists(profile_path):
            patt = os.path.join(profile_folder, f"*{int(row['year']):04d}*{int(row['month']):02d}*{int(row['day']):02d}*{row['time_utc']}*.csv")
            matches = glob.glob(patt)
            if matches:
                profile_path = matches[0]
            else:
                continue
        try:
            df = pd.read_csv(profile_path)
        except Exception:
            continue

        # detect RH column
        rh_col = None
        for c in ['RELH', 'RH', 'relh', 'rh']:
            if c in df.columns:
                rh_col = c
                break
        if rh_col is None:
            continue

        # numeric + near-surface selection
        df[rh_col] = pd.to_numeric(df[rh_col], errors='coerce')
        if 'Height_m' in df.columns:
            near = df[df['Height_m'] <= 500]
        else:
            near = df

        rh_mean = near[rh_col].mean()
        if pd.isna(rh_mean):
            continue

        cond = "Inversion" if row['has_inversion'] else "No-Inversion"
        records.append({
            'season': row['season'],
            'condition': cond,
            'RH': float(rh_mean),
            'file_name': fname
        })

    st_df = pd.DataFrame.from_records(records)
    if st_df.empty:
        return st_df

    # keep only realistic RH range
    st_df = st_df[(st_df['RH'] >= 0) & (st_df['RH'] <= 100)].copy()
    st_df['season'] = pd.Categorical(st_df['season'], categories=season_order, ordered=True)
    st_df['condition'] = pd.Categorical(st_df['condition'], categories=["Inversion","No-Inversion"], ordered=True)
    return st_df

# ---------------- PLOTTING ----------------
sns.set_style("whitegrid")
fig, axes = plt.subplots(2,2, figsize=(16,11))
axes = axes.flatten()

for i, station in enumerate(tqdm(stations, desc="Stations", leave=True)):
    ax = axes[i]
    try:
        df_station = prepare_station_df(station, time_label)
    except FileNotFoundError as e:
        ax.text(0.5, 0.5, str(e), ha='center', va='center', fontsize=11)
        ax.set_axis_off()
        continue

    if df_station.empty:
        ax.text(0.5, 0.5, f"No valid data for {station}", ha='center', va='center', fontsize=12)
        ax.set_axis_off()
        continue

    # draw BW boxplot grouped by season with hue=condition
    sns.boxplot(
        x='season', y='RH', hue='condition', data=df_station,
        order=season_order, hue_order=["Inversion","No-Inversion"],
        palette=['0.15','0.75'],  # dark grey / light grey
        ax=ax, showcaps=True, width=0.6,
        boxprops={'linewidth':1.1,'zorder':2},
        whiskerprops={'linewidth':1,'color':'black'},
        capprops={'linewidth':1,'color':'black'},
        medianprops={'color':'black','linewidth':1.6},
        flierprops={'marker':'o','markersize':3,'markerfacecolor':'none','markeredgecolor':'black','alpha':0.6}
    )

    ax.set_ylim(0, 100)
    ax.set_title(f"{station} — Near-surface RH (mean 0–500 m), {time_label} UTC", fontsize=12)
    ax.set_xlabel("")
    ax.set_ylabel("Relative Humidity (%)" if i % 2 == 0 else "")

    # legend
    ax.legend(title="Condition", fontsize=9, title_fontsize=10, loc='upper right')

    # annotate counts (n=) inside the plot near bottom
    counts = df_station.groupby(['season','condition']).size().unstack(fill_value=0).reindex(index=season_order).fillna(0)
    for j, s in enumerate(season_order):
        inv_n = int(counts.loc[s].get('Inversion', 0)) if s in counts.index else 0
        noinv_n = int(counts.loc[s].get('No-Inversion', 0)) if s in counts.index else 0
        ax.text(j - 0.18, 5, f"n={inv_n}", ha='center', va='bottom', fontsize=8, color='black', rotation=90)
        ax.text(j + 0.18, 5, f"n={noinv_n}", ha='center', va='bottom', fontsize=8, color='black', rotation=90)

    ax.set_xticklabels(season_order, rotation=0, fontsize=10)

# hide unused axes
for k in range(len(stations), 4):
    axes[k].set_axis_off()

plt.suptitle("Near-surface Relative Humidity (mean 0–500 m) — Inland stations", fontsize=16)
plt.tight_layout(rect=[0, 0.03, 1, 0.96])

# save figure
plt.savefig(output_path, dpi=300, bbox_inches='tight')
plt.show()

print("Saved figure to:", output_path)
