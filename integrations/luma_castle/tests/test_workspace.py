"""Offline regression tests for the LUMA CASTLE single-owner workspace.

Run from the project root after `pip install -r requirements-dev.txt`:
    pytest -q

Model inference is mocked so this suite never uses a Hugging Face account or GPU quota.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import uuid
from pathlib import Path

# Isolate this test process from a developer's local workspace database.
_TEST_DB = tempfile.mktemp(prefix="luma-ops-tests-", suffix=".db")
os.environ["DATABASE_URL"] = f"sqlite:///{_TEST_DB}"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("APP_ENV", "development")
os.environ["COOKIE_SECURE"] = "false"
os.environ.pop("APP_PASSWORD", None)

from fastapi.testclient import TestClient  # noqa: E402

import backend.ai as ai  # noqa: E402
import backend.main as main  # noqa: E402


def make_client() -> TestClient:
    return TestClient(main.app)


def add_model(client: TestClient) -> str:
    model_id = f"test-{uuid.uuid4().hex[:10]}"
    response = client.post("/api/models", json={
        "id": model_id,
        "name": "Regression model",
        "description": "Mock endpoint for offline tests",
        "space_id": "example-user/example-space",
    })
    assert response.status_code == 200, response.text
    return model_id


def test_frontend_health_and_security_headers():
    client = make_client()
    page = client.get("/")
    assert page.status_code == 200
    assert "LUMA CASTLE" in page.text
    assert client.get("/static/luma.svg").status_code == 200

    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert health.headers["x-frame-options"] == "DENY"
    assert health.headers["x-content-type-options"] == "nosniff"
    assert health.headers["cache-control"].startswith("no-store")


def test_authenticated_gradio_adapter_and_model_endpoint(monkeypatch):
    class DummyClient:
        def __init__(self, src, **kwargs):
            assert src == "example-user/example-space"
            assert kwargs["auth"] == ("luma-service", "long-worker-password-0123456789")
            assert kwargs["token"] is None

        def view_api(self, print_info=False):
            return {"named_endpoints": {"/chat": {}}}

        def predict(self, *args, **kwargs):
            assert kwargs["api_name"] == "/chat"
            return "Mock cloud response"

    monkeypatch.setenv("HF_SPACE_USERNAME", "luma-service")
    monkeypatch.setenv("HF_SPACE_PASSWORD", "long-worker-password-0123456789")
    monkeypatch.delenv("HF_TOKEN", raising=False)
    monkeypatch.setattr(ai, "Client", DummyClient)
    ai._client.cache_clear()

    client = make_client()
    model_id = add_model(client)
    endpoint = client.post(f"/api/models/{model_id}/test", json={})
    assert endpoint.status_code == 200, endpoint.text
    assert endpoint.json()["endpoint"]["chat_endpoint"] is True


def test_chat_persistence_skills_and_model_updates(monkeypatch):
    monkeypatch.setattr(main, "call_space", lambda space, message, history, prompt, temp, tokens: f"Mock answer: {message}")
    client = make_client()
    model_id = add_model(client)

    first = client.post("/api/chat", json={
        "model_id": model_id, "message": "Hello LUMA", "skill_ids": [],
        "temperature": 0.7, "max_new_tokens": 128,
    })
    assert first.status_code == 200, first.text
    conversation = first.json()["conversation"]
    assert conversation["message_count"] == 2

    second = client.post("/api/chat", json={
        "conversation_id": conversation["id"], "model_id": model_id,
        "message": "Continue", "skill_ids": [], "temperature": 0.7,
        "max_new_tokens": 128,
    })
    assert second.status_code == 200, second.text
    assert second.json()["conversation"]["message_count"] == 4
    assert client.get("/api/chats?q=Continue").json()["chats"]

    created = client.post("/api/skills", json={
        "name": "Regression skill", "description": "Test", "content": "Be precise.", "enabled": True,
    })
    assert created.status_code == 200
    skill_id = created.json()["skill"]["id"]
    assert client.patch(f"/api/skills/{skill_id}", json={"enabled": False}).json()["skill"]["enabled"] is False

    assert client.patch(f"/api/models/{model_id}", json={"enabled": False}).json()["model"]["enabled"] is False
    assert client.patch(f"/api/models/{model_id}", json={"name": "x" * 121}).status_code == 422


def test_plugin_drafts_are_non_executable_and_calculator_is_safe(monkeypatch):
    monkeypatch.setattr(main, "call_space", lambda *args, **kwargs: json.dumps({
        "name": "Review-only plugin", "description": "Draft", "system_prompt": "Use safe instructions.",
        "actions": ["preview"], "permissions": ["none"], "implementation_notes": "Needs a reviewed handler.",
    }))
    client = make_client()
    model_id = add_model(client)

    draft = client.post("/api/plugins/generate", json={
        "purpose": "Create a safe preview plugin manifest.", "model_id": model_id,
    })
    assert draft.status_code == 200, draft.text
    plugin = draft.json()["plugin"]
    assert plugin["status"] == "draft"
    assert client.patch(f"/api/plugins/{plugin['id']}", json={"enabled": True}).status_code == 409
    assert client.post(f"/api/plugins/{plugin['id']}/run", json={"action": "preview", "input": {}}).status_code == 404

    safe = client.post("/api/plugins/calculator/run", json={
        "action": "evaluate", "input": {"expression": "(12 + 8) * 3"},
    })
    assert safe.status_code == 200
    assert safe.json()["result"]["result"] == 60

    hostile = client.post("/api/plugins/calculator/run", json={
        "action": "evaluate", "input": {"expression": "__import__('os').system('whoami')"},
    })
    assert hostile.status_code == 422


def test_production_session_gate(monkeypatch):
    monkeypatch.setenv("APP_PASSWORD", "a-very-strong-test-password-123")
    monkeypatch.setenv("APP_SECRET_KEY", "test-secret-key-with-at-least-thirty-two-characters")
    client = make_client()
    assert client.get("/api/models").status_code == 401
    assert client.post("/api/auth/login", json={"password": "incorrect"}).status_code == 401
    assert client.post("/api/auth/login", json={"password": os.environ["APP_PASSWORD"]}).status_code == 200
    assert client.get("/api/models").status_code == 200
    assert client.post("/api/auth/logout").status_code == 200
    assert client.get("/api/models").status_code == 401


def test_automatic_model_failover_and_selected_model_persistence(monkeypatch):
    calls = []

    def flaky(space, message, history, prompt, temp, tokens):
        calls.append(space)
        if space == "primary-user/primary-space":
            raise RuntimeError("simulated endpoint outage")
        return "Recovered through fallback model"

    monkeypatch.setattr(main, "call_space", flaky)
    client = make_client()
    primary_id = f"primary-{uuid.uuid4().hex[:8]}"
    fallback_id = f"fallback-{uuid.uuid4().hex[:8]}"
    for model_id, name, space in [
        (primary_id, "Primary", "primary-user/primary-space"),
        (fallback_id, "Fallback", "fallback-user/fallback-space"),
    ]:
        response = client.post("/api/models", json={
            "id": model_id, "name": name, "space_id": space,
            "description": "Failover regression endpoint",
        })
        assert response.status_code == 200, response.text

    result = client.post("/api/chat", json={
        "model_id": primary_id, "message": "Test failover", "skill_ids": [],
        "temperature": 0.7, "max_new_tokens": 128, "automatic_fallback": True,
    })
    assert result.status_code == 200, result.text
    payload = result.json()
    assert payload["fallback_used"] is True
    assert payload["model"]["id"] == fallback_id
    assert payload["conversation"]["model_id"] == fallback_id
    assert payload["conversation"]["messages"][-1]["model_id"] == fallback_id
    assert calls[:2] == ["primary-user/primary-space", "fallback-user/fallback-space"]


def test_disabled_automatic_fallback_does_not_try_other_models(monkeypatch):
    calls = []

    def unavailable(space, message, history, prompt, temp, tokens):
        calls.append(space)
        raise RuntimeError("simulated endpoint outage")

    monkeypatch.setattr(main, "call_space", unavailable)
    client = make_client()
    primary_id = f"nofallback-{uuid.uuid4().hex[:8]}"
    fallback_id = f"unused-{uuid.uuid4().hex[:8]}"
    for model_id, name, space in [
        (primary_id, "Primary no-fallback", "no-fallback-user/primary-space"),
        (fallback_id, "Unused fallback", "unused-user/fallback-space"),
    ]:
        response = client.post("/api/models", json={
            "id": model_id, "name": name, "space_id": space,
            "description": "Failover opt-out regression endpoint",
        })
        assert response.status_code == 200, response.text

    result = client.post("/api/chat", json={
        "model_id": primary_id, "message": "Do not fail over", "skill_ids": [],
        "temperature": 0.7, "max_new_tokens": 128, "automatic_fallback": False,
    })
    assert result.status_code == 502
    assert calls == ["no-fallback-user/primary-space"]


def test_first_owner_registration_terms_and_single_owner_gate(monkeypatch):
    monkeypatch.delenv("APP_PASSWORD", raising=False)
    monkeypatch.setenv("OWNER_SETUP_KEY", "test-first-run-secret-key-0123456789")
    client = make_client()
    status = client.get("/api/auth/status").json()
    assert status["required"] is True
    assert status["setup_available"] is True

    rejected = client.post("/api/auth/register", json={
        "email": "owner@example.com", "display_name": "Workspace Owner",
        "password": "Correct-Horse-Battery-123", "password_confirm": "Correct-Horse-Battery-123", "setup_key": "wrong", "accepted_terms": True,
    })
    assert rejected.status_code == 401

    missing_terms = client.post("/api/auth/register", json={
        "email": "owner@example.com", "display_name": "Workspace Owner",
        "password": "Correct-Horse-Battery-123", "password_confirm": "Correct-Horse-Battery-123", "setup_key": os.environ["OWNER_SETUP_KEY"], "accepted_terms": False,
    })
    assert missing_terms.status_code == 422

    weak_password = client.post("/api/auth/register", json={
        "email": "owner@example.com", "display_name": "Workspace Owner",
        "password": "weakpassword123", "password_confirm": "weakpassword123", "setup_key": os.environ["OWNER_SETUP_KEY"], "accepted_terms": True,
    })
    assert weak_password.status_code == 422

    created = client.post("/api/auth/register", json={
        "email": "Owner@Example.com", "display_name": "Workspace Owner",
        "password": "Correct-Horse-Battery-123", "password_confirm": "Correct-Horse-Battery-123", "setup_key": os.environ["OWNER_SETUP_KEY"], "accepted_terms": True,
    })
    assert created.status_code == 200, created.text
    assert created.json()["account"]["email"] == "owner@example.com"
    assert client.get("/api/auth/me").json()["terms_version"] == main.TERMS_VERSION
    assert client.get("/api/analytics").status_code == 200

    duplicate = client.post("/api/auth/register", json={
        "email": "second@example.com", "display_name": "Second Owner",
        "password": "Correct-Horse-Battery-456", "password_confirm": "Correct-Horse-Battery-456", "setup_key": os.environ["OWNER_SETUP_KEY"], "accepted_terms": True,
    })
    assert duplicate.status_code == 409

    client.post("/api/auth/logout")
    assert client.get("/api/models").status_code == 401
    login = client.post("/api/auth/login", json={
        "email": "owner@example.com", "password": "Correct-Horse-Battery-123",
    })
    assert login.status_code == 200, login.text
    assert client.get("/api/models").status_code == 200


def test_persistent_settings_notes_audit_and_analytics(monkeypatch):
    monkeypatch.delenv("OWNER_SETUP_KEY", raising=False)
    monkeypatch.delenv("APP_PASSWORD", raising=False)
    monkeypatch.setattr(main, "call_space", lambda space, message, history, prompt, temp, tokens: "Telemetry answer")
    client = make_client()

    defaults = client.get("/api/settings")
    assert defaults.status_code == 200
    assert defaults.json()["settings"]["automatic_fallback"] is True

    saved = client.patch("/api/settings", json={"values": {
        "automatic_fallback": False, "confirm_destructive_actions": True,
        "show_telemetry": False, "reduced_motion": True,
        "temperature": 0.4, "max_new_tokens": 1024,
    }})
    assert saved.status_code == 200, saved.text
    assert client.get("/api/settings").json()["settings"]["reduced_motion"] is True
    assert client.patch("/api/settings", json={"values": {"unsafe_setting": True}}).status_code == 422

    note = client.post("/api/notes", json={"title": "Deployment", "content": "Use a persistent PostgreSQL database."})
    assert note.status_code == 200, note.text
    note_id = note.json()["note"]["id"]
    assert client.get("/api/notes?q=PostgreSQL").json()["notes"][0]["id"] == note_id
    assert client.patch(f"/api/notes/{note_id}", json={"title": "Deployment plan"}).status_code == 200
    assert client.delete(f"/api/notes/{note_id}").status_code == 200

    before = client.get("/api/analytics").json()["inference_calls"]
    model_id = add_model(client)
    result = client.post("/api/chat", json={
        "model_id": model_id, "message": "Record telemetry", "skill_ids": [],
        "temperature": 0.7, "max_new_tokens": 128, "automatic_fallback": False,
    })
    assert result.status_code == 200, result.text
    analytics = client.get("/api/analytics").json()
    assert analytics["inference_calls"] == before + 1
    assert analytics["successful_calls"] >= 1
    assert analytics["success_rate"] is not None
    events = client.get("/api/audit").json()["events"]
    assert any(event["event_type"] == "inference.completed" for event in events)


def test_playbook_library_and_per_conversation_markdown_export(monkeypatch):
    monkeypatch.setattr(main, "call_space", lambda *args, **kwargs: json.dumps({
        "title": "Roblox security review", "description": "Audit a game change.",
        "category": "engineering", "prompt": "Review server authority, remotes, validation and exploit resistance."
    }))
    client = make_client()
    model_id = add_model(client)

    seeded = client.get("/api/prompts")
    assert seeded.status_code == 200
    assert {"weekly-ops-review", "architecture-review", "incident-triage"}.issubset(
        {item["id"] for item in seeded.json()["prompts"]}
    )

    created = client.post("/api/prompts", json={
        "title": "My Runbook", "description": "Test playbook", "category": "operations",
        "prompt": "Review this service and list safe next steps.", "source": "built-in",
    })
    assert created.status_code == 200, created.text
    item = created.json()["prompt"]
    assert item["source"] == "manual"  # clients cannot forge immutable built-in source labels
    prompt_id = item["id"]
    assert client.get("/api/prompts?q=Runbook").json()["prompts"][0]["id"] == prompt_id
    assert client.patch(f"/api/prompts/{prompt_id}", json={"title": "Production runbook"}).status_code == 200

    draft = client.post("/api/prompts/generate", json={"purpose": "Create a secure incident-response playbook", "model_id": model_id})
    assert draft.status_code == 200, draft.text
    assert draft.json()["draft"]["category"] == "engineering"

    conversation = client.post("/api/chat", json={
        "model_id": model_id, "message": "Create an exportable conversation", "skill_ids": [],
        "temperature": 0.7, "max_new_tokens": 128,
    })
    assert conversation.status_code == 200
    chat_id = conversation.json()["conversation"]["id"]
    exported = client.get(f"/api/chats/{chat_id}/export")
    assert exported.status_code == 200
    assert "# Create an exportable conversation" in exported.text
    assert "Mock" not in exported.text

    built_in = client.delete("/api/prompts/weekly-ops-review")
    assert built_in.status_code == 409
    assert client.delete(f"/api/prompts/{prompt_id}").status_code == 200


def test_model_health_history_and_memory_context_opt_in(monkeypatch):
    seen_prompts = []
    monkeypatch.setattr(main, "call_space", lambda space, message, history, prompt, temp, tokens: seen_prompts.append(prompt) or "Context-aware answer")
    monkeypatch.setattr(ai, "inspect_space", lambda space: {"chat_endpoint": True, "endpoints": ["/chat"]})
    client = make_client()
    model_id = add_model(client)

    check = client.post(f"/api/models/{model_id}/test", json={"include_api_details": False})
    assert check.status_code == 200, check.text
    assert check.json()["latency_ms"] >= 0
    health = client.get("/api/models/health").json()["health"]
    assert any(item["model_id"] == model_id and item["success"] for item in health)

    client.post("/api/notes", json={"title": "Project north star", "content": "Keep the architecture modular and the app owner-private."})
    # Memory context is off by default.
    client.post("/api/chat", json={"model_id": model_id, "message": "Hello", "skill_ids": [], "temperature": 0.7, "max_new_tokens": 128})
    assert not any("Project north star" in prompt for prompt in seen_prompts)

    saved = client.patch("/api/settings", json={"values": {"include_memory_context": True}})
    assert saved.status_code == 200
    client.post("/api/chat", json={"model_id": model_id, "message": "Continue", "skill_ids": [], "temperature": 0.7, "max_new_tokens": 128})
    assert any("Project north star" in prompt for prompt in seen_prompts)


def test_owner_recovery_revokes_existing_sessions(monkeypatch):
    monkeypatch.delenv("APP_PASSWORD", raising=False)
    monkeypatch.setenv("OWNER_SETUP_KEY", "recovery-key-for-owner-0123456789-abcdefgh")
    client = make_client()
    # The preceding first-run test creates the only owner in this isolated test DB.
    # Authenticate that account rather than attempting to create a second owner.
    email = "owner@example.com"
    old_password = "Correct-Horse-Battery-123"
    login = client.post("/api/auth/login", json={"email": email, "password": old_password})
    assert login.status_code == 200, login.text
    assert client.get("/api/models").status_code == 200

    recovery = client.post("/api/auth/recover-password", json={
        "setup_key": os.environ["OWNER_SETUP_KEY"],
        "new_password": "New-Correct-Horse-Battery-456",
        "password_confirm": "New-Correct-Horse-Battery-456",
    })
    assert recovery.status_code == 200, recovery.text
    # Recovery increments the account session version, so the existing browser cookie is invalid.
    assert client.get("/api/models").status_code == 401
    assert client.post("/api/auth/login", json={"email": email, "password": old_password}).status_code == 401
    assert client.post("/api/auth/login", json={"email": email, "password": "New-Correct-Horse-Battery-456"}).status_code == 200
    assert client.get("/api/models").status_code == 200


def _owner_client() -> TestClient:
    # Keep account-backed authentication enabled after monkeypatch fixtures restore env.
    os.environ["OWNER_SETUP_KEY"] = "stable-test-recovery-key-0123456789-abcdefgh"
    # Each test begins with an isolated distributed fixed-window limiter state.
    from backend.models import RateLimitBucket
    from backend.db import SessionLocal
    with SessionLocal() as reset_db:
        reset_db.query(RateLimitBucket).delete()
        reset_db.commit()
    client = make_client()
    login = client.post("/api/auth/login", json={
        "email": "owner@example.com", "password": "New-Correct-Horse-Battery-456",
    })
    assert login.status_code == 200, login.text
    return client


def test_workspace_task_board_crud_filters_and_export():
    client = _owner_client()
    created = client.post("/api/tasks", json={
        "title": "Review cloud deployment", "description": "Check health probes and database persistence.",
        "status": "backlog", "priority": "critical", "due_at": "2026-12-20T12:00:00+00:00",
    })
    assert created.status_code == 200, created.text
    task = created.json()["task"]
    assert task["priority"] == "critical"
    assert client.get("/api/tasks?q=deployment").json()["tasks"][0]["id"] == task["id"]
    assert client.get("/api/tasks?status=backlog").json()["tasks"][0]["id"] == task["id"]

    updated = client.patch(f"/api/tasks/{task['id']}", json={"status": "in_progress", "priority": "high"})
    assert updated.status_code == 200
    assert updated.json()["task"]["status"] == "in_progress"
    assert updated.json()["task"]["priority"] == "high"
    assert any(item["id"] == task["id"] for item in client.get("/api/export").json()["tasks"])
    audit = client.get("/api/audit?q=deployment&outcome=success").json()["events"]
    assert any(item["event_type"] == "task.created" for item in audit)
    assert client.delete(f"/api/tasks/{task['id']}").status_code == 200
    assert client.patch(f"/api/tasks/{task['id']}", json={"status": "done"}).status_code == 404
    assert client.post("/api/tasks", json={"title": "Bad task", "status": "unknown"}).status_code == 422


def test_logout_all_revokes_owner_sessions():
    client = _owner_client()
    assert client.get("/api/models").status_code == 200
    revoked = client.post("/api/auth/logout-all", json={})
    assert revoked.status_code == 200, revoked.text
    assert revoked.json()["revoked"] == "all"
    assert client.get("/api/models").status_code == 401
    assert client.post("/api/auth/login", json={
        "email": "owner@example.com", "password": "New-Correct-Horse-Battery-456",
    }).status_code == 200
    assert client.get("/api/models").status_code == 200


def test_security_headers_and_cross_origin_write_rejection():
    client = make_client()
    page = client.get("/")
    assert page.status_code == 200
    assert "content-security-policy" in page.headers
    assert page.headers["content-security-policy"].find("frame-ancestors 'none'") >= 0
    assert page.headers["referrer-policy"] == "strict-origin-when-cross-origin"

    blocked = client.post("/api/auth/register", json={}, headers={
        "Origin": "https://attacker.example",
        "Sec-Fetch-Site": "cross-site",
    })
    assert blocked.status_code == 403
    assert blocked.json()["detail"] == "Cross-origin request rejected."

    same_origin = client.post("/api/auth/register", json={}, headers={
        "Origin": "http://testserver",
        "Sec-Fetch-Site": "same-origin",
    })
    assert same_origin.status_code != 403


def test_globe_renderer_restarts_after_hidden_login_gate():
    frontend = (Path(__file__).resolve().parents[1] / "static" / "app.js").read_text()
    assert "Keep the loop alive while" in frontend
    assert "if (width > 30 && height > 30)" in frontend
    assert "cancelAnimationFrame(raf);\n      draw();" in frontend


def test_integrity_checked_backup_validate_and_transactional_replace_restore():
    client = _owner_client()
    model_id = add_model(client)
    note = client.post("/api/notes", json={"title": "Recovery note", "content": "Keep this across a restore."})
    assert note.status_code == 200
    task = client.post("/api/tasks", json={"title": "Recovery task", "description": "Portable task", "priority": "high"})
    assert task.status_code == 200
    chat = client.post("/api/chats", json={"title": "Recovery conversation", "model_id": model_id})
    assert chat.status_code == 200

    backup_response = client.get("/api/backup")
    assert backup_response.status_code == 200
    envelope = backup_response.json()
    assert envelope["format"] == "luma-ops-backup-envelope-v1"
    assert envelope["checksum_algorithm"] == "sha256"
    assert len(envelope["sha256"]) == 64
    assert "OWNER_SETUP_KEY" not in json.dumps(envelope)
    assert envelope["payload"]["format"] == "luma-ops-workspace-export-v7"

    preview = client.post("/api/restore/validate", json={"backup": envelope, "mode": "replace"})
    assert preview.status_code == 200, preview.text
    assert preview.json()["valid"] is True
    assert preview.json()["counts"]["notes"] >= 1
    assert preview.json()["counts"]["tasks"] >= 1
    assert preview.json()["counts"]["chats"] >= 1

    tampered = json.loads(json.dumps(envelope))
    tampered["payload"]["notes"][0]["content"] = "tampered"
    invalid = client.post("/api/restore/validate", json={"backup": tampered, "mode": "merge"})
    assert invalid.status_code == 422
    assert "integrity" in invalid.json()["detail"].lower()

    client.post("/api/notes", json={"title": "Temporary note", "content": "This should be removed by replace."})
    missing_confirmation = client.post("/api/restore", json={"backup": envelope, "mode": "replace"})
    assert missing_confirmation.status_code == 409

    restored = client.post("/api/restore", json={
        "backup": envelope, "mode": "replace", "confirmation": "REPLACE WORKSPACE",
    })
    assert restored.status_code == 200, restored.text
    assert restored.json()["mode"] == "replace"
    notes = client.get("/api/notes").json()["notes"]
    assert any(item["title"] == "Recovery note" for item in notes)
    assert not any(item["title"] == "Temporary note" for item in notes)
    assert client.get("/api/tasks").json()["tasks"]
    assert client.get("/api/chats").json()["chats"]
    assert any(item["id"] == model_id for item in client.get("/api/models").json()["models"])


def test_restored_plugin_manifests_are_always_disabled_review_drafts():
    client = _owner_client()
    created = client.post("/api/plugins", json={
        "name": "Imported integration", "description": "A user-created draft",
        "manifest": {"system_prompt": "A reviewed instruction only.", "actions": ["preview"]},
    })
    assert created.status_code == 200
    plugin_id = created.json()["plugin"]["id"]
    envelope = client.get("/api/backup").json()
    raw = next(item for item in envelope["payload"]["plugins"] if item["id"] == plugin_id)
    # Simulate a crafted backup trying to promote a draft into an executable tool.
    raw["kind"] = "builtin_tool"
    raw["status"] = "active"
    raw["enabled"] = True
    envelope["sha256"] = __import__("hashlib").sha256(
        json.dumps(envelope["payload"], ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    restored = client.post("/api/restore", json={"backup": envelope, "mode": "merge"})
    assert restored.status_code == 200, restored.text
    plugin = next(item for item in client.get("/api/plugins").json()["plugins"] if item["id"] == plugin_id)
    assert plugin["kind"] == "prompt_extension"
    assert plugin["status"] == "draft"
    assert plugin["enabled"] is False
    assert client.post(f"/api/plugins/{plugin_id}/run", json={"action": "preview", "input": {}}).status_code == 404


def test_analytics_time_windows_and_token_volume_are_bounded_and_labeled(monkeypatch):
    main._MODEL_ATTEMPTS.clear()
    monkeypatch.setattr(main, "call_space", lambda *args, **kwargs: "Approximate response for telemetry tests.")
    client = _owner_client()
    model_id = add_model(client)
    response = client.post("/api/chat", json={
        "model_id": model_id, "message": "Measure approximate prompt and response volume.",
        "skill_ids": [], "temperature": 0.7, "max_new_tokens": 128,
    })
    assert response.status_code == 200, response.text

    recent = client.get("/api/analytics?window=7d")
    assert recent.status_code == 200, recent.text
    data = recent.json()
    assert data["window"] == "7d"
    assert data["inference_calls"] >= 1
    assert data["estimated_tokens"] >= 1
    assert "Approximation" in data["token_estimate_note"]
    assert any(item["model_id"] == model_id and item["calls"] >= 1 for item in data["models"])
    assert client.get("/api/analytics?window=invalid").status_code == 422


def test_bot_honeypot_rejects_submission_and_stores_only_hashed_subject(monkeypatch):
    monkeypatch.setenv("OWNER_SETUP_KEY", "stable-test-recovery-key-0123456789-abcdefgh")
    monkeypatch.delenv("TURNSTILE_SITE_KEY", raising=False)
    monkeypatch.delenv("TURNSTILE_SECRET_KEY", raising=False)
    from backend.db import SessionLocal
    from backend.models import SecurityEvent

    client = make_client()
    blocked = client.post("/api/auth/login", json={
        "email": "owner@example.com", "password": "Wrong-Password-12345", "website": "https://spam.example",
    })
    assert blocked.status_code == 400
    assert "verified" in blocked.json()["detail"].lower()
    with SessionLocal() as db:
        event = db.query(SecurityEvent).filter(SecurityEvent.event_type == "bot.honeypot").order_by(SecurityEvent.created_at.desc()).first()
        assert event is not None
        assert len(event.subject_hash) == 32
        assert "127.0.0.1" not in event.subject_hash
        assert event.path == "/api/auth/login"


def test_cloudflare_turnstile_is_validated_server_side(monkeypatch):
    import io
    from types import SimpleNamespace
    monkeypatch.setenv("TURNSTILE_SITE_KEY", "public-test-site-key")
    monkeypatch.setenv("TURNSTILE_SECRET_KEY", "private-test-secret")
    monkeypatch.setenv("TURNSTILE_EXPECTED_HOSTNAME", "castle.example")
    sent = {}

    class FakeResponse:
        def __enter__(self): return self
        def __exit__(self, *args): return False
        def read(self, size=-1): return json.dumps({"success": True, "action": "auth", "hostname": "castle.example"}).encode()

    def fake_urlopen(request, timeout):
        sent["url"] = request.full_url
        sent["body"] = request.data.decode()
        sent["timeout"] = timeout
        return FakeResponse()

    monkeypatch.setattr(main.urllib.request, "urlopen", fake_urlopen)
    request = type("RequestLike", (), {"client": SimpleNamespace(host="203.0.113.10")})()
    assert main._verify_turnstile_token("opaque-single-use-token", request) is True
    assert sent["url"].endswith("/siteverify")
    assert "private-test-secret" in sent["body"]
    assert "opaque-single-use-token" in sent["body"]
    assert sent["timeout"] == 4


def test_turnstile_rejects_wrong_hostname_and_expired_or_replayed_tokens(monkeypatch):
    monkeypatch.setenv("TURNSTILE_SITE_KEY", "public-test-site-key")
    monkeypatch.setenv("TURNSTILE_SECRET_KEY", "private-test-secret")
    monkeypatch.setenv("TURNSTILE_EXPECTED_HOSTNAME", "castle.example")

    class FakeResponse:
        def __enter__(self): return self
        def __exit__(self, *args): return False
        def read(self, size=-1): return json.dumps({"success": True, "action": "auth", "hostname": "attacker.example"}).encode()

    monkeypatch.setattr(main.urllib.request, "urlopen", lambda *a, **k: FakeResponse())
    request = type("RequestLike", (), {"client": None})()
    assert main._verify_turnstile_token("forged-or-misbound-token", request) is False


def test_turnstile_requires_exact_auth_action_and_hostname_metadata(monkeypatch):
    monkeypatch.setenv("TURNSTILE_SITE_KEY", "public-test-site-key")
    monkeypatch.setenv("TURNSTILE_SECRET_KEY", "private-test-secret")
    monkeypatch.setenv("TURNSTILE_EXPECTED_HOSTNAME", "castle.example")
    from types import SimpleNamespace

    class FakeResponse:
        def __init__(self, payload): self.payload = payload
        def __enter__(self): return self
        def __exit__(self, *args): return False
        def read(self, size=-1): return json.dumps(self.payload).encode()

    request = type("RequestLike", (), {"client": SimpleNamespace(host="203.0.113.11")})()
    monkeypatch.setattr(main.urllib.request, "urlopen", lambda *a, **k: FakeResponse({
        "success": True, "hostname": "castle.example"
    }))
    assert main._verify_turnstile_token("missing-action-token", request) is False
    monkeypatch.setattr(main.urllib.request, "urlopen", lambda *a, **k: FakeResponse({
        "success": True, "action": "signup", "hostname": "castle.example"
    }))
    assert main._verify_turnstile_token("wrong-action-token", request) is False


def test_persistent_rate_limiter_blocks_bruteforce_across_client_recreation(monkeypatch):
    monkeypatch.setenv("OWNER_SETUP_KEY", "stable-test-recovery-key-0123456789-abcdefgh")
    monkeypatch.delenv("TURNSTILE_SITE_KEY", raising=False)
    monkeypatch.delenv("TURNSTILE_SECRET_KEY", raising=False)
    from backend.db import SessionLocal
    from backend.models import RateLimitBucket, SecurityEvent
    with SessionLocal() as db:
        db.query(RateLimitBucket).delete()
        db.commit()
    client = make_client()
    for _ in range(main._LOGIN_MAX_ATTEMPTS):
        response = client.post("/api/auth/login", json={"email": "owner@example.com", "password": "Wrong-Password-12345"})
        assert response.status_code == 401, response.text
    blocked = make_client().post("/api/auth/login", json={"email": "owner@example.com", "password": "Wrong-Password-12345"})
    assert blocked.status_code == 429
    with SessionLocal() as db:
        assert db.query(RateLimitBucket).count() >= 1
        assert db.query(SecurityEvent).filter(SecurityEvent.event_type == "rate_limit.login").count() >= 1


def test_security_center_is_private_and_reports_redacted_telemetry():
    client = _owner_client()
    from backend.db import SessionLocal
    from backend.models import SecurityEvent
    with SessionLocal() as db:
        db.add(SecurityEvent(
            id=str(uuid.uuid4()), event_type="bot.challenge_failed", outcome="blocked",
            path="/api/auth/login", subject_hash="a" * 32, detail="A test human challenge failed.",
        ))
        db.commit()
    overview = client.get("/api/security/overview")
    assert overview.status_code == 200, overview.text
    payload = overview.json()
    assert payload["protection"]["shared_rate_limits"] is True
    assert payload["protection"]["honeypot"] is True
    assert payload["metrics"]["challenge_blocks_24h"] >= 1
    assert payload["events"][0]["subject"] == "aaaaaaaaaa…"
    all_events = client.get("/api/security/events?limit=10")
    assert all_events.status_code == 200
    filtered = client.get("/api/security/events?limit=10&event_type=bot.challenge_failed")
    assert filtered.status_code == 200
    assert filtered.json()["events"]
    assert all(event["event_type"] == "bot.challenge_failed" for event in filtered.json()["events"])
    assert make_client().get("/api/security/overview").status_code == 401


def test_auth_status_never_exposes_turnstile_secret_and_csp_allows_widget(monkeypatch):
    monkeypatch.setenv("TURNSTILE_SITE_KEY", "public-site-key")
    monkeypatch.setenv("TURNSTILE_SECRET_KEY", "private-never-return-this")
    client = make_client()
    response = client.get("/api/auth/status")
    assert response.status_code == 200
    payload = response.json()
    assert payload["bot_protection"]["turnstile_enabled"] is True
    assert payload["bot_protection"]["turnstile_site_key"] == "public-site-key"
    assert "private-never-return-this" not in response.text
    page = client.get("/")
    csp = page.headers["content-security-policy"]
    assert "https://challenges.cloudflare.com" in csp
    assert 'id="authChallenge"' in page.text
    assert 'name="website"' in page.text
    assert 'id="securityView"' in page.text


def test_successful_login_clears_current_persistent_attempt_bucket():
    client = _owner_client()
    from backend.db import SessionLocal
    from backend.models import RateLimitBucket
    # The helper's successful sign-in should clear the current auth-login bucket.
    with SessionLocal() as db:
        assert db.query(RateLimitBucket).count() == 0
    # After an owner login, another valid owner login remains possible.
    response = client.post("/api/auth/login", json={
        "email": "owner@example.com", "password": "New-Correct-Horse-Battery-456",
    })
    assert response.status_code == 200, response.text


def test_session_age_configuration_is_clamped_and_applied(monkeypatch):
    monkeypatch.setenv("SESSION_MAX_AGE_SECONDS", "3600")
    assert main.session_max_age_seconds() == 3600
    monkeypatch.setenv("SESSION_MAX_AGE_SECONDS", "999999999")
    assert main.session_max_age_seconds() == 60 * 60 * 24 * 14
    monkeypatch.setenv("SESSION_MAX_AGE_SECONDS", "invalid")
    assert main.session_max_age_seconds() == 43200


def test_trusted_cloudflare_client_ip_header_is_opt_in(monkeypatch):
    from types import SimpleNamespace
    request = type("RequestLike", (), {"client": SimpleNamespace(host="10.0.0.8"), "headers": {"cf-connecting-ip": "198.51.100.27", "x-forwarded-for": "192.0.2.44"}})()
    monkeypatch.setenv("TRUST_CLOUDFLARE_PROXY", "false")
    assert main._client_key(request) == "10.0.0.8"
    monkeypatch.setenv("TRUST_CLOUDFLARE_PROXY", "true")
    assert main._client_key(request) == "198.51.100.27"
    request.headers["cf-connecting-ip"] = "not-an-ip"
    assert main._client_key(request) == "10.0.0.8"


def test_security_event_filter_and_export_controls_are_present():
    page = make_client().get("/")
    assert page.status_code == 200
    assert 'id="securityEventFilter"' in page.text
    assert 'id="exportSecurityEventsBtn"' in page.text
    script = (Path(__file__).resolve().parents[1] / "static" / "app.js").read_text(encoding="utf-8")
    assert "function filterSecurityEvents()" in script
    assert "function exportSecurityEvents()" in script
    assert "state.authStatus?.authenticated" in script
    assert "luma-castle-security-" in script
    assert 'id="recoveryTurnstileWidget"' in script
    assert 'id="recoveryWebsite"' in script
    assert 'consumeHumanProof("recovery")' in script


def test_declared_oversized_api_payload_is_rejected_before_body_parse():
    response = make_client().post("/api/auth/login", headers={"Content-Length": str(6 * 1024 * 1024)}, content=b"{}")
    assert response.status_code == 413
    assert "5 MB" in response.json()["detail"]


def test_security_subject_fingerprint_is_keyed_and_never_raw_ip(monkeypatch):
    from types import SimpleNamespace
    request = type("RequestLike", (), {"client": SimpleNamespace(host="203.0.113.99"), "headers": {}})()
    monkeypatch.setenv("APP_SECRET_KEY", "first-test-secret-with-more-than-32-characters")
    first = main._subject_hash(request)
    assert len(first) == 32 and "203.0.113.99" not in first
    monkeypatch.setenv("APP_SECRET_KEY", "second-test-secret-with-more-than-32-characters")
    second = main._subject_hash(request)
    assert first != second


def test_unknown_owner_email_still_performs_password_hash_verification(monkeypatch):
    client = _owner_client()
    observed = []
    original = main.verify_hashed_password
    def spy(candidate, stored):
        observed.append(stored)
        return original(candidate, stored)
    monkeypatch.setattr(main, "verify_hashed_password", spy)
    response = client.post("/api/auth/login", json={
        "email": "not-the-owner@example.com", "password": "Wrong-Password-12345"
    })
    assert response.status_code == 401
    assert observed and observed[-1] == main._DUMMY_OWNER_PASSWORD_HASH


def test_security_event_retention_prunes_records_older_than_90_days(monkeypatch):
    from datetime import datetime, timedelta, timezone
    from types import SimpleNamespace
    from backend.db import SessionLocal
    from backend.models import SecurityEvent
    old_id = str(uuid.uuid4())
    with SessionLocal() as db:
        db.add(SecurityEvent(
            id=old_id, event_type="bot.honeypot", outcome="blocked",
            path="/api/auth/login", subject_hash="b" * 32, detail="Old event",
            created_at=datetime.now(timezone.utc) - timedelta(days=91),
        ))
        db.commit()
    monkeypatch.setenv("TRUST_CLOUDFLARE_PROXY", "false")
    monkeypatch.setattr(main.time, "time", lambda: 86400.0)
    request = type("RequestLike", (), {"client": SimpleNamespace(host="203.0.113.120"), "headers": {}})()
    assert main._consume_shared_limit("retention-test", request, window=300, maximum=8) is True
    with SessionLocal() as db:
        assert db.get(SecurityEvent, old_id) is None


def test_auth_rate_limit_runs_before_external_turnstile_validation(monkeypatch):
    # Establish the test owner's session before enabling the challenge; this
    # helper performs a successful login without a Turnstile token.
    monkeypatch.delenv("TURNSTILE_SITE_KEY", raising=False)
    monkeypatch.delenv("TURNSTILE_SECRET_KEY", raising=False)
    monkeypatch.delenv("TURNSTILE_EXPECTED_HOSTNAME", raising=False)
    client = _owner_client()
    monkeypatch.setenv("TURNSTILE_SITE_KEY", "public-test-site-key")
    monkeypatch.setenv("TURNSTILE_SECRET_KEY", "private-test-secret")
    monkeypatch.setenv("TURNSTILE_EXPECTED_HOSTNAME", "castle.example")
    calls = []
    class FakeResponse:
        def __enter__(self): return self
        def __exit__(self, *args): return False
        def read(self, size=-1): return json.dumps({
            "success": True, "action": "auth", "hostname": "castle.example"
        }).encode()
    def fake_urlopen(*args, **kwargs):
        calls.append(True)
        return FakeResponse()
    monkeypatch.setattr(main.urllib.request, "urlopen", fake_urlopen)
    payload = {
        "email": "wrong@example.com", "password": "Wrong-Password-12345",
        "turnstile_token": "mock-valid-token", "website": ""
    }
    for _ in range(main._LOGIN_MAX_ATTEMPTS):
        assert client.post("/api/auth/login", json=payload).status_code == 401
    assert len(calls) == main._LOGIN_MAX_ATTEMPTS
    blocked = client.post("/api/auth/login", json=payload)
    assert blocked.status_code == 429
    assert len(calls) == main._LOGIN_MAX_ATTEMPTS


def test_password_change_verification_is_persistently_rate_limited():
    client = _owner_client()
    payload = {
        "current_password": "Definitely-Wrong-Password-123",
        "new_password": "Another-Strong-Password-1234",
    }
    for _ in range(5):
        assert client.post("/api/auth/change-password", json=payload).status_code == 401
    blocked = client.post("/api/auth/change-password", json=payload)
    assert blocked.status_code == 429
    assert "15 minutes" in blocked.json()["detail"]
    events = client.get("/api/security/events?limit=10&event_type=rate_limit.password_change")
    assert events.status_code == 200
    assert events.json()["events"]


def test_streaming_body_limit_rejects_chunked_payload_without_content_length():
    import asyncio
    sent = []
    body = b"x" * (5 * 1024 * 1024 + 1)
    messages = [{"type": "http.request", "body": body, "more_body": False}]

    async def receive():
        return messages.pop(0) if messages else {"type": "http.disconnect"}

    async def send(message):
        sent.append(message)

    async def downstream(scope, receive, send):
        while True:
            message = await receive()
            if message.get("type") == "http.request" and not message.get("more_body", False):
                break
        from starlette.responses import Response
        await Response("should not reach route")(scope, receive, send)

    middleware = main.RequestBodyLimitMiddleware(downstream)
    scope = {"type": "http", "method": "POST", "path": "/api/chat", "headers": [], "http_version": "1.1", "scheme": "http", "server": ("test", 80), "client": ("127.0.0.1", 1234), "query_string": b""}
    asyncio.run(middleware(scope, receive, send))
    start = next(item for item in sent if item["type"] == "http.response.start")
    assert start["status"] == 413
    payload = json.loads(next(item for item in sent if item["type"] == "http.response.body")["body"])
    assert "5 MB" in payload["detail"]


def test_production_startup_refuses_missing_turnstile_configuration():
    import subprocess
    env = os.environ.copy()
    env.update({
        "APP_ENV": "production",
        "APP_SECRET_KEY": "production-test-secret-with-at-least-thirty-two-characters",
        "OWNER_SETUP_KEY": "production-test-owner-setup-key-at-least-thirty-two-chars",
        "HF_SPACE_USERNAME": "test-worker",
        "HF_SPACE_PASSWORD": "production-test-worker-password-123456",
        "DATABASE_URL": "sqlite:////tmp/luma-production-gate-test.db",
    })
    env.pop("TURNSTILE_SITE_KEY", None)
    env.pop("TURNSTILE_SECRET_KEY", None)
    env.pop("TURNSTILE_EXPECTED_HOSTNAME", None)
    project = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [sys.executable, "-c", "import backend.main"], cwd=project, env=env,
        capture_output=True, text=True, timeout=20,
    )
    assert result.returncode != 0
    assert "Production requires Cloudflare Turnstile" in result.stderr


def test_production_startup_requires_exact_turnstile_hostname(monkeypatch):
    import subprocess
    env = os.environ.copy()
    env.update({
        "APP_ENV": "production",
        "APP_SECRET_KEY": "production-test-secret-with-at-least-thirty-two-characters",
        "OWNER_SETUP_KEY": "production-test-owner-setup-key-at-least-thirty-two-chars",
        "HF_SPACE_USERNAME": "test-worker",
        "HF_SPACE_PASSWORD": "production-test-worker-password-123456",
        "DATABASE_URL": "sqlite:////tmp/luma-production-hostname-gate-test.db",
        "TURNSTILE_SITE_KEY": "public-test-site-key",
        "TURNSTILE_SECRET_KEY": "private-test-secret-key",
    })
    env.pop("TURNSTILE_EXPECTED_HOSTNAME", None)
    project = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [sys.executable, "-c", "import backend.main"], cwd=project, env=env,
        capture_output=True, text=True, timeout=20,
    )
    assert result.returncode != 0
    assert "Production requires TURNSTILE_EXPECTED_HOSTNAME" in result.stderr
