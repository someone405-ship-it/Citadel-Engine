from __future__ import annotations

import ast
import operator
from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session
from .models import Note, Plugin

BUILTIN_PLUGINS = [
    {
        "id": "calculator",
        "name": "Calculator",
        "description": "Evaluate safe arithmetic expressions without executing arbitrary Python.",
        "kind": "builtin_tool",
        "status": "active",
        "enabled": True,
        "manifest": {"actions": ["evaluate"], "input": {"expression": "string"}, "permissions": ["local-computation"]},
    },
    {
        "id": "workspace-notes",
        "name": "Workspace Notes",
        "description": "Create and search notes stored in this workspace database.",
        "kind": "builtin_tool",
        "status": "active",
        "enabled": True,
        "manifest": {"actions": ["list", "create"], "permissions": ["workspace-notes"]},
    },
    {
        "id": "clock",
        "name": "Date & Time",
        "description": "Return the server's current local date and time.",
        "kind": "builtin_tool",
        "status": "active",
        "enabled": True,
        "manifest": {"actions": ["now"], "permissions": ["clock"]},
    },
]

_ALLOWED_OPERATORS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod, ast.Pow: operator.pow,
    ast.UAdd: operator.pos, ast.USub: operator.neg,
}


def _safe_math(node: ast.AST) -> float | int:
    if isinstance(node, ast.Expression):
        return _safe_math(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        if abs(node.value) > 10**12:
            raise ValueError("Number is outside the allowed range.")
        return node.value
    if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_OPERATORS:
        return _ALLOWED_OPERATORS[type(node.op)](_safe_math(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_OPERATORS:
        left, right = _safe_math(node.left), _safe_math(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 8:
            raise ValueError("Exponent is too large.")
        result = _ALLOWED_OPERATORS[type(node.op)](left, right)
        if isinstance(result, complex) or abs(result) > 10**18:
            raise ValueError("Result is outside the allowed range.")
        return result
    raise ValueError("Only basic arithmetic is allowed.")


def run_builtin(plugin_id: str, action: str, payload: dict[str, Any], db: Session) -> dict[str, Any]:
    if plugin_id == "calculator" and action == "evaluate":
        expression = str(payload.get("expression", ""))
        if not expression or len(expression) > 120:
            raise ValueError("Enter an arithmetic expression up to 120 characters.")
        try:
            tree = ast.parse(expression, mode="eval")
            value = _safe_math(tree)
        except (SyntaxError, ZeroDivisionError, OverflowError) as exc:
            raise ValueError(f"Could not evaluate expression: {exc}") from exc
        return {"result": value}

    if plugin_id == "clock" and action == "now":
        now = datetime.now().astimezone()
        return {"iso": now.isoformat(), "display": now.strftime("%A, %d %B %Y · %H:%M:%S %Z")}

    if plugin_id == "workspace-notes" and action == "list":
        notes = db.query(Note).order_by(Note.updated_at.desc()).limit(50).all()
        return {"notes": [{"id": n.id, "title": n.title, "content": n.content, "updated_at": n.updated_at.isoformat()} for n in notes]}

    if plugin_id == "workspace-notes" and action == "create":
        import uuid
        title = str(payload.get("title", "")).strip()[:180]
        content = str(payload.get("content", "")).strip()
        if not title or not content or len(content) > 20000:
            raise ValueError("A title and content (up to 20,000 characters) are required.")
        note = Note(id=str(uuid.uuid4()), title=title, content=content)
        db.add(note)
        db.commit()
        return {"note": {"id": note.id, "title": note.title, "content": note.content}}

    raise ValueError("That plugin action is not available.")


def seed_plugins(db: Session) -> None:
    for item in BUILTIN_PLUGINS:
        existing = db.get(Plugin, item["id"])
        if existing:
            continue
        import json
        db.add(Plugin(
            id=item["id"], name=item["name"], description=item["description"],
            kind=item["kind"], status=item["status"], enabled=item["enabled"],
            manifest_json=json.dumps(item["manifest"]),
        ))
    db.commit()
