import os
import pandas as pd
import numpy as np

# Input and output folders for 12Z
input_folder = r"C:\Users\study\OneDrive\Desktop\csv_data\Jodhpur_00Z_csv_data"
output_folder = r"C:\Users\study\OneDrive\Desktop\interpolated_data\Jodhpur_0_interpolated_data"

# Create output folder if it doesn't exist
os.makedirs(output_folder, exist_ok=True)

# Define interpolation grid (0 to 5500 m every 50 m)
height_grid = np.arange(0, 5501, 50)

# Loop through CSV files
for file in os.listdir(input_folder):
    if file.endswith(".csv"):
        file_path = os.path.join(input_folder, file)
        df = pd.read_csv(file_path)

        # Ensure HGHT column exists and convert to numeric
        if "HGHT" not in df.columns:
            print(f"'HGHT' missing in {file}")
            continue
        df["HGHT"] = pd.to_numeric(df["HGHT"], errors="coerce")

        # Convert other numeric columns
        for col in df.columns:
            if col != "HGHT":
                df[col] = pd.to_numeric(df[col], errors="coerce")

        # QC: drop invalid HGHT and keep ≤ 5500 m
        df = df.dropna(subset=["HGHT"])
        df = df[df["HGHT"] <= 5500].sort_values("HGHT")

        if df.empty:
            print(f"Skipping {file}: no valid data")
            continue

        # Identify numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns

        # Prepare interpolated DataFrame
        interp_df = pd.DataFrame({"Height_m": height_grid})
        for col in numeric_cols:
            if col == "HGHT":
                continue
            series = df[["HGHT", col]].dropna()
            if len(series) < 2:
                interp_df[col] = np.nan
                continue
            interp_df[col] = np.interp(height_grid, series["HGHT"], series[col])

        # Save to CSV
        output_file = os.path.join(output_folder, file)
        interp_df.to_csv(output_file, index=False)
        print(f"Interpolated and saved: {output_file}")

print("Interpolation completed for 0Z data.")
