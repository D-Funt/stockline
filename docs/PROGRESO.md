# Progreso de Stockline

Única fuente del temario y del calendario. Claude la actualiza solo cuando Dylan confirma que un tema cumple la definición de terminado (ver `CLAUDE.md`).

Leyenda: `[ ]` pendiente · `[~]` a medias · `[x]` terminado

**Registro de cada casilla:**
- Al empezarla pasa a `[~]` y se anota `inicio AAAA-MM-DD`. Al terminarla pasa a `[x]` y se añade `fin AAAA-MM-DD`.
- Antes de marcarla como terminada, Claude hace un **mini examen** de 3 a 5 preguntas sin mirar apuntes. Debajo de la casilla queda una línea `Gaps:` con lo que no supe responder bien, o `Gaps: ninguno`. Si el examen está pendiente, se indica.
- Un gap no reabre la casilla: se repasa antes de cerrar el tema y se vuelve a preguntar en el siguiente mini examen.

Ejemplo:
```
- [x] Clúster kind, namespaces, contextos (inicio 2027-01-05 · fin 2027-01-07)
  - Gaps: diferencia entre contexto y cluster en el kubeconfig
```

## Resumen

| Bloque | Hechos | Total | % |
|---|---|---|---|
| **Ruta a marzo** (temas P0–P7) | 4 | 41 | 10 % |
| **Ruta a marzo** (escenarios de fallo) | 0 | 7 | 0 % |
| **Ruta a marzo** (entregables del repo) | 0 | 13 | 0 % |
| **Ruta a marzo (total)** | **4** | **61** | **7 %** |
| Después de marzo | 0 | 25 | 0 % |

**Semana actual:** 1 (15 a 21 de diciembre de 2026)
**Tema actual:** P1. App y contenedor (P0 terminado el 15 de diciembre)
**Próximo punto de control:** 25 de enero de 2027

---

# RUTA A MARZO (prioridad absoluta)

**Qué debe demostrar el repo:** que puedo tomar una aplicación, desplegarla de forma automatizada, mantenerla, detectar problemas y recuperarla. No es una colección de herramientas instaladas: es capacidad de operar.

## Calendario

Es una estimación inicial y se ajusta en cada punto de control. Cuento unas 6 horas semanales de proyecto.

| Semana | Fechas | Foco | Entregable |
|---|---|---|---|
| 1 y 2 | 15 a 28 dic | P0 y P1: app, Docker y Compose; Linux y redes básicos | La app arranca de cero con un comando |
| 3 | 29 dic a 4 ene | P2: CI con tests, build, GHCR, Trivy y permisos mínimos | Pipeline verde con imagen versionada por SHA |
| 4 y 5 | 5 a 18 ene | P3: Kubernetes a mano con kind y diagnóstico | App en kind, rolling update y fallos diagnosticados |
| 6 | 19 a 25 ene | P4: GitOps con Helm y Argo CD. **Punto de control: 25 de enero** | Un cambio en el repo de configuración llega al clúster |
| 7 y 8 | 26 ene a 8 feb | P5: Prometheus y Grafana, SLI y SLO, alertas | Dashboard RED y una alerta que dispara |
| — | ~15 feb | **Hito: repo presentable** para procesos avanzados | README, diagrama y ADRs al día |
| 9 y 10 | 9 a 22 feb | P6: Terraform y OIDC en AWS (demo pequeña) y secretos mínimos | Rol OIDC sin claves guardadas; infraestructura destruida después |
| 11 | 23 feb a 1 mar | P7: seguridad mínima (Pod Security, NetworkPolicies y escaneo) | Namespace en nivel restricted, con política de red |
| 12 y 13 | 2 a 15 mar | Pulir: completar fallos y postmortems, runbooks y demo grabada | Repo final |
| 14 y 15 | 16 a 31 mar | Entrevistas, repaso y colchón | Oferta |

**Punto de control del 25 de enero.** Si no existe el MVP (app, Docker, Actions, Kubernetes y al menos un despliegue con Helm), hay que recortar. El orden de recorte, de lo primero a lo último, es:
1. Argo CD pasa a concepto, con una demo mínima.
2. Helm se queda en un chart sencillo.
3. Se reduce la parte de seguridad.

No se recortan: Docker, CI, Kubernetes a mano, diagnóstico de fallos ni postmortems.

**Arriesgado:** las semanas 1 y 2 tienen mucha carga y caen en Navidad. Si P1 no está cerrada el 28 de diciembre, revisar el calendario antes de empezar P2.

## P0. Preparación
- [x] Repo `stockline` en GitHub (público), README inicial, `.gitignore`, `.gitattributes`, convención de commits y de ramas (inicio 2026-11-16 · fin 2026-12-15)
  - Gaps: qué mensaje deja el squash en main (título y cuerpo de la PR, no los commits); qué error concreto evita `eol=lf` en un .sh (`bad interpreter` por el `\r`)
