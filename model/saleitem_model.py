from dataclasses import dataclass, field
import uuid

from model.product_model import Products

class Items:
    def __init__(self, data: dict):
        self.id = str(uuid.uuid4())
        self.sale_id = data.get('sale_id')
        self.unit_price = data.get('unit_price')
        self.quantity = data.get('quantity')
        self.price = data.get('price')
        self.product_id = data.get('product_id')
       