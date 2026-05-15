import pandas as pd
import requests
import sqlite3
from datetime import datetime

   
# Step 1: Extract Data from API
   

url = 'https://api.coingecko.com/api/v3/coins/markets'

params = {
    'vs_currency': 'usd',
    'order': 'market_cap_desc',
    'per_page': 50,
    'page': 1,
    'sparkline': False
}

# API Request
response = requests.get(url, params=params)

# Raise error if API request fails
response.raise_for_status()

# Convert JSON response to Python object
data = response.json()

# Convert data to DataFrame
crypto_df = pd.DataFrame(data)

print("API Data Extracted Successfully!")

   
# Step 2: Transform Data
   

# Select required columns
crypto_df = crypto_df[
    [
        'id',
        'symbol',
        'name',
        'current_price',
        'market_cap',
        'total_volume',
        'price_change_percentage_24h'
    ]
]

# Clean column names
crypto_df.columns = (
    crypto_df.columns
    .str.lower()
    .str.replace(' ', '_')
)

# Add Market Cap Percentage Column
crypto_df['market_cap_pct'] = (
    crypto_df['market_cap']
    / crypto_df['market_cap'].sum()
) * 100

# Add Current Date Column
crypto_df['date'] = datetime.now().date()

# Remove missing values
crypto_df.dropna(inplace=True)

print("Data Transformation Completed!")

   
# Step 3: Load Data to CSV
   

crypto_df.to_csv('crypto_live.csv', index=False)

print("CSV File Created Successfully!")

   
# Step 4: Load Data to SQLite
   

conn = sqlite3.connect('crypto.db')

try:
    # Check existing dates in database
    existing = pd.read_sql(
        "SELECT DISTINCT date FROM crypto_table",
        conn
    )

    # Insert only if today's data doesn't exist
    if str(datetime.now().date()) not in existing['date'].values:

        crypto_df.to_sql(
            'crypto_table',
            conn,
            if_exists='append',
            index=False
        )

        print("New Data Loaded into Database!")

    else:
        print("Today's data already exists in database.")

# First-time table creation
except Exception:

    crypto_df.to_sql(
        'crypto_table',
        conn,
        if_exists='append',
        index=False
    )

    print("Database Created and Data Inserted!")

# Close database connection
conn.close()

   
# ETL Completed
   

print("ETL Process Completed Successfully!")
print("Files Created: crypto_live.csv & crypto.db")
