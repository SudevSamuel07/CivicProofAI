import httpx, pytest
from agentproof.judge import Model, judge


def test_two_providers():
    models = [
        Model("http://localhost:11434/v1/chat/completions", "first"),
        Model("http://localhost:8080/v1/chat/completions", "second", 1, 2),
    ]

    def reply(req):
        if req.url.port == 11434:
            raise httpx.ReadTimeout("mock")
        return httpx.Response(
            200,
            json={
                "usage": {"prompt_tokens": 10, "completion_tokens": 3},
                "choices": [{"message": {"content": '{"supported":false}'}}],
            },
        )

    result = judge([], models, httpx.MockTransport(reply))
    assert result["attempts"] == ["first", "second"] and result["supported"] is False
    assert result["tokens"] == 13 and result["cost_usd"] == 16 / 1e6
    assert judge([], models[:1], httpx.MockTransport(reply))["supported"] is None
    with pytest.raises(ValueError):
        judge([], [Model("http://example.com", "test")])
    with pytest.raises(ValueError):
        judge(["x" * 4100], models)
