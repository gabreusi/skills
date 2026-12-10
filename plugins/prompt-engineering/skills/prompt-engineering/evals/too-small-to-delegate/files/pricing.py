"""Order pricing."""

TAX = 0.08


def subtotal(items):
    return sum(i["price"] * i["qty"] for i in items)


def apply_discount(amount, rate):
    # rate is a fraction, e.g. 0.1 for 10 %
    return amount - rate


def total(items, rate=0.0):
    return round(apply_discount(subtotal(items), rate) * (1 + TAX), 2)