- [x] Herramientas: Docker (y Compose), kind, kubectl, git, `gh` (inicio 2026-12-15 · fin 2026-12-15)
  - Gaps: distinguir "could not be found in this WSL 2 distro" (cliente de Windows, integración inactiva) de "permission denied" (grupo docker); version skew de kubectl (±1 minor respecto al kube-apiserver, resuelto el 2026-12-16)
- [x] `docs/PROGRESO.md`, carpeta `docs/adr` para decisiones y carpeta `docs/postmortems` (inicio 2026-11-16 · fin 2026-12-15)
  - Gaps: ninguno

## P1. App y contenedor
- [x] App Django con los endpoints y las reglas de producción (config por entorno, health live y ready, logs JSON, migraciones aparte) (inicio 2026-12-15 · fin 2026-12-16)
  - Gaps: para qué firma SECRET_KEY y por qué fail fast; ejemplo concreto de "pasa en local, falla en CI" (migración sin git add, dependencia fuera de uv.lock)
- [ ] Dockerfile multi-stage, usuario sin privilegios, base fijada, `.dockerignore`, forma exec y SIGTERM
- [ ] Docker Compose con la app y PostgreSQL, con healthcheck; levantar todo con un comando
- [ ] Redes de contenedores: DNS interno, puertos, comunicación entre servicios; diagnosticar un fallo de conectividad
- [ ] Análisis de la imagen: tamaño, capas y caché; tags por SHA

## P2. CI con GitHub Actions
- [ ] Workflow de PR: tests, lint, matriz, caché, concurrency, permisos mínimos del token
- [ ] Workflow de release: build, publicación en GHCR, tags por SHA y por versión; separar PR y release
- [ ] Actions fijadas por SHA y Dependabot; CodeQL; Trivy sobre la imagen y SBOM
- [ ] Protección de rama o ruleset con checks obligatorios; `CODEOWNERS` sobre `.github/workflows/`
- [ ] Prueba de seguridad: inyección en un step a propósito y su arreglo

## P3. Kubernetes a mano (kind)
- [ ] Clúster kind, namespaces, contextos
- [ ] Deployment, Service, Ingress, ConfigMap y Secret
- [ ] PostgreSQL con almacenamiento persistente (StatefulSet y PVC)
- [ ] Probes, requests y limits; Job de migraciones
- [ ] Rolling update sin caída, `rollout status`, `history` y `undo`; PodDisruptionBudget; HPA
- [ ] RBAC mínimo con ServiceAccount propia
- [ ] Diagnóstico: Pods que no arrancan, errores de scheduling, DNS, servicios inaccesibles y reinicios continuos

## P4. GitOps con Helm y Argo CD
- [ ] Chart de Helm de la API con values para desarrollo y producción
- [ ] Repo de configuración separado del repo de la app
- [ ] Argo CD en kind: Application, sincronización automática con `prune` y `selfHeal`
- [ ] El pipeline actualiza la versión de la imagen en el repo de configuración; rollback con `git revert`
- [ ] Prueba de deriva: cambio manual en el clúster y reacción de Argo CD
- [ ] Concepto (sin demo): despliegue directo desde el pipeline (push) frente a GitOps (pull), y cuándo elegiría cada uno

## P5. Observabilidad básica y SLO
- [ ] Prometheus y Grafana en el clúster; métricas de la API (peticiones, latencia p50, p95 y p99, errores)
- [ ] Reglas de alerta con Alertmanager; qué alerta despierta a alguien y cuál es ruido
- [ ] Logs JSON estructurados; recorrer con ellos la investigación de un aumento de errores
- [ ] Definir SLIs y un SLO con presupuesto de error
- [ ] Cardinalidad de las etiquetas: explicar por qué un ID de usuario no es una etiqueta

## P6. Terraform y AWS (demo pequeña)
- [ ] Terraform: recursos pequeños, variables, outputs, estado remoto con bloqueo, `plan` en cada PR
- [ ] Rol IAM con proveedor OIDC de GitHub y política de confianza restringida; el workflow asume el rol sin claves guardadas
- [ ] Opcional si hay tiempo y presupuesto: ECR o un entorno EKS temporal, destruido tras cada prueba
- [ ] `terraform destroy` de todo lo creado y comprobación en la consola
- [ ] Pedir siempre confirmación antes de crear algo que cobre

## P7. Secretos y seguridad mínima
- [ ] Demostrar por qué un Secret de Kubernetes no es cifrado
- [ ] Una solución para GitOps, External Secrets (con AWS) o Sealed Secrets, y saber compararlas con SOPS
- [ ] Pod Security (nivel restricted en mi namespace) y `securityContext` completo
- [ ] NetworkPolicies con denegación por defecto (comprobar que el CNI las aplica)
- [ ] Escaneo de imágenes ya integrado en CI; Kyverno y Cosign solo si hay tiempo

## Escenarios de fallo y postmortems

Para cada escenario: provoco el fallo a propósito, lo diagnostico yo y escribo un postmortem corto en `docs/postmortems` (plantilla en `docs/postmortems/PLANTILLA.md`). Para los incidentes habituales, escribo también un runbook. Se hacen a medida que avanzan las etapas, no todos al final.

