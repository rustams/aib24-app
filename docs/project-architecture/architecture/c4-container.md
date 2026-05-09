# C4 - Container View

## Scope
Describe runtime containers/services and their responsibilities.

## Initial Container Set
- Frontend (Nuxt)
- Backend services (PHP/Python/Node variants)
- Database
- Queue (optional RabbitMQ)
- Agent orchestration/documentation layer

## Container Diagram (Mermaid)
```mermaid
graph TB
  FE["Frontend"] --> BE["Backend API"]
  BE --> DB["Database"]
  BE --> MQ["Queue"]
  AG["Agent Workflow"] --> FE
  AG --> BE
  AG --> DOCS["Docs and Memory"]
```

## Notes
- Update when service boundaries or ownership change.
