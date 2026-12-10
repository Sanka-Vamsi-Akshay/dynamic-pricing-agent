import streamlit as st
import pandas as pd
import json
from decimal import Decimal

from services.data_service import load_json, get_product
from agent.graph import pricing_agent
from database.audit_service import get_pricing_history


# Page configuration
st.set_page_config(
    page_title="Dynamic Pricing Agent",
    page_icon="📊",
    layout="wide"
)


# Application header
st.title("Dynamic Pricing Agent")

st.caption(
    "Competitor-aware pricing recommendations "
    "for D2C brands"
)


# Load available products
products = load_json("products.json")

product_options = {
    product["sku"]: product["name"]
    for product in products
}


# Product selection
st.subheader("Product Configuration")

selected_sku = st.selectbox(
    "Select Product",
    options=list(product_options.keys()),
    format_func=lambda sku: (
        f"{sku} — {product_options[sku]}"
    )
)

product = get_product(selected_sku)


# Product details
st.caption(
    f"Cost Price: ₹{product['cost_price']:.2f} per unit"
)


# Pricing input fields
col1, col2, col3 = st.columns(3)

with col1:

    current_price = st.number_input(
        "Current Selling Price (₹)",
        min_value=0.01,
        value=float(product["current_price"]),
        step=1.0,
        format="%.2f",
        key=f"current_price_{selected_sku}"
    )

with col2:

    floor_price = st.number_input(
        "Minimum Floor Price (₹)",
        min_value=0.01,
        value=float(product["floor_price"]),
        step=1.0,
        format="%.2f",
        key=f"floor_price_{selected_sku}"
    )

with col3:

    target_margin = st.number_input(
        "Target Margin (%)",
        min_value=0.0,
        max_value=99.99,
        value=float(product["target_margin"]),
        step=1.0,
        format="%.2f",
        key=f"target_margin_{selected_sku}"
    )


# Recommendation button
if st.button(
    "Generate Pricing Recommendation",
    type="primary",
    use_container_width=True
):

    try:

        with st.spinner("Analyzing competitor prices..."):

            result = pricing_agent.invoke({
                "sku": selected_sku,
                "current_price": current_price,
                "floor_price": floor_price,
                "target_margin": target_margin
            })

        st.session_state["pricing_result"] = result

    except Exception as error:

        st.session_state.pop("pricing_result", None)

        st.error(f"Unable to generate recommendation: {error}")


# Retrieve the latest recommendation
result = st.session_state.get("pricing_result")


# Display results only for the matching configuration
if result and (
    result["sku"] == selected_sku
    and result["product"]["current_price"] == current_price
    and result["product"]["floor_price"] == floor_price
    and result["product"]["target_margin"] == target_margin
):

    decision = result["decision"]
    margin = decision["margin_report"]

    st.divider()

    # Pricing recommendation
    st.subheader("Pricing Recommendation")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Current Selling Price",
            f"₹{decision['current_price']:.2f}"
        )

    with col2:

        st.metric(
            "Recommended Price",
            f"₹{decision['recommended_price']:.2f}",
            delta=f"{margin['price_change']:+.2f} INR",
            delta_color="off"
        )

    with col3:

        st.metric(
            "Pricing Strategy",
            decision["strategy"].replace("_", " ")
        )


    # Decision justification
    if decision["strategy"] == "MANUAL_REVIEW":

        st.warning(decision["reason"])

    else:

        st.info(decision["reason"])


    st.caption(
        f"Minimum safe selling price: "
        f"₹{decision['minimum_safe_price']:.2f}"
    )

    st.divider()


    # Competitor comparison
    st.subheader("Competitor Price Comparison")

    competitor_rows = []

    for competitor in result["competitors"]:

        shipping_fee = competitor.get("shipping_fee", 0)

        competitor_rows.append({
            "Platform": competitor["platform"],
            "Product Price (₹)": competitor["price"],
            "Shipping Fee (₹)": shipping_fee,
            "Effective Price (₹)": round(
                competitor["price"] + shipping_fee, 2
            ),
            "Stock Status": (
                "In Stock"
                if competitor["in_stock"]
                else "Out of Stock"
            )
        })

    competitor_df = pd.DataFrame(competitor_rows)

    st.dataframe(
        competitor_df,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Effective price includes shipping fees. "
        "Out-of-stock competitors are excluded "
        "from pricing calculations."
    )

    st.divider()


    # Financial margin report
    st.subheader("Financial Margin Report")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Current Margin",
            f"{margin['old_margin']:.2f}%"
        )

    with col2:

        st.metric(
            "Recommended Margin",
            f"{margin['new_margin']:.2f}%"
        )

    with col3:

        st.metric(
            "Margin Variance",
            f"{margin['margin_variance']:+.2f} pp"
        )


    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Current Profit per Unit",
            f"₹{margin['old_profit']:.2f}"
        )

    with col2:

        st.metric(
            "Recommended Profit per Unit",
            f"₹{margin['new_profit']:.2f}"
        )

    with col3:

        st.metric(
            "Profit Variance per Unit",
            f"₹{margin['profit_variance']:+.2f}"
        )


    # Financial constraints
    st.subheader("Financial Constraints")

    recommended = Decimal(str(decision["recommended_price"]))
    floor = Decimal(str(decision["floor_price"]))
    cost = Decimal(str(margin["cost_price"]))
    target = Decimal(str(decision["target_margin"]))

    constraints_df = pd.DataFrame([
        {
            "Constraint": "Minimum Floor Price",
            "Required": f"₹{decision['floor_price']:.2f}",
            "Actual": f"₹{decision['recommended_price']:.2f}",
            "Status": (
                "Satisfied"
                if recommended >= floor
                else "Not Satisfied"
            )
        },
        {
            "Constraint": "Target Margin",
            "Required": f"{decision['target_margin']:.2f}%",
            "Actual": f"{margin['new_margin']:.2f}%",
            "Status": (
                "Satisfied"
                if (recommended - cost) * 100
                >= recommended * target
                else "Not Satisfied"
            )
        }
    ])

    st.dataframe(
        constraints_df,
        use_container_width=True,
        hide_index=True
    )

    # Stock availability alerts
    alerts = result.get("alerts", [])

    if alerts:

        st.subheader("Stock Availability Alerts")

        for alert in alerts:

            st.warning(alert["message"])

        if decision["strategy"] == "TEMPORARY_INCREASE":

            st.success(
                "Temporary price increase recommended "
                "due to reduced competitor availability."
            )

    else:

        st.caption(
            "No new competitor out-of-stock events detected."
        )


    st.divider()


    # Pricing action payload
    st.subheader("Pricing Action Payload")

    payload = result["action_payload"]

    st.markdown(
        f"**Recommended Action:** {payload['action']}"
    )

    st.caption(
        "Recommendation only. No actual selling price has been modified."
    )

    with st.expander("View JSON Action Payload"):

        st.json(payload)

    st.download_button(
        label="Download Action Payload",
        data=json.dumps(payload, indent=4),
        file_name=f"{selected_sku}_pricing_action.json",
        mime="application/json"
    )

