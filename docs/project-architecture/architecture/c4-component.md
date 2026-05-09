# C4 - Component View

## Scope
Describe internal components of the selected container.

## Suggested Focus
Start with backend API components:
- API routes/controllers
- domain logic/services
- data access layer
- observability/telemetry

## Component Diagram (Template)
```mermaid
graph LR
  API["API Layer"] --> SVC["Domain Services"]
  SVC --> REPO["Repositories"]
  API --> OBS["Telemetry/Logging"]
```

## Notes
- Keep components mapped to real modules/directories.
