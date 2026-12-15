from collections import defaultdict

import pytest
from fastapi.testclient import TestClient

from nodes_list import main
from nodes_list.main import CRNData, DataCache


def _make_cache() -> DataCache:
    cache = DataCache()
    cache.crn_infos = defaultdict(CRNData)
    nodes = [
        {"hash": "abc123", "inactive_since": None},
        {"hash": "def456", "inactive_since": None},
    ]
    cache.node_list.set_data({"data": {"corechannel": {"resource_nodes": nodes}}})
    for node in nodes:
        crn = CRNData()
        crn.node_url = "https://node.example/"
        cache.crn_infos[node["hash"]] = crn
    return cache


@pytest.mark.asyncio
async def test_format_response_filters_by_crn_hash():
    cache = _make_cache()

    resp = await cache.format_response(filter_inactive=False, crn_hash_filter="ABC123")
    assert [crn["hash"] for crn in resp["crns"]] == ["abc123"]

    resp = await cache.format_response(filter_inactive=False, crn_hash_filter="missing")
    assert resp["crns"] == []


def test_crns_json_filters_by_crn_query_param():
    original_cache = main.data_cache
    main.data_cache = _make_cache()
    try:
        with TestClient(main.app) as client:
            response = client.get("/crns.json", params={"crn": "ABC123"})
        assert response.status_code == 200
        assert [crn["hash"] for crn in response.json()["crns"]] == ["abc123"]
    finally:
        main.data_cache = original_cache
