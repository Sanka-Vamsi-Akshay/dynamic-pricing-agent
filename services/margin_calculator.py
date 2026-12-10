from decimal import Decimal, ROUND_UP, ROUND_HALF_UP


def calculate_profit(selling_price, cost_price):
    """Calculate gross profit per unit."""
    price = Decimal(str(selling_price))
    cost = Decimal(str(cost_price))

    return float(price - cost)


def calculate_margin(selling_price, cost_price):
    """Calculate gross profit margin percentage."""
    price = Decimal(str(selling_price))
    cost = Decimal(str(cost_price))

    if price <= 0:
        raise ValueError("Selling price must be positive.")

    if cost < 0:
        raise ValueError("Cost price cannot be negative.")

    margin = ((price - cost) / price) * 100

    return float(
        margin.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )
    )


def calculate_minimum_safe_price(
    cost_price, floor_price, target_margin
):
    """Calculate the minimum price satisfying both limits."""
    cost = Decimal(str(cost_price))
    floor = Decimal(str(floor_price))
    margin = Decimal(str(target_margin))

    if cost < 0 or floor <= 0:
        raise ValueError("Invalid cost or floor price.")

    if not 0 <= margin < 100:
        raise ValueError(
            "Target margin must be between 0 and 100."
        )

    margin_based_price = cost / (1 - margin / 100)

    safe_price = max(floor, margin_based_price)

    return float(
        safe_price.quantize(
            Decimal("0.01"),
            rounding=ROUND_UP
        )
    )


def generate_margin_report(
    old_price, new_price, cost_price
):
    """Compare financial impact before and after repricing."""
    old_profit = calculate_profit(old_price, cost_price)
    new_profit = calculate_profit(new_price, cost_price)

    old_margin = calculate_margin(old_price, cost_price)
    new_margin = calculate_margin(new_price, cost_price)

    return {
        "old_price": old_price,
        "new_price": new_price,
        "cost_price": cost_price,
        "price_change": round(new_price - old_price, 2),
        "old_profit": old_profit,
        "new_profit": new_profit,
        "profit_variance": round(new_profit - old_profit, 2),
        "old_margin": old_margin,
        "new_margin": new_margin,
        "margin_variance": round(new_margin - old_margin, 2)
    }