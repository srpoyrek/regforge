from regforge.naming import ClusterNaming


def test_cluster_request_uses_header_then_dim_then_template():
    assert ClusterNaming.request("Engine", "Port", "CH%s") == "Engine"
    assert ClusterNaming.request(None, "Port", "CH%s") == "Port"
    assert ClusterNaming.request(None, None, "CH%s") == "CH"
