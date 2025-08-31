import uuid
from datetime import datetime
class Users:
    def __init__(self, data: dict):
        self.id = str(uuid.uuid4())
        self.username: str = data.get('username')
        self.email = data.get('email')
        self.password = data.get('password')
        self.date = datetime.now()
        self.last_login = datetime.now()