# RC9.2 — Agentic Observability Engineering

## Qué incorpora esta versión

Un agente especializado `observability-engineer`, siete skills y un contrato JSON Schema mínimo con ejemplo sintético. Patrones y checklist de aceptación se incluyen en `docs/agentic/observability/`. **No hay servicio de ingesta, SDK, base de datos, adaptadores, dashboards ni conectores cloud preimplementados.** Claude diseña una solución específica y coordina su construcción con los roles existentes, solo dentro del alcance aprobado. No se altera el motor de gates, KB ni seguridad; los criterios nuevos se revisan mediante artefactos y controles existentes, no mediante un nuevo gate automático.

## 1. Empezar desde Claude (Desktop Code, VS Code o CLI)

Abre la raíz exterior de tu instancia RC9.2, la misma que usabas en RC9.1. Si no está inicializada usa `/dea-init`; si existe, simplemente pide retomar el proyecto (o `/dea-start`). No crees otro proyecto. Tras instalar, reinicia Code. No necesitas memorizar comandos Python: el padre consulta contexto/KB con el runner permitido, elige skills y delega. El especialista es de solo lectura y devuelve propuestas; no le concedas permisos extra. Los agentes existentes Data Engineer, Cloud Infrastructure, DevOps y QA realizan el trabajo autorizado bajo coordinación de Claude. El comportamiento de selección automática es previsto por instrucciones; no certificación de un LLM.

### Discovery — entender necesidades

**Pega en Claude:**

> Utiliza el agente Observability Engineer. Revisa el contexto del proyecto y la Knowledge Base autorizada. Identifica requisitos de logging histórico, auditoría, Data Quality, rendimiento, SLA, retención y servicios existentes. Separa hechos confirmados, candidatos, hipótesis y preguntas pendientes. No elijas tecnología ni implementes nada todavía.

**Resultado:** requisitos/gaps trazables, preguntas concretas (volumen, política de retención, infraestructura disponible, identidad, requisitos de auditoría y SLA). Claude prepara actualizaciones de los documentos editables de Discovery; no accede al ledger privado ni confirma candidatos. Si debes incorporar una reunión nueva, solicita ingesta autorizada mediante el procedimiento KB existente; aprobación/sync siguen humanas.

### Inception / G2 — elegir solución

**Pega en Claude:**

> Con los requisitos confirmados, pide al Observability Engineer que compare las opciones de ingesta, persistencia y monitorización nativa. Prioriza servicios existentes y la solución más simple que cumpla. Propón una arquitectura, contrato de eventos y correlación, retención, seguridad, tratamiento de duplicados y caída del logging, costes a validar y plan de pruebas. Presenta alternativas y gaps sin aprobar ni desplegar.

**Resultado:** borrador de arquitectura/ADR y modelo de eventos, requisitos y criterios de aceptación vinculados al scope. No se impone Cosmos DB, DynamoDB, Functions, Lambda ni ningún otro servicio. ADF + Databricks podría necesitar una API existente o Web Activity, Glue podría publicar eventos a una cola, Fabric podría reutilizar monitorización nativa: son ejemplos de alternativas que deben validarse. Pide confirmar disponibilidad, versiones, permisos y coste; si no hay evidencia, mantén la decisión pendiente. Integra la propuesta en las narrativas y artefactos de Inception/G2 existentes para revisión humana. No crees una aprobación propia.

### G3 — planificar

> Con la arquitectura de observabilidad revisada, incorpora los requisitos y tests a las historias del incremento real. Prioriza habilitar la capa común antes de instrumentar pipelines que dependan de ella. Indica qué infraestructura existe, qué se debe implementar y qué debe ejecutar el operador humano. No apruebes historias ni gates.

**Resultado:** historias propuestas, dependencias, criterios de aceptación y pruebas trazables. El responsable revisa G3/validación/DEV mediante los mecanismos existentes.

### G4 — construir e instrumentar

