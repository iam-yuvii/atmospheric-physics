import os
import requests
from calendar import monthrange

# -------------------------
# SETTINGS
# -------------------------
years = range(2007, 2025)   # 2007 → 2024
station_id = "42111"        
times = ["12"]              # Evening (12Z)

# -------------------------
# SAVE DIRECTORY
# -------------------------
save_dir = r"C:\Users\study\OneDrive\Desktop\DATA(12)\Dehradun_Radiosonde_12Z"
os.makedirs(save_dir, exist_ok=True)

# -------------------------
# DOWNLOAD LOOP (with resume)
# -------------------------
for year in years:
    for month in range(1, 13):
        days_in_month = monthrange(year, month)[1]
        for day in range(1, days_in_month + 1):
            day_str = f"{day:02d}"
            month_str = f"{month:02d}"
            for time in times:
                filename = f"{station_id}_{year}_{month_str}_{day_str}_{time}Z.txt"
                filepath = os.path.join(save_dir, filename)

                # Skip if already downloaded
                if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
                    print(f"Skipped (already exists): {filename}")
                    continue

                try:
                    url = (
                        f"https://weather.uwyo.edu/cgi-bin/sounding"
                        f"?region=seasia&TYPE=TEXT%3ALIST&YEAR={year}"
                        f"&MONTH={month_str}&FROM={day_str}{time}"
                        f"&TO={day_str}{time}&STNM={station_id}"
                    )

                    response = requests.get(url, timeout=15)
                    response.raise_for_status()

                    with open(filepath, "w", encoding="utf-8") as f:
                        f.write(response.text)

                    print(f"Saved: {filename}")

                except Exception as e:
                    print(f"Failed: {year}-{month_str}-{day_str} {time}Z | Error: {e}")
