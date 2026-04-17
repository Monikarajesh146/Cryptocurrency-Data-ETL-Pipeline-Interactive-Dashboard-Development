import pandas as pd
import requests
import sqlite3
from datetime import datetime


#Extract (API)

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

#Convert to DataFrame
crypto_df = pd.DataFrame(data)


#Transform

crypto_df = crypto_df[['id','symbol','name','current_price','market_cap','total_volume','price_change_percentage_24h']]

crypto_df.columns = crypto_df.columns.str.lower().str.replace(' ', '_')


crypto_df['market_cap_pct'] = (crypto_df['market_cap'] / crypto_df['market_cap'].sum()) * 100
from datetime import datetime, timedelta
crypto_df['date'] = datetime.now().date() - timedelta(days=1)

#Load (CSV)

crypto_df.to_csv('crypto_live.csv', index=False)

#Load (SQL)

conn = sqlite3.connect('crypto.db')

crypto_df.to_sql('crypto_table', conn, if_exists='append', index=False)

conn.close()


print("ETL Process Completed Successfully!")
print("Files Created: crypto_live.csv & crypto.db")