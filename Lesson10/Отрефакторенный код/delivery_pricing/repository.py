import csv
from decimal import Decimal
from pathlib import Path

from delivery_pricing.models import Quote, Shipment

FIELDS = ("weight_kg", "distance_km", "service", "fragile", "discount_percent", "total")


class CsvQuoteRepository:
    def __init__(self, path: Path) -> None:
        self.path = path

    def save(self, shipment: Shipment, quote: Quote) -> None:
        needs_header = not self.path.exists() or self.path.stat().st_size == 0
        with self.path.open("a", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            if needs_header:
                writer.writeheader()
            writer.writerow(
                {
                    "weight_kg": shipment.weight_kg,
                    "distance_km": shipment.distance_km,
                    "service": shipment.service.value,
                    "fragile": shipment.fragile,
                    "discount_percent": shipment.discount_percent,
                    "total": quote.total,
                }
            )

    def list_quotes(self) -> list[Quote]:
        if not self.path.exists():
            return []
        with self.path.open("r", encoding="utf-8", newline="") as file:
            return [Quote(total=Decimal(row["total"])) for row in csv.DictReader(file)]