- [ ] Una release introduce errores 500: detectarlo con métricas y hacer rollback (P4–P5)
- [ ] PostgreSQL deja de responder: investigar conectividad, logs y dependencias (P1–P3)
- [ ] Un Pod consume demasiada memoria: identificar OOMKilled y corregir los recursos (P3)
- [ ] Un Pod no supera readiness: diagnosticar por qué Kubernetes no lo considera listo (P3)
- [ ] Un servicio no resuelve DNS: investigar la red y CoreDNS (P3)
- [ ] Un despliegue se queda atascado: investigar eventos, scheduling y estado de Argo CD (P4)
- [ ] Una credencial deja de funcionar: investigar IAM, permisos y gestión de secretos (P6–P7)

## Entregables del repositorio (checklist final)
- [ ] Diagrama de arquitectura y descripción de componentes
- [ ] README para instalar y ejecutar desde cero
- [ ] Dockerfile y Docker Compose
- [ ] Workflows de GitHub Actions
- [ ] Manifiestos de Kubernetes y chart de Helm
- [ ] Configuración de Argo CD
- [ ] Terraform y documentación de la infraestructura AWS
- [ ] Dashboards de Grafana y reglas de alerta
- [ ] Definición de SLI y SLO
- [ ] Tres runbooks de incidentes habituales
- [ ] Al menos dos postmortems de fallos simulados
- [ ] ADRs con decisiones y alternativas (por ejemplo: Argo CD o Flux, Helm o Kustomize, OIDC o access keys, kind antes que EKS)
- [ ] Demo grabada de un despliegue y de una recuperación

---

# DESPUÉS DE MARZO

Todo esto sigue como objetivo. Se aborda cuando termine la Ruta a marzo, o antes si una oferta concreta lo exige. Mismo criterio: un tema a la vez y definición de terminado.

## Complementarios
- [ ] M1. Migración desde Jenkins (y Azure DevOps a nivel de concepto): Jenkins en Docker, Jenkinsfile, GitHub Actions Importer (`audit`, `forecast`, `dry-run`, `migrate`), lo no convertible y plan por olas. Más prioritario si una oferta lo menciona.
- [ ] M2. Runners self-hosted y Actions Runner Controller: ARC con runner scale sets en kind, runners efímeros, grupos de runners y despliegue al clúster
- [ ] M3. Secretos en profundidad: comparar Sealed Secrets, External Secrets y SOPS; rotación, Vault, cert-manager e identidad de carga de trabajo
- [ ] M4. Terraform en profundidad: módulos propios, pruebas, Ansible (inventario, roles, handlers, `--check --diff`) y políticas
- [ ] M5. DORA y métricas de entrega: panel con las cinco métricas actuales y datos de la API de GitHub; definiciones acordadas
- [ ] M6. Logs con Elastic Stack y OpenSearch: comprobar antes la memoria; ECK, Fluent Bit o Filebeat, ECS, ILM y Kibana; comparar con Loki
- [ ] M7. Seguridad del clúster avanzada: Kyverno o Gatekeeper, Cosign con verificación en admisión, attestations, auditoría, Falco y kube-bench
- [ ] M8. Entrega progresiva: Argo Rollouts (canary y blue-green), análisis con métricas, expand y contract, feature flags y Flagger
- [ ] M9. Helm y Kustomize en profundidad: hooks, valores por entorno, Kustomize con base y overlays, y cuándo usar cada uno
- [ ] M10. Alternativas y cultura de plataforma: Flux, Tekton y Backstage

## Extensiones (conceptual o mini-demo)
- [ ] cert-manager y TLS en el Ingress
- [ ] Backups y recuperación con Velero (simular una pérdida y restaurar)
- [ ] Costes: OpenCost o Kubecost y FinOps
- [ ] Crossplane y Cluster API
- [ ] Service mesh (mTLS, división de tráfico) y Gateway API
- [ ] Policy as code con OPA y Conftest; pruebas de infraestructura (Terratest, kuttl)
- [ ] SRE avanzado: gestión de incidentes y guardias
- [ ] Platform engineering: golden paths, plataforma como producto e IDP; reusable workflow y composite action como golden path
- [ ] GitHub a escala: EMU, rulesets de organización, registro de auditoría, GitHub Apps, API REST y GraphQL
- [ ] Gestión de artefactos: GitHub Packages, Artifactory y Nexus
- [ ] Kubernetes gestionado (EKS, AKS y GKE) y qué cambia respecto a kind
- [ ] Linux tipo RHEL (systemd, dnf, SELinux) y Podman en profundidad
- [ ] IA en el ciclo de desarrollo: gobierno, revisión humana, permisos de agentes y un ejemplo propio
- [ ] Marco SPACE y límites de las métricas de productividad
- [ ] Certificaciones: CKS (ya comprado), Terraform, GitHub y AWS DevOps, con fechas realistas
