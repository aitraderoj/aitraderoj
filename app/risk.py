def calculate_quantity(cash, entry, stop, cfg):
    if cash <= 0 or entry <= 0 or stop <= 0 or stop >= entry:
        return 0.0
    risk_budget = cash*cfg["risk_per_trade"]
    qty_by_risk = risk_budget/(entry-stop)
    qty_by_cap = cash*cfg["max_position_fraction"]/entry
    return max(0.0, min(qty_by_risk, qty_by_cap))
