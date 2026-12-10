from datetime import datetime, timezone


def generate_action_payload(decision):
    """Generate a structured pricing update action."""

    current_price = decision["current_price"]
    recommended_price = decision["recommended_price"]
    strategy = decision["strategy"]

    margin = decision["margin_report"]

    if strategy == "MANUAL_REVIEW":
        action = "MANUAL_REVIEW"

    elif recommended_price != current_price:
        action = "UPDATE_PRICE"

    else:
        action = "NO_CHANGE"

    payload = {
        "action": action,
        "sku": decision["sku"],
        "product_name": decision["product_name"],
        "currency": "INR",
        "current_price": current_price,
        "new_price": recommended_price,
        "price_change": margin["price_change"],
        "strategy": strategy,
        "reason": decision["reason"],

        "financial_constraints": {
            "floor_price": decision["floor_price"],
            "target_margin": decision["target_margin"],
            "minimum_safe_price": decision[
                "minimum_safe_price"
            ]
        },

        "financial_impact": {
            "old_profit": margin["old_profit"],
            "new_profit": margin["new_profit"],
            "profit_variance": margin["profit_variance"],
            "old_margin": margin["old_margin"],
            "new_margin": margin["new_margin"],
            "margin_variance": margin["margin_variance"]
        },

        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "execution_status": "NOT_EXECUTED"
    }

    return payload