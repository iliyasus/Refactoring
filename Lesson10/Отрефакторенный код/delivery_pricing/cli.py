import argparse
from collections.abc import Sequence
from decimal import Decimal

from delivery_pricing.models import ServiceLevel, Shipment
from delivery_pricing.pricing import calculate_quote


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Рассчитать стоимость доставки")
    parser.add_argument("--weight", type=Decimal, required=True, help="Вес в кг")
    parser.add_argument("--distance", type=int, required=True, help="Расстояние в км")
    parser.add_argument(
        "--service",
        choices=[service.value for service in ServiceLevel],
        default=ServiceLevel.STANDARD.value,
    )
    parser.add_argument("--fragile", action="store_true", help="Хрупкий груз")
    parser.add_argument("--discount", type=Decimal, default=Decimal("0"))
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        shipment = Shipment(
            weight_kg=args.weight,
            distance_km=args.distance,
            service=ServiceLevel(args.service),
            fragile=args.fragile,
            discount_percent=args.discount,
        )
    except ValueError as error:
        parser.error(str(error))
    quote = calculate_quote(shipment)
    print(f"Стоимость: {quote.total} {quote.currency}")
    return 0
