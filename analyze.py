import pickle
import pandas as pd
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from IPython.display import display
from pandasgui import show

def count_sales_last_week(rows, tz="Europe/Kyiv"):
    tzinfo = ZoneInfo(tz)
    now = datetime.now(tz=tzinfo)
    start = now - timedelta(days=7)
    total = 0
    for r in rows:
        ts = datetime.fromtimestamp(r.get("date", 0), tz=timezone.utc).astimezone(tzinfo)
        if ts >= start:
            total += int(r.get("count", 1)) or 0
    return total
with open('data/all_market_data.pkl', 'rb') as file:
    loaded_data = pickle.load(file)

comission_dict = {
    'dmarket': 0.05,
    'waxpeer': 0.02,
    'market_csgo': 0.10,
    'white_market': 0.05,
}

# Преобразуем каждый объект в словарь
dict_list = [item.dict() for item in loaded_data]

def deviation_history(history):
    history = sell['sales_history']
    prices = [item['price'] for item in history]
    try:
        avg_history_price = sum(prices) / len(prices)
    except ZeroDivisionError:
        return 1
    return prices[0] / avg_history_price

# Создаем DataFrame из списка словарей
df = pd.DataFrame(dict_list)
all_deals = []
for data in df['item_name'].unique():
    df_by_skin = df[df['item_name'] == data].sort_values(by='price')
    buy = df_by_skin.iloc[0]
    sell = df_by_skin.iloc[-1]
    

    buy_comission = comission_dict[buy['market']]

    
    history = sell['sales_history'][:10]
    prices = [item['price'] for item in history]
    try:
        avg_history_price = sum(prices) / len(prices)
    except ZeroDivisionError:
        avg_history_price = 0
    
    
    deviation = deviation_history(history)


    profit = avg_history_price - buy['price']
    profit_pct = (profit / buy['price'] - buy_comission)* 100


    avg_markets_price = df_by_skin['price'].mean()
    
    if sell['buy_orders']:
        instant_sell = float(sell['buy_orders'][0]['price'])
        _profit = instant_sell - buy['price']
        instant_profit_pct = (_profit / buy['price'] - buy_comission)* 100


    week_sales = count_sales_last_week(sell['sales_history'])


    deal = {'name': data, 
            'buy_market': buy['market'], 'buy_price': buy['price'], 
            'sell_market': sell['market'], 'sell_price': sell['price'], 'instant_sell': instant_sell,
            'profit': profit, 'profit_pct': profit_pct, 'instant_profit_pct': instant_profit_pct,
            'avg_history_price': avg_history_price,
            'avg_markets_price': avg_markets_price,
            'deviation': deviation,
            'week_sales': week_sales,
            'full_data': df_by_skin}
    all_deals.append(deal)
all_deals_df = pd.DataFrame(all_deals)
filtred_all_deals_df = all_deals_df[
    (all_deals_df['week_sales'] >= 3) & (all_deals_df['deviation'] <= 1.25)
].sort_values(by='profit_pct', ascending=False)

def show_df(df: pd.DataFrame, ignore_cols=None, max_rows=20, max_cols=100):
    """
    Отображает датафрейм, скрывая ненужные колонки.
    Оригинальный df не изменяется.
    """
    ignore_cols = ignore_cols or []
    show(df.loc[:, ~df.columns.isin(ignore_cols)])

show_df(filtred_all_deals_df, ignore_cols=["full_data"])
