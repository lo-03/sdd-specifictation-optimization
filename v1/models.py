from dataclasses import dataclass, field
from typing import List, Dict

@dataclass
class Product:
    id: int
    name: str
    pack_size: int
    price: int

    def get_progress(self, current_qty: int) -> Dict:
        """核心業務邏輯：計算循環箱數與百分比"""
        cycle = (current_qty // self.pack_size) + 1
        rem = current_qty % self.pack_size
        percent = (rem / self.pack_size) * 100
        return {
            "cycle": cycle,
            "remainder": rem,
            "percent": percent,
            "is_full": rem == 0 and current_qty > 0
        }

@dataclass
class Demand:
    user: str
    pid: int
    qty: int
    status: str = "pending"

@dataclass
class Order:
    id: int
    user: str
    items: List[Dict]
    total_price: int