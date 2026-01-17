import requests
import json
import time
from collect_data.main_struct import MarketStruct


class WhiteMarket:
    def __init__(self, proxy=None):
        self.token = 'EnterYourTokenHere'
        #self.auth_key = self._get_auth_key()
        self.item_name = None
        self.data_struct = MarketStruct

    
    def _get_auth_key(self):
        cookies = {'token': self.token,}
        json_data = {
            'query': '\n  mutation AuthToken {\n    auth_token {\n      accessToken\n    }\n  }\n',
            'operationName': 'AuthToken',
        }
        response = requests.post('https://api.white.market/graphql/api', cookies=cookies, json=json_data)
        auth_token = response.json()['data']['auth_token']['accessToken']
        return ''
    

    def _check_auth(self, message):
        print(message)
        if 'code' in message and 'message' in message:
            self.auth_key = self.get_auth_key()
            print("Auth key updated")
            return False
        return True
        

    def get_skin_data(self, item_name):
        """Получение данных по скину для получения переменных для будущих запросов"""
        json_data = {
            'query': '\n  query MarketList($search: MarketProductSearchInput, $forwardPagination: ForwardPaginationInput) {\n    market_list(search: $search, forwardPagination: $forwardPagination) {\n      totalCount\n      pageInfo {\n        hasNextPage\n        endCursor\n      }\n      edges {\n        node {\n          promo {\n            text\n            video\n            image\n            url\n          }\n          id\n          price {\n            value\n            currency\n          }\n          slug\n          similarQty\n          storeSimilarQty\n          store {\n            slug\n            storeName\n            avatar\n            isStoreNamePublic\n            isTopSeller\n            steamAvatar\n            customAvatar\n          }\n          item {\n            \n  ... on CSGOInventoryItem {\n    maxPriceForSell {\n      value\n      currency\n    }\n    link\n    paintSeed\n    paintIndex\n    phaseEnum\n    float\n    stickers {\n      name\n      title\n      icon\n      minPrice {\n        currency\n        value\n      }\n    }\n  }\n  isAdditionalDataMissed\n  appId\n  id\n  description {\n    steamPrice {\n      value\n      currency\n    }\n    description\n    icon(width: 90, height: 90)\n    iconLarge(width: 400, height: 300)\n    name\n    nameHash\n    isTradeable\n    ... on CSGOSteamItem {\n      isStatTrak\n      isSouvenir\n      charmImage\n      charmTitle\n      charmMinPrice {\n        value\n        currency\n      }\n      short\n      shortEn\n      skin\n      skinEn\n      collection {\n        key\n        value\n      }\n      categoryEnum\n      categoryTitle\n      subcategoryEnum\n      subcategoryTitle\n      rarity {\n        value\n        key\n      }\n      exterior {\n        value\n        key\n      }\n      containsRare\n      contains\n    }\n  }\n\n          }\n          offerType\n          isSuperDeal\n        }\n      }\n    }\n  }\n',
            'variables': {
                'search': {
                    'sort': {
                        'field': 'NAME',
                        'type': 'ASC',
                    },
                    'distinctValues': True,
                    'name': item_name,
                },
                'forwardPagination': {
                    'after': None,
                    'first': 100,
                },
            },
            'operationName': 'MarketList',
        }
        for _ in range(3):
            try:
                response = requests.post('https://api.white.market/graphql/api', json=json_data)
                response.raise_for_status()
                data = response.json()
                return data
            except requests.RequestException as e:
                print(f"Ошибка при получении ордеров на покупку: {e}")
                time.sleep(5)
        return None


    def parse_skin_data(self, item_name):
        data = self.get_skin_data(item_name)
        if data and self.item_name != item_name:
            self.item_name = item_name
            data = data['data']['market_list']['edges'][0]['node']
            self.lowercased_name = data['slug']
            self.category = data['item']['description']['categoryEnum']
            self.subcategory = data['item']['description']['subcategoryEnum']
            self.skin = data['item']['description']['skin']
            self.stattrak = data['item']['description']['isStatTrak']
            self.souvenir = data['item']['description']['isSouvenir']
            self.exterior = data['item']['description']['exterior']['value'].replace(' ', '_').replace('-', '_').upper()
        return data
        

    def get_sell_orders(self, item_name):
        self.parse_skin_data(item_name)
        json_data = {
            'query': '\n  query MarketList($search: MarketProductSearchInput, $forwardPagination: ForwardPaginationInput) {\n    market_list(search: $search, forwardPagination: $forwardPagination) {\n      totalCount\n      pageInfo {\n        hasNextPage\n        endCursor\n      }\n      edges {\n        node {\n          promo {\n            text\n            video\n            image\n            url\n          }\n          id\n          price {\n            value\n            currency\n          }\n          slug\n          similarQty\n          storeSimilarQty\n          store {\n            slug\n            storeName\n            avatar\n            isStoreNamePublic\n            isTopSeller\n            steamAvatar\n            customAvatar\n          }\n          item {\n            \n  ... on CSGOInventoryItem {\n    maxPriceForSell {\n      value\n      currency\n    }\n    link\n    paintSeed\n    paintIndex\n    phaseEnum\n    float\n    stickers {\n      name\n      title\n      icon\n      minPrice {\n        currency\n        value\n      }\n    }\n  }\n  isAdditionalDataMissed\n  appId\n  id\n  description {\n    steamPrice {\n      value\n      currency\n    }\n    description\n    icon(width: 90, height: 90)\n    iconLarge(width: 400, height: 300)\n    name\n    nameHash\n    isTradeable\n    ... on CSGOSteamItem {\n      isStatTrak\n      isSouvenir\n      charmImage\n      charmTitle\n      charmMinPrice {\n        value\n        currency\n      }\n      short\n      shortEn\n      skin\n      skinEn\n      collection {\n        key\n        value\n      }\n      categoryEnum\n      categoryTitle\n      subcategoryEnum\n      subcategoryTitle\n      rarity {\n        value\n        key\n      }\n      exterior {\n        value\n        key\n      }\n      containsRare\n      contains\n    }\n  }\n\n          }\n          offerType\n          isSuperDeal\n        }\n      }\n    }\n  }\n',
            'variables': {
                'search': {
                    'csgoItemCategoryEnum': self.category,
                    'csgoItemSubcategoryEnum': self.subcategory,
                    'csgoItemSkin': self.skin,
                    'csgoStatTrak': self.stattrak,
                    'csgoSouvenir': self.souvenir,
                    'csgoExteriorEnum': [
                        self.exterior,
                    ],
                    'sort': {
                        'field': 'PRICE',
                        'type': 'ASC',
                    },
                    'priceFrom': {
                        'value': '0',
                        'currency': 'USD',
                    },
                    'priceTo': {
                        'value': '1000000',
                        'currency': 'USD',
                    },
                },
                'forwardPagination': {
                    'after': None,
                    'first': 75,
                },
            },
            'operationName': 'MarketList',
        }
        for _ in range(3):
            try:
                response = requests.post('https://api.white.market/graphql/api', json=json_data)
                sell_orders = response.json()
                response.raise_for_status()
                return sell_orders
            except requests.RequestException as e:
                print(f"Ошибка при получении ордеров на покупку: {e}")
                time.sleep(5)
        return None


    def parse_sell_orders(self, item_name):
        sell_orders = self.get_sell_orders(item_name)
        sell_orders = sell_orders['data']['market_list']['edges']
        sell_orders_clear = []
        if sell_orders:
            for order in sell_orders:
                sell_orders_clear.append({'count': 1, 'price': order['node']['price']['value']})
            self.lowercase_name = order['node']['slug']
            return sell_orders_clear



    def get_buy_orders(self, item_name):
        endpint = 'https://api.white.market/graphql/api'
        json_data = {
            'query': '\n  query OrderOffers($app: SteamApp!, $nameHash: String!, $phase: String) {\n    order_offers(app: $app, nameHash: $nameHash, phase: $phase) {\n      quantity\n      price {\n        value\n        currency\n      }\n      params {\n        param\n        value\n      }\n    }\n  }\n',
            'variables': {
                'app': 'CSGO',
                'nameHash': item_name,
                'phase': None,
            },
            'operationName': 'OrderOffers',
        }
        for _ in range(3):
            try:
                response = requests.post(endpint, json=json_data)
                buy_orders = response.json()
                return buy_orders
            except requests.RequestException as e:
                print(f"Ошибка при получении ордеров на покупку: {e}")
                time.sleep(5)
        return None


    def parse_buy_orders(self, item_name):
        buy_orders = self.get_buy_orders(item_name)['data']['order_offers']
        clean_buy_orders = []
        if buy_orders:
            for order in buy_orders:
                clean_buy_orders.append({'count': order['quantity'], 'price': order['price']['value']})
            return clean_buy_orders


    def get_sales_history(self, item_name=None):
        self.parse_skin_data(item_name)
        endpoint = f'https://white.market/item/{self.lowercased_name}'
        headers = {'rsc': '1',}
        params = {'_rsc': '1h7y0',}
        for _ in range(3):
            try:
                response = requests.get(endpoint, params=params, headers=headers)
                response.raise_for_status()
                raw_history = response.text
                return raw_history
            except requests.RequestException as e:
                print(f"Ошибка при получении ордеров на покупку: {e}")
                time.sleep(5)
        return None
    
    def parse_sales_history(self, item_name):
        history = self.get_sales_history(item_name)
        clean_list_of_dicts = []
        history = history.split('\n')
        if history:
            for line in history:
                if 'priceAvg' in line and 'date' in line and 'volume' in line and len(line) < 1000:
                    line_parts = line.split(':{')
                    # 1. Восстанавливаем полную и валидную JSON-строку
                    json_string = '{' + line_parts[1]
                    
                    try:
                        data_dict = json.loads(json_string)
                        data_dict['count'] = data_dict.pop('volume')
                        data_dict['price'] = data_dict.pop('priceAvg')
                        data_dict['date'] = data_dict['date'] / 1000
                        clean_list_of_dicts.append(data_dict)
                    except json.JSONDecodeError as e:
                        print(f"Ошибка парсинга JSON: {e}")
                        print(f"Проблемная строка: {json_string}")
                
        return clean_list_of_dicts

    def get_sell_event_data(self, item_name):
        """Получение финальной структуры данных предмета"""
        sales_history = self.parse_sales_history(item_name)
        sell_orders = self.parse_sell_orders(item_name)
        buy_orders = self.parse_buy_orders(item_name)
        return self.data_struct(market="white_market", event_type='sell', item_name=item_name, price=sell_orders[0]['price'], sales_history=sales_history, sell_orders=sell_orders, buy_orders=buy_orders)


    def get_buy_event_data(self, item_name):
        """Получение финальной структуры данных предмета"""
        sell_orders = self.parse_sell_orders(item_name)
        return self.data_struct(market="white_market", event_type='buy', item_name=item_name, price=sell_orders[0]['price'],  sell_orders=sell_orders)


if __name__ == "__main__":
    wm = WhiteMarket()
    data = wm.get_sell_event_data('★ Talon Knife | Slaughter (Factory New)')
    print(data)