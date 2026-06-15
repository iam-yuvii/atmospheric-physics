import os
import pandas as pd
import numpy as np

# Input (evening interpolated profiles) and output
input_folder = r"C:\Users\study\OneDrive\Desktop\interpolated_data\Jodhpur_0_interpolated_data"
output_folder = r"C:\Users\study\OneDrive\Desktop\inversion_metrices"
os.makedirs(output_folder, exist_ok=True)

def find_column(df, candidates):
    lower_map = {c.lower(): c for c in df.columns}
    for cand in candidates:
        if cand.lower() in lower_map:
            return lower_map[cand.lower()]
    return None

results = []
files = [f for f in os.listdir(input_folder) if f.lower().endswith(".csv")]
print(f"Found {len(files)} evening files.")

for idx, file in enumerate(files, start=1):
    file_path = os.path.join(input_folder, file)
    df = pd.read_csv(file_path)

    # Show progress
    print(f"[{idx}/{len(files)}] Processing {file}...", end=" ")

    # Find height and temp columns
    height_col = find_column(df, ["Height_m", "HGHT", "height"])
    temp_col   = find_column(df, ["Temp_C", "TEMP", "Temperature"])

    if height_col is None or temp_col is None:
        print("Missing columns. Skipped.")
        continue

    # Parse file name (42182_2007_01_01_12Z.csv)
    name_parts = os.path.splitext(file)[0].split("_")
    station = name_parts[0] if len(name_parts) > 0 else None
    year    = name_parts[1] if len(name_parts) > 1 else None
    month   = name_parts[2] if len(name_parts) > 2 else None
    day     = name_parts[3] if len(name_parts) > 3 else None
    time_utc= name_parts[4] if len(name_parts) > 4 else "12Z"

    # Convert to numeric and clean
    df[height_col] = pd.to_numeric(df[height_col], errors="coerce")
    df[temp_col]   = pd.to_numeric(df[temp_col], errors="coerce")
    sub = df[[height_col, temp_col]].dropna()
    sub = sub[sub[height_col] <= 2000].sort_values(height_col)

    if len(sub) < 2:
        print("No valid points. Skipped.")
        results.append({
            "file_name": file, "station": station, "year": year, "month": month, "day": day, "time_utc": time_utc,
            "has_inversion": False, "inv_base_m": np.nan, "inv_top_m": np.nan,
            "inv_depth_m": np.nan, "inv_strength_C": np.nan
        })
        continue

    # Calculate inversion
    z = sub[height_col].to_numpy()
    T = sub[temp_col].to_numpy()
    dT = np.diff(T)
    pos = np.where(dT > 0)[0]

    if len(pos) == 0:
        print("No inversion found.")
        results.append({
            "file_name": file, "station": station, "year": year, "month": month, "day": day, "time_utc": time_utc,
            "has_inversion": False, "inv_base_m": np.nan, "inv_top_m": np.nan,
            "inv_depth_m": np.nan, "inv_strength_C": np.nan
        })
        continue

    best_strength = 0.0
    best_base = None
    best_top  = None
    i = 0
    while i < len(pos):
        start = pos[i]
        end = start
        strength = dT[start]
        while i + 1 < len(pos) and pos[i+1] == pos[i] + 1:
            i += 1
            end = pos[i]
            strength += dT[end]
        if strength > best_strength:
            best_strength = strength
            best_base = z[start]
            best_top = z[end+1]
        i += 1

    if best_strength >= 0.5:
        print(f"Inversion: {best_strength:.2f}°C at {best_base:.0f}-{best_top:.0f} m")
        results.append({
            "file_name": file, "station": station, "year": year, "month": month, "day": day, "time_utc": time_utc,
            "has_inversion": True, "inv_base_m": best_base, "inv_top_m": best_top,
            "inv_depth_m": best_top - best_base, "inv_strength_C": best_strength
        })
    else:
        print("Weak inversion (<0.5°C).")
        results.append({
            "file_name": file, "station": station, "year": year, "month": month, "day": day, "time_utc": time_utc,
            "has_inversion": False, "inv_base_m": np.nan, "inv_top_m": np.nan,
            "inv_depth_m": np.nan, "inv_strength_C": np.nan
        })

# Save once at the end
out_csv = os.path.join(output_folder, "Jodhpur_0_inversion_metrics.csv")
pd.DataFrame(results).to_csv(out_csv, index=False)
print(f"\nAll done. inversion metrics saved to: {out_csv}")
