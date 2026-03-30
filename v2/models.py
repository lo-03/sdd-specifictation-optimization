from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Optional

@dataclass
class Product:
    id: int
    name: str
    pack_size: int
    price: int

    def get_progress(self, current_qty: int) -> Dict:
        # 計算下一箱還差多少
        rem = current_qty % self.pack_size
        needed = self.pack_size - rem if rem != 0 else 0
        percent = (rem / self.pack_size) * 100
        
        return {
            "cycle": (current_qty // self.pack_size) + (1 if rem > 0 else 0),
            "total_qty": current_qty,
            "needed": needed,
            "percent": percent,
            "is_full": current_qty >= self.pack_size  # 滿足至少一箱門檻
        }

@dataclass
class Demand:
    user: str
    pid: int
    qty: int
    # 預設使用目前時間，但允許從 storage 讀取舊資料時傳入 None
    timestamp: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

@dataclass
class Order:
    id: int
    user: str
    items: List[Dict]
    total_price: int