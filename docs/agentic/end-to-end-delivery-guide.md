# Data Engineering Accelerator RC9.2 — Guía conversacional revisada

Guía conversacional basada en RC9.1-py314 y las capacidades incorporadas en RC9.2. No certifica el comportamiento nativo de Claude. Una instancia, un proyecto interno, una raíz abierta. La variante 3.14 está habilitada estructuralmente, pero no certificada en Windows/Python 3.14.6. El runtime físico sigue 3.11.

## Nueva capacidad transversal: observabilidad

Pide a Claude que utilice Observability Engineer en Discovery, Inception, planificación, implementación y revisión de cada pipeline. El agente es de solo lectura y coordina mediante el padre; los roles existentes implementan historias aprobadas. No hay SDK, adaptadores ni servicios desplegados. Consulta `docs/agentic/observability-guide.md`.

## Cómo leer esta guía
Los prompts son ejemplos redactados a partir de las capacidades existentes, no comandos nuevos ni transcripciones reales. Claude ejecuta consultas y validaciones permitidas mediante el runner; un bloqueo se comunica, no se elude. Los pasos humanos se identifican explícitamente. Las guías y archivos fuente son rutas relativas a la raíz del Accelerator.

## 1. Tu mapa de trabajo

**Objetivo:** Entender cómo trabajar en una instancia autocontenida.

**Qué pedirle a Claude**

> Retoma el proyecto, dime qué proyecto interno existe, qué fase tiene, qué perfil está activo y cuál es el siguiente paso permitido. No cambies archivos.

**Qué hará Claude / resultado esperado:** Claude consulta estado persistido, sin cargar masivamente fuentes privadas. Distingue si aún no hay proyecto, Discovery neutral o implementación; recomienda una acción acotada.

**Checkpoint humano:** Si aún no hay proyecto, utiliza /dea-init y confirma el preview. No hace falta abrir el hijo ni la Factory externa.

**Fuentes:** `CLAUDE.md`, `docs/agentic/self-contained-instance-guide.md`

## 2. RC9.2 · Conversational-first

**Objetivo:** Trabajar por objetivos, sin memorizar comandos.

**Qué pedirle a Claude**

> Analiza el estado del proyecto y dime qué necesitas de mí. Utiliza las skills y agentes pertinentes y ejecuta las consultas permitidas internamente. Presenta resultados, fuentes, bloqueos y decisiones pendientes.

**Qué hará Claude / resultado esperado:** El padre coordina el trabajo y usa el runner; los delegados de solo lectura analizan y devuelven propuestas. Claude debe comunicar un bloqueo en lugar de simular un resultado.

**Checkpoint humano:** Las skills manuales siguen disponibles mediante slash commands. /dea-init requiere invocación explícita. Las aprobaciones, registro de extensiones, actualización y operación DEV son humanas.

**Fuentes:** `CLAUDE.md`, `docs/agentic/conversational-playbook.md`

## 3. RC9.2 · Inicializar desde Claude Code

**Objetivo:** Crear el único proyecto interno sin abandonar la raíz.

**Qué pedirle a Claude**

> Comprueba si esta instancia está lista para inicializar. Dime si hay errores de Python, dependencias o política. No modifiques configuración.

**Qué hará Claude / resultado esperado:** Una vez preparado el entorno, /dea-doctor consulta estado real. /dea-init pide código, tipo, modalidad y opciones DevOps; genera preview y hash real. Tras confirmar crea el hijo neutral. /dea-start recupera su estado.

**Checkpoint humano:** Preparar Python y dependencias una sola vez (módulo Preparar la estación). Escribir /dea-init en Claude, revisar el destino y confirmar después del preview. No usar la alternativa CLI si se inicializa desde Claude.

**Secuencia en Claude:** `/dea-doctor` (diagnóstico), `/dea-init` (manual obligatorio para creación), código y opciones, revisión del preview, confirmación, `/dea-start`. No inicializar dos veces.

**Fuentes:** `.claude/skills/dea-init/SKILL.md`, `.claude/skills/dea-doctor/SKILL.md`, `.claude/skills/dea-start/SKILL.md`, `docs/agentic/project-bootstrap-guide.md`

## 4. RC9.2 · Una instancia por cliente

**Objetivo:** Comprender la carpeta exterior, el hijo y las rutas.

**Qué pedirle a Claude**

> Identifica el proyecto interno y su fase. Explícame dónde debo colocar documentación del cliente, dónde se guarda su conocimiento y dónde aparecerá el código. No cambies la carpeta abierta.

**Qué hará Claude / resultado esperado:** Claude devuelve ruta del hijo, perfil, KB, IDs reales y gates registrados; identifica rutas del cliente bajo ese hijo. La raíz contiene agentes/skills comunes y proyecciones nativas; no se usa como datos del cliente.

**Checkpoint humano:** Un ZIP nuevo por cliente. No publicar la raíz ni editar .dea. Si se activan perfiles, se registran extensiones o se actualiza, reiniciar Claude en la misma raíz tras la operación humana.

**Secuencia en Claude:** `/dea-doctor` (diagnóstico), `/dea-init` (manual obligatorio para creación), código y opciones, revisión del preview, confirmación, `/dea-start`. No inicializar dos veces.

**Fuentes:** `scripts/instance.py`, `docs/agentic/self-contained-instance-guide.md`, `CLAUDE.md`

## 5. RC9.2 · Versionado, extensiones y mantenimiento

**Objetivo:** Gestionar versiones, extensiones y mantenimiento sin perder trabajo.

**Qué pedirle a Claude**

> Dime la versión fijada, si hay modificaciones locales y qué extensiones están registradas. Si una capacidad falta, prepara una propuesta local para revisión, sin cambiar la release.

**Qué hará Claude / resultado esperado:** Claude consulta pin/drift y extensiones; las skills dea-create-agent/skill y dea-contribute permiten preparar borradores, no registrar o publicar. Puede preparar un plan de actualización con la release de referencia.

**Checkpoint humano:** Registrar extensión, mantenimiento y actualización desde terminal humana exterior, con preview/hash, backup y reinicio; no modificar directamente el motor o la seguridad. Los ejemplos workspace standalone son legacy.

<details>
<summary>Registro de extensión, mantenimiento y actualización: terminal humana exterior</summary>

Cada operación es independiente. Claude prepara borradores y te indica argumentos exactos. Revisa las fuentes dentro del hijo y el backup antes de cada operación. Ejecuta el preview y repite el MISMO comando añadiendo --confirm-plan con su hash real. No uses un hash de otra operación. Para una actualización incremental RC9 → RC9.2 usa el instalador externo de esa versión; el comando update aquí espera una distribución completa revisada. No edites archivos protegidos directamente.

```powershell
python -m scripts.instance extension --kind agents --name local-mining --source '<ruta-absoluta-al-borrador-del-hijo>'
python -m scripts.instance maintenance --proposal '<ruta-absoluta-al-json-revisado>'
python -m scripts.instance update --release '<raiz-absoluta-del-release-revisado>'
```

</details>

**Fuentes:** `.claude/skills/dea-update/SKILL.md`, `.claude/skills/dea-create-agent/SKILL.md`, `.claude/skills/dea-create-skill/SKILL.md`, `.claude/skills/dea-contribute/SKILL.md`, `docs/agentic/self-contained-instance-guide.md`

## 6. Preparar la estación de trabajo

**Objetivo:** Preparar el entorno local antes de que Claude pueda ejecutar herramientas.

**Qué pedirle a Claude**

> Comprueba el entorno de esta instancia y dime si está listo. Identifica los problemas concretos que debe corregir el operador; no instales dependencias ni cambies políticas.

**Qué hará Claude / resultado esperado:** Claude utiliza dea-doctor y reporta preparación de Python, PyYAML, FTS5, inventario y política; los probes directos no certifican hooks nativos. Python 3.14 está admitido estructuralmente en la variante candidata, no certificado en Windows; runtime físico 3.11.

**Checkpoint humano:** Extraer ZIP, instalar/autenticar Claude Code, preparar Python y dependencias en terminal humana si faltan, abrir raíz exterior; después ejecutar /dea-doctor o pedir diagnóstico. No relajar políticas.

<details>
<summary>Instalación inicial (terminal humana; solo si todavía no está preparado)</summary>

