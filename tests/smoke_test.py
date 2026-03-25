from tw_wateroff.tools import summarize_outages_by_county, list_upcoming_outages


def test_smoke():
    # Just ensure it runs without exceptions.
    text = summarize_outages_by_county(within_hours=48)
    assert isinstance(text, str)

    text2 = list_upcoming_outages(within_hours=24, limit=3)
    assert isinstance(text2, str)
