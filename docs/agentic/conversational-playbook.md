# RC9.2 — Conversational-First Playbook

**Una instancia por cliente, una carpeta abierta, lenguaje natural como interfaz habitual.** La release sigue siendo RC9 en arquitectura; RC9.1 (`1.0.0rc9.post1` en metadatos Python) añade instrucciones de orquestación, selección automática de diez skills de consulta y un actualizador incremental externo. RC9.2 (`1.0.0rc9.post2`) incorpora Observability Engineer y siete skills; no añade perfiles, gates, MCP ni nuevas autorizaciones.

## Cómo utilizarlo

Abre la raíz exterior en Claude Desktop Code, VS Code con Claude Code o CLI. Prepara Python/venv una vez siguiendo el Bootstrap. En una instancia nueva ejecuta `/dea-doctor` y `/dea-init`; revisa el preview y confirma explícitamente la creación. Luego di: **«Retoma el proyecto, dime dónde estamos y qué debemos hacer a continuación».** Claude consulta el estado y selecciona las capacidades. Puedes seguir usando `/dea-start` y otros slash commands como atajos; no debes memorizar los scripts.

| Nivel | Quién actúa |
|---|---|
| Conversación | Claude analiza, selecciona skills, coordina roles, ejecuta consultas, prepara drafts y pruebas permitidas. |
| Atajo explícito | `/dea-init` inicia con preview; otras skills manuales siguen disponibles, por ejemplo `/kb-ingest`, `/dea-activate`, `/dea-update`. |
| Control humano | Revisar/aprobar, registrar decisiones protegidas, sincronizar KB, activar tecnología, registrar extensiones, actualizar, publicar y ejecutar DEV autorizado en terminal independiente. |

El padre utiliza `python -m scripts.instance run scripts.<module> ...` desde la raíz exterior para scripts de proyecto; las rutas de archivos llevan el código del hijo. Los comandos de esta guía son una **referencia interna**, no tareas para el usuario salvo donde se marca HUMANO. No usar `cd` en la sesión, shell chaining ni bypass. Los delegados de solo lectura no ejecutan Python ni editan. Si no puede ejecutar una operación permitida, Claude comunica el error y solicita la mínima intervención; no simula resultados.

## Prompts prácticos por etapa

Los ejemplos son sintéticos; sustituye alcance, IDs y fuentes por los del proyecto real. Las consultas se ejecutan según disponibilidad y fase; no son promesas de que un modelo seleccione una skill en todos los casos.

| Etapa | Pídele a Claude | Resultado esperado / herramientas internas |
|---|---|---|
| Inicio diario | «Retoma el proyecto, revisa fase, perfil, KB, bloqueos y próximos pasos. No cambies archivos». | `scripts.instance start`, `dea-start/status`; estado registrado, no aprobación. |
| Diagnóstico | «Comprueba si mi entorno está listo para trabajar». | `scripts.instance doctor`, `dea-doctor`; fallos reales y reparación humana si procede. |
| Discovery | «Analiza estas fuentes autorizadas. Identifica objetivos, stakeholders, fuentes de datos, gaps y preguntas». | Context plan global, discovery-assessment, Business Analyst; drafts trazables, sin implementación. |
| Casos de uso y tecnología | «Con los requisitos confirmados, propón casos de uso y compara los cuatro perfiles del Accelerator. Recomienda una arquitectura y justifica alternativas y restricciones». | `scripts.inception options` vía runner, contexto KB, Data Architect y Security Reviewer; propuesta, no decisión aprobada. |
| KB ingesta | «Quiero incorporar el transcript de la reunión al conocimiento. Pregúntame por la autorización y clasificación antes de leerlo». | Procedimiento kb-ingest; candidatos, fuentes y conflictos; humano confirma registros. |
| KB consulta | «¿Qué decisiones confirmadas tenemos sobre seguridad y acceso? Cita sus fuentes». | kb-search/context con términos acotados, sin candidatos salvo solicitud. |
| Inception | «Prepara el borrador de Inception con las alternativas, DevOps, roadmap y gaps; verifica si podemos revisarlo». | inception status, devops show/validate, KB audit, inception review-draft; hash real si válido. HUMANO registra revisión y activa. |
| G0 | «Analiza el alcance del incremento acordado y prepara Discovery del incremento para revisión». | Context plan actual G0, discovery-assessment, increment check; aprobación humana. |
| G1 | «Define requisitos, reglas de negocio y casos de uso del incremento; verifica trazabilidad». | requirements-engineering, extract-business-rules, create-use-case, validate-traceability; check G1. |
| G2 | «Diseña la arquitectura y contratos de datos del incremento; identifica capacidades pendientes». | architecture-review, create-data-contract, create-adr, review-security y perfil; check G2. |
| G3 | «Divide el incremento en historias verificables, define dependencias y propone pruebas y readiness DEV». | create-implementation-plan, generate-backlog, generate-test-cases; plan a revisar; no aprobación. |
| G4 | «Comprueba G0–G3 y la historia acordada; si está autorizada, implementa solo esa historia y prueba localmente». | Context plan historia, perfil y skills de ingeniería; tests, DEV prepare/verify si corresponde; HUMANO publica/ejecuta, QA independiente. |
| G5 | «Evalúa evidencia de aceptación, calidad y reconciliación; señala qué falta para G5». | review-definition-of-done, review-data-quality, validate-traceability, increment check; humano acepta. |
| G6 | «Prepara la revisión de release: evidencias, riesgos y pasos de promoción». | Gate G6, CI/artefactos, revisión humana; sin despliegue. |
| Extensiones | «Prepara un agente local especialista en mi dominio, sin permisos nuevos». | Procedimiento dea-create-agent/skill; propuesta privada; humano registra y reinicia. |
| Actualización | «Dime qué versión tengo, si hay drift y cómo incorporar una nueva release». | dea-version/diff, preparar instrucciones; HUMANO ejecuta actualizador. |
| Cierre diario | «Resume lo hecho, pruebas, artefactos, decisiones y pendientes; actualiza el estado editable». | Estado/roadmap permitido; preserva aprobaciones y KB privada. |

