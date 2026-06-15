import os
import pandas as pd

# Input and output folders for 12Z
input_folder = r"C:\Users\study\OneDrive\Desktop\DATA(0)\Jodhpur_Radiosonde_00Z"
output_folder = r"C:\Users\study\OneDrive\Desktop\csv_data\Jodhpur_00Z_csv_data"

# Make sure output folder exists
os.makedirs(output_folder, exist_ok=True)

# Loop through all text files
for file in os.listdir(input_folder):
    if file.endswith(".txt"):
        file_path = os.path.join(input_folder, file)
        
        # Read file and skip header lines until table starts
        with open(file_path, "r") as f:
            lines = f.readlines()
        
        # Find line index where the table starts (header with PRES, HGHT, TEMP, etc.)
        start_idx = None
        for i, line in enumerate(lines):
            if line.strip().startswith("PRES"):
                start_idx = i
                break
        
        if start_idx is None:
            print(f"Header not found in {file}")
            continue
        
        # Read the table portion
        table_lines = lines[start_idx+1:]
        data = []
        for line in table_lines:
            line = line.strip()
            if not line or line.startswith("<") or line.startswith("-"):
                continue
            parts = line.split()
            if len(parts) >= 6:
                data.append(parts)
        
        # Create DataFrame
        columns = lines[start_idx].strip().split()
        df = pd.DataFrame(data, columns=columns[:len(data[0])])
        
        # Save as CSV
        output_file = os.path.join(output_folder, file.replace(".txt", ".csv"))
        df.to_csv(output_file, index=False)
        print(f"Saved: {output_file}")

print("Conversion completed for 0Z files.")