En Windows con Python 3.14.6 instalado, abre una terminal humana en la raíz exterior. Crea el entorno únicamente si no existe; no borres uno existente. La variante candidata admite 3.14 para herramientas estructurales. Instala el extra de verificación. Si alguna dependencia no es compatible, detente y revisa el entorno; no se ha certificado 3.14.6. Asegúrate de que Claude y sus hooks usan el mismo intérprete. No cambies la política de ejecución de PowerShell.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[verification]"
```

</details>

**Fuentes:** `pyproject.toml`, `scripts/bootstrap.py`, `.claude/skills/dea-doctor/SKILL.md`, `docs/agentic/project-bootstrap-guide.md`

## 7. Cómo trabajar con Claude Code

**Objetivo:** Entender la colaboración entre Claude, roles, skills y scripts.

**Qué pedirle a Claude**

> Actúa como coordinador. Identifica la fase real, selecciona solo las capacidades necesarias para mi objetivo y dime qué entregables prepararás. Usa el contexto acotado y no apruebes decisiones.

**Qué hará Claude / resultado esperado:** Los roles especializados y skills del perfil aportan procedimientos; el padre ejecuta consultas y tests permitidos. El context plan limita lecturas por fase, incremento y story; no es garantía de aislamiento.

**Checkpoint humano:** Validar alcance, acceso a fuentes y resultados. No dar credenciales de operador a Claude ni solicitar bypass.

**Fuentes:** `CLAUDE.md`, `docs/agentic/agent-responsibility-matrix.md`, `docs/agentic/skill-catalog.md`, `scripts/context_plan.py`

## 8. Living Project Knowledge Base

**Objetivo:** Entender la KB privada del proyecto, distinta de Microsoft Data & AI Foundation.

**Qué pedirle a Claude**

> Explícame el estado del conocimiento de este proyecto: fuentes registradas, candidatos, conflictos y cambios pendientes. Distingue registros confirmados de propuestas.

**Qué hará Claude / resultado esperado:** Las skills de consulta reportan estado y búsqueda acotada. Los tres roles de conocimiento extraen, curan y analizan impacto; JSON privado es canónico, SQLite FTS5 es índice derivado. No hay ingesta autónoma.

**Checkpoint humano:** Autorizar fuentes antes de procesar; confirmar registros y cambios en terminal humana. Mantener inbox, ledger e índice privados.

**Fuentes:** `docs/agentic/project-knowledge-guide.md`, `.claude/skills/kb-status/SKILL.md`, `.claude/skills/kb-search/SKILL.md`

## 9. Laboratorio de ingesta (sin cloud)

**Objetivo:** Incorporar una reunión, email exportado o archivo autorizado.

**Qué pedirle a Claude**

> Quiero incorporar estas notas de reunión. Antes de leerlas, pregúntame por la autorización de tratamiento, clasificación y archivo. Después identifica hechos, requisitos, decisiones, riesgos y conflictos, con citas exactas.

**Qué hará Claude / resultado esperado:** Claude sigue kb-ingest (atajo manual disponible), ingiere copia autorizada del inbox, obtiene SRC, extrae candidatos con citas y scope, registra deduplicación y propone impactos. No confirma candidatos.

**Checkpoint humano:** Proporcionar fuente y autorización real antes de lectura. Para practicar: transcript sintético sobre retención Bronze de 365 días, no requisito real. Confirmar/disputar/rechazar candidatos separadamente.

**Fuentes:** `.claude/skills/kb-ingest/SKILL.md`, `docs/agentic/project-knowledge-guide.md`, `scripts/project_kb.py`

## 10. Revisión y living documentation

**Objetivo:** Revisar candidatos y sincronizar narrativas de manera gobernada.

**Qué pedirle a Claude**

> Prepara un paquete de revisión de los candidatos y conflictos. Si se confirma un cambio, identifica narrativas afectadas y prepara el parche exacto, su hash e impactos. No apruebes ni sincronices.

**Qué hará Claude / resultado esperado:** Claude prepara revisión y propuesta de parche; consulta los registros y muestra evidencia. La KB admite parches exactos de narrativas permitidas, no YAML protegido, código o gates. Cambios pendientes pueden bloquear checks/DEV prepare.

**Checkpoint humano:** El humano ejecuta record-review, change-review, sync y acknowledge en terminal independiente, revisa diff y revalida o retira gates afectados. Las confirmaciones en chat no sustituyen esos registros.

<details>
<summary>Revisión y sincronización humana de KB</summary>

Ejemplos de sintaxis para la terminal independiente situada en el HIJO. Sustituye todos los IDs, identidad, motivos, evidencia y hash por los reales que te entregue Claude; no ejecutes todos juntos. Confirma registros solo tras revisar evidencia. Aprueba un cambio únicamente tras revisar el parche exacto. Sync comprueba el contenido anterior. Antes de acknowledge, revisa impactos y gates obsoletos. La consulta y propuesta del parche las prepara Claude.

```powershell
python -m scripts.project_kb record-review --id '<KB-ID>' --decision confirmed --reviewer '<responsable-real>' --reason '<motivo-real>'
python -m scripts.project_kb change-review --id '<CHG-ID>' --decision approved --reviewer '<responsable-real>' --reason '<motivo-real>' --hash '<REVIEW-SHA256>'
python -m scripts.project_kb sync --id '<CHG-ID>'
python -m scripts.project_kb acknowledge --id '<CHG-ID>' --reviewer '<responsable-real>' --reason '<motivo-real>' --evidence '<evidencia-real>'
```

</details>

**Fuentes:** `.claude/skills/kb-review/SKILL.md`, `.claude/skills/kb-sync/SKILL.md`, `docs/agentic/project-knowledge-guide.md`

## 11. Contexto y conservación del conocimiento

**Objetivo:** Consultar conocimiento relevante sin cargar todo el proyecto.

**Qué pedirle a Claude**

> ¿Qué requisitos y decisiones confirmados tenemos sobre retención y seguridad? Usa el alcance real de la fase o incremento. Cita fuentes; separa candidatos y disputas si los solicito.

**Qué hará Claude / resultado esperado:** Claude usa search/context y filtro global + incremento, términos acotados, confirmados por defecto. Si el índice derivado falla, puede seguir el procedimiento manual kb-rebuild y auditarlo sin editar ledger.

**Checkpoint humano:** Revisar si las fuentes y alcance son apropiados; no interpretar conocimiento confirmado como aprobación formal del Gate.

**Fuentes:** `.claude/skills/kb-search/SKILL.md`, `.claude/skills/kb-context/SKILL.md`, `.claude/skills/kb-rebuild/SKILL.md`

## 12. Formatos, seguridad y próximos pasos

**Objetivo:** Entender qué fuentes puede procesar la KB y qué límites tiene.

**Qué pedirle a Claude**

> Evalúa qué documentos autorizados de este proyecto son compatibles con la KB y qué conversiones o dependencias faltan. No leas fuentes no autorizadas ni secretos.

**Qué hará Claude / resultado esperado:** Claude identifica formatos de texto, EML textual y parsers opcionales PDF/DOCX/XLSX/PPTX. No hay OCR, MSG nativo, audio/vídeo, adjuntos de correo, MCP vivo ni embeddings en esta KB.

**Checkpoint humano:** Autorizar tratamiento y clasificación; exportar texto cuando sea necesario; instalar parsers en entorno humano si faltan; proteger retención, backups, OS/ACL. Extracción local no implica inferencia local.

**Fuentes:** `docs/agentic/project-knowledge-guide.md`, `.claude/skills/kb-ingest/SKILL.md`, `pyproject.toml`

## 13. Crear el espacio neutral

**Objetivo:** Crear un proyecto tecnológicamente neutral.

**Qué pedirle a Claude**

> Comprueba si la instancia ya tiene un proyecto. Si no, guíame para crear uno nuevo en esta misma raíz. Quiero empezar Discovery sin elegir tecnología todavía.

**Qué hará Claude / resultado esperado:** Claude ofrece /dea-init explícito; valida código y opciones, prepara preview sin escritura y crea únicamente tras confirmación. Se crea el hijo neutral, sin incrementos, Git ni cloud.

**Checkpoint humano:** Escribir /dea-init, indicar código real (por ejemplo mining-analytics), tipo, modo y opciones, confirmar preview. Después /dea-start o pedir retomar el proyecto.

**Secuencia en Claude:** `/dea-doctor` (diagnóstico), `/dea-init` (manual obligatorio para creación), código y opciones, revisión del preview, confirmación, `/dea-start`. No inicializar dos veces.

**Fuentes:** `.claude/skills/dea-init/SKILL.md`, `scripts/instance.py`, `docs/agentic/project-bootstrap-guide.md`

## 14. Entender al cliente


**RC9.2 — Observabilidad:** Identifica requisitos de auditoría, histórico, SLA, privacidad y servicios de observabilidad con el nuevo agente; no elijas proveedor todavía.
**Objetivo:** Comprender cliente y fuentes antes de diseñar.

**Qué pedirle a Claude**

> Analiza exclusivamente estas fuentes autorizadas. Identifica objetivos, stakeholders, situación actual, fuentes de datos, restricciones, riesgos, preguntas y posibles casos de uso. Separa hechos con localizadores, supuestos y propuestas. Prepara las narrativas globales sin implementar.

**Qué hará Claude / resultado esperado:** Claude recupera contexto global, usa discovery-assessment y roles pertinentes; prepara inception.yaml, discovery, architecture, security, roadmap y project-status bajo el hijo. Identifica gaps y responsables.

**Checkpoint humano:** Facilitar documentación autorizada, revisar las preguntas y completar reuniones. No autorizar implementación todavía. En un ejercicio usa datos sintéticos, no datos reales.

**Fuentes:** `.claude/skills/discovery-assessment/SKILL.md`, `docs/agentic/project-inception-guide.md`, `CLAUDE.md`

## 15. Casos de uso, tecnología y roadmap


**RC9.2 — Observabilidad:** Solicita al Observability Engineer una propuesta de arquitectura operacional y criterios de aceptación; revisa alternativas y gaps.
**Objetivo:** Identificar casos de uso, alternativas tecnológicas y roadmap.

**Qué pedirle a Claude**

> Consulta las capacidades de referencia de los cuatro Technology Profiles. Compara los perfiles con los requisitos confirmados, propón casos de uso priorizados, una arquitectura y un roadmap de incrementos. Justifica las alternativas, riesgos y gaps. No apruebes ni actives nada.

**Qué hará Claude / resultado esperado:** Claude ejecuta la consulta de opciones mediante el runner, usa Data Architect y Business Analyst cuando proceda y completa las narrativas de Foundation. Distingue necesidad (UC), entrega funcional (INC) e historia verificable (US). Presenta alternativas y limitaciones, no una certificación de adecuación.

**Checkpoint humano:** Revisar criterios de decisión, prioridad, requisitos no conocidos, costes/licencias/conectividad pendientes. Elegir con el cliente antes de Inception review. No ejecutar manualmente la consulta de opciones.

**Fuentes:** `CLAUDE.md`, `.claude/skills/discovery-assessment/SKILL.md`, `scripts/inception.py`, `profiles/aws-glue/profile.yaml`, `profiles/azure-databricks/profile.yaml`, `profiles/azure-fabric/profile.yaml`, `profiles/azure-native/profile.yaml`

## 16. Elegir CI/CD desde Discovery

**Objetivo:** Decidir CI/CD, infraestructura y delivery por separado.

**Qué pedirle a Claude**

> Compara GitHub Actions, Azure DevOps y CI/CD existente con las restricciones del cliente. Evalúa Terraform frente a infraestructura existente y delivery manual/controlled/existing. Propón valores y riesgos de config/devops.yaml, sin editarlo.

**Qué hará Claude / resultado esperado:** Claude consulta estado/validación DevOps y prepara opciones con responsables, runners, red, identidades, permisos, dependencias y evidencias. No confunde plataforma de datos con proveedor CI/CD.

**Checkpoint humano:** El responsable decide y registra configuración protegida. Resolver pending antes de activar; controlled no implica CD universal.

**Fuentes:** `scripts/devops.py`, `docs/agentic/enterprise-cicd-guide.md`, `docs/agentic/project-inception-guide.md`

## 17. Water Technology: Discovery

**Objetivo:** Evaluar una solución de búsqueda documental para un cliente (ejemplo sintético Water Technology).

**Qué pedirle a Claude**

> Analiza si el caso necesita SharePoint, base de datos, búsqueda documental y control de acceso. Pregunta por sitios, permisos, conectividad, cambios, revocación, coste y alcance de búsqueda. No presupongas RAG ni una plataforma aprobada.

**Qué hará Claude / resultado esperado:** Claude identifica casos de uso, gaps y arquitectura candidata. Microsoft Data & AI Foundation es opción para los perfiles Azure, no la KB privada del proyecto ni servicio certificado.

**Checkpoint humano:** Confirmar fuentes y permisos, tenant y necesidades. Solo fuentes de prueba autorizadas; no introducir credenciales.

**Fuentes:** `docs/agentic/microsoft-data-ai-foundation-guide.md`, `docs/agentic/project-inception-guide.md`

## 18. Revisión global y decisión humana

**Objetivo:** Preparar la revisión global de Inception.

**Qué pedirle a Claude**

> Revisa Inception, las decisiones DevOps, los casos de uso, las prioridades, dependencias, gaps y KB. Ejecuta las comprobaciones permitidas y prepara el expediente con el snapshot SHA-256 real. No apruebes nada.

**Qué hará Claude / resultado esperado:** Claude obtiene estado, validación y review-draft; devuelve errores o hash real y contenido pendiente de revisión. No crea una aprobación. Si cambia un documento del snapshot, queda obsoleta la revisión.

**Checkpoint humano:** El responsable revisa y escribe inception-review.yaml con decisión real, reviewer, timestamp ISO y hash real; después pedir a Claude comprobarlo. No equivale a G0. Assessment-only puede cerrar aquí.

<details>
<summary>Registro humano: docs/project/foundation/inception-review.yaml</summary>

Solo el responsable autorizado completa el archivo del HIJO después de comprobar el snapshot. null son campos pendientes; no es una aprobación existente.

```yaml
decision: approved
reviewer: null
reviewed_at: null
snapshot_sha256: null
```

</details>

**Fuentes:** `scripts/inception.py`, `docs/agentic/project-inception-guide.md`, `docs/agentic/human-approval-policy.md`

## 19. Activar la tecnología elegida

**Objetivo:** Activar el perfil aprobado sin cambiar de workspace.

**Qué pedirle a Claude**

> Prepara la activación del perfil revisado. Comprueba que Inception está aprobado y vigente; indícame exactamente qué debo revisar y ejecutar como humano, sin activar tú.

**Qué hará Claude / resultado esperado:** Claude sigue dea-activate, verifica el check y prepara instrucciones para preview y confirmación; tras activación humana aparecen perfil y workpacks de borrador, sin gates aprobados. Se conservan carpeta y KB.

**Checkpoint humano:** Hacer backup y cerrar sesiones que escriben. Ejecutar preview/confirmación en terminal exterior independiente (ver operación humana); instalar extras del perfil y reabrir la misma raíz. Assessment-only no activa.

<details>
<summary>Activación protegida: ejecutar únicamente como humano</summary>

Cierra sesiones que escriben y conserva backup de la instancia. Desde la raíz EXTERIOR ejecuta primero el preview, revisa el plan y usa el hash real para confirmar. No ejecutar desde Claude. Luego reabre Claude en la misma raíz y pide que diagnostique el proyecto y confirme el perfil. Los extras del perfil se instalan por separado conforme a su README.

```powershell
python -m scripts.instance activate
# Solo después de revisar el preview:
python -m scripts.instance activate --confirm-plan '<hash-real>'
```

</details>

**Fuentes:** `.claude/skills/dea-activate/SKILL.md`, `scripts/instance.py`, `docs/agentic/self-contained-instance-guide.md`

## 20. Ruta directa: plataforma y alcance conocidos

**Objetivo:** Usar una plataforma ya conocida sin omitir gobernanza.

**Qué pedirle a Claude**

> El cliente ya ha elegido la plataforma. Verifica qué requisitos y restricciones soportan esa decisión, abrevia Discovery donde haya evidencia y prepara la revisión de Inception.

**Qué hará Claude / resultado esperado:** Claude sigue ruta neutral RC9 con Discovery acotado; confirma perfil soportado mediante catálogo. No activa tecnología por asumir que ya se conoce.

**Checkpoint humano:** Revisión global y activación humana siguen obligatorias. La generación externa directa es legacy; no usarla para el flujo RC9 autocontenido.

**Fuentes:** `docs/agentic/project-bootstrap-guide.md`, `docs/agentic/self-contained-instance-guide.md`

## 21. Git y Pull Requests

**Objetivo:** Planificar control de versiones solo si el cliente lo requiere.

**Qué pedirle a Claude**

> Revisa la estrategia Git acordada y el alcance de archivos que podrían versionarse. Identifica exclusiones y riesgos de privacidad; prepara las instrucciones para el repositorio del cliente.

**Qué hará Claude / resultado esperado:** Claude propone ramas, PR, checks y exclusiones; no crea ni publica el repositorio por su cuenta. Puede revisar estado permitido, pero no publicar contenido ni la raíz exterior.

**Checkpoint humano:** Si se acuerda Git, humano configura únicamente el hijo interno y revisa .gitignore, secretos, IP, datos privados y política de ramas. Git no es prerrequisito de RC9.

<details>
<summary>Git opcional: solo terminal humana del hijo</summary>

Únicamente si el cliente ha acordado Git y no existe repositorio. Revisa exclusiones, información privada y destino antes de inicializar. No inicializar Git en la raíz exterior.

```powershell
git status --ignored
# Si fue autorizado y no existe repositorio:
git init -b main
```

</details>

**Fuentes:** `CLAUDE.md`, `docs/agentic/self-contained-instance-guide.md`, `docs/agentic/enterprise-cicd-guide.md`

## 22. GitHub Actions paso a paso

**Objetivo:** Preparar GitHub Actions para un proyecto que lo ha seleccionado.

**Qué pedirle a Claude**

> Revisa el workflow de CI del perfil activo, los checks, tests y artefactos. Prepara la configuración de ramas y PR que necesitamos en GitHub. No publiques nada.

**Qué hará Claude / resultado esperado:** Claude analiza .github/workflows/ci.yml, si está materializado, y propone checks, revisión independiente y engineering-build; distingue CI verde de publicación efectiva.

**Checkpoint humano:** El humano configura repositorio, permisos y branch protection, abre PR y revisa logs reales; no desactiva checks. No se crea GitHub automáticamente.

**Fuentes:** `docs/agentic/enterprise-cicd-guide.md`, `scripts/devops_templates.py`

## 23. Azure DevOps paso a paso

**Objetivo:** Preparar CI en Azure DevOps si es el proveedor acordado.

**Qué pedirle a Claude**

> Revisa azure-pipelines.yml del proyecto y explícame cómo integrarlo en Azure Repos, qué branch policies faltan y qué artefacto debemos obtener.

**Qué hará Claude / resultado esperado:** Claude analiza YAML generado cuando corresponde, propone Build validation, reviewers, runners y restricciones. pr: none por sí solo no habilita validación de PR de Azure Repos.

**Checkpoint humano:** Humano crea pipeline apuntando al YAML, configura políticas obligatorias, runners y permisos; revisa ejecución y engineering-build. No compartir credenciales.

**Fuentes:** `docs/agentic/enterprise-cicd-guide.md`, `scripts/devops_templates.py`

## 24. CI/CD existente del cliente

**Objetivo:** Integrar controles en una CI existente.

**Qué pedirle a Claude**

> Analiza la CI/CD existente y compárala con los checks del Accelerator para este perfil. Propón una integración mínima de metadata, tests, build y binding de artefactos, con las brechas de evidencia.

**Qué hará Claude / resultado esperado:** Claude identifica comandos reales disponibles en el perfil y prepara propuesta de integración; no genera automáticamente YAML para existing ni declara una CI no verificada.

**Checkpoint humano:** Cliente/DevOps adapta pipeline y revisa equivalencia, revision binding y evidencias. No publicar desde Claude.

**Fuentes:** `docs/agentic/enterprise-cicd-guide.md`, `scripts/devops.py`, `scripts/delivery_artifact.py`

## 25. CI: qué se ejecuta realmente

**Objetivo:** Comprender qué certifican CI y los artefactos.

**Qué pedirle a Claude**

> Revisa los resultados de CI y los tests de esta historia. Identifica fallos, skips críticos, la revisión del build y qué falta para verificar el artefacto.

**Qué hará Claude / resultado esperado:** Claude analiza logs y metadatos autorizados, ejecuta validaciones locales permitidas y distingue pruebas, build, binding e infraestructura. No supone ejecución cloud por CI verde.

**Checkpoint humano:** Humano descarga/revisa artefacto de CI autorizado, realiza verificación de revisión exacta si requiere Git/ruta externa y aprueba PR. Los fallos no se omiten.

**Fuentes:** `docs/agentic/enterprise-cicd-guide.md`, `scripts/delivery_artifact.py`

## 26. Migrar/adoptar un proyecto existente

**Objetivo:** Distinguir actualización de una instancia y migración de un proyecto previo.

**Qué pedirle a Claude**

> Comprueba la versión y drift. Dime si esta instancia admite actualización o si estamos ante un proyecto externo antiguo. Prepara un plan que preserve datos y código.

**Qué hará Claude / resultado esperado:** Claude consulta pin/diff y prepara instrucciones. No existe importación automática de proyectos RC8 externos a RC9; compatibilidad standalone es una ruta distinta.

**Checkpoint humano:** No sobrescribir ZIP sobre proyecto existente. Usar paquete incremental oficial o release compatible con backup y preview; migración externa revisada por mantenedor.

<details>
<summary>Actualización incremental RC9 → RC9.2 candidata Python 3.14</summary>

Solo si aún estás en RC9. Cierra Claude y conserva backup completo; extrae el paquete py314 fuera de la instancia. Desde la carpeta del actualizador ejecuta preview, revisa conflictos y, si está conforme, ejecuta aplicación y escribe APLICAR. Después verifica. Define $target con la ruta real de la raíz exterior RC9. Si ya actualizaste, no reapliques; solo verifica. No usar sobre un proyecto externo RC8.

```powershell
python -B -X utf8 .\update.py --target "$target" --preview
python -B -X utf8 .\update.py --target "$target"
python -B -X utf8 .\update.py --target "$target" --verify
```

</details>

**Fuentes:** `.claude/skills/dea-update/SKILL.md`, `docs/agentic/self-contained-instance-guide.md`, `scripts/instance.py`

## 27. Foundation y selección del incremento real

**Objetivo:** Identificar el incremento real después de activar.

**Qué pedirle a Claude**

> Revisa qué incrementos existen, sus casos de uso, dependencias, estado y Gate. Recomiéndame el siguiente incremento e historia disponibles, sin inventar IDs ni aprobar nada.

**Qué hará Claude / resultado esperado:** Claude lista incrementos y consulta perfil, modo, DevOps y KB; recupera plan de contexto relevante, documentos y código bajo el hijo. Los workpacks de activación son borradores.

**Checkpoint humano:** Elegir alcance y revisar dependencias y plan; acordar control de versiones si aplica. No usar IDs de laboratorio en un proyecto real.

**Fuentes:** `scripts/increment.py`, `scripts/context_plan.py`, `CLAUDE.md`

## 28. G0 · Discovery del incremento

**Objetivo:** Preparar Discovery del incremento real.

**Qué pedirle a Claude**

> Analiza el incremento acordado. Registra fuentes autorizadas, alcance, objetivos, restricciones y gaps, con sus responsables. Ejecuta el check de G0 y prepara el resultado para mi revisión.

**Qué hará Claude / resultado esperado:** Claude usa contexto G0, discovery-assessment y workpack correspondiente; produce sources, gaps y assessment según contratos. Bloqueantes abiertos impiden avanzar.

**Checkpoint humano:** Responsable revisa y registra G0 en gates.yaml con identidad, fecha y evidencia real. Un check PASS no es aprobación.

**Fuentes:** `.claude/skills/discovery-assessment/SKILL.md`, `docs/agentic/quality-gates.md`, `scripts/increment.py`

## 29. Cómo aprobar un gate

**Objetivo:** Distinguir validación estructural y aprobación humana.

**Qué pedirle a Claude**

> Comprueba si el Gate actual está listo para revisión. Muestra alcance, evidencias, criterios faltantes y qué registro debe completar el responsable, sin aprobarlo.

**Qué hará Claude / resultado esperado:** Claude ejecuta check del Gate real, muestra PASS/FAIL y revisiones obsoletas; no edita gates.yaml, no fabrica aprobaciones ni evidencia independiente.

**Checkpoint humano:** Humano autorizado registra ID, estado, reviewer, timestamp ISO, evidence_ref y scope reales. Revisa cambios que invalidan decisiones; conserva historial. G6 no autoriza despliegue.

<details>
<summary>Registro humano: docs/project/increments/<INC-ID>/gates.yaml</summary>

Plantilla ilustrativa de una entrada; conservar histórico y sustituir ID, scope y campos por los reales. No editar desde Claude.

```yaml
gates:
  - id: G0
    status: approved
    reviewer: null
    decision_at: null
    evidence_ref: null
    scope: <INC-ID>
