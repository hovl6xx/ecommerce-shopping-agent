"""Product data model."""
from dataclasses import dataclass, field


@dataclass
class Product:
    id: str
    name: str
    category: str
    brand: str
    price: float
    description: str
    specifications: str = ""
    features: list[str] = field(default_factory=list)
    image_url: str = ""

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "brand": self.brand,
            "price": self.price,
            "description": self.description,
            "specifications": self.specifications,
            "features": self.features,
            "image_url": self.image_url,
        }

    def to_search_text(self) -> str:
        """Compose searchable text for embedding."""
        parts = [
            self.name,
            self.brand,
            self.category,
            self.description,
            self.specifications,
            " ".join(self.features),
        ]
        return " ".join(p for p in parts if p)
