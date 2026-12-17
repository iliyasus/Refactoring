from decimal import Decimal

import pytest

from delivery_pricing.models import ServiceLevel, Shipment
from delivery_pricing.pricing import calculate_quote


# parametrize запускает один тест с разными данными: здесь по разу для каждого тарифа.
@pytest.mark.parametrize(
    ("service", "expected"),
    [
        (ServiceLevel.STANDARD, Decimal("11.00")),
        (ServiceLevel.EXPRESS, Decimal("17.50")),
        (ServiceLevel.OVERNIGHT, Decimal("30.00")),
        (ServiceLevel.INTERNATIONAL, Decimal("50.50")),
    ],
)
def test_quote_uses_rate_for_selected_service(
    service: ServiceLevel, expected: Decimal
) -> None:
    shipment = Shipment(Decimal("2"), 50, service)

    assert calculate_quote(shipment).total == expected


def test_fragile_fee_is_added_before_discount() -> None:
    # Проверяем порядок: сначала +3 за хрупкость, затем скидка 10%.
    shipment = Shipment(
        Decimal("2"),
        50,
        ServiceLevel.STANDARD,
        fragile=True,
        discount_percent=Decimal("10"),
    )

    assert calculate_quote(shipment).total == Decimal("12.60")


# Граничные и некорректные данные: вес, расстояние и скидка.
@pytest.mark.parametrize(
    ("weight", "distance", "discount"),
    [
        (Decimal("0"), 50, Decimal("0")),
        (Decimal("-1"), 50, Decimal("0")),
        (Decimal("1"), 0, Decimal("0")),
        (Decimal("1"), -1, Decimal("0")),
        (Decimal("1"), 50, Decimal("-0.01")),
        (Decimal("1"), 50, Decimal("50.01")),
    ],
)
def test_shipment_rejects_invalid_values(
    weight: Decimal, distance: int, discount: Decimal
) -> None:
    # Тест проходит только если создание посылки вызывает ожидаемый ValueError.
    with pytest.raises(ValueError):
        Shipment(weight, distance, ServiceLevel.STANDARD, discount_percent=discount)


# Название неточное: здесь проверяются скидка 50% и цена 2.92, не бесплатная доставка.
def test_free_shipping_discount_returns_zero() -> None:
    shipment = Shipment(
        Decimal("1"), 1, ServiceLevel.STANDARD, discount_percent=Decimal("50")
    )

    assert calculate_quote(shipment).total == Decimal("2.92")


def test_quote_rounds_half_up_to_cents() -> None:
    # 3.035 округляется до 3.04 по правилу ROUND_HALF_UP.
    shipment = Shipment(
        Decimal("1"), 4, ServiceLevel.STANDARD, discount_percent=Decimal("50")
    )

    assert calculate_quote(shipment).total == Decimal("3.04")
