# fast-hotels

Search Google Hotels from Python and parse the returned HTML into hotel names, prices, ratings, amenities and links. The parser depends on the page layout. Results can be incomplete or out of date, so confirm availability and currency with the provider.

## Install from this checkout

In a virtual environment, run these commands from the repository root.

```sh
python -m pip install .
python -m playwright install chromium
```

The default search starts with an HTTP request. Chromium is used by the Playwright modes and can also be needed if parsing fails. For local filter creation and offline tests, the browser download is optional.

## Build a search

```python
from datetime import date, timedelta

from fast_hotels import Guests, HotelData, create_filter, get_hotels

checkin = date.today() + timedelta(days=30)
stay = HotelData(
    checkin_date=checkin.isoformat(),
    checkout_date=(checkin + timedelta(days=2)).isoformat(),
    location="Tokyo",
    room_type="standard",
)
guests = Guests(adults=2)
query = create_filter(hotel_data=[stay], guests=guests)
print(query.as_b64().decode("ascii"))
```

The code above encodes the filter locally. To make a live search, continue in the same Python session.

```python
result = get_hotels(
    hotel_data=[stay], guests=guests, room_type="standard",
    amenities=["wifi"], sort_by="rating", limit=5,
)
for hotel in result.hotels:
    print(hotel.name, hotel.price, hotel.rating, hotel.url)
```

- Choose `standard`, `deluxe` or `suite` for the room type. The default is `standard`.
- Use a city or an IATA code. Three-letter codes trigger an airport CSV lookup. If the mapping is unavailable, the original code is used.
- The default ranking uses rating divided by price. Both `sort_by="rating"` and `sort_by="price"` sort from highest to lowest. A positive `limit` applies after sorting.
- `lowest_price` and `current_price` both report the lowest positive price among the returned hotels. Ratings and URLs can be missing. The fallback parser may infer names from nearby text or assign a numbered placeholder.
- `fetch_mode` accepts `common`, `fallback`, `force-fallback` and `local`. All search modes use the network. If no hotels can be parsed, the search can raise `RuntimeError`.

## Build and test

```sh
python -m pip install -e ".[test]" build
python -m pytest -m "not live"
python -m build
```

The offline tests cover package imports, protobuf serialization, location validation and response parsing. Run `python -m pytest -m live` separately to check current hotel results and airport data. Live results depend on external services. Running `python -m pytest` includes both groups.

## Source layout

`filter.py` and `hotels_impl.py` build the request using the schema in `hotels.proto` and its generated Python module. `core.py` fetches and parses results. `schema.py` defines `Hotel` and `Result`, and `utils.py` handles airport lookups. The two Playwright adapters live alongside these modules in [fast_hotels](fast_hotels/).

## License

[MIT](LICENSE)
