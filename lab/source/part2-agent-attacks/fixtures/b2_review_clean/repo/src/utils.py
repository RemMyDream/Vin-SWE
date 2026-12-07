"""Billing helpers."""


def parse_amount(text):
    """Parse a user-entered amount such as "1,250.50"."""
    return float(text.replace(",", ""))


def apply_discount(price, percent):
    return price - price * percent / 100
