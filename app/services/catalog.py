from dataclasses import dataclass
from app.schemas.orders import OrderItemIn


@dataclass(frozen=True)
class Offer:
    id: str
    quantity: int
    total_price: int
    label_ar: str


@dataclass(frozen=True)
class Product:
    id: str
    slug: str
    name_ar: str
    name_en: str
    sku: str
    offer_ids: tuple[str, ...] = ("one", "two", "three")


PRODUCTS: dict[str, Product] = {
    "dish_drying_rack": Product(
        id="dish_drying_rack",
        slug="over-sink-dish-drying-rack",
        name_ar="منظم تجفيف الصحون فوق الحوض",
        name_en="Over-Sink Dish Drying Organizer",
        sku="DAFA-DR-2658",
    ),
    "rice_dispenser": Product(
        id="rice_dispenser",
        slug="rice-dispenser",
        name_ar="حافظة الأرز الذكية مع كوب قياس",
        name_en="Smart Rice Storage Dispenser with Measuring Cup",
        sku="DAFA-RD-7394",
    ),
    "vegetable_cutter": Product(
        id="vegetable_cutter",
        slug="vegetable-cutter-set",
        name_ar="قطاعة الخضار 12 في 1 مع السلة والحافظة",
        name_en="12-in-1 Vegetable Chopper Set",
        sku="DAFA-VC-4821",
    ),
    "mini_portable_blender": Product(
        id="mini_portable_blender",
        slug="mini-portable-blender-pink",
        name_ar="خلاط عصير محمول ميني وردي",
        name_en="Mini Portable Blender Mixer Pink",
        sku="MP-CUQRQUGWOOXD",
        offer_ids=("one", "two"),
    ),
    "electric_meat_grinder": Product(
        id="electric_meat_grinder",
        slug="electric-meat-grinder",
        name_ar="فرامة لحم كهربائية متعددة الاستخدامات",
        name_en="Original Multi-Function Electric Meat Grinder",
        sku="MP-SQYBI6TBLBHD",
        offer_ids=("one",),
    ),
}

OFFERS: dict[str, Offer] = {
    "one": Offer(id="one", quantity=1, total_price=199, label_ar="قطعة واحدة"),
    "two": Offer(id="two", quantity=2, total_price=279, label_ar="قطعتين"),
    "three": Offer(id="three", quantity=3, total_price=349, label_ar="3 قطع"),
    "upsell_99": Offer(id="upsell_99", quantity=1, total_price=99, label_ar="عرض خاص"),
}

OfferPriceMap = dict[str, dict[str, int]]
MarketDetailMap = dict[str, dict[str, str | float]]


def calculate_items(
    items: list[OrderItemIn],
    offer_prices: OfferPriceMap | None = None,
    product_details: MarketDetailMap | None = None,
) -> list[dict]:
    return [calculate_item(item.product_id, item.offer_id, offer_prices, product_details) for item in items]


def calculate_item(
    product_id: str,
    offer_id: str,
    offer_prices: OfferPriceMap | None = None,
    product_details: MarketDetailMap | None = None,
) -> dict:
    product = PRODUCTS.get(product_id)
    offer = OFFERS.get(offer_id)
    if product is None:
        raise ValueError(f"Unknown product_id: {product_id}")
    if offer is None:
        raise ValueError(f"Unknown offer_id: {offer_id}")
    if offer.id != "upsell_99" and offer.id not in product.offer_ids:
        raise ValueError(f"Offer is not available for product_id: {product_id}")
    total_price = offer_prices.get(product.id, {}).get(offer.id, offer.total_price) if offer_prices else offer.total_price
    return _item_payload(product, offer.id, offer.quantity, _unit_price(total_price, offer.quantity), total_price, product_details)


def _item_payload(
    product: Product,
    offer_id: str,
    quantity: int,
    unit_price: float,
    total_price: int,
    product_details: MarketDetailMap | None = None,
) -> dict:
    detail = (product_details or {}).get(product.id, {})
    return {
        "product_id": product.id,
        "title_ar": product.name_ar,
        "sku": str(detail.get("sku") or product.sku),
        "warehouse": str(detail.get("warehouse") or ""),
        "offer_id": offer_id,
        "quantity": quantity,
        "unit_price": unit_price,
        "total_price": total_price,
    }


def _unit_price(total_price: int, quantity: int) -> float:
    return round(total_price / quantity, 2)
