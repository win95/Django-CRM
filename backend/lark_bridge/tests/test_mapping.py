from lark_bridge.mapping import lead_fields, opportunity_fields


def test_lead_fields():
    f = lead_fields(
        {
            "id": "abc",
            "first_name": "Jane",
            "last_name": "Doe",
            "email": "j@x.com",
            "phone": "1",
            "status": "new",
            "source": "web",
        }
    )
    assert f["BottleCRM_ID"] == "abc"
    assert f["Name"] == "Jane Doe"
    assert f["Active"] is True


def test_opp_amount():
    f = opportunity_fields({"id": "d1", "name": "Acme", "amount": "1000", "stage": "Proposal"})
    assert f["Amount"] == 1000.0
    assert f["Stage"] == "Proposal"
