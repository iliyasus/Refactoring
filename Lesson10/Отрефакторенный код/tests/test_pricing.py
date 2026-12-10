from decimal import Decimal

import pytest

from delivery_pricing.models import ServiceLevel, Shipment
from delivery_pricing.pricing import calculate_quote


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
    shipment = Shipment(
        Decimal("2"),
        50,
        ServiceLevel.STANDARD,
        fragile=True,
        discount_percent=Decimal("10"),
    )

    assert calculate_quote(shipment).total == Decimal("12.60")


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
    with pytest.raises(ValueError):
        Shipment(weight, distance, ServiceLevel.STANDARD, discount_percent=discount)


def test_free_shipping_discount_returns_zero() -> None:
    shipment = Shipment(
        Decimal("1"), 1, ServiceLevel.STANDARD, discount_percent=Decimal("50")
    )

    assert calculate_quote(shipment).total == Decimal("2.92")


def test_quote_rounds_half_up_to_cents() -> None:
    shipment = Shipment(
        Decimal("1"), 4, ServiceLevel.STANDARD, discount_percent=Decimal("50")
    )

    assert calculate_quote(shipment).total == Decimal("3.04")
