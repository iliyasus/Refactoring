from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from delivery_pricing.models import Quote, ServiceLevel, Shipment

# Decimal из строк подходит для денежных расчётов: у float бывают двоичные погрешности.
CENT = Decimal("0.01")
DISCOUNT_LIMIT = Decimal("100")
FRAGILE_FEE = Decimal("3.00")


# Rate хранит базовую ставку и цену за килограмм и километр.
@dataclass(frozen=True)
class Rate:
    base: Decimal
    per_kg: Decimal
    per_km: Decimal

    def calculate(self, shipment: Shipment) -> Decimal:
        return (
            self.base
            + self.per_kg * shipment.weight_kg
            + self.per_km * shipment.distance_km
        )


# Диспетчеризация словарём заменяет цепочку if/elif: тариф выбирает объект Rate.
# Это альтернатива классической Strategy, а не отдельные классы для каждого тарифа.
RATES: dict[ServiceLevel, Rate] = {
    ServiceLevel.STANDARD: Rate(Decimal("4.50"), Decimal("1.25"), Decimal("0.08")),
    ServiceLevel.EXPRESS: Rate(Decimal("8.00"), Decimal("1.75"), Decimal("0.12")),
    ServiceLevel.OVERNIGHT: Rate(Decimal("15.00"), Decimal("2.50"), Decimal("0.20")),
    ServiceLevel.INTERNATIONAL: Rate(
        Decimal("25.00"), Decimal("4.00"), Decimal("0.35")
    ),
}


def calculate_quote(shipment: Shipment) -> Quote:
    # Без input, print и файлов: тест передаёт посылку и проверяет результат.
    subtotal = RATES[shipment.service].calculate(shipment)
    if shipment.fragile:
        subtotal += FRAGILE_FEE
    multiplier = Decimal("1") - shipment.discount_percent / DISCOUNT_LIMIT
    # Сначала доплата за хрупкость, затем скидка и округление до копеек.
    # Например, express: (8 + 2*1.75 + 50*0.12 + 3) * 0.9 = 18.45.
    total = (subtotal * multiplier).quantize(CENT, rounding=ROUND_HALF_UP)
    return Quote(total=total)
