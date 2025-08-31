from dataclasses import dataclass, field
import uuid

from pydantic import BaseModel

@dataclass
class Products:
    def __init__(self, data: dict):
        self.id = str(uuid.uuid4())
        self.name = data.get("name")
        self.price= data.get("price")
        self.stock_quantity = data.get("stock_quantity") or 0
        self.category_id = data.get("category_id")
