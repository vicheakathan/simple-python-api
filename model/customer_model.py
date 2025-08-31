from dataclasses import dataclass, field
import uuid

from pydantic import BaseModel

@dataclass
class Customers:
    def __init__(self, data: dict):
        self.id = str(uuid.uuid4())
        self.name = data.get('name')
        self.email = data.get('email')
        self.phone_number = data.get('phone_number', 'N/A')
        self.address = data.get('address')
        self.city = data.get('city')
        self.postal_code = data.get('postal_code')