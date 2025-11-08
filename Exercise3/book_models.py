from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from collections import Counter, defaultdict
from typing import Iterable, Dict, List, Optional, Tuple


@dataclass(frozen=True)
class Book:
    id: str
    title: str
    author: str
    pages: int
    price: Decimal
    weight_kg: float

@dataclass(frozen=True)
class MusicAlbum:
    id: str
    artist: str
    title: str
    tracks: int
    price: Decimal
    weight_kg: float

@dataclass(frozen=True)
class SoftwareLicense:
    id: str
    name: str
    price: Decimal
    weight_kg: float = 0.0

class ShoppingCart:
    def __init__(self) -> None:
        self.cart_items: List[object] = []
        self.cart_order: List[str] = []

    def add_items(self, product, qty: int = 1) -> None:
        if qty < 1:
            raise ValueError("Quantity of a product must be >= 1")
        for _ in range(qty):
            self.cart_items.append(product)
            self.cart_order.append(product.id)

    def remove_items(self, product_id: str, qty: int = 1) -> int:
        removed, keep = 0, []
        for p in self.cart_items:
            if removed < qty and getattr(p, "id") == product_id:
                removed += 1
            else:
                keep.append(p)
        self.cart_items = keep
        return removed

    def calculate_total_price(self) -> Decimal:
        total = sum((getattr(p, "price") for p in self.cart_items), Decimal("0"))
        return round(total, 2)

    def calculate_total_weight(self) -> float:
        return float(sum(getattr(p, "weight_kg") for p in self.cart_items))

    def get_addition_order(self) -> List[str]:
        return list(self.cart_order)

    def __len__(self) -> int:
        return len(self.cart_items)



def recommend_product_selection(carts: Iterable["ShoppingCart"]) -> Dict[str, Optional[Tuple[str, int]]]:
    after = defaultdict(Counter)
    seen: set[str] = set()

    for cart in carts:
        ids = cart.get_addition_order()
        seen.update(ids)
        for curr, prev in zip(ids[1:], ids[:-1]):
            after[curr][prev] += 1

    out: Dict[str, Optional[Tuple[str, int]]] = {}
    for pid in seen:
        counter = after.get(pid)
        if not counter:
            out[pid] = None
            continue

        top_count = counter.most_common(1)[0][1]
        best_pred = min(p for p, c in counter.items() if c == top_count)
        out[pid] = (best_pred, top_count)

    return out



if __name__ == "__main__":
    b = Book("B001", "Clean Code", "Martin", 432, Decimal("34.90"), 0.75)
    m = MusicAlbum("M001", "Monotonia", "Shakira", 10, Decimal("12.99"), 0.09)
    s = SoftwareLicense("S001", "Pycharm Pro - 1yr", Decimal("99.00"))

    c1, c2 = ShoppingCart(), ShoppingCart()
    c1.add_items(b); c1.add_items(m); c1.add_items(m)
    c2.add_items(b); c2.add_items(m); c2.add_items(s)

    print(len(c1), "items,", c1.calculate_total_price(), "EUR,", c1.calculate_total_weight(), "kg")
    c1.remove_items("M001", 1)
    print("after remove:", c1.calculate_total_price(), "EUR")

    print(recommend_product_selection([c1, c2]))
