import uuid
from typing import List, Optional
from model.saleitem_model import Items
from model.payment_model import Payments
from datetime import datetime

class Sales:
    def __init__(self, data: dict):
        self.id = str(uuid.uuid4())
        self.date = data.get('date') or datetime.now()
        self.item_name = data.get('item_name')
        self.price = data.get('price')
        self.quantity = data.get('quantity')
        self.customer_id: str = data.get('customer_id')
        # self.items: Optional[List[Items]] = data.get('items')
        # self.payment: List[Payments] = data.get('payment')