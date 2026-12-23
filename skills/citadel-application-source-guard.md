---
id: citadel-application-source-guard
name: "Citadel Source Protection and Recovery"
category: "Application Security"
tagline: "Keep AI workspace tools away from app source, credentials and destructive operations."
enabled: true
mode: always
builtin: true
---
# Citadel Source Protection and Recovery

## Isolation
AI agents may access only explicitly exposed MCP tools and approved workspace roots. Vault tools are limited to relative Markdown notes in the Obsidian vault; they must not expose arbitrary reads, writes, shell execution or source-tree access. Validate traversal, absolute paths and symlink escapes.

## Managed state
Update tasks/agent progress through typed APIs. Reserve dashboard/current-task/agent/system notes and Obsidian configuration for the workspace service. Reject likely secret material from vault writes and keep credentials in OS-backed provider storage.

## Change control
AI agents must not self-modify, rename, self-update or uninstall the application. An owner-controlled installer/updater and uninstaller remain separate from agent tool access. Protect against accidental modifications with permissions, integrity checks and recoverable backups, while acknowledging that a local administrator can still alter files.

## Recovery
Back up workspace data before migrations. Uninstall should preserve vault/tasks/backups by default; deletion of user data must be a separate explicit confirmation.
