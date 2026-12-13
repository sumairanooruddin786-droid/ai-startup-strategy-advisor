"""Deterministic 24-month forecast and break-even calculation."""
import math


def forecast(a: dict, months: int = 24) -> dict:
    startup = sum(c["usd"] for c in a["startup_costs"])
    fixed = sum(c["usd"] for c in a["monthly_fixed_costs"])
    price, variable = a["price_per_customer_month"], a["variable_cost_per_customer_month"]
    growth = min(a["monthly_growth_percent"], 30) / 100
    churn = min(a["monthly_churn_percent"], 100) / 100
    customers, new, cash, rows = 0.0, a["new_customers_first_month"], -startup, []
    for month in range(1, months + 1):
        customers = customers * (1 - churn) + new
        revenue = customers * price
        expenses = fixed + customers * variable
        cash += revenue - expenses
        rows.append({"month": month, "customers": round(customers),
                     "revenue": round(revenue), "expenses": round(expenses),
                     "profit": round(revenue - expenses), "cash": round(cash)})
        new *= 1 + growth
    margin = price - variable
    return {
        "startup_cost_total": round(startup),
        "monthly_fixed_total": round(fixed),
        "break_even_customers": math.ceil(fixed / margin) if margin > 0 else None,
        "break_even_month": next((r["month"] for r in rows if r["profit"] >= 0), None),
        "funding_needed": round(max(0, -min([-startup] + [r["cash"] for r in rows])) * 1.2),
        "forecast": rows,
    }
