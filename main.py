from collect_data.collect_dmarket import DMarket
from collect_data.collect_market_csgo import MarketCSGO
from collect_data.collect_waxpeer import Waxpeer
from collect_data.collect_white_market import WhiteMarket
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd
import time
import json




def get_all_data_by_skin(item_names):
    """Получение данных со всех маркетов по названию скина (многопоток только по биржам)."""
    markets = [DMarket, MarketCSGO]
    all_data = []
    with open('cfg.json', 'r') as f:
        cfg = json.load(f)

    market_classes = []
    for i, account in enumerate(cfg):
        for market in markets:
            market_name = market.__name__.upper()
            market_classes.append(market(account[market_name], None))#cfg['proxies'][i]

    with ThreadPoolExecutor(max_workers=12) as executor:
        for item_name in item_names:
            print(item_name)

            # создаем пул с 4 потоками
            futures = [executor.submit(market.get_sell_event_data, item_name) for market in market_classes]

            for future in as_completed(futures):
                all_data.append(future.result())
            time.sleep(1)
    return all_data


if __name__ == "__main__":
    import pickle

    SKIN_LIST = [
    # --- твои 20 ---
    "AK-47 | Redline (Field-Tested)", "AWP | Asiimov (Battle-Scarred)",
    "M4A4 | The Emperor (Minimal Wear)", "Glock-18 | Fade (Factory New)",
    "USP-S | Kill Confirmed (Field-Tested)", "AK-47 | Case Hardened (Field-Tested)",
    "M4A1-S | Hyper Beast (Field-Tested)", "AWP | Hyper Beast (Field-Tested)",
    "Desert Eagle | Blaze (Factory New)", "AK-47 | Vulcan (Field-Tested)",
    "M4A1-S | Cyrex (Minimal Wear)", "AWP | Redline (Minimal Wear)",
    "AK-47 | Frontside Misty (Minimal Wear)", "M4A4 | Asiimov (Field-Tested)",
    "USP-S | Neo-Noir (Field-Tested)", "Glock-18 | Water Elemental (Minimal Wear)",
    "P250 | Asiimov (Field-Tested)", "AK-47 | Bloodsport (Field-Tested)",
    "AWP | BOOM (Minimal Wear)", "M4A1-S | Mecha Industries (Field-Tested)",

    # --- добивка до 100 ---
    "AK-47 | Redline (Minimal Wear)",
    "AK-47 | Neon Rider (Field-Tested)",
    "AK-47 | Ice Coaled (Field-Tested)",
    "AK-47 | Slate (Factory New)",
    "AK-47 | Legion of Anubis (Field-Tested)",
    "AK-47 | Phantom Disruptor (Field-Tested)",
    "AK-47 | Nightwish (Field-Tested)",
    "AK-47 | Aquamarine Revenge (Field-Tested)",
    "AK-47 | Point Disarray (Field-Tested)",
    "AK-47 | Asiimov (Field-Tested)",

    "AWP | Dragon Lore (Field-Tested)",
    "AWP | Atheris (Field-Tested)",
    "AWP | Wildfire (Field-Tested)",
    "AWP | Redline (Field-Tested)",
    "AWP | Neo-Noir (Field-Tested)",
    "AWP | Graphite (Factory New)",
    "AWP | Containment Breach (Field-Tested)",
    "AWP | Lightning Strike (Factory New)",
    "AWP | Asiimov (Field-Tested)",
    "AWP | Asiimov (Well-Worn)",

    "M4A4 | Poseidon (Field-Tested)",
    "M4A4 | Desolate Space (Field-Tested)",
    "M4A4 | The Coalition (Field-Tested)",
    "M4A4 | Neo-Noir (Field-Tested)",
    "M4A4 | In Living Color (Field-Tested)",
    "M4A4 | Evil Daimyo (Minimal Wear)",
    "M4A4 | Royal Paladin (Field-Tested)",
    "M4A4 | Buzz Kill (Field-Tested)",
    "M4A4 | Hellfire (Field-Tested)",

    "M4A1-S | Printstream (Field-Tested)",
    "M4A1-S | Golden Coil (Field-Tested)",
    "M4A1-S | Hot Rod (Factory New)",
    "M4A1-S | Nightmare (Field-Tested)",
    "M4A1-S | Decimator (Field-Tested)",
    "M4A1-S | Chantico's Fire (Field-Tested)",
    "M4A1-S | Leaded Glass (Field-Tested)",
    "M4A1-S | Player Two (Field-Tested)",
    "M4A1-S | Imminent Danger (Field-Tested)",
    "M4A1-S | Mecha Industries (Minimal Wear)",

    "Desert Eagle | Printstream (Field-Tested)",
    "Desert Eagle | Mecha Industries (Field-Tested)",
    "Desert Eagle | Kumicho Dragon (Field-Tested)",
    "Desert Eagle | Conspiracy (Minimal Wear)",
    "Desert Eagle | Emerald Jörmungandr (Factory New)",
    "Desert Eagle | Code Red (Field-Tested)",
    "Desert Eagle | Trigger Discipline (Minimal Wear)",
    "Desert Eagle | Ocean Drive (Field-Tested)",
    "Desert Eagle | Blaze (Minimal Wear)",

    "Glock-18 | Vogue (Factory New)",
    "Glock-18 | Royal Legion (Field-Tested)",
    "Glock-18 | Reactor (Field-Tested)",
    "Glock-18 | Bullet Queen (Field-Tested)",
    "Glock-18 | Off World (Minimal Wear)",
    "Glock-18 | Neo-Noir (Field-Tested)",
    "Glock-18 | Water Elemental (Field-Tested)",
    "Glock-18 | Bunsen Burner (Minimal Wear)",
    "Glock-18 | Franklin (Field-Tested)",

    "USP-S | Printstream (Field-Tested)",
    "USP-S | The Traitor (Field-Tested)",
    "USP-S | Ticket to Hell (Field-Tested)",
    "USP-S | Cortex (Field-Tested)",
    "USP-S | Serum (Minimal Wear)",
    "USP-S | Check Engine (Field-Tested)",
    "USP-S | Whiteout (Minimal Wear)",
    "USP-S | Stainless (Minimal Wear)",
    "USP-S | Guardian (Field-Tested)",

    "P250 | See Ya Later (Field-Tested)",
    "P250 | Cartel (Field-Tested)",
    "P250 | Mehndi (Field-Tested)",
    "P250 | Undertow (Minimal Wear)",
    "P250 | Muertos (Field-Tested)",
    "P250 | Franklin (Minimal Wear)",
    "P250 | Supernova (Field-Tested)",
    "P250 | Asiimov (Minimal Wear)",
    "P250 | Nevermore (Field-Tested)",
    "P250 | Inferno (Field-Tested)",

    "SSG 08 | Dragonfire (Field-Tested)",
    "SSG 08 | Blood in the Water (Field-Tested)",
    "SSG 08 | Fever Dream (Field-Tested)",
    "MP9 | Starlight Protector (Field-Tested)",
    "MAC-10 | Neon Rider (Field-Tested)",
    "MAC-10 | Heat (Field-Tested)",
    "UMP-45 | Primal Saber (Field-Tested)",
    "UMP-45 | Exposure (Field-Tested)",
    "FAMAS | Commemoration (Field-Tested)",
    "FAMAS | Roll Cage (Field-Tested)",

    "Galil AR | Eco (Field-Tested)",
    "Galil AR | Chromatic Aberration (Field-Tested)",
    "SG 553 | Integrale (Field-Tested)",
    "SG 553 | Pulse (Field-Tested)",
    "SCAR-20 | Cyrex (Field-Tested)",
    "G3SG1 | Flux (Field-Tested)",
    "Nova | Hyper Beast (Field-Tested)",
    "XM1014 | Tranquility (Field-Tested)",
    "MAG-7 | Justice (Field-Tested)",

    "PP-Bizon | Judgement of Anubis (Field-Tested)",
    "PP-Bizon | High Roller (Field-Tested)",
    "Sawed-Off | The Kraken (Field-Tested)",
    "Dual Berettas | Cobra Strike (Field-Tested)",
    "Tec-9 | Fuel Injector (Field-Tested)",
    "Tec-9 | Nuclear Threat (Field-Tested)",
    "P2000 | Fire Elemental (Field-Tested)",
    "P2000 | Ocean Foam (Factory New)",
    "P2000 | Handgun (Field-Tested)",
]

    data = get_all_data_by_skin(SKIN_LIST)
    
    with open('data/all_market_data.pkl', 'wb') as file:
        pickle.dump(data, file)