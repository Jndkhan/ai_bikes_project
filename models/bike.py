from dataclasses import dataclass, field
from typing import Any


@dataclass
class Bike:
    name: str
    price: float
    quantity: int
    description: str
    image_urls: list[str] = field(default_factory=list)
    category: str = "Other"
    bike_id: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name.strip(),
            "price": float(self.price),
            "quantity": int(self.quantity),
            "description": self.description.strip(),
            "image_urls": list(self.image_urls),
            "category": self.category,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any], bike_id: str | None = None):
        return cls(
            name=data.get("name", ""),
            price=float(data.get("price", 0)),
            quantity=int(data.get("quantity", 0)),
            description=data.get("description", ""),
            image_urls=data.get("image_urls") or [],
            category=data.get("category", "Other"),
            bike_id=bike_id,
        )