```

</details>

**Fuentes:** `docs/agentic/human-approval-policy.md`, `docs/agentic/quality-gates.md`, `scripts/increment.py`

## 30. G1 · Requerimientos y reglas

**Objetivo:** Definir requisitos y reglas verificables del incremento.

**Qué pedirle a Claude**

> Elabora requisitos funcionales y no funcionales, reglas de negocio y casos de uso del incremento. Relaciona cada uno con fuentes y criterios comprobables. Ejecuta la validación de G1 sin aprobar.

**Qué hará Claude / resultado esperado:** Claude utiliza requirements-engineering, extract-business-rules, create-use-case y validate-traceability cuando aplican. Prepara artefactos y muestra contradicciones o gaps.

**Checkpoint humano:** Business owner revisa requisitos, reglas y UC y registra las aprobaciones exigidas y G1. No inferir aceptación de candidatos de KB.

**Fuentes:** `.claude/skills/requirements-engineering/SKILL.md`, `.claude/skills/extract-business-rules/SKILL.md`, `.claude/skills/create-use-case/SKILL.md`, `docs/agentic/quality-gates.md`

## 31. G2 · Arquitectura y diseño


**RC9.2 — Observabilidad:** Solicita revisión del contrato de eventos, correlación, persistencia, seguridad y resiliencia. No implementes.
**Objetivo:** Diseñar contratos, arquitectura y capacidades del incremento.

**Qué pedirle a Claude**

> Diseña la solución del incremento para el perfil activo: contratos, mappings, pipeline, decisiones ADR, seguridad y pruebas. Identifica capacidades no cubiertas y ejecuta el check G2.

**Qué hará Claude / resultado esperado:** Claude consulta contexto/KB y capacidades, utiliza architecture-review, create-data-contract, create-adr, review-security y skills pertinentes. Produce diseño trazable y gaps. No implementa historias.

**Checkpoint humano:** Arquitectura, seguridad y QA revisan; spikes DEV requieren autorización y operador separado. Registrar G2 tras revisión; no llamar al cloud desde Claude.

**Fuentes:** `.claude/skills/architecture-review/SKILL.md`, `.claude/skills/create-data-contract/SKILL.md`, `scripts/capabilities.py`, `docs/agentic/quality-gates.md`

## 32. G3 · Planificar entregas pequeñas


**RC9.2 — Observabilidad:** Incluye historias y tests de observabilidad según arquitectura revisada.
**Objetivo:** Dividir el incremento en historias listas y plan de validación.

**Qué pedirle a Claude**

> Propón un backlog de historias verticales verificables, dependencias, criterios de aceptación, paths permitidos y plan de pruebas por historia, incluido DEV cuando aplique. Verifica G3.

**Qué hará Claude / resultado esperado:** Claude usa delivery-planner y skills de backlog/implementación/test; prepara plan y verifica dependencias/cobertura. Un incremento dependiente requiere G5 vigente upstream para G3+.

**Checkpoint humano:** Humano revisa el plan de validación, readiness y alcance, registra campos protegidos y G3. Operador prepara DEV por separado.

**Fuentes:** `.claude/skills/create-implementation-plan/SKILL.md`, `.claude/skills/generate-backlog/SKILL.md`, `.claude/skills/generate-test-cases/SKILL.md`, `docs/agentic/incremental-dev-guide.md`

## 33. DEV desde el principio

**Objetivo:** Preparar DEV temprano sin usar credenciales en Claude.

**Qué pedirle a Claude**

> Evalúa qué falta para ejecutar la primera historia en DEV: identidad, red, compute, fuentes, destinos, costes, workload y versión. Prepara la lista de readiness y autorización para el operador.

**Qué hará Claude / resultado esperado:** Claude puede consultar estado y proponer diseño y bindings; distingue entorno local y DEV físico. No registra readiness, grant ni ejecuta operaciones cloud.

**Checkpoint humano:** Operador autorizado provisiona/publica, valida recursos y registra environments.yaml y DEV grant con hash, alcance y expiración reales. Mantener credenciales fuera de Claude.

<details>
<summary>Identificador del entorno DEV para revisión humana</summary>

En la terminal independiente del hijo, una vez comprobados recursos, binding y readiness del operador, calcula el hash real del ambiente para el DEV grant. No sustituye una autorización. El contrato de environment y grant está en la referencia DEV; utiliza datos reales.

```powershell
python -m scripts.dev_run environment-hash
```

</details>

**Fuentes:** `docs/agentic/incremental-dev-guide.md`, `scripts/dev_run.py`, `docs/agentic/artifact-catalog.md`

## 34. CD: publicar en DEV y promover

**Objetivo:** Entender la publicación y promoción específicas del perfil.

**Qué pedirle a Claude**

> Prepara un plan de publicación DEV para el perfil activo, con la revisión de código, artefactos, identidad, destino, verificación y rollback. Distingue qué está automatizado y qué corresponde al operador.

**Qué hará Claude / resultado esperado:** Claude revisa activos y límites: AWS Terraform manual histórico, Databricks Bundle, Fabric REST/deployment, Azure Native REST/ADF; CD controlled de Azure Search es opcional y acotado. No despliega.

**Checkpoint humano:** Operador ejecuta publicación revisada fuera de Claude con identidad restringida; aprobación separada para promoción. No autorizar PROD por G6 o CI verde.

**Fuentes:** `docs/agentic/enterprise-cicd-guide.md`, `docs/agentic/enterprise-release-guide.md`, `docs/agentic/technology-profile-guide.md`

## 35. AWS Glue · S3 y Parquet

**Objetivo:** Implementar una historia en AWS Glue con S3/Parquet.

**Qué pedirle a Claude**

> Para el incremento acordado en AWS Glue, revisa contratos y G0–G3. Si la historia está ready, implementa solo esa historia, valida metadata, ejecuta tests permitidos y prepara el build y plan de publicación DEV.

**Qué hará Claude / resultado esperado:** Claude trabaja con skills AWS Glue y assets reales del perfil. Distingue tests locales de pruebas físicas Parquet/Spark y de ejecución en Glue. Reporta skips y prepara binding account/region/job aprobado.

**Checkpoint humano:** Humano prepara dependencias físicas, valida Terraform y publica job/revisión en DEV; operador ejecuta la prueba física y QA inspecciona fuente, destino, esquema y replay.

**Fuentes:** `profiles/aws-glue/README.md`, `docs/agentic/incremental-dev-guide.md`, `scripts/profile.py`

## 36. Azure Databricks · Unity Catalog y Delta

**Objetivo:** Implementar una historia en Azure Databricks con Unity Catalog/Delta.

**Qué pedirle a Claude**

> Con Databricks activo y la historia autorizada, revisa catálogo, contratos y dependencias. Implementa la historia, prueba código y metadata, prepara Bundle/artefactos y señala qué falta para DEV.

**Qué hará Claude / resultado esperado:** Claude usa skills y assets del perfil, build y pruebas disponibles; identifica parámetros de catálogo, compute e identidad. No instala skills externas, despliega ni llama a cloud.

**Checkpoint humano:** Operador configura workspace/metastore/compute, valida y publica Bundle revisado; QA prueba datos Delta físicos y replay. Runtime 3.11/Java 17 según requisitos del perfil.

**Fuentes:** `profiles/azure-databricks/README.md`, `docs/agentic/incremental-dev-guide.md`, `scripts/profile.py`

## 37. Microsoft Fabric · OneLake y notebooks

**Objetivo:** Implementar una historia en Microsoft Fabric.

**Qué pedirle a Claude**

> Con Fabric activo y la historia aprobada, implementa la lógica y notebook/pipeline pertinente. Revisa metadata, tests, build, dependencias de Lakehouse y prepara el plan de publicación.

**Qué hará Claude / resultado esperado:** Claude usa activos y capacidades del perfil; explica qué se renderiza y qué necesita IDs reales, capacidad, permisos y runtime. Local Delta no certifica Fabric.

**Checkpoint humano:** Operador publica Lakehouse, notebooks y pipeline en orden, revisa IDs/LRO y versión; ejecuta DEV y QA física. No asumir promoción productiva automatizada.

**Fuentes:** `profiles/azure-fabric/README.md`, `docs/agentic/incremental-dev-guide.md`, `scripts/profile.py`

## 38. Azure Native · ADLS, ADF y Synapse

**Objetivo:** Implementar una historia en Azure Native (ADLS, ADF, Synapse).

**Qué pedirle a Claude**

> Con Azure Native activo, revisa la historia autorizada, contratos y pipeline. Implementa código y notebooks, ejecuta pruebas permitidas, valida metadata y prepara la publicación DEV.

**Qué hará Claude / resultado esperado:** Claude usa activos del perfil, identifica linked services, identidad, red y bindings. Los tests locales no prueban conectividad ni ejecución ADF/Synapse real.

**Checkpoint humano:** Operador valida infraestructura y publica artefactos revisados, verifica pipeline y QA Delta física, registra evidencias; no usar credenciales en Claude.

**Fuentes:** `profiles/azure-native/README.md`, `docs/agentic/incremental-dev-guide.md`, `scripts/profile.py`

## 39. G4 · Implementar una historia


**RC9.2 — Observabilidad:** Pide a Claude instrumentar el pipeline con la estrategia aprobada y los roles autorizados.
**Objetivo:** Desarrollar una historia vertical, no todo el proyecto.

**Qué pedirle a Claude**

> Comprueba G0–G3, story ready, alcance y dependencias aceptadas. Si está permitido, implementa únicamente la historia acordada y sus tests. Ejecuta validaciones locales y build permitidos, prepara DEV y presenta evidencias.

**Qué hará Claude / resultado esperado:** Claude recupera contexto por historia y perfil, desarrolla código primero y adaptadores, valida casos normales, errores y replay; usa DEV prepare/verify cuando corresponda. Story-check y G4 check no aprueban.

**Checkpoint humano:** Humano revisa código, PR/CI si aplica y publicación; operador ejecuta DEV y QA independiente registra resultados. Repetir si falla, aceptar historia y G4 solo con evidencia válida.

**Fuentes:** `CLAUDE.md`, `docs/agentic/incremental-dev-guide.md`, `scripts/increment.py`, `scripts/dev_run.py`

## 40. Ejecutar y observar en DEV

**Objetivo:** Preparar y verificar una ejecución DEV sin ceder credenciales al agente.

**Qué pedirle a Claude**

> Prepara un intento DEV para la historia y workload aprobados. Comprueba revisión publicada, grant, entorno, hashes y restricciones. Devuélveme el plan de ejecución y, cuando tenga el receipt autorizado, verifica la evidencia.

**Qué hará Claude / resultado esperado:** Claude usa prepare/verify/status/review-draft permitidos del broker, no start/observe. El hash liga el plan; no es autenticación. No repite una submission incierta.

**Checkpoint humano:** Operador ejecuta start/observe desde terminal independiente con identidad acotada, usa hash y attempt real, registra receipt; QA verifica datos físicos y resultados. DEV broker no ejecuta UAT/PROD.

<details>
<summary>Ejecución DEV: solo operador autorizado</summary>

Ejemplo de sintaxis en terminal independiente del HIJO. Claude entrega el plan prepare con el hash real; el operador comprueba que revisión, entorno, autorización y workload no hayan cambiado. Sustituye placeholders por valores reales. No ejecutar si no hay grant vigente y revisión publicada. No reintentar una submission incierta. Después pide a Claude verificar el receipt y a QA independiente comprobar datos físicos.

```powershell
python -m scripts.dev_run start --increment '<INC-ID>' --workload '<workload-real>' --level dev-story --story '<US-ID>' --revision-ref '<revision-real>' --attempt '<RUN-ID>' --confirm '<hash-real-del-prepare>'
python -m scripts.dev_run observe --increment '<INC-ID>' --attempt '<RUN-ID>'
```

</details>

**Fuentes:** `scripts/dev_run.py`, `docs/agentic/incremental-dev-guide.md`, `config/security-policy.json`

## 41. QA y Definition of Done

**Objetivo:** Verificar resultados técnicos y de negocio con evidencia independiente.

**Qué pedirle a Claude**

> Analiza los tests, receipts y evidencias autorizadas de la historia. Comprueba esquema, calidad, reconciliación, replay y trazabilidad, y prepara el borrador de revisión QA. Distingue datos físicos de simulación.

**Qué hará Claude / resultado esperado:** Claude usa review-data-quality, validate-transformation y review-definition-of-done según alcance; ejecuta checks permitidos y señala faltantes. Un job succeeded no demuestra aceptación del negocio.

**Checkpoint humano:** QA independiente comprueba output físico y registra informe, hashes y aprobación reales; humano revisa historia y Gate. No fabricar ni editar evidencia protegida.

**Fuentes:** `.claude/skills/review-data-quality/SKILL.md`, `.claude/skills/review-definition-of-done/SKILL.md`, `docs/agentic/incremental-dev-guide.md`

## 42. Customers · US-001 Bronze

**Objetivo:** Ejemplo Customers: primera historia de Bronze, exclusivamente sintético.

**Qué pedirle a Claude**

> En el laboratorio Customers, comprueba la historia Bronze y G0–G3. Implementa la ingesta que conserva los seis registros originales según el contrato. Ejecuta tests locales y prepara DEV, sin implementar Silver o Gold.

**Qué hará Claude / resultado esperado:** Claude aplica lógica de historia, tests y build del perfil; conserva registros y metadatos requeridos. El número seis es dato de laboratorio, no requisito de un cliente.

**Checkpoint humano:** Operador publica y ejecuta workload Bronze autorizado. QA verifica seis registros físicos, esquema, trazabilidad y replay antes de aceptación; repetir ante diferencias.

**Fuentes:** `docs/agentic/end-to-end-delivery-guide.md`, `docs/agentic/incremental-dev-guide.md`

## 43. Customers · US-002 Silver

**Objetivo:** Ejemplo Customers: validar y deduplicar tras Bronze aceptado.

**Qué pedirle a Claude**

> Comprueba la aceptación de Bronze y la historia Silver. Implementa las reglas acordadas de validación y deduplicación, conserva rechazados según contrato, prueba localmente y prepara la validación DEV.

**Qué hará Claude / resultado esperado:** En el ejemplo sintético, la expectativa documentada es tres válidos y tres rechazados. Claude verifica reglas y trazabilidad; no deduce esa cifra para otros clientes.

**Checkpoint humano:** Operador ejecuta Silver con fuente y versión aprobadas; QA independiente verifica valores, errores, claves, reconciliación y replay antes de aceptar.

**Fuentes:** `docs/agentic/end-to-end-delivery-guide.md`, `docs/agentic/incremental-dev-guide.md`

## 44. Customers · US-003 Gold

**Objetivo:** Ejemplo Customers: agregar y comprobar el caso de uso completo.

**Qué pedirle a Claude**

> Comprueba que Bronze y Silver están aceptados. Implementa la historia Gold con el conteo por país según el caso de uso; prepara pruebas de historia, integración y caso de uso, sin ampliar alcance.

**Qué hará Claude / resultado esperado:** Claude desarrolla el agregado y verifica relaciones y resultados. Solo para el laboratorio Customers: ES=2, UY=1. Prepara evidencias y no declara aceptación por tests locales.

**Checkpoint humano:** Operador ejecuta integración DEV y QA comprueba valores físicos, reconciliación y replay; business owner revisa aceptación.

**Fuentes:** `docs/agentic/end-to-end-delivery-guide.md`, `docs/agentic/incremental-dev-guide.md`

## 45. G5 · Aceptación y UAT


**RC9.2 — Observabilidad:** Solicita revisión de la evidencia de observabilidad y gaps de runtime; no aprobar.
**Objetivo:** Preparar aceptación del incremento y UAT cuando corresponda.

**Qué pedirle a Claude**

> Evalúa evidencia de todas las historias, integración, caso de uso, reconciliación, calidad, seguridad y UAT requerido. Comprueba G5 y dime qué falta para aceptación.

**Qué hará Claude / resultado esperado:** Claude revisa hashes y evidencias vigentes, aplica skills QA y trazabilidad, distingue pruebas pendientes de aceptación. No usa broker DEV para UAT.

**Checkpoint humano:** Business owner/QA/seguridad revisan evidencia independiente; humano registra UAT y G5 si proceden, o justifica ausencia según plan revisado.

**Fuentes:** `docs/agentic/quality-gates.md`, `docs/agentic/incremental-dev-guide.md`, `scripts/increment.py`

## 46. G6 · Release readiness


**RC9.2 — Observabilidad:** Incluye runbook, retención, alertas, rollback y responsable operacional.
**Objetivo:** Preparar readiness de release, sin desplegar.

**Qué pedirle a Claude**

> Prepara el expediente G6: artefacto/revisión, evidencias DEV/UAT, riesgos, configuración, dependencias, monitorización, responsables, plan de promoción y rollback. Comprueba readiness, sin publicar ni desplegar.

**Qué hará Claude / resultado esperado:** Claude consulta pruebas y contratos reales, identifica gaps y prepara release package. G6 readiness no confiere permiso ni certifica una plataforma productiva.

**Checkpoint humano:** Release authority registra decisión G6; autorización de cambio y ejecución de promoción son independientes, con versión y destino revisados. Operador realiza smoke tests y entrega operativa.

**Fuentes:** `docs/agentic/quality-gates.md`, `docs/agentic/enterprise-release-guide.md`, `docs/agentic/human-approval-policy.md`

## 47. Siguiente incremento y cambios

**Objetivo:** Continuar, gestionar cambios y cerrar un proyecto.

**Qué pedirle a Claude**

> Retoma el proyecto desde sus archivos, no desde el historial de chat. Dime qué incremento e historia siguen, qué gates y QA están vigentes y qué bloqueos existen. Actualiza solo el estado editable si te lo pido.

**Qué hará Claude / resultado esperado:** Claude recupera briefing y contexto acotado. Selecciona incrementos existentes; propone un nuevo workpack solo con alcance y dependencias revisados. No reutiliza aprobaciones de otro scope ni repite submission incierta.

**Checkpoint humano:** Revisar nuevo alcance, revalidar decisiones afectadas, aceptar entregables y retirar accesos de acuerdo con cliente. Assessment-only termina con informe global.

**Fuentes:** `scripts/increment.py`, `scripts/context_plan.py`, `docs/agentic/end-to-end-delivery-guide.md`

## 48. Primera historia vertical

**Objetivo:** Diseñar una primera historia de búsqueda documental autorizada.

**Qué pedirle a Claude**

> Para el caso Water Technology, propone una primera historia vertical con un documento autorizado, landing, extracción, chunks, ACL, búsqueda y prueba positiva/negativa de acceso. Separa lo soportado de las integraciones pendientes.

**Qué hará Claude / resultado esperado:** Claude diseña con los activos Microsoft Foundation existentes; evalúa alcance de Graph y filtro ACL sin llamar a servicios. No asume que identidad de ingesta equivale a permisos del usuario final.

**Checkpoint humano:** Operador valida conectividad, Graph y búsqueda DEV; QA revisa autorización y revocación. No extender a base de datos hasta comprobar la primera historia.

**Fuentes:** `docs/agentic/microsoft-data-ai-foundation-guide.md`

## 49. Laboratorio local de Knowledge Foundation

**Objetivo:** Aprender con el laboratorio local Microsoft Foundation, no con datos de cliente.

**Qué pedirle a Claude**

> Comprueba si el perfil activo contiene el laboratorio Microsoft Foundation. Explica las dos fuentes sintéticas, prepara pruebas locales de extracción, chunks, ACL, replay y revocación y ejecuta solo lo permitido en rutas internas nuevas.

**Qué hará Claude / resultado esperado:** Claude verifica módulo y tests disponibles; reporta resultados reales. El laboratorio local usa referencia sintética y SQLite, no Azure AI Search ni RAG certificado.

**Checkpoint humano:** Si faltan dependencias o el laboratorio necesita destino externo, humano prepara entorno aislado. No copiar datos privados ni tratar simulación como cloud.

**Fuentes:** `docs/agentic/microsoft-data-ai-foundation-guide.md`, `docs/agentic/end-to-end-delivery-guide.md`

## 50. Conectores y seguridad documental

**Objetivo:** Entender conectores y seguridad de Microsoft Foundation.

**Qué pedirle a Claude**

> Revisa qué conectores de referencia existen para Graph, landing, base de datos y búsqueda. Identifica qué falta para permisos efectivos, borrados, revocación, throttling, embeddings y un backend autenticado.

**Qué hará Claude / resultado esperado:** Claude revisa activos del perfil Azure; distingue lectura Graph delta, patrón SQL Server/SQLite, extracción TXT/MD/DOCX y filtros ACL de un servicio empresarial completo. No ejecuta llamadas cloud.

**Checkpoint humano:** Cliente confirma permisos y clasificación; operador valida identidad/red y QA valida controles negativos. No exponer índice directamente ni afirmar RAG certificado.

**Fuentes:** `docs/agentic/microsoft-data-ai-foundation-guide.md`

## 51. Infraestructura privada y entrega

**Objetivo:** Diseñar infraestructura y entrega de Foundation.

**Qué pedirle a Claude**

> Evalúa infraestructura Azure existente para Foundation, red privada, almacenamiento, Search, identidades y despliegue. Propón un diseño y plan DEV, indicando gaps y activos de referencia del perfil.

**Qué hará Claude / resultado esperado:** Claude revisa root Terraform de referencia, diseño y riesgos; puede preparar código permitido y validaciones locales aplicables. No realiza Terraform CLI, apply ni conectividad cloud.

**Checkpoint humano:** Operador valida/provisiona infraestructura autorizada, revisa estado, coste, roles y evidencias, bajo identidad separada. No asumir arquitectura de referencia productiva.

**Fuentes:** `docs/agentic/microsoft-data-ai-foundation-guide.md`, `docs/agentic/enterprise-cicd-guide.md`

## 52. CD controlado de Azure Search

**Objetivo:** Preparar el CD controlado de Azure AI Search sintético, si aplica.

**Qué pedirle a Claude**

> Comprueba si este perfil Azure tiene controlled y GitHub o Azure DevOps seleccionado. Revisa el workflow de publicación Search DEV sintético, artifact binding, environment, runner privado, federación y restricciones.

**Qué hará Claude / resultado esperado:** Claude comprueba los activos realmente disponibles y prepara instrucciones; prepare/validate de artefactos solo si existen y son permitidos. No publica índices cloud. Este flujo no despliega pipelines de datos ni PROD.

**Checkpoint humano:** Humano configura environment, approvals/checks, runner e identidad restringida; CI/operador publica revisión autorizada, verifica documentos/filtros y aporta evidencia independiente.

<details>
<summary>Publicación de Azure AI Search DEV sintético: solo operador/CI autorizado</summary>

Únicamente si existen activos Azure Foundation, proveedor compatible, CD controlled y artefacto exacto revisado. El operador usa la identidad federada y environment autorizados. No ejecutar desde Claude. El comando original es una referencia de publicación DEV; no sustituye los workflows ni aprobación del entorno.

```powershell
python -m scripts.knowledge_publish publish --directory '<directorio-revisado>' --revision '<sha-completo>' --service '<servicio-dev-autorizado>' --confirm-dev
```

</details>

**Fuentes:** `docs/agentic/microsoft-data-ai-foundation-guide.md`, `docs/agentic/enterprise-cicd-guide.md`, `scripts/devops_templates.py`

## 53. Laboratorio incremental común

**Objetivo:** Practicar incremental, watermark y replay con laboratorio Retail sintético.

**Qué pedirle a Claude**

> Si el perfil contiene el laboratorio Retail, explica el manifest y los tres lotes. Prepara un estado SQLite nuevo dentro del proyecto, ejecuta individualmente los pasos permitidos y analiza SCD1/SCD2, upsert, watermark y replay.

**Qué hará Claude / resultado esperado:** Claude verifica disponibilidad del motor común y usa resultados reales. Expectativa sintética: tres pedidos, 42,50 EUR, watermark 3, replay sin cambio lógico; rollback transaccional ante lote inválido. No es CDC ni motor distribuido.

**Checkpoint humano:** Revisar salida y no borrar estado previo. Si el guard o dependencias bloquean, pedir instrucciones para terminal humana, no simular resultados. No confundir desarrollo por historias con cargas incrementales.

**Fuentes:** `scripts/run_incremental.py`, `scripts/inspect_incremental.py`, `docs/agentic/transformation-engineering-guide.md`

## 54. Validar el Accelerator y auditar evidencias

**Objetivo:** Distinguir verificación del producto de aceptación del cliente.

**Qué pedirle a Claude**

> Explícame qué pruebas de release se realizaron realmente, qué dependencias faltan, y qué necesitaríamos validar en Windows/Python 3.14 y en los runtimes físicos. No declares una certificación inexistente.

**Qué hará Claude / resultado esperado:** Claude identifica evidencia de release y límites: verificación estructural, laboratorio local, runtime y cloud son diferentes. El producto puede preparar una matriz de perfiles con release_check, no demuestra los servicios cloud.

**Checkpoint humano:** Mantenedor ejecuta regresión del producto en entorno independiente con dependencias adecuadas; para runtime físico 3.11/Java 17 y extras según perfil. QA del cliente valida su DEV/UAT separadamente.

**Fuentes:** `scripts/release_check.py`, `docs/agentic/validation-v1.0.0-rc9.1.md`, `docs/agentic/technology-profile-guide.md`

## 55. Resolver errores frecuentes

**Objetivo:** Diagnosticar errores sin saltarse controles.

**Qué pedirle a Claude**

> Analiza este error con el estado real de la instancia y del proyecto. Identifica causa, comandos permitidos que puedes ejecutar, artefactos afectados y mínima intervención humana necesaria. No desactives políticas ni fabriques evidencias.

**Qué hará Claude / resultado esperado:** Claude consulta doctor/status, revisa contexto, bloqueantes, evidencia obsoleta y permisos. Distingue error de entorno, Gate, datos, versión publicada o red. Si guard bloquea, se detiene.

**Checkpoint humano:** Humano corrige entorno, política corporativa o credenciales/operación autorizada fuera de Claude. No borrar transacciones, forzar updates o reintentar submissions inciertas.

**Fuentes:** `.claude/skills/dea-doctor/SKILL.md`, `docs/agentic/self-contained-instance-guide.md`, `docs/agentic/end-to-end-delivery-guide.md`

## 56. Manual End-to-End · recorrido conversacional

**Objetivo:** Recorrer el ciclo completo sin convertirlo en una lista de scripts.

**Qué pedirle a Claude**

> Guíame por la fase actual del proyecto. Dime el objetivo, qué información falta, qué agente o skill utilizarás, qué puedes preparar y qué decisión humana hace falta antes del siguiente paso.

**Qué hará Claude / resultado esperado:** El ciclo es instalación inicial, Bootstrap, Discovery/KB, Inception, activación, G0–G3, G4 por historia, G5/G6 y continuidad. Consulta módulos específicos para prompts y operaciones humanas.

**Checkpoint humano:** Revisar y registrar decisiones conforme a controles; terminal independiente solo para setup, acciones protegidas y operador. Las referencias detalladas son material de consulta.

**Fuentes:** `docs/agentic/end-to-end-delivery-guide.md`, `CLAUDE.md`

## 57. Contratos técnicos de DEV y aprobación

**Objetivo:** Consultar contratos técnicos DEV y revisión sin ejecutar operaciones.

**Qué pedirle a Claude**

> Explícame qué contratos debe cumplir el incremento, validation plan, binding de entorno, autorización DEV, receipt y QA. Revisa los archivos existentes y prepara los valores que debe confirmar el operador.

**Qué hará Claude / resultado esperado:** Claude consulta contratos y checks; no escribe campos protegidos, prepara borradores y verifica evidencia disponible. El hash no autentica a un humano.

**Checkpoint humano:** Humano registra validation plan, readiness, grant, revisión QA y aprobaciones; operador usa start/observe independientemente. Ver esquemas de referencia solo para formato.

**Fuentes:** `docs/agentic/incremental-dev-guide.md`, `docs/agentic/artifact-catalog.md`, `docs/agentic/human-approval-policy.md`

## 58. Límites y cambios de RC9.2

**Objetivo:** Reconocer límites reales de la edición y la validación disponible.

**Qué pedirle a Claude**

> Dime qué capacidades están implementadas en RC9.2, cuáles son ejemplos, cuáles están pendientes de validar en mi entorno y cuáles no existen. Usa evidencias de la release, no suposiciones.

**Qué hará Claude / resultado esperado:** Claude distingue 46 skills, 11 roles y cuatro perfiles, flujos gobernados, actualización y KB. No hay MCP cloud vivo, plugin, RAG certificado, PROD automático ni certificación nativa del modelo. Variante Python 3.14 candidata.

**Checkpoint humano:** Verificar localmente Windows/Claude Desktop/VS Code y runtime según perfil; no tratar pruebas seleccionadas Linux 3.13 como certificación 3.14.6.

**Fuentes:** `docs/agentic/validation-v1.0.0-rc9.1.md`, `docs/agentic/conversational-playbook.md`, `docs/agentic/self-contained-instance-guide.md`

## 59. Referencia Enterprise CI/CD (EN)

**Objetivo:** Consultar el contrato Enterprise CI/CD cuando se necesita detalle.

**Qué pedirle a Claude**

> Revisa la estrategia CI/CD real y explícame las condiciones de configuración, verificación de artefacto, permisos y publicación para mi proveedor. Señala las referencias legacy que no debo ejecutar en RC9.

**Qué hará Claude / resultado esperado:** Claude selecciona secciones pertinentes y prepara integración específica. No activa GitHub/ADO o publica por sí solo; no sustituye evidencia del cliente.

**Checkpoint humano:** Configuración y publicación humana de acuerdo con módulos Git y CI/CD. La ruta externa de scripts.init_project pertenece a compatibilidad legacy.

**Fuentes:** `docs/agentic/enterprise-cicd-guide.md`, `scripts/devops.py`

## 60. Contrato incremental DEV (EN)

**Objetivo:** Consultar el contrato incremental DEV en profundidad.

**Qué pedirle a Claude**

> Revisa el validation plan, estado del entorno DEV, grant y workload de la historia; prepara la validación de lo que falta y explica qué pasos son exclusivos del operador.

**Qué hará Claude / resultado esperado:** Claude usa prepare/verify/status/review-draft y documentación; las muestras de YAML ilustran esquemas, no autorizaciones reales.

**Checkpoint humano:** Operador registra y ejecuta acciones protegidas; QA y responsables aprueban. No ejecutar un ejemplo con IDs ficticios.

**Fuentes:** `docs/agentic/incremental-dev-guide.md`, `scripts/dev_run.py`

## 61. Referencia Microsoft Foundation (EN)

**Objetivo:** Consultar referencia de Microsoft Foundation según necesidad.

**Qué pedirle a Claude**

> Resume las partes aplicables a nuestro caso de Microsoft Foundation: conectores, landing, chunks, ACL, búsqueda e infraestructura. Identifica activos de referencia y gaps; no llames a cloud.

**Qué hará Claude / resultado esperado:** Claude analiza perfil Azure y guías, propone diseño y pruebas acotadas. Foundation no es la KB interna ni un servicio productivo completo.

**Checkpoint humano:** Operador y responsables validan conexión, permisos, costes, seguridad y pruebas físicas; publicación por identidad separada.

**Fuentes:** `docs/agentic/microsoft-data-ai-foundation-guide.md`

## 62. Referencia Project Knowledge Base (EN)

**Objetivo:** Consultar detalles de la KB sin manipular ledger manualmente.

**Qué pedirle a Claude**

> Revisa el ciclo de una fuente autorizada desde ingesta a candidatos, revisión, propuesta de cambio, sincronización y recuperación de contexto. Señala qué partes puedes hacer tú y cuáles debo registrar yo.

**Qué hará Claude / resultado esperado:** Claude usa consultas y preparación según skills KB; dedup, conflictos, fuentes, parches e índice se gestionan por motor. Los ejemplos de JSON son sintéticos.

**Checkpoint humano:** Humano confirma registros, revisa y aplica parches, reconoce revalidación y autoriza export privado. No abrir/editar ledger o índice manualmente.

**Fuentes:** `docs/agentic/project-knowledge-guide.md`, `scripts/project_kb.py`



---

## Formación especializada RC9.2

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
