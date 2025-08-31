import uuid

class Payments:
    def __init__(self, data: dict):
        self.id = str(uuid.uuid4())
        self.sale_id: str = data.get('sale_id')
        self.payment_method = data.get('payment_method')
        self.amount = data.get('amount')