from decimal import Decimal

from services.margin_calculator import (
    calculate_minimum_safe_price,
    generate_margin_report
)


UNDERCUT_AMOUNT = Decimal("1.00")


def get_available_competitors(competitors):
    """Filter available competitors and calculate effective prices."""

    available = []

    for competitor in competitors:

        if not competitor["in_stock"]:
            continue

        price = Decimal(str(competitor["price"]))
        shipping = Decimal(
            str(competitor.get("shipping_fee", 0))
        )

        if price <= 0 or shipping < 0:
            raise ValueError("Invalid competitor price or shipping fee.")

        effective_price = price + shipping

        available.append({
            **competitor,
            "effective_price": float(effective_price)
        })

    return available


def recommend_price(product, competitors):
    """Recommend a financially safe selling price."""

    current_price = Decimal(str(product["current_price"]))
    cost_price = product["cost_price"]
    floor_price = product["floor_price"]
    target_margin = product["target_margin"]

    if current_price <= 0:
        raise ValueError("Current selling price must be positive.")

    minimum_safe_price = Decimal(str(
        calculate_minimum_safe_price(
            cost_price,
            floor_price,
            target_margin
        )
    ))

    available = get_available_competitors(competitors)

    cheapest = min(
        available,
        key=lambda item: item["effective_price"],
        default=None
    )

    recommended_price = current_price
    strategy = "STAY_FIRM"
    reason = ""

    # Rule 1: Existing price violates financial limits
    if current_price < minimum_safe_price:

        strategy = "MANUAL_REVIEW"

        reason = (
            "Current selling price is below the minimum "
            "safe price. Manual review is required."
        )

    # Rule 2: No available competitors
    elif cheapest is None:

        reason = (
            "No in-stock competitors are available. "
            "Keeping the current price."
        )

    else:

        competitor_price = Decimal(
            str(cheapest["effective_price"])
        )

        undercut_price = competitor_price - UNDERCUT_AMOUNT

        # Rule 3: Our price is already competitive
        if current_price <= competitor_price:

            reason = (
                "Current price is already equal to or lower "
                "than the cheapest available competitor."
            )

        # Rule 4: Undercutting is financially safe
        elif undercut_price >= minimum_safe_price:

            recommended_price = undercut_price
            strategy = "UNDERCUT"

            reason = (
                f"Undercutting {cheapest['platform']} by Rs. 1. "
                "Floor price and target margin are satisfied."
            )

        # Rule 5: Matching is financially safe
        elif competitor_price >= minimum_safe_price:

            recommended_price = competitor_price
            strategy = "MATCH"

            reason = (
                f"Matching {cheapest['platform']}. "
                "Undercutting would violate financial limits."
            )

        # Rule 6: Neither strategy is financially safe
        else:

            reason = (
                "Matching or undercutting the competitor "
                "would violate the floor price or target margin. "
                "Keeping the current price."
            )

    margin_report = generate_margin_report(
        float(current_price),
        float(recommended_price),
        cost_price
    )

    return {
        "sku": product["sku"],
        "product_name": product["name"],
        "current_price": float(current_price),
        "recommended_price": float(recommended_price),
        "floor_price": floor_price,
        "target_margin": target_margin,
        "minimum_safe_price": float(minimum_safe_price),
        "strategy": strategy,
        "reason": reason,
        "cheapest_competitor": cheapest,
        "available_competitors": available,
        "margin_report": margin_report
    }