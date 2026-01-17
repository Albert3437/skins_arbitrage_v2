from collect_data.main_struct import MarketStruct
import requests
import time
import hmac
import hashlib
import time

class DMarket:
    def __init__(self, keys, proxy=None):
        self.PUBLIC_KEY = keys['PUBLIC_KEY']
        self.SECRET_KEY = keys['SECRET_KEY']
        self.AUTH_TOKEN = keys['AUTH_TOKEN']

        self.BASE_URL = "https://api.dmarket.com"
        self.data_struct = MarketStruct
        self.proxy = proxy

    def create_dmarket_headers(self, method: str, api_path: str, body: str = ""):
        """Создает необходимые заголовки с подписью для запроса к DMarket API."""
        nonce = str(int(time.time()))
        string_to_sign = method + api_path + nonce + body
        
        signature = hmac.new(
            self.SECRET_KEY.encode('utf-8'),
            string_to_sign.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        return {
            "X-Api-Key": self.PUBLIC_KEY,
            "X-Sign-Date": nonce,
            "X-Request-Sign": f"dmar ed25519 {signature}"
        }

    def get_market_depth(self, item_name):
        """Получает полный стакан (ордера на продажу и покупку)."""
        method = "GET"
        api_path = f"/marketplace-api/v1/market-depth?gameId=a8db&title={item_name.replace(' ', '%20')}&aggregatedData=Full"
        headers = self.create_dmarket_headers(method, api_path)
        for _ in range(3):
            try:
                response = requests.get(self.BASE_URL + api_path, headers=headers, proxies=self.proxy)
                response.raise_for_status()
                return response.json()
            except requests.RequestException as e:
                print(f"Ошибка при получении стакана DMarket: {e}")
                time.sleep(5)
        return None


    def parse_market_depth(self, item_name):
        """Обработка ордеров на покупку и продажу предмета"""
        orders = []
        offers = []
        depth = self.get_market_depth(item_name)
        if depth:
            for order in depth['orders']:
                if not order['attributes']:
                    orders.append({'price': float(order['price'])/100,'count': int(order['amount'])})
            for offer in depth['offers']:
                offers.append({'price': float(offer['price'])/100,'count': int(offer['amount'])})

            return orders, offers
        return None, None


    def get_sales_history(self, item_name, game_id = "a8db", limit = 20):
        """Получает историю продаж предмета."""
        url = "https://api.dmarket.com/trade-aggregator/v1/last-sales"
        params = {"title": item_name, "gameId": game_id, "limit": limit}
        headers = {"Authorization": self.AUTH_TOKEN}
        for _ in range(3):
            try:
                response = requests.get(url, params=params, headers=headers, proxies=self.proxy)
                response.raise_for_status()
                return response.json()
            except requests.RequestException as e:
                print(f"Ошибка при получении истории DMarket: {e}")
                time.sleep(5)
        return None
    
    def parse_sales_history(self, item_name):
        """Обработка истории продаж предмета"""
        sales_history_clear = []
        sales_history = self.get_sales_history(item_name)
        if sales_history:
            for sale in sales_history['sales']:
                sales_history_clear.append({'price': float(sale['price']), 'date': int(sale['date']), 'count': 1})

            return sales_history_clear or None
        return None

    def get_sell_event_data(self, item_name):
        """Получение финальной структуры данных предмета"""
        sales_history = self.parse_sales_history(item_name)
        buy_orders, sell_orders = self.parse_market_depth(item_name)
        return self.data_struct(market="dmarket", event_type='sell', item_name=item_name, price=sell_orders[0]['price'], sales_history=sales_history, sell_orders=sell_orders, buy_orders=buy_orders)


    def get_buy_event_data(self, item_name):
        """Получение финальной структуры данных предмета"""
        _, sell_orders = self.parse_market_depth(item_name)
        return self.data_struct(market="dmarket", event_type='buy', item_name=item_name, price=sell_orders[0]['price'],  sell_orders=sell_orders)




if __name__ == "__main__":
    # Вызываем первую функцию (Ордера на продажу)
    from config import DMARKET_KEYS
    dmarket = DMarket(DMARKET_KEYS)
    data = dmarket.parse_sales_history(item_name="AK-47 | Redline (Field-Tested)")
    print(data)
