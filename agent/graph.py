from langgraph.graph import StateGraph, START, END

from agent.state import PricingState

from agent.nodes import (
    load_product_node,
    fetch_competitors_node,
    pricing_decision_node,
    stock_alert_node,
    action_payload_node,
    audit_log_node
)


def build_pricing_graph():
    """Build and compile the pricing agent workflow."""

    workflow = StateGraph(PricingState)

    # Register nodes
    workflow.add_node(
        "load_product",
        load_product_node
    )

    workflow.add_node(
        "fetch_competitors",
        fetch_competitors_node
    )

    workflow.add_node(
        "pricing_decision",
        pricing_decision_node
    )

    workflow.add_node(
        "stock_alert",
        stock_alert_node
    )

    workflow.add_node(
        "action_payload",
        action_payload_node
    )

    workflow.add_node(
        "audit_log",
        audit_log_node
    )

    # Define execution order
    workflow.add_edge(START, "load_product")

    workflow.add_edge(
        "load_product",
        "fetch_competitors"
    )

    workflow.add_edge(
        "fetch_competitors",
        "pricing_decision"
    )

    workflow.add_edge(
        "pricing_decision",
        "stock_alert"
    )

    workflow.add_edge(
        "stock_alert",
        "action_payload"
    )

    workflow.add_edge(
        "action_payload",
        "audit_log"
    )

    workflow.add_edge("audit_log", END)

    return workflow.compile()


pricing_agent = build_pricing_graph()