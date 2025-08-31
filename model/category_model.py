from dataclasses import dataclass, field
import uuid

@dataclass
class Categories:
    def __init__(self, data: dict):
        self.id = str(uuid.uuid4())
        self.name = data.get("name")
        self.sku = data.get("sku") or None
        self.slug = data.get("slug") or None