from risk_rules import label_risk, score_transaction


def test_label_risk_thresholds():
    assert label_risk(10) == "low"
    assert label_risk(35) == "medium"
    assert label_risk(75) == "high"


def test_large_amount_adds_risk():
    tx = {
        "device_risk_score": 10,
        "is_international": 0,
        "amount_usd": 1200,
        "velocity_24h": 1,
        "failed_logins_24h": 0,
        "prior_chargebacks": 0,
    }
    assert score_transaction(tx) >= 25


# A low-risk baseline transaction: small, domestic, clean history.
BASELINE_TX = {
    "device_risk_score": 10,
    "is_international": 0,
    "amount_usd": 50,
    "velocity_24h": 1,
    "failed_logins_24h": 0,
    "prior_chargebacks": 0,
}


def score_with(**changes):
    return score_transaction({**BASELINE_TX, **changes})


def test_baseline_is_low_risk():
    assert score_with() == 0
    assert label_risk(score_with()) == "low"


def test_high_risk_device_adds_more_risk_than_medium_device():
    assert score_with(device_risk_score=50) > score_with()
    assert score_with(device_risk_score=85) > score_with(device_risk_score=50)


def test_international_adds_risk():
    assert score_with(is_international=1) > score_with()


def test_high_velocity_adds_more_risk_than_moderate_velocity():
    assert score_with(velocity_24h=4) > score_with()
    assert score_with(velocity_24h=8) > score_with(velocity_24h=4)


def test_prior_chargebacks_add_risk():
    assert score_with(prior_chargebacks=1) > score_with()
    assert score_with(prior_chargebacks=3) > score_with(prior_chargebacks=1)


def test_classic_fraud_pattern_is_high_risk():
    # Mirrors transaction 50011: risky device, international, high velocity,
    # many failed logins and a prior chargeback.
    score = score_with(
        device_risk_score=85,
        is_international=1,
        amount_usd=1400,
        velocity_24h=8,
        failed_logins_24h=7,
        prior_chargebacks=1,
    )
    assert score == 100
    assert label_risk(score) == "high"
