from src.handoff_service import decide_handoff


def test_high_confidence_evidence_allows_handoff():
    result = decide_handoff("ord-1042", [("seller label uploaded", 0.91), ("buyer address confirmed", 0.84)])
    assert result.state == "ready_for_handoff"
    assert result.evidence == ["seller label uploaded", "buyer address confirmed"]
