from agent.state import PricingState
from database.audit_service import (
    save_pricing_decision,
    get_latest_competitor_snapshot
)
from services.action_service import generate_action_payload
from services.data_service import (
    get_product,
    fetch_competitors
)
from services.stock_service import (
    detect_stock_alerts,
    apply_stock_based_pricing
)
from services.pricing_engine import recommend_price


def load_product_node(state: PricingState) -> dict:
    """Retrieve product details and apply user inputs."""

    product = get_product(state["sku"])

    # Override catalog defaults with user-provided values
    for field in [
        "current_price",
        "floor_price",
        "target_margin"
    ]:
        if field in state:
            product[field] = state[field]

    return {
        "sku": product["sku"],
        "product": product
    }


def fetch_competitors_node(state: PricingState) -> dict:
    """Retrieve competitor prices and stock availability."""

    competitors = fetch_competitors(state["sku"])

    return {
        "competitors": competitors
    }


def pricing_decision_node(state: PricingState) -> dict:
    """Execute pricing rules and generate a recommendation."""

    decision = recommend_price(
        state["product"],
        state["competitors"]
    )

    return {
        "decision": decision
    }


def audit_log_node(state: PricingState) -> dict:
    """Save the complete pricing decision and action payload."""

    decision = {
        **state["decision"],
        "alerts": state.get("alerts", []),
        "action_payload": state["action_payload"]
    }

    audit_id = save_pricing_decision(
        decision,
        state["competitors"]
    )

    return {
        "audit_id": audit_id
    }


def action_payload_node(state: PricingState) -> dict:
    """Generate the final pricing action payload."""

    payload = generate_action_payload(
        state["decision"]
    )

    payload["alerts"] = state.get("alerts", [])

    return {
        "action_payload": payload
    }


def stock_alert_node(state: PricingState) -> dict:
    """Detect stock changes and evaluate temporary pricing."""

    previous_competitors = get_latest_competitor_snapshot(
        state["sku"]
    )

    alerts = detect_stock_alerts(
        previous_competitors,
        state["competitors"]
    )

    catalog_price = get_product(
        state["sku"]
    )["current_price"]

    decision = apply_stock_based_pricing(
        state["product"],
        state["decision"],
        alerts,
        catalog_price
    )

    return {
        "alerts": alerts,
        "decision": decision
    }