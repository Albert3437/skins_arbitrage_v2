from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field
import pandas as pd
import numpy as np
# --- Наша модель, которую мы определили ранее ---
class MarketStruct(BaseModel):
    """
    Единая модель, использующая только базовые типы Python.
    """
    # --- ОБЯЗАТЕЛЬНЫЕ ПОЛЯ ---
    item_id: int = None
    market: str
    item_name: str
    collected_at: datetime = Field(default_factory=datetime.now)

    # --- ОПЦИОНАЛЬНЫЕ ПОЛЯ ---
    event_type: str = None
    price: Optional[float] = None  # Цена в долларах США
    quantity: Optional[int] = None  # Количество предметов
    float_value: Optional[float] = None
    paint_seed: Optional[int] = None
    item_id: Optional[str] = None

    # --- СЛОЖНЫЕ ПОЛЯ ---
    # tuple(price, quantity)
    buy_orders: Optional[List[Dict]] = None
    sell_orders: Optional[List[Dict]] = None
    sales_history: Optional[List[Dict]] = None


if __name__ == '__main__':
    pass
    