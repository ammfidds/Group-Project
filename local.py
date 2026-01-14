import os
import pandas as pd
import sqlite3

# --- Set the directory where your CSV files are ---
CSV_FOLDER = "/Users/ammarfirdaus/Documents/BusinessAnalytics/Group Project"
DB_NAME = os.path.join(CSV_FOLDER, "main.db")

# --- CSV files and table names ---
CSV_FILES = {
    "Forest Reserve Area" : "forest_reserve_state.csv",
    "Forest Reserve" : "forest_reserve.csv",
    "CO2" : "Co2_Gas.csv",
    "Area Of State" : "area_state.csv",
    "air_pollution" : "air_pollution.csv", 
    "Ghg_emissions" : "ghg_emissions.csv",
    "Area of Land" : "Area State.csv"

}

# --- Connect to database ---
conn = sqlite3.connect(DB_NAME)
print(f"✅ Connected to database: {DB_NAME}")

# --- Load & insert each file ---
for table_name, filename in CSV_FILES.items():
    file_path = os.path.join(CSV_FOLDER, filename)
    if os.path.exists(file_path):
        df = pd.read_csv(file_path)
        df.to_sql(table_name, conn, if_exists='replace', index=False)
        print(f"✅ Loaded: {filename} → Table: {table_name}")
    else:
        print(f"⚠️ File not found: {filename}, skipping.")

conn.commit()
conn.close()
print(" All data loaded into SQLite database.")