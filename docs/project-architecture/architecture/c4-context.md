# C4 - System Context

## Scope
Describe how this system interacts with external users, services, and platforms.

## Actors
- Product team
- End users
- AI agents
- External platform APIs (e.g., Bitrix24)

## Context Diagram (Mermaid)
```mermaid
graph LR
  User["End User"] --> App["Newmarketing System"]
  Agent["AI Agent"] --> App
  App --> B24["Bitrix24 APIs"]
  Team["Engineering Team"] --> App
```

## Notes
- Keep this level technology-agnostic.
- Link ADRs when boundaries change.
