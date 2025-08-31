import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

# Model for each individual item within a sale
class Item1(BaseModel):
    # 'sale_id' is optional for the incoming payload
    sale_id: Optional[uuid.UUID] = None
    unit_price: float
    quantity: int
    product_id: uuid.UUID

# Model for the payment information
class Payment1(BaseModel):
    payment_method: str
    amount: float

# Model for the entire sale record
class SaleRecord(BaseModel):
    # UUIDs will be validated automatically
    id: uuid.UUID
    # The 'date' field will be parsed into a datetime object
    date: datetime
    item_name: str
    price: float
    customer_id: uuid.UUID
    # This field expects a list of the Item models defined above
    items: List[Item1]
    # This field expects a Payment model
    payment: Payment1