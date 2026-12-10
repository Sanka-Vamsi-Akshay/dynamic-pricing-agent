import json
import pytest

import database.db as db
import agent.nodes as nodes

from agent.graph import pricing_agent

from database.audit_service import (
    get_pricing_history,
    get_latest_competitor_snapshot
)

from services.data_service import fetch_competitors


# Isolate the database for every test
@pytest.fixture(autouse=True)
def isolated_database(tmp_path, monkeypatch):

    monkeypatch.setattr(
        db,
        "DB_PATH",
        tmp_path / "test_pricing.db"
    )

    db.initialize_database()


# Test complete LangGraph execution
def test_agent_workflow():

    result = pricing_agent.invoke({
        "sku": "FW001"
    })

    assert result["sku"] == "FW001"
    assert result["decision"]["strategy"] == "UNDERCUT"
    assert result["decision"]["recommended_price"] == 449.0

    assert "margin_report" in result["decision"]
    assert "action_payload" in result
    assert "alerts" in result
    assert result["audit_id"] == 1


# Test custom pricing inputs
def test_agent_custom_inputs():

    result = pricing_agent.invoke({
        "sku": "FW001",
        "current_price": 520,
        "floor_price": 460,
        "target_margin": 30
    })

    assert result["product"]["current_price"] == 520
    assert result["product"]["floor_price"] == 460
    assert result["product"]["target_margin"] == 30

    assert result["decision"]["strategy"] == "STAY_FIRM"
    assert result["decision"]["recommended_price"] == 520


# Test action payload generation
@pytest.mark.parametrize(
    "sku, expected_action, expected_price",
    [
        ("FW001", "UPDATE_PRICE", 449.0),
        ("SH002", "NO_CHANGE", 350.0),
        ("LB005", "UPDATE_PRICE", 90.0)
    ]
)
def test_action_payload(
    sku,
    expected_action,
    expected_price
):

    result = pricing_agent.invoke({"sku": sku})

    payload = result["action_payload"]

    assert payload["sku"] == sku
    assert payload["action"] == expected_action
    assert payload["new_price"] == expected_price
    assert payload["currency"] == "INR"
    assert payload["execution_status"] == "NOT_EXECUTED"

    assert "financial_impact" in payload
    assert "financial_constraints" in payload
    assert "reason" in payload


# Test manual review action
def test_manual_review_payload():

    result = pricing_agent.invoke({
        "sku": "FW001",
        "current_price": 350
    })

    assert result["decision"]["strategy"] == "MANUAL_REVIEW"

    assert (
        result["action_payload"]["action"]
        == "MANUAL_REVIEW"
    )


# Test SQLite audit persistence
def test_audit_logging():

    result = pricing_agent.invoke({
        "sku": "FW001"
    })

    history = get_pricing_history("FW001")

    assert len(history) == 1

    record = history[0]

    assert record["id"] == result["audit_id"]
    assert record["sku"] == "FW001"
    assert record["recommended_price"] == 449.0
    assert record["strategy"] == "UNDERCUT"
    assert record["margin_variance"] == -6.82
    assert record["profit_variance"] == -51.0

    stored = json.loads(record["decision_json"])

    assert stored["action_payload"] == result["action_payload"]
    assert stored["alerts"] == result["alerts"]
    assert stored["reason"] == result["decision"]["reason"]


# Test competitor snapshot persistence
def test_competitor_snapshots():

    pricing_agent.invoke({"sku": "FW001"})

    snapshots = get_latest_competitor_snapshot("FW001")

    assert len(snapshots) == 3

    stock = {
        competitor["platform"]: competitor["in_stock"]
        for competitor in snapshots
    }

    assert stock["Amazon"] is True
    assert stock["Blinkit"] is True
    assert stock["Zepto"] is False


# Test pricing history separation by SKU
def test_history_by_sku():

    pricing_agent.invoke({"sku": "FW001"})
    pricing_agent.invoke({"sku": "MC004"})

    assert len(get_pricing_history()) == 2
    assert len(get_pricing_history("FW001")) == 1
    assert len(get_pricing_history("MC004")) == 1
    assert get_pricing_history("UNKNOWN") == []


# Test complete stock change lifecycle
def test_stock_change_lifecycle(monkeypatch):

    # Establish baseline competitor availability
    baseline = pricing_agent.invoke({
        "sku": "FW001"
    })

    assert baseline["alerts"] == []
    assert baseline["decision"]["recommended_price"] == 449.0

    # Simulate Blinkit going out of stock
    original = fetch_competitors("FW001")

    modified = [
        {**competitor, "in_stock": False}
        if competitor["platform"] == "Blinkit"
        else competitor.copy()
        for competitor in original
    ]

    monkeypatch.setattr(
        nodes,
        "fetch_competitors",
        lambda sku: modified
    )

    result = pricing_agent.invoke({
        "sku": "FW001",
        "current_price": 449
    })

    assert len(result["alerts"]) == 1
    assert result["alerts"][0]["platform"] == "Blinkit"

    assert (
        result["alerts"][0]["type"]
        == "COMPETITOR_OUT_OF_STOCK"
    )

    assert (
        result["decision"]["strategy"]
        == "TEMPORARY_INCREASE"
    )

    assert result["decision"]["recommended_price"] == 469.0

    report = result["decision"]["margin_report"]

    assert report["profit_variance"] == 20.0
    assert report["margin_variance"] == 2.85

    assert result["action_payload"]["action"] == "UPDATE_PRICE"

    # Verify alert persistence
    record = get_pricing_history("FW001")[0]

    stored = json.loads(record["decision_json"])

    assert stored["alerts"] == result["alerts"]

    assert (
        stored["action_payload"]["alerts"]
        == result["alerts"]
    )

    # Verify duplicate alerts are prevented
    repeated = pricing_agent.invoke({
        "sku": "FW001",
        "current_price": 469
    })

    assert repeated["alerts"] == []
    assert repeated["decision"]["strategy"] == "STAY_FIRM"
    assert repeated["decision"]["recommended_price"] == 469.0

    # Simulate competitor restocking
    monkeypatch.setattr(
        nodes,
        "fetch_competitors",
        lambda sku: original
    )

    restored = pricing_agent.invoke({
        "sku": "FW001",
        "current_price": 469
    })

    assert restored["alerts"] == []
    assert restored["decision"]["strategy"] == "UNDERCUT"
    assert restored["decision"]["recommended_price"] == 449.0


# Test missing competitor history
def test_missing_competitor_history():

    assert get_latest_competitor_snapshot("FW001") == []


# Test invalid SKU through the complete agent
def test_agent_invalid_sku():

    with pytest.raises(ValueError):

        pricing_agent.invoke({
            "sku": "UNKNOWN"
        })

    assert get_pricing_history() == []