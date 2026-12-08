from analyze_fraud import load_inputs, score_transactions


def test_all_known_chargebacks_are_flagged():
    """Every confirmed fraud case in the sample data should be medium or high risk."""
    accounts, transactions, chargebacks = load_inputs()
    scored = score_transactions(transactions, accounts)

    fraud = scored[scored["transaction_id"].isin(chargebacks["transaction_id"])]
    assert len(fraud) == len(chargebacks)
    assert set(fraud["risk_label"]) <= {"medium", "high"}


def test_no_legitimate_transaction_is_high_risk():
    """Guard against false positives at the top tier on the sample data."""
    accounts, transactions, chargebacks = load_inputs()
    scored = score_transactions(transactions, accounts)

    legit = scored[~scored["transaction_id"].isin(chargebacks["transaction_id"])]
    assert (legit["risk_label"] != "high").all()
