import json
import time
from collect_data.collect_dmarket import DMarket
from collect_data.collect_market_csgo import MarketCSGO
from collect_data.collect_waxpeer import Waxpeer
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
from itertools import cycle



def collect_data(market_index, items):

    markets = [DMarket, Waxpeer, MarketCSGO]
    market = markets[market_index]
    
    all_data = []
    with open('cfg.json', 'r') as f:
        cfg = json.load(f)

    market_classes = []
    for i, account in enumerate(cfg):
        market_name = market.__name__.upper()
        market_classes.append(market(account[market_name], account['PROXIES']))

    with ThreadPoolExecutor(max_workers=100) as executor:
        market_cycle = cycle(market_classes)
        cyclic_items = []
        
        for item in items:
            market_class = next(market_cycle)
            cyclic_items.append((market_class, item))
            
            if len(cyclic_items) >= len(market_classes):
                futures = [executor.submit(item[0].get_sell_event_data, item[1]) for item in cyclic_items]

                for future in as_completed(futures):
                    print(1)
                    all_data.append(future.result())
                time.sleep(1)
                cyclic_items = []
    return all_data


def main(markets, items):
    with ProcessPoolExecutor(max_workers=12) as executor:
        all_data = []
        futures = [executor.submit(collect_data, i, items) for i,_ in enumerate(markets)]

        for future in as_completed(futures):
            all_data.extend(future.result())
        print(all_data)


if __name__ == "__main__":
    markets = [DMarket, Waxpeer, MarketCSGO]
    items = ["AK-47 | Redline (Field-Tested)", "AWP | Asiimov (Field-Tested)", "Desert Eagle | Blaze (Factory New)"]
    main(markets, items)