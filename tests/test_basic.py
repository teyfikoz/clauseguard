def test_version():
    import clauseguard
    assert clauseguard.__version__ == "1.0.2"


def test_import():
    from clauseguard import ClauseGuard
    assert ClauseGuard is not None


def test_basic_usage():
    from clauseguard import ClauseGuard
    cg = ClauseGuard()
    result = cg.analyze("This agreement shall be governed by the laws of the State of Delaware")
    assert isinstance(result, dict)
    assert "clause_type" in result
    assert "risk_level" in result
    assert "risk_score" in result


def test_risk_levels():
    from clauseguard import ClauseGuard
    cg = ClauseGuard()
    result = cg.analyze("LIMITATION OF LIABILITY: In no event shall either party be liable")
    assert result["clause_type"] == "limitation_liability"


def test_batch():
    from clauseguard import ClauseGuard
    cg = ClauseGuard()
    results = cg.analyze_batch(["governing law clause", "termination clause"])
    assert len(results) == 2
