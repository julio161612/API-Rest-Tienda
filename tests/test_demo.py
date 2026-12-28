from scripts.load_demo import load_demo


def test_load_demo_is_idempotent(client):
    assert load_demo(client) is True
    assert load_demo(client) is False
    assert len(client.get("/orders").json()) == 4
