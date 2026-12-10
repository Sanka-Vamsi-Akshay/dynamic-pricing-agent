from decimal import Decimal

from services.margin_calculator import generate_margin_report

from services.pricing_engine import UNDERCUT_AMOUNT


def detect_stock_alerts(previous_competitors, current_competitors):
    """Detect competitors that have recently gone out of stock."""

    previous_stock = {
        competitor["platform"]: competitor["in_stock"]
        for competitor in previous_competitors
    }

    alerts = []

    for competitor in current_competitors:

        platform = competitor["platform"]

        if (
            previous_stock.get(platform) is True
            and competitor["in_stock"] is False
        ):

            alerts.append({
                "type": "COMPETITOR_OUT_OF_STOCK",
                "platform": platform,
                "previous_status": "IN_STOCK",
                "current_status": "OUT_OF_STOCK",
                "message": (
                    f"{platform} has gone out of stock. "
                    "Evaluate temporary price increase."
                )
            })

    return alerts


def apply_stock_based_pricing(
    product,
    decision,
    alerts,
    catalog_price
):
    """Recommend a temporary price increase when appropriate."""

    # No stock transition detected
    if not alerts:
        return decision

    # Do not override financial safety warnings
    if decision["strategy"] == "MANUAL_REVIEW":
        return decision

    cheapest = decision["cheapest_competitor"]

    # No available competitor for price comparison
    if cheapest is None:
        return decision

    current_price = Decimal(
        str(product["current_price"])
    )

    minimum_safe_price = Decimal(
        str(decision["minimum_safe_price"])
    )

    competitor_price = Decimal(
        str(cheapest["effective_price"])
    )

    maximum_price = Decimal(str(catalog_price))

    # Remain competitive and respect the catalog price cap
    candidate_price = min(
        competitor_price - UNDERCUT_AMOUNT,
        maximum_price
    )

    # Only increase the price when financially safe
    if (
        candidate_price > current_price
        and candidate_price >= minimum_safe_price
    ):

        updated_decision = decision.copy()

        updated_decision["recommended_price"] = float(
            candidate_price
        )

        updated_decision["strategy"] = "TEMPORARY_INCREASE"

        platforms = ", ".join(
            alert["platform"] for alert in alerts
        )

        updated_decision["reason"] = (
            f"{platforms} went out of stock. "
            f"Temporarily increasing price while remaining "
            f"competitive against {cheapest['platform']}. "
            "Floor price and target margin are satisfied."
        )

        updated_decision["margin_report"] = (
            generate_margin_report(
                float(current_price),
                float(candidate_price),
                product["cost_price"]
            )
        )

        return updated_decision

    return decision