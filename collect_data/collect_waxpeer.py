import requests
from collect_data.main_struct import MarketStruct
import time
from datetime import datetime


class Waxpeer:

    def __init__(self, keys, proxy=None):
        self.api_key =keys['PUBLIC_KEY']
        self.cookies = keys['COOKIE']
        self.data_struct = MarketStruct
        self.proxy = proxy


    def get_items_sales_history(self, item_name, period=30):
        """Получение истории продаж предмета"""
        endpoint = 'https://waxpeer.com/api/sales-history'
        payload = {'name': item_name, 'time': period, 'provider': "waxpeer"}
        for _ in range(3):
            try:
                response = requests.post(endpoint, data=payload, proxies=self.proxy)
                response.raise_for_status() # Проверка на HTTP ошибки (4xx, 5xx)
                return response.json()
            except requests.RequestException as e:
                print(f"Ошибка при получении истории продаж: {e}")
                time.sleep(5)
        return None


    def parse_sales_history(self, item_name):
        """Обработка истории продаж предмета"""
        ##########################################
        """Переписать под общепринятый формат"""
        ##########################################
        sales_history = self.get_items_sales_history(item_name)
        if sales_history:
            for sale in sales_history:
                sale['price'] = sale.pop('avg') / 1000
                dt_object = datetime.fromisoformat(sale['date'].replace('Z', '+00:00'))

                # 2. Вызываем метод .timestamp() для получения Unix timestamp
                sale['date'] = dt_object.timestamp()

        return sales_history


    def get_items_sell_orders(self, item_name, limit=20):
        """Получение ордеров на продажу предмета"""

        endpoint = 'https://waxpeer.com/api/filter-listings'
        payload = {'name': item_name, 'limit': limit, 'skip': 0, 'game': "csgo", 'sort': "ASC"}
        for _ in range(3):
            try:
                response = requests.get(endpoint, params=payload, proxies=self.proxy)
                response.raise_for_status()
                return response.json()
            except requests.RequestException as e:
                print(f"Ошибка при получении ордеров на продажу: {e}")
                time.sleep(5)
        return None
    

    def parse_sell_orders(self, item_name):
        """Обработка ордеров на продажу предмета"""

        sell_orders_clear = []
        sell_orders = self.get_items_sell_orders(item_name)
        sell_orders = sell_orders['data'] if 'data' in sell_orders else None
        if sell_orders:
            for order in sell_orders:
                sell_orders_clear.append({'count': 1, 'price': order['price'] / 1000})
            return sell_orders_clear
        return sell_orders_clear


    def get_items_buy_orders(self, item_name):
        """Получение ордеров на покупку предмета"""

        endpoint = 'https://waxpeer.com/api/get-offers'
        headers = {'cookie': self.cookies}
        payload = {'name': item_name, 'skip': 0, 'game': "csgo"}
        for _ in range(3):
            try:
                response = requests.get(endpoint, params=payload, headers=headers, proxies=self.proxy)
                response.raise_for_status()
                return response.json()
            except requests.RequestException as e:
                print(f"Ошибка при получении ордеров на покупку: {e}")
                time.sleep(5)
        return None
    

    def parse_buy_orders(self, item_name):
        """Обработка ордеров на покупку предмета"""
        
        buy_orders_clear = []
        buy_orders = self.get_items_buy_orders(item_name)
        if buy_orders:
            for order in buy_orders:
                buy_orders_clear.append({'count': order['amount'], 'price': order['price']})
            return buy_orders_clear or None
        return buy_orders_clear
    

    def get_sell_event_data(self, item_name):
        """Получение финальной структуры данных предмета"""
        sales_history = self.parse_sales_history(item_name)
        sell_orders = self.parse_sell_orders(item_name)
        buy_orders = self.parse_buy_orders(item_name)
        price = sell_orders[0]['price'] if sell_orders else None
        return self.data_struct(market="waxpeer", event_type='sell', item_name=item_name, price = price, sales_history=sales_history, sell_orders=sell_orders, buy_orders=buy_orders)


    def get_buy_event_data(self, item_name):
        """Получение финальной структуры данных предмета"""
        sell_orders = self.parse_sell_orders(item_name)
        return self.data_struct(market="waxpeer", event_type='buy', item_name=item_name, price=sell_orders[0]['price'],  sell_orders=sell_orders)



if __name__ == "__main__":
    from config import WAXPEER_KEYS
    waxpeer = Waxpeer(WAXPEER_KEYS)
    data = waxpeer.parse_sales_history(item_name="Glock-18 | Moonrise (Factory New)")
    print(data)