## Ejemplo completo: comparar perfiles

**Tú:** «Estamos evaluando un Data Lake para minería. Usa el contexto confirmado y compara perfiles, arquitectura medallion, operación, costes a validar y seguridad. No selecciones nada todavía».

**Claude (comportamiento esperado):** recupera contexto y `scripts.inception options` mediante runner; solicita al Data Architect y Security Reviewer análisis acotado si corresponde. Presenta alternativas soportadas, restricciones verificadas frente a supuestas, recomendación razonada, preguntas pendientes y próximos pasos. Si no hay datos de costes o conectividad, los marca pendientes en vez de inventarlos. Si se pide actualizar la propuesta, modifica solo artefactos de borrador autorizados.

**Tú:** «Prepara la revisión de Inception». Claude consulta estado y obtiene `review-draft`. Si no pasa, presenta gaps; si pasa, muestra hash real y contenido pendiente de revisión. La aprobación y activación se hacen en terminal humana según la guía. Reinicia Code en la misma carpeta.

## Qué no cambia

No se aprueban gates en conversación, no se escriben directamente ledgers ni metadatos, no se registran evidencias independientes ficticias, no se ejecuta cloud, no se debilita el Agent Guard. Ni la selección automática de skills ni la ejecución real nativa de Claude Desktop/VS Code están certificadas por pruebas Python. Comprueba el flujo con prompts de arriba en una instancia sintética. La salida debe mostrar qué consultó, qué artefacto cambió, qué no pudo verificar y qué decisión corresponde al humano. Si se detecta una instrucción contradictoria en una guía técnica, sigue CLAUDE.md y controles vigentes.

## RC9.2 — Observability with Claude
Pide: «Utiliza Observability Engineer para revisar los requisitos confirmados, diseñar la solución de logging y preparar las actividades de la fase actual. No apruebes ni despliegues». Sigue `docs/agentic/observability-guide.md` (ruta desde la raíz). Los siete procedimientos son capacidades de diseño/ingeniería, no servicios cloud desplegados. Aplica gates y operaciones humanas existentes; evidencia autorizada únicamente.

### Prompts de observabilidad por fase

| Fase | Pídele a Claude | Resultado esperado |
|---|---|---|
| Discovery | «Usa Observability Engineer para identificar requisitos de logging histórico, auditoría y SLA desde la KB autorizada». | Requisitos y gaps trazables; no tecnología seleccionada. |
| Inception / G2 | «Compara opciones de ingesta y persistencia, reutiliza servicios existentes y propón un contrato y arquitectura». | Propuesta y criterios para revisión humana. |
| G3 | «Incorpora las historias de observabilidad y sus pruebas al plan del incremento». | Dependencias, alcance y pruebas propuestas. |
| G4 | «Con G0–G3 aprobados e historia ready, coordina al especialista y los implementadores para instrumentar este pipeline». | Código y pruebas específicos del proyecto; sin despliegue. |
| G5–G6 | «Revisa evidencias reales de observabilidad y prepara el runbook y los gaps». | PASS/FAIL/SKIP, revisión humana; sin aprobación automática. |
| Incidente | «Reconstruye la cronología de esta exportación sanitizada de eventos; no consultes producción». | Hipótesis y acciones propuestas, no ejecución. |

Lee `docs/agentic/observability-guide.md` para el recorrido completo.
