from typing import TypedDict, NotRequired


class PricingState(TypedDict):

    # User inputs
    sku: str
    current_price: NotRequired[float]
    floor_price: NotRequired[float]
    target_margin: NotRequired[float]

    # Retrieved data
    product: NotRequired[dict]
    competitors: NotRequired[list[dict]]

    # Pricing decision
    decision: NotRequired[dict]

    # Stock availability alerts
    alerts: NotRequired[list[dict]]

    # Final outputs
    action_payload: NotRequired[dict]
    audit_id: NotRequired[int]