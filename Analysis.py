import pandas as pd
import numpy as np
import requests
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta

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

crypto_df = pd.DataFrame(data)

#Transform
crypto_df = crypto_df[['id','symbol','name','current_price','market_cap','total_volume','price_change_percentage_24h']]

crypto_df.columns = crypto_df.columns.str.lower().str.replace(' ', '_')

# Add calculated columns
crypto_df['market_cap_pct'] = (crypto_df['market_cap'] / crypto_df['market_cap'].sum()) * 100

crypto_df['price_change_flag'] = np.where(
    crypto_df['price_change_percentage_24h'] > 0,
    'Gain',
    'Loss'
)

crypto_df['date'] = datetime.now().date() - timedelta(days=1)

#Load (CSV)
crypto_df.to_csv('crypto_live.csv', index=False)

#Load (SQL)
conn = sqlite3.connect('crypto.db')
crypto_df.to_sql('crypto_table', conn, if_exists='append', index=False)
conn.close()

print("ETL Completed!")

#Analysis


# Top 10 coins by market cap
top10 = crypto_df.sort_values("market_cap", ascending=False).head(10)

#Bar chart
plt.figure()
plt.bar(top10['name'], top10['market_cap'])
plt.xticks(rotation=45)
plt.title("Top 10 Cryptocurrencies by Market Cap")
plt.xlabel("Coins")
plt.ylabel("Market Cap")
plt.show()

#Price Change Distribution
plt.figure()
plt.hist(crypto_df['price_change_percentage_24h'].dropna())
plt.title("Price Change Distribution (24h)")
plt.xlabel("Price Change %")
plt.ylabel("Frequency")
plt.show()

#Correlation Heatmap
plt.figure()
sns.heatmap(
    crypto_df[['current_price','market_cap','total_volume']].corr(),
    annot=True
)
plt.title("Crypto Correlation Heatmap")
plt.show()