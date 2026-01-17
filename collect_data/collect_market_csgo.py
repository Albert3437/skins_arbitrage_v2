
import requests
from collect_data.main_struct import MarketStruct # Убедись, что MarketStruct импортируется
from typing import Optional
import time


class MarketCSGO:
    def __init__(self, keys, proxy=None):
        self.api_key = keys['PUBLIC_KEY']
        self.base_url = "https://market.csgo.com/api/v2" # Примерный базовый URL, может отличаться
        self.data_struct = MarketStruct
        self.proxy = proxy


    def get_usd_rub_rate(self):
        url = "https://api.exchangerate-api.com/v4/latest/USD"
        response = requests.get(url)
        data = response.json()
        rub_rate = data['rates']['RUB']
        return rub_rate  # Сколько рублей за 1 доллар


    def get_market_depth(self, item_name: str) -> Optional[dict]:
        """Получает стакан (bid-ask) по названию предмета."""
        endpoint = f"{self.base_url}/bid-ask"
        params = {
            "key": self.api_key,
            "hash_name": item_name
        }
        for _ in range(3):
            try:
                response = requests.get(endpoint, params=params, proxies=self.proxy)
                response.raise_for_status()
                return response.json()
            except requests.RequestException as e:
                print(f"Ошибка при получении стакана с market.csgo.com: {e}")
                time.sleep(5)
        return None


    def parse_market_depth(self, item_name):
        depth = self.get_market_depth(item_name)
        if depth:
            rub_rate = self.get_usd_rub_rate()
            for item in depth['bid']:
                item['count'] = item.pop('total')
                item['price'] = round(float(item['price'])/rub_rate, 2)  # Цена в долларах
            for item in depth['ask']:
                item['count'] = item.pop('total')
                item['price'] = round(float(item['price'])/rub_rate, 2)  # Цена в долларах
            bid, ask = depth['bid'], depth['ask']
            return bid, ask
        return None, None


    def get_sales_history(self, item_name: str) -> Optional[dict]:
        """Получает историю продаж по названию предмета."""
        endpoint = f"{self.base_url}/get-list-items-info"
        params = {
            "key": self.api_key,
            "list_hash_name[]": item_name,
        }
        for _ in range(3):
            try:
                response = requests.get(endpoint, params=params, proxies=self.proxy)
                response.raise_for_status()
                return response.json()
            except requests.RequestException as e:
                print(f"Ошибка при получении истории с market.csgo.com: {e}")
                time.sleep(5)
        return None
    

    def parse_sales_history(self, item_name):
        history_data = []
        history = self.get_sales_history(item_name)
        if history:
            history = history['data'][item_name]['history']
            rub_rate = self.get_usd_rub_rate()
            for item in history:
                history_data.append({'price': round(item[1]/rub_rate, 2), 'date': item[0], 'count': 1})

            return history_data or None
        return None


    def get_sell_event_data(self, item_name):
        """Получение финальной структуры данных предмета"""
        sales_history = self.parse_sales_history(item_name)
        time.sleep(0.5)  
        buy_orders, sell_orders = self.parse_market_depth(item_name)
        return self.data_struct(market="market_csgo", event_type='sell', item_name=item_name, price=sell_orders[0]['price'], sales_history=sales_history, sell_orders=sell_orders, buy_orders=buy_orders)


    def get_buy_event_data(self, item_name):
        """Получение финальной структуры данных предмета"""
        _, sell_orders = self.parse_market_depth(item_name)
        return self.data_struct(market="market_csgo", event_type='buy', item_name=item_name, price=sell_orders[0]['price'],  sell_orders=sell_orders)



if __name__ == "__main__":
    from config import MARKETCSGO_KEYS
    market_csgo = MarketCSGO(MARKETCSGO_KEYS)

    data = market_csgo.parse_market_depth("AK-47 | Redline (Field-Tested)")
    print(data)
