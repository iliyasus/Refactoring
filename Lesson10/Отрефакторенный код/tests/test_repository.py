from decimal import Decimal

from delivery_pricing.models import ServiceLevel, Shipment
from delivery_pricing.pricing import calculate_quote
from delivery_pricing.repository import CsvQuoteRepository


def test_csv_repository_saves_and_reads_quotes(tmp_path) -> None:
    repository = CsvQuoteRepository(tmp_path / "quotes.csv")
    shipment = Shipment(Decimal("2"), 50, ServiceLevel.EXPRESS, fragile=True)
    quote = calculate_quote(shipment)

    repository.save(shipment, quote)
    repository.save(shipment, quote)

    assert repository.list_quotes() == [quote, quote]


def test_csv_repository_returns_empty_list_for_missing_file(tmp_path) -> None:
    repository = CsvQuoteRepository(tmp_path / "missing.csv")

    assert repository.list_quotes() == []
