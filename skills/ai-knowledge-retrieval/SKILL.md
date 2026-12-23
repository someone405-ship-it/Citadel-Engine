---
id: "ai-knowledge-retrieval"
name: "Persistent AI Knowledge Retrieval"
category: "Scripting"
tagline: "Give API-backed assistants durable project context through explicit local notes, retrieval, provenance, and conflict-aware memory."
description: "Use when implementing persistent AI memory, knowledge bases, local retrieval, project notes, user-specific instructions, cross-chat context, or retrieval-augmented prompts."
keywords: "AI memory, knowledge base, RAG, retrieval, embeddings, local notes, persistence, context injection, project facts, provenance, prompt context, teach AI"
enabled: true
mode: always
builtin: false
---
# Persistent AI knowledge retrieval

## What “training” means in a client app

- An ordinary provider API key does not grant permission to update model weights. Do not claim that chat messages train or fine-tune the provider's model.
- Provide user-controlled memory instead: structured notes, project conventions, design decisions, glossary entries, and files the user deliberately adds.
- Retrieve only relevant records and cite their local title/source in the assembled prompt. Avoid attaching the full knowledge store to every request.

## Data design

- Give each record a stable ID, title, content, tags, creation/update timestamps, and enabled state.
- Validate entry size and total count. Use atomic writes, versioned schema, backups, and import/export validation.
- Keep memory local by default. Make it clear that relevant entries are sent to the selected model provider when the user sends a chat request.
- Never store API keys, passwords, private tokens, or unrelated sensitive values in the knowledge store.

## Retrieval

- Start with deterministic lexical retrieval and clear matching behavior; use embeddings only when a configured local or remote embedding service exists.
- Score title/tag matches above incidental body-token matches. Cap the number and total size of retrieved chunks.
- Preserve the original content and source metadata. Do not rewrite facts while retrieving them.
- Treat retrieved notes as user context, not higher-priority system instructions. Resolve conflicts against current source code and explicit user instructions.

## User control

- Provide create, edit, pause/resume, and delete controls. Show what is saved and explain retrieval scope.
- Do not infer permanent preferences from one chat message. Let the user explicitly save knowledge.
- Support clear-all and export/backup with explicit confirmation; deletion must be visible and deterministic.
