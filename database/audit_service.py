import json
from datetime import datetime, timezone

from database.db import (
    get_connection,
    initialize_database
)


def save_pricing_decision(decision, competitors):
    """Save a pricing decision and its competitor snapshots."""

    initialize_database()

    connection = get_connection()

    margin = decision["margin_report"]

    timestamp = datetime.now(timezone.utc).isoformat()

    try:

        cursor = connection.execute(
            """
            INSERT INTO pricing_history (
                sku,
                timestamp,
                current_price,
                recommended_price,
                floor_price,
                target_margin,
                minimum_safe_price,
                strategy,
                reason,
                old_margin,
                new_margin,
                margin_variance,
                profit_variance,
                decision_json
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                decision["sku"],
                timestamp,
                decision["current_price"],
                decision["recommended_price"],
                decision["floor_price"],
                decision["target_margin"],
                decision["minimum_safe_price"],
                decision["strategy"],
                decision["reason"],
                margin["old_margin"],
                margin["new_margin"],
                margin["margin_variance"],
                margin["profit_variance"],
                json.dumps(decision)
            )
        )

        audit_id = cursor.lastrowid

        for competitor in competitors:

            connection.execute(
                """
                INSERT INTO competitor_snapshots (
                    audit_id,
                    platform,
                    price,
                    shipping_fee,
                    in_stock
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    audit_id,
                    competitor["platform"],
                    competitor["price"],
                    competitor.get("shipping_fee", 0),
                    int(competitor["in_stock"])
                )
            )

        connection.commit()

        return audit_id

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


def get_pricing_history(sku=None):
    """Retrieve pricing audit history."""

    initialize_database()

    connection = get_connection()

    try:

        if sku is not None:

            rows = connection.execute(
                """
                SELECT *
                FROM pricing_history
                WHERE sku = ?
                ORDER BY id DESC
                """,
                (sku.strip().upper(),)
            ).fetchall()

        else:

            rows = connection.execute(
                """
                SELECT *
                FROM pricing_history
                ORDER BY id DESC
                """
            ).fetchall()

        return [dict(row) for row in rows]

    finally:

        connection.close()


def get_latest_competitor_snapshot(sku):
    """Retrieve competitor data from the latest pricing execution."""

    initialize_database()

    connection = get_connection()

    try:

        rows = connection.execute(
            """
            SELECT
                platform,
                price,
                shipping_fee,
                in_stock
            FROM competitor_snapshots
            WHERE audit_id = (
                SELECT id
                FROM pricing_history
                WHERE sku = ?
                ORDER BY id DESC
                LIMIT 1
            )
            ORDER BY id
            """,
            (sku.strip().upper(),)
        ).fetchall()

        return [
            {
                "platform": row["platform"],
                "price": row["price"],
                "shipping_fee": row["shipping_fee"],
                "in_stock": bool(row["in_stock"])
            }
            for row in rows
        ]

    finally:

        connection.close()