# Pricing history and audit log
st.divider()

st.subheader("Pricing History and Audit Log")

history = get_pricing_history(selected_sku)

if history:

    history_df = pd.DataFrame(history)

    display_columns = {
        "id": "Audit ID",
        "timestamp": "Timestamp (UTC)",
        "sku": "SKU",
        "current_price": "Old Price (₹)",
        "recommended_price": "Recommended Price (₹)",
        "strategy": "Strategy",
        "old_margin": "Old Margin (%)",
        "new_margin": "New Margin (%)",
        "margin_variance": "Margin Variance (pp)",
        "profit_variance": "Profit Variance (₹)",
        "reason": "Decision Justification"
    }

    display_df = history_df[
        list(display_columns.keys())
    ].rename(columns=display_columns)

    # Compact history table for pricing analysts
    summary_df = display_df[[
        "Audit ID",
        "Timestamp (UTC)",
        "Old Price (₹)",
        "Recommended Price (₹)",
        "Strategy",
        "Margin Variance (pp)",
        "Profit Variance (₹)"
    ]].copy()

    # Simplify timestamp display
    summary_df["Timestamp (UTC)"] = pd.to_datetime(
        summary_df["Timestamp (UTC)"],
        format="ISO8601",
        utc=True
    ).dt.strftime("%Y-%m-%d %H:%M:%S")

    # Improve strategy readability
    summary_df["Strategy"] = (
        summary_df["Strategy"].str.replace("_", " ")
    )

    st.dataframe(
        summary_df,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Total pricing records for {selected_sku}: "
        f"{len(history)}"
    )

    # Inspect individual audit records
    with st.expander("Inspect Audit Record"):

        selected_audit_id = st.selectbox(
            "Select Audit ID",
            options=[record["id"] for record in history]
        )

        audit_record = next(
            record
            for record in history
            if record["id"] == selected_audit_id
        )

        stored_decision = json.loads(
            audit_record["decision_json"]
        )

        st.write(
            "**Decision justification:**",
            audit_record["reason"]
        )

        stored_alerts = stored_decision.get("alerts", [])

        if stored_alerts:

            st.write("**Recorded stock alerts:**")

            for alert in stored_alerts:

                st.warning(alert["message"])

        st.json(stored_decision)

    # Export pricing history
    st.download_button(
        label="Download Pricing History (CSV)",
        data=display_df.to_csv(index=False).encode("utf-8"),
        file_name=f"{selected_sku}_pricing_history.csv",
        mime="text/csv"
    )

else:

    st.info(
        "No pricing history available for this product."
    )