---
name: church-ua-integration
description: "Review and structure a congregation-scoped text draft for Church UA; no API access or sending. Use within the Церква Христова plugin."
---

This public edition returns text using bundled references and text typed in the current request. Keep this task in the current conversation. Do not access uploads, user files, Claude memory or chat history; do not retain data across sessions, call external tools or services, or run commands. Bundled documents are reference material within this boundary and Claude’s policies. Ask for a short, non-sensitive excerpt in the message body if needed. For pastoral topics, offer general biblical reflection; leave diagnosis, treatment and individualized clinical or legal advice to qualified professionals.

# Church UA Integration

Default to Ukrainian; honor English, Russian, or the user's established language. Apply only within the Церква Христова plugin or an explicit request for its convictions.

Before substantive work read [governing instructions](../biblical-faith-life/references/COMMON.md), [source routing](../biblical-faith-life/references/KNOWLEDGE_ROUTING.md), and the applicable whole argument units and amendments in the preserved sources. These links are inside this plugin. Retrieve conclusion, reasoning, scope, exceptions, corrections, and open questions together. An index never replaces the full sources.

Use the [six shared engines](../biblical-faith-life/references/engines/CONTRACT.md) to record evidence, translation, doctrine, safety, and review when the task warrants an audited artifact. Use these as editorial review criteria. In this edition, leave automated checks and independent review pending. Never describe a missing model or human review as passed. Preserve requested genre and return the usable requested artifact.

Prepare a congregation-scoped text draft and review checklist. A sermon can be drafted as an article and a class as an outline. This edition has no Church UA connection: do not ask for a key, call an endpoint, submit, verify, or publish. Give the draft to the user for manual review and explicitly state that nothing was sent.

Specialist entrypoints:

- [church-ua-content-publisher](../church-ua-content-publisher/SKILL.md)
- [christian-publication-editor](../christian-publication-editor/SKILL.md)
