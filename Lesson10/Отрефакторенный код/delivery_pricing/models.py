from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum


# StrEnum перечисляет допустимые тарифы со строковыми значениями (Python 3.11+).
class ServiceLevel(StrEnum):
    STANDARD = "standard"
    EXPRESS = "express"
    OVERNIGHT = "overnight"
    INTERNATIONAL = "international"


# dataclass создаёт конструктор и сравнение; frozen запрещает обычное изменение полей.
@dataclass(frozen=True)
class Shipment:
    weight_kg: Decimal
    distance_km: int
    service: ServiceLevel
    fragile: bool = False
    discount_percent: Decimal = Decimal("0")

    def __post_init__(self) -> None:
        # Вызывается после создания: недопустимые данные вызывают ValueError.
        # Аннотации типов сами не проверяют вход во время работы.
        if self.weight_kg <= 0:
            raise ValueError("Вес должен быть больше нуля")
        if self.distance_km <= 0:
            raise ValueError("Расстояние должно быть больше нуля")
        if not Decimal("0") <= self.discount_percent <= Decimal("50"):
            raise ValueError("Скидка должна быть от 0 до 50 процентов")


# Quote — результат расчёта; Shipment выше описывает входные данные.
@dataclass(frozen=True)
class Quote:
    total: Decimal
    currency: str = "RUB"
