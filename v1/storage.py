import json
import os
from abc import ABC, abstractmethod
from models import Product, Demand, Order

class BaseStorage(ABC):
    @abstractmethod
    def load(self): pass
    @abstractmethod
    def save(self): pass
    @abstractmethod
    def add_product(self, p: Product): pass
    @abstractmethod
    def add_demand(self, d: Demand): pass

class JSONStorage(BaseStorage):
    def __init__(self, filename="storage.json"):
        # 確保路徑永遠在 v1 資料夾內
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.path = os.path.join(base_dir, filename)
        self.data = {"products": {}, "demands": [], "orders": []}
        self.load()

    def load(self):
        if os.path.exists(self.path):
            try:
                with open(self.path, 'r', encoding='utf-8') as f:
                    raw = json.load(f)
                    # 重新組裝成物件
                    self.data["products"] = {int(k): Product(**v) for k, v in raw.get("products", {}).items()}
                    self.data["demands"] = [Demand(**d) for d in raw.get("demands", [])]
                    self.data["orders"] = [Order(**o) for o in raw.get("orders", [])]
            except Exception as e:
                print(f"⚠️ 讀取錯誤，初始化資料庫: {e}")

    def save(self):
        with open(self.path, 'w', encoding='utf-8') as f:
            # 轉換為字典存檔
            out = {
                "products": {k: v.__dict__ for k, v in self.data["products"].items()},
                "demands": [d.__dict__ for d in self.data["demands"]],
                "orders": [o.__dict__ for o in self.data["orders"]]
            }
            json.dump(out, f, indent=4, ensure_ascii=False)

    def add_product(self, p: Product):
        if p.id == 0:
            p.id = max(self.data["products"].keys() or [0]) + 1
        self.data["products"][p.id] = p
        self.save()
        return p.id

    def add_demand(self, d: Demand):
        self.data["demands"].append(d)
        self.save()

    def delete_product(self, pid: int):
        """刪除商品及其相關認購"""
        if pid in self.data["products"]:
            del self.data["products"][pid]
            # 連帶刪除相關認購 (這就是前瞻性設計：考慮資料關聯性)
            self.data["demands"] = [d for d in self.data["demands"] if d.pid != pid]
            self.save()
            return True
        return False

    def remove_demand(self, pid: int, user: str):
        """取消特定使用者的認購"""
        initial_len = len(self.data["demands"])
        self.data["demands"] = [d for d in self.data["demands"] if not (d.pid == pid and d.user == user)]
        if len(self.data["demands"]) < initial_len:
            self.save()
            return True
        return False