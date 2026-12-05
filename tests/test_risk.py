from app.risk import calculate_quantity

CFG={"risk_per_trade":0.005,"max_position_fraction":0.50}

def test_risk_sizing():
    assert abs(calculate_quantity(100,10,9,CFG)-0.05)<1e-9

def test_invalid_stop():
    assert calculate_quantity(100,10,11,CFG)==0

def test_position_cap():
    assert calculate_quantity(100,10,1,CFG)<=5