> Revisa los Gates G0–G3 y la historia ready del incremento. Utiliza al Observability Engineer como especialista y coordina con Data Engineer, Cloud Infrastructure, DevOps y QA. Implementa únicamente los componentes de observabilidad aprobados y la instrumentación de este pipeline. Reutiliza servicios existentes, crea pruebas sintéticas para eventos y fallos, conserva el estado de error del pipeline, y reporta cambios y resultados reales. No despliegues ni ejecutes operaciones cloud.

**Resultado:** código/infraestructura/test específicos del cliente en rutas autorizadas del proyecto interno; no se generan en el Core. Si no existe historia ready o arquitectura aprobada, Claude debe detenerse y preparar el siguiente paso de revisión. Cualquier ejecución cloud, acceso o cambio de permisos es de operador autorizado. Usa el pipeline/profile y la estructura real del proyecto; no supongas que `src/observability` existe. El contrato común puede copiarse/extenderse bajo control del proyecto. Nunca guardar secretos o payloads de negocio en eventos.

### G4–G6 — validar y preparar la operación

> Pide al Observability Engineer y QA que revisen las pruebas y evidencias reales de observabilidad del incremento. Comprueba cobertura de inicio/fin/error, correlación, reintentos, cancelación, calidad, redacción, permisos y retención según los requisitos aprobados. Separa PASS, FAIL, SKIP y pruebas pendientes en DEV. Prepara el expediente de revisión y runbook, sin aprobar ningún Gate.

**Resultado:** revisión de Definition of Done, traceability y pruebas; independencia de QA y operador se mantiene. Un PASS local no acredita Azure/AWS/Databricks/Fabric. Criterios de observabilidad se aplican mediante requisitos/tests existentes, revisión humana; no hay nuevo validador automático de observabilidad.

### Incidentes — tras disponer de evidencias autorizadas

> Analiza esta exportación sanitizada de eventos operacionales del intervalo que te indique. Usa Observability Engineer para reconstruir ejecuciones por correlation ID, identificar errores y proponer hipótesis de causa raíz. Distingue hechos y lagunas. No conectes a producción ni relances pipelines.

**Resultado:** cronología, impacto, causas verificadas o hipótesis, próximos pasos de diagnóstico y mitigación. No hay acceso live ni MCP en RC9.2. Las fuentes operacionales no pasan automáticamente a la KB; si se necesita conocimiento de proyecto, ingesta y revisión autorizadas.

## 2. Skills disponibles

| Skill | Uso |
|---|---|
| `observability-assessment` | Requisitos y gaps |
| `observability-design` | Arquitectura y alternativas |
| `operational-event-modeling` | Contrato y correlación |
| `pipeline-instrumentation` | Instrumentación bajo historia autorizada |
| `monitoring-and-alerting` | Métricas, alertas, runbook |
| `observability-testing` | Validar resiliencia, seguridad y evidencia |
| `incident-analysis` | Analizar exportaciones autorizadas |

Las skills se pueden seleccionar por intención; no es necesario invocarlas manualmente. Pide explícitamente que Claude utilice el agente si deseas asegurar que considere su rol. Si Claude no puede delegar, debe comunicarlo y usar las instrucciones permitidas, nunca simular resultados. Los nombres son los registrados en el Accelerator.

## 3. Referencias y límites

- `docs/agentic/observability/architecture-patterns.md`: alternativas por perfil, sin adaptadores existentes.
- `docs/agentic/observability/operational-event.schema.json` y `example-event.json`: contrato base versionado y ejemplo ficticio. Requiere validación de formato, pruebas y revisión de privacidad; no implementa persistencia ni certifica auditoría.
- `docs/agentic/observability/acceptance-checklist.md`: criterios para los gates existentes.
- `docs/agentic/roles/observability-engineer.md`: responsabilidades y colaboración.

Las opciones de almacenamiento, API, mensajería, logging nativo, SDK y dashboards deben seleccionarse y construirse en el proyecto con servicios confirmados. No hay quinto Technology Profile. Mantén separación entre histórico operacional del Data Lake, historial de datos de negocio y KB del SDLC. Python 3.14 habilitado para herramientas estructurales; runtime físico sigue 3.11. No se certifica el host Claude ni cloud por esta guía.
