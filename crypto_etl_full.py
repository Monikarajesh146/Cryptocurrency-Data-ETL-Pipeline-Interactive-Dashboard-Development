import pandas as pd
import numpy as np
import requests
import sqlite3
from datetime import datetime

#EXTRACT (API)
url = 'https://api.coingecko.com/api/v3/coins/markets'

params = {
    'vs_currency': 'usd',
    'order': 'market_cap_desc',
    'per_page': 50,
    'page': 1,
    'sparkline': False
}

response = requests.get(url, params=params)
data = response.json()

crypto_df = pd.DataFrame(data)

#TRANSFORM
crypto_df = crypto_df[
    ['id','symbol','name','current_price','market_cap','total_volume','price_change_percentage_24h']
]


crypto_df.columns = crypto_df.columns.str.lower().str.replace(' ', '_')

#Market share %
crypto_df['market_cap_pct'] = (
    crypto_df['market_cap'] / crypto_df['market_cap'].sum()
) * 100

crypto_df['price_change_flag'] = np.where(
    crypto_df['price_change_percentage_24h'] > 0,
    'Gain',
    'Loss'
)
crypto_df['timestamp'] = datetime.now()
#LOAD (CSV)
crypto_df.to_csv('crypto_live.csv', index=False)

#LOAD (SQL)
conn = sqlite3.connect('crypto.db')

crypto_df.to_sql(
    'crypto_table',
    conn,
    if_exists='replace',   # important
    index=False
)

conn.close()

print("ETL Process Completed Successfully!")
