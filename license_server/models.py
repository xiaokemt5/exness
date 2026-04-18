from dataclasses import dataclass
from datetime import datetime


@dataclass
class User:
    id: int
    name: str
    email: str
    license_key: str
    expires_at: datetime
    is_active: bool
    created_at: datetime
