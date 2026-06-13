import importlib
import sys


def test_mongo_history_tool_does_not_connect_on_import(monkeypatch):
    import pymongo

    calls = []

    def fake_mongo_client(*args, **kwargs):
        calls.append((args, kwargs))
        raise AssertionError("MongoClient should not be created during module import")

    monkeypatch.setattr(pymongo, "MongoClient", fake_mongo_client)
    sys.modules.pop("app.clients.mongo_history_utils", None)

    module = importlib.import_module("app.clients.mongo_history_utils")

    assert module._history_mongo_tool is None
    assert calls == []
