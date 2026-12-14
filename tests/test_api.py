import pytest
from fastapi.testclient import TestClient

from app.engine.core import EngineError, run_program
from app.main import create_app
from app.schemas import WoxInstruction


def test_api_host_is_loopback_by_default(monkeypatch: pytest.MonkeyPatch) -> None:
    import app.ui
    from app.main import main

    captured: dict[str, object] = {}
    monkeypatch.delenv("WOX_API_HOST", raising=False)
    monkeypatch.delenv("WOX_API_TOKEN", raising=False)
    monkeypatch.setattr(
        app.ui,
        "run_desktop",
        lambda application, **kwargs: captured.update(kwargs),
    )

    main()

    assert captured["host"] == "127.0.0.1"


def test_api_refuses_network_bind_without_token(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from app.main import main

    monkeypatch.setenv("WOX_API_HOST", "0.0.0.0")
    monkeypatch.delenv("WOX_API_TOKEN", raising=False)

    with pytest.raises(RuntimeError, match="WOX_API_TOKEN"):
        main()


def test_api_host_can_be_configured_for_lan(monkeypatch: pytest.MonkeyPatch) -> None:
    import app.ui as ui
    from app.main import app, main

    captured: dict[str, object] = {}
    monkeypatch.setenv("WOX_API_HOST", "0.0.0.0")
    monkeypatch.setenv("WOX_API_TOKEN", "test-token")
    monkeypatch.setattr(
        ui,
        "run_desktop",
        lambda application, **kwargs: captured.update(kwargs),
    )

    main()

    assert captured["host"] == "0.0.0.0"
    assert app.state.api_token == "test-token"


def test_api_requires_token_when_configured() -> None:
    client = TestClient(create_app(api_token="test-token"))

    assert client.get("/health").status_code == 200
    assert client.get("/api/v1/engine").status_code == 401
    assert client.get(
        "/api/v1/engine", headers={"Authorization": "Bearer test-token"}
    ).status_code == 200


def test_chat_returns_clear_error_when_ai_provider_is_not_configured(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for name in ("WOX_AI_BASE_URL", "WOX_AI_API_KEY", "WOX_AI_MODEL"):
        monkeypatch.delenv(name, raising=False)
    client = TestClient(create_app())

    response = client.post(
        "/api/v1/chat",
        json={"messages": [{"role": "user", "content": "Windows için not uygulaması"}]},
    )

    assert response.status_code == 503
    assert "WOX_AI_API_KEY" in response.json()["detail"]


def test_chat_uses_configured_provider_without_executing_generated_code(
    client: TestClient,
) -> None:
    class FakeProvider:
        def complete(self, messages: list) -> str:
            assert messages[-1].content == "Linux için bir shell taslağı yaz"
            return "İşte inceleyebileceğin bir kod taslağı."

    client.app.state.ai_provider = FakeProvider()
    response = client.post(
        "/api/v1/chat",
        json={
            "messages": [
                {"role": "user", "content": "Linux için bir shell taslağı yaz"}
            ]
        },
    )

    assert response.status_code == 200
    assert response.json() == {"reply": "İşte inceleyebileceğin bir kod taslağı."}


def test_chat_rejects_assistant_as_last_message(client: TestClient) -> None:
    response = client.post(
        "/api/v1/chat",
        json={"messages": [{"role": "assistant", "content": "Cevap"}]},
    )

    assert response.status_code == 422


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app())


def test_health_and_openapi_31(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok", "engine": "Wox Core"}
    assert client.get("/openapi.json").json()["openapi"] == "3.1.0"


def test_engine_reports_host_isolation_and_planned_guests(client: TestClient) -> None:
    info = client.get("/api/v1/engine").json()
    assert info["name"] == "Wox Core"
    assert info["host_access"] is False
    assert info["guest_os_boot"] is False
    assert "Pardus ARM64" in info["planned_guest_systems"]


def test_custom_engine_runs_bounded_arithmetic_program(client: TestClient) -> None:
    response = client.post(
        "/api/v1/engine/run",
        json={
            "program": [
                {"op": "load_imm", "register": 0, "value": 7},
                {"op": "load_imm", "register": 1, "value": 35},
                {"op": "add", "register": 0, "source": 1},
                {"op": "print", "register": 0},
                {"op": "halt"},
            ]
        },
    )
    assert response.status_code == 200
    assert response.json()["output"] == ["42"]
    assert response.json()["registers"] == [42, 35, 0, 0]
    assert response.json()["halted"] is True


def test_custom_engine_loads_and_stores_only_virtual_memory() -> None:
    result = run_program(
        [
            WoxInstruction(op="load_imm", register=0, value=1234),
            WoxInstruction(op="store", source=0, address=8),
            WoxInstruction(op="load_imm", register=0, value=0),
            WoxInstruction(op="load", register=1, address=8),
            WoxInstruction(op="print", register=1),
            WoxInstruction(op="halt"),
        ]
    )
    assert result.output == ["1234"]
    assert result.registers[1] == 1234


def test_engine_rejects_host_code_and_unrecognized_fields(client: TestClient) -> None:
    response = client.post(
        "/api/v1/engine/run",
        json={
            "program": [
                {"op": "load_imm", "register": 0, "value": 1, "python": "print(1)"},
                {"op": "halt"},
            ]
        },
    )
    assert response.status_code == 422


def test_engine_rejects_missing_operands_and_out_of_bounds_memory(client: TestClient) -> None:
    missing_operand = client.post(
        "/api/v1/engine/run",
        json={"program": [{"op": "load_imm", "register": 0}, {"op": "halt"}]},
    )
    assert missing_operand.status_code == 422
    out_of_bounds = client.post(
        "/api/v1/engine/run",
        json={
            "program": [
                {"op": "load", "register": 0, "address": 65530},
                {"op": "halt"},
            ]
        },
    )
    assert out_of_bounds.status_code == 422


def test_engine_stops_at_instruction_limit() -> None:
    program = [
        WoxInstruction(op="jump", target=0),
    ]
    with pytest.raises(EngineError, match="işlem sınırını"):
        run_program(program)


def test_previous_demo_api_routes_are_removed(client: TestClient) -> None:
    assert client.get("/api/v1/memories", headers={"X-User-ID": "demo"}).status_code == 404
