
from pathlib import Path
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "warehouse" / "nexus.db"

engine = create_engine(f"sqlite:///{DB}")

queries = {
    "TOTAL REVENUE": """
        SELECT ROUND(SUM(amount), 2)
        FROM payments
        WHERE payment_status = 'Paid';
    """,

    "ACTIVE SUBSCRIPTIONS": """
        SELECT COUNT(*)
        FROM subscriptions
        WHERE status = 'Active';
    """,

    "CANCELLED SUBSCRIPTIONS": """
        SELECT COUNT(*)
        FROM subscriptions
        WHERE status = 'Cancelled';
    """,

    "REVENUE BY PLAN": """
        SELECT s.plan_id, p.plan_name,
               ROUND(SUM(pay.amount), 2) AS revenue
        FROM payments pay
        JOIN subscriptions s
            ON pay.subscription_id = s.subscription_id
        JOIN plans p
            ON s.plan_id = p.plan_id
        WHERE pay.payment_status = 'Paid'
        GROUP BY s.plan_id, p.plan_name
        ORDER BY revenue DESC;
    """,

    "REVENUE BY COUNTRY": """
        SELECT c.country,
               ROUND(SUM(pay.amount), 2) AS revenue
        FROM payments pay
        JOIN subscriptions s
            ON pay.subscription_id = s.subscription_id
        JOIN customers c
            ON s.customer_id = c.customer_id
        WHERE pay.payment_status = 'Paid'
        GROUP BY c.country
        ORDER BY revenue DESC;
    """
}

with engine.connect() as connection:
    for title, query in queries.items():
        print("\n" + "=" * 50)
        print(title)
        print("=" * 50)

        result = connection.execute(text(query))

        for row in result:
            print(row)
