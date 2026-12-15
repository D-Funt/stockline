# Stockline

API de stock y productos para retail (Django y PostgreSQL) que uso como excusa para recorrer el camino completo **del código al clúster**: contenedores, CI/CD con GitHub Actions, Kubernetes, GitOps con Helm y Argo CD, observabilidad, IaC y seguridad. Y, sobre todo, para **operarla**: provocar fallos, diagnosticarlos, recuperarlos y escribir sus postmortems.

> **Estado:** en construcción (P0, preparación). El progreso detallado está en [docs/PROGRESO.md](docs/PROGRESO.md).

## Qué hay (y habrá) en este repo

| Pieza | Estado |
|---|---|
| App Django (`/products`, `/stock`, `/health/live`, `/health/ready`) | Pendiente |
| Docker y Docker Compose | Pendiente |
| CI con GitHub Actions (tests, build, GHCR, escaneo) | Pendiente |
| Kubernetes en kind | Pendiente |
| GitOps con Helm y Argo CD | Pendiente |
| Prometheus, Grafana, SLI y SLO | Pendiente |
| Terraform y OIDC en AWS | Pendiente |
| Postmortems y runbooks | Pendiente |

## Documentación

- [docs/PROGRESO.md](docs/PROGRESO.md): temario, calendario y estado.
- [docs/adr/](docs/adr/): decisiones de arquitectura y sus alternativas.
- [docs/postmortems/](docs/postmortems/): análisis de fallos provocados a propósito.

## Cómo contribuir (convención del repo)

- **Ramas:** trunk-based. Ramas cortas (horas o 1–2 días) con el formato `tipo/descripcion-corta`, por ejemplo `feat/stock-post` o `ci/trivy-scan`.
- **Integración:** siempre vía pull request y **solo squash merge**, así que `main` tiene un commit por PR y un historial lineal.
- **Mensajes:** el título de la PR sigue [Conventional Commits](https://www.conventionalcommits.org/es/v1.0.0/) (`feat:`, `fix:`, `docs:`, `ci:`, `build:`, `refactor:`, `test:`, `chore:`), porque se convierte en el mensaje del commit en `main`.
- **Finales de línea:** `.gitattributes` fuerza LF en el repo, así que los scripts funcionan en Linux aunque se editen en Windows.
- **Secretos:** nunca en el repo. `.env.example` lleva solo valores ficticios.
