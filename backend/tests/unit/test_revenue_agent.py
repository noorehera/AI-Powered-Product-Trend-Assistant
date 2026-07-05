import pytest
from app.agents.revenue_agent import attribute_revenue_proportional

def test_equal_split_three_claims():
    claims = [{"id": 1}, {"id": 2}, {"id": 3}]
    results = attribute_revenue_proportional(1, 300.0, claims)
    assert len(results) == 3
    assert sum(r.attributed_revenue for r in results) == 300.0
    assert all(r.weight == pytest.approx(1/3) for r in results)

def test_single_claim_gets_all():
    claims = [{"id": 1}]
    results = attribute_revenue_proportional(1, 500.0, claims)
    assert len(results) == 1
    assert results[0].attributed_revenue == 500.0

def test_zero_revenue_returns_empty():
    assert attribute_revenue_proportional(1, 0, [{"id": 1}]) == []
