import pytest

from services.data_service import (
    get_product,
    fetch_competitors
)

from services.pricing_engine import recommend_price

from services.margin_calculator import (
    calculate_margin,
    calculate_profit,
    calculate_minimum_safe_price
)


# Test all five product pricing scenarios
@pytest.mark.parametrize(
    "sku, expected_strategy, expected_price",
    [
        ("FW001", "UNDERCUT", 449.0),
        ("SH002", "STAY_FIRM", 350.0),
        ("SP003", "STAY_FIRM", 600.0),
        ("MC004", "UNDERCUT", 359.0),
        ("LB005", "MATCH", 90.0)
    ]
)
def test_product_pricing(
    sku,
    expected_strategy,
    expected_price
):

    product = get_product(sku)
    competitors = fetch_competitors(sku)

    decision = recommend_price(product, competitors)

    assert decision["strategy"] == expected_strategy

    assert decision["recommended_price"] == expected_price

    assert decision["recommended_price"] >= product["floor_price"]

    assert (
        decision["margin_report"]["new_margin"]
        >= product["target_margin"]
    )


# Test customized floor price
def test_custom_floor_price():

    product = get_product("FW001")
    product["floor_price"] = 460

    decision = recommend_price(
        product,
        fetch_competitors("FW001")
    )

    assert decision["strategy"] == "STAY_FIRM"
    assert decision["recommended_price"] == 500.0


# Test customized target margin
def test_custom_target_margin():

    product = get_product("FW001")
    product["target_margin"] = 35

    decision = recommend_price(
        product,
        fetch_competitors("FW001")
    )

    assert decision["strategy"] == "STAY_FIRM"
    assert decision["recommended_price"] == 500.0


# Test out-of-stock competitor exclusion
def test_out_of_stock_exclusion():

    product = get_product("FW001")

    decision = recommend_price(
        product,
        fetch_competitors("FW001")
    )

    assert decision["cheapest_competitor"]["platform"] == "Blinkit"

    assert all(
        competitor["in_stock"]
        for competitor in decision["available_competitors"]
    )


# Test when all competitors are unavailable
def test_all_competitors_out_of_stock():

    product = get_product("FW001")

    competitors = [
        {**competitor, "in_stock": False}
        for competitor in fetch_competitors("FW001")
    ]

    decision = recommend_price(product, competitors)

    assert decision["strategy"] == "STAY_FIRM"
    assert decision["recommended_price"] == 500.0
    assert decision["cheapest_competitor"] is None


# Test shipping fee consideration
def test_shipping_fee_calculation():

    product = get_product("MC004")

    decision = recommend_price(
        product,
        fetch_competitors("MC004")
    )

    cheapest = decision["cheapest_competitor"]

    assert cheapest["platform"] == "Blinkit"
    assert cheapest["effective_price"] == 360.0
    assert decision["recommended_price"] == 359.0


# Test financial safety
def test_manual_review():

    product = get_product("FW001")
    product["current_price"] = 350

    decision = recommend_price(
        product,
        fetch_competitors("FW001")
    )

    assert decision["strategy"] == "MANUAL_REVIEW"
    assert decision["recommended_price"] == 350.0


# Test margin calculations
def test_margin_calculation():

    assert calculate_margin(500, 300) == 40.0
    assert calculate_margin(449, 300) == 33.18


# Test profit calculations
def test_profit_calculation():

    assert calculate_profit(500, 300) == 200.0
    assert calculate_profit(449, 300) == 149.0


# Test minimum safe selling price
def test_minimum_safe_price():

    assert calculate_minimum_safe_price(
        300, 400, 25
    ) == 400.0

    assert calculate_minimum_safe_price(
        300, 400, 35
    ) == 461.54


# Test financial margin variance report
def test_margin_variance_report():

    decision = recommend_price(
        get_product("FW001"),
        fetch_competitors("FW001")
    )

    report = decision["margin_report"]

    assert report["price_change"] == -51.0
    assert report["profit_variance"] == -51.0
    assert report["margin_variance"] == -6.82


# Test invalid SKU
def test_invalid_sku():

    with pytest.raises(ValueError):

        get_product("UNKNOWN")


# Test invalid selling price
def test_invalid_selling_price():

    with pytest.raises(ValueError):

        calculate_margin(0, 300)


# Test invalid target margin
def test_invalid_target_margin():

    with pytest.raises(ValueError):

        calculate_minimum_safe_price(300, 400, 100)