from dataclasses import dataclass
from datetime import date

@dataclass
class Transaction:
    day: date
    description: str
    amount: float      # in original currency
    currency: str
