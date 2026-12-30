import requests

import tools


def test_known_and_missing():
    assert tools.execute("lookup_profile", {"field": "education"}, "public")["status"] == "ok"
    assert tools.execute("lookup_profile", {"field": "favorite_movie"}, "public")["status"] == "unavailable"


def test_unknown_and_bad_json():
    assert tools.execute("os.system", {}, "public")["status"] == "error"
    assert tools.execute("lookup_profile", "{bad", "public")["status"] == "error"


def test_public_never_sends(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("network used")
    monkeypatch.setattr(requests, "post", boom)
    monkeypatch.setenv("NTFY_TOPIC", "secret")
    assert tools.execute("request_notification", {"message": "hi"}, "public")["status"] == "simulated"
    assert tools.send_ntfy("hi", "public").startswith("Blocked")
    assert tools.execute("request_notification", {"message": "hi"}, "local")["status"] == "pending_approval"


def test_approved_local_send(monkeypatch):
    sent = []

    class OK:
        def raise_for_status(self):
            pass
    monkeypatch.setattr(requests, "post", lambda *a, **k: sent.append(k["json"]) or OK())
    monkeypatch.setenv("NTFY_TOPIC", "t")
    assert tools.send_ntfy("hi", "local") == "Notification sent."
    assert sent[0]["topic"] == "t"
