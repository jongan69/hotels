"""Package contract tests that do not contact external services."""

import pytest

import fast_hotels
from fast_hotels import Guests, HotelData, Result, create_filter, get_hotels
from fast_hotels import core, hotels_pb2


def stay(**options):
    return HotelData(
        checkin_date="2030-05-01", checkout_date="2030-05-03",
        location="Tokyo", **options
    )


def test_public_imports():
    for name in fast_hotels.__all__:
        assert hasattr(fast_hotels, name)
    assert Result(hotels=[]).hotels == []


def test_filter_round_trip():
    query = create_filter(hotel_data=[stay()], guests=Guests(adults=2))
    info = hotels_pb2.Info.FromString(query.to_string())
    assert info.room_type == hotels_pb2.STANDARD
    assert info.data[0].location.city == "Tokyo"
    assert list(info.guests.guests) == [hotels_pb2.ADULT, hotels_pb2.ADULT]


def test_explicit_room_type_and_amenities():
    query = create_filter(
        hotel_data=[stay(room_type="suite", amenities=["wifi"])],
        guests=Guests(),
    )
    assert query.pb().room_type == hotels_pb2.SUITE
    assert list(query.pb().amenities) == ["wifi"]
    with pytest.raises(ValueError, match="room_type"):
        create_filter(hotel_data=[stay()], guests=Guests(), room_type="other")


def test_only_airport_codes_request_the_airport_map(monkeypatch):
    lookups = []

    def resolve(code):
        lookups.append(code)
        return "Tokyo"

    monkeypatch.setattr(core, "get_city_from_iata", resolve)
    assert core._validate_location(" Tokyo ") == "Tokyo"
    assert core._validate_location("hnd") == "Tokyo"
    assert lookups == ["hnd"]


def test_search_with_fixture(monkeypatch):
    class Page:
        text = """
        <div class="uaTTDe"><h2 class="BgYkof">North</h2>
            <span>$200</span> now <span>$125</span></div>
        <div class="uaTTDe"><h2 class="BgYkof">South</h2>
            <span>$110</span></div>
        """

    monkeypatch.setattr(core, "fetch", lambda params, location: Page())
    result = get_hotels(
        hotel_data=[stay()], guests=Guests(), sort_by="price", limit=1
    )
    assert [(h.name, h.price) for h in result.hotels] == [("North", 125)]
    assert result.lowest_price == result.current_price == 125
