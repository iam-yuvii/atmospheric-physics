import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Coastal inversion metric file paths
files = {
    "delhi": r"C:\Users\study\OneDrive\Desktop\inversion_metrices\delhi_0_inversion_metrics.csv",
    "Banglore": r"C:\Users\study\OneDrive\Desktop\inversion_metrices\Bangalore_0_inversion_metrics.csv",
    "Nagpur": r"C:\Users\study\OneDrive\Desktop\inversion_metrices\Nagpur_0_inversion_metrics.csv",
    "Jodhpur": r"C:\Users\study\OneDrive\Desktop\inversion_metrices\Jodhpur_0_inversion_metrics.csv"
}

# Combine data into one DataFrame with station labels
df_list = []
for station, path in files.items():
    if os.path.exists(path):
        temp = pd.read_csv(path)
        temp["station"] = station
        # Keep only valid inversion strength values
        temp = temp[pd.to_numeric(temp["inv_strength_C"], errors="coerce").notnull()]
        df_list.append(temp)

coastal_df = pd.concat(df_list, ignore_index=True)

# Plot violin plot for each station
plt.figure(figsize=(10, 6))
sns.violinplot(data=coastal_df, x="station", y="inv_strength_C", palette="Set2", inner="box")

plt.title("Distribution of Inversion Strength – Inland Stations (Morning 0Z)")
plt.ylabel("Inversion Strength (°C)")
plt.xlabel("Station")
plt.tight_layout()

save_path = r"C:\Users\study\OneDrive\Desktop\Figures\Figure 4\figure_4_Inland(0Z)_violin.png"
plt.savefig(save_path, dpi=300)
plt.show()

print(f"Figure saved to: {save_path}")
