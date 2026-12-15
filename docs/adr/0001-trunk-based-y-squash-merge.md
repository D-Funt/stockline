# ADR-0001: Trunk-based, Conventional Commits y solo squash merge

- **Estado:** aceptado
- **Fecha:** 2026-12-15

## Contexto

Stockline necesita una convención de ramas, de mensajes y de integración antes de escribir código, por tres motivos:

- La CI (P2) se dispara por ramas y PRs, y los rulesets protegen `main`.
- En GitOps (P4), un rollback es un `git revert`, así que `main` tiene que ser fácil de revertir.
- Las métricas de entrega (DORA) se calculan a partir de commits, PRs y despliegues.

El proyecto lo desarrolla una sola persona, con unas 6 horas semanales, y busca despliegues pequeños y frecuentes.

## Alternativas consideradas

**Modelo de ramas**

| Opción | A favor | En contra |
|---|---|---|
| GitFlow (`develop`, `release/`, `hotfix/`) | Encaja con varias versiones publicadas a la vez | Pesado para despliegue continuo; ramas largas y merges grandes |
| GitHub Flow | Sencillo; `main` siempre desplegable | Sin límite explícito a la duración de las ramas |
| **Trunk-based** (ramas de horas o 1–2 días) | Integración diaria, pocos conflictos; es la práctica que *Accelerate* y DORA asocian con alto rendimiento | Exige buena CI y feature flags para el trabajo incompleto |

**Método de integración**

| Opción | A favor | En contra |
|---|---|---|
| Merge commit | Conserva todos los commits de la rama | Historial no lineal; todos los commits deben cumplir el formato; para revertir hay que usar `git revert -m 1`; incompatible con *Require linear history* |
| Rebase merge | Historial lineal y granular | Exige cuidar cada commit de la rama |
| **Squash merge** | Un commit por PR; `git revert` directo; historial lineal | Se pierde en `main` el detalle de los commits de la rama |

## Decisión

- **Trunk-based**, con ramas `tipo/descripcion-corta` y siempre vía PR.
- **Conventional Commits** en el **título de la PR**.
- **Solo squash merge**, configurado en GitHub con el título de la PR como mensaje del commit y su descripción como cuerpo. Merge commit y rebase están desactivados, y la rama se borra al integrar.

## Consecuencias

- **Lo que gano:**
  - `main` tiene un commit por PR, legible como un changelog.
  - Un rollback es un `git revert <sha>` sin ambigüedad, también en GitOps.
  - Herramientas como release-please pueden calcular versiones a partir de los títulos.
  - Las métricas DORA quedan limpias: una PR equivale a un cambio y a un despliegue.
- **Lo que pierdo:**
  - El detalle de los commits intermedios no queda en `main`, aunque sigue en la PR de GitHub.
  - `git blame` señala la PR entera, no el paso concreto.
  - Encadenar ramas da conflictos tras el squash.
- **Pendiente:** hoy nada comprueba que el título de la PR cumpla Conventional Commits. En P2 se añadirá un check en la CI, obligatorio en el ruleset de `main`.
- **Cuándo lo revisaría:** si hubiera que mantener varias versiones publicadas a la vez, o si las PRs dejaran de ser pequeñas.
