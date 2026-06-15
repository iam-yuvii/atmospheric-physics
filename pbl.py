import os
import pandas as pd
import numpy as np

# Input (evening interpolated profiles) and output
input_folder = r"C:\Users\study\OneDrive\Desktop\interpolated_data\Jodhpur_0_interpolated_data"
output_folder = r"C:\Users\study\OneDrive\Desktop\boundary_layer_metrices"
os.makedirs(output_folder, exist_ok=True)

def find_column(df, candidates):
    """Find the first matching column in df given a list of candidate names (case-insensitive)."""
    lower_map = {c.lower(): c for c in df.columns}
    for cand in candidates:
        if cand.lower() in lower_map:
            return lower_map[cand.lower()]
    return None

results = []
files = [f for f in os.listdir(input_folder) if f.lower().endswith(".csv")]
print(f"Found {len(files)} evening files.")

for idx, file in enumerate(files, start=1):
    print(f"[{idx}/{len(files)}] Processing {file}...")
    file_path = os.path.join(input_folder, file)
    df = pd.read_csv(file_path)

    # Identify important columns
    height_col = find_column(df, ["Height_m", "HGHT", "height"])
    temp_col   = find_column(df, ["Temp_C", "TEMP"])
    pres_col   = find_column(df, ["PRES", "Pressure"])
    dewpt_col  = find_column(df, ["DWPT", "Dewpt", "DPT"])
    relh_col   = find_column(df, ["RELH", "RH"])

    if height_col is None or temp_col is None:
        print("Missing essential columns. Skipping.")
        continue

    # Convert numeric
    for c in [height_col, temp_col, pres_col, dewpt_col, relh_col]:
        if c and c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")

    df = df.dropna(subset=[height_col, temp_col])
    df = df.sort_values(height_col).reset_index(drop=True)
    if len(df) < 2:
        continue

    heights = df[height_col].to_numpy()
    temps = df[temp_col].to_numpy()

    # Potential temperature θ = (T+273.15)*(1000/P)**0.286
    if pres_col and pres_col in df.columns:
        pres = df[pres_col].to_numpy()
        theta = (temps + 273.15) * (1000 / pres) ** 0.286
    else:
        theta = temps + 273.15  # fallback if no pressure

    # Simple PBL indicator: first positive θ gradient
    dtheta = np.diff(theta)
    dz = np.diff(heights)
    grad = dtheta / dz
    pbl_height = np.nan
    for i, g in enumerate(grad):
        if g > 0.0:
            pbl_height = heights[i]
            break

    # LCL estimate: using surface temperature and dewpoint
    lcl_height = np.nan
    if dewpt_col and dewpt_col in df.columns:
        T_surf = temps[0]
        Td_surf = df[dewpt_col].iloc[0]
        if pd.notnull(Td_surf):
            lcl_height = (T_surf - Td_surf) * 125.0

    # Parse filename for metadata
    parts = os.path.splitext(file)[0].split("_")
    station = parts[0] if len(parts) > 0 else None
    year = parts[1] if len(parts) > 1 else None
    month = parts[2] if len(parts) > 2 else None
    day = parts[3] if len(parts) > 3 else None
    time_utc = parts[4] if len(parts) > 4 else "12Z"

    results.append({
        "file_name": file,
        "station": station,
        "year": year,
        "month": month,
        "day": day,
        "time_utc": time_utc,
        "PBL_height_m": pbl_height,
        "LCL_height_m": lcl_height
    })

# Save all results
output_file = os.path.join(output_folder, "Jodhpur_0_boundary_metrics.csv")
pd.DataFrame(results).to_csv(output_file, index=False)
print(f"\n boundary-layer metrics saved to: {output_file}")
