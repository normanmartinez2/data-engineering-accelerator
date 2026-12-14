# Technical reference — RC9.1 inherited procedures (secondary)

Not the conversational workflow. Legacy commands and examples are reference only; human-only commands remain independent. Follow current CLAUDE.md and RC9.2 guide.

# Guía práctica End-to-End de desarrollo — v1.0-RC9.1

> **RC9.1 — variante candidata Python 3.14:** se amplía el rango declarado para instalación, actualización, Bootstrap, doctor, Knowledge Base y herramientas estructurales. La ejecución real en Python 3.14.6/Windows todavía debe validarse. No se modifica la versión de Python del runtime físico Spark/Glue/Delta (3.11). Las dependencias opcionales pueden requerir su propio entorno. Las pruebas anteriores de RC9.1 corresponden a Python 3.13.5 y no certifican esta variante. Los proyectos ya generados conservan su propio `pyproject.toml` de negocio.

## RC9.1 — Trabajar conversando con Claude

El flujo principal es lenguaje natural. Abre la misma raíz de la instancia y explica tu objetivo; Claude consulta el estado, elige agentes/skills y ejecuta los scripts permitidos mediante el runner del proyecto. Los bloques CLI son referencias técnicas, salvo los pasos señalados como humanos (aprobación, activación, sincronización, registro, actualización, publicación y DEV autorizado). No los memorices ni los ejecutes rutinariamente. Consulta [Conversational Playbook](conversational-playbook.md). Si el guard bloquea una acción, no lo eludas.

**Ejemplo de prompt:** «Retoma el proyecto, revisa el estado y propón el siguiente paso. Analiza las fuentes autorizadas, compara alternativas y prepara los entregables de la fase actual. Detente ante cualquier aprobación humana».


## De cero a un proyecto Data Engineering con Claude Code, Enterprise CI/CD y pruebas continuas en DEV

**Data Engineering Accelerator | Guía operativa consolidada | Release RC9.1 · Self-Contained Project Accelerator + Living Knowledge Base**

Esta guía está pensada para seguirla mientras trabajas, no para memorizar el framework. Integra Project Inception y Global Discovery (introducidos en RC4), el contrato incremental DEV (introducido en RC3) y las capacidades Enterprise CI/CD y Microsoft Data & AI Foundation de RC5. RC6 añade una **Living Project Knowledge Base** privada, independiente del perfil, para incorporar documentos, emails exportados, chats y transcripts, extraer conocimiento trazable y proponer actualizaciones gobernadas de la documentación. Los gates siguen siendo G0–G6. **No necesitas terminar la solución para usar DEV.** Trabajaremos por historias y por casos de uso.

RC7 introdujo Project Bootstrap; RC8 añadió activación in-place, lock, extensiones y actualización. RC9 encapsula un único proyecto dentro de cada distribución ZIP y mantiene la misma raíz abierta desde inicio a fin. Preserva las aprobaciones y KB. Consulta [Self-Contained Instance Guide](self-contained-instance-guide.md).

El laboratorio principal conserva Customer Analytics con Databricks y datos sintéticos. Para aprender RC9 elegiremos GitHub Actions, infraestructura existente y publicación manual, suponiendo que el responsable del laboratorio los aprueba; también se explica la alternativa Azure DevOps. No son defaults recomendados para todo cliente. El laboratorio Microsoft Knowledge Foundation es opcional, separado y aplicable a los perfiles Azure.

## 0. Empezar desde una instancia autocontenida — RC9

Consulta [DEA Project Bootstrap](project-bootstrap-guide.md) y [Self-Contained Instance Guide](self-contained-instance-guide.md). Extrae la distribución completa en `C:\dev\miproyecto\data-engineering-accelerator`. Prepara Python 3.11 recomendado (3.12–3.13 estructural), venv, `python -m pip install -e ".[verification]"` y verifica el PATH real del host. No uses Python 3.14.

1. Abre esa raíz en Claude Desktop → Code local, VS Code + Claude Code o CLI. No abras un segundo workspace.
2. Ejecuta `/dea-doctor`; corrige fallos como humano fuera de Claude.
3. Ejecuta `/dea-init`; introduce código `client-analytics`, tipo y modalidad. Por defecto CI/CD e infraestructura pending, delivery manual. No indica padre: destino interno `C:\dev\miproyecto\data-engineering-accelerator\client-analytics`. Revisa y confirma el preview antes de crear.
4. Permanece en la misma sesión y ejecuta `/dea-start`. El briefing devuelve `project_path` y metadatos. Al día siguiente abre la misma raíz.
5. Discovery global, sin perfil ni incrementos. Usa `/kb-ingest` solo para fuentes autorizadas. Rutas de archivos siempre prefijadas `client-analytics/` o absolutas bajo el hijo.
6. Inception y activación humana (§4): backup, `scripts.instance activate` con preview/hash en terminal exterior independiente; reinicia Claude en **la misma raíz exterior** tras activar. No gates aprobados.

CLI equivalente sin LLM, desde la raíz exterior:

```powershell
python -m scripts.instance preview --name client-analytics
python -m scripts.instance create --name client-analytics --confirm-plan '<hash-real>'
python -m scripts.instance start
python -m scripts.instance run scripts.context_plan --global-discovery
```

**Convención para toda la guía:** los comandos `python -m scripts.X` y rutas `docs/`, `knowledge/`, `src/`, etc. que siguen son relativos al **hijo interno**. Desde Claude en raíz sustituye cada comando de proyecto por `python -m scripts.instance run scripts.X ...`; tests `python -m scripts.instance run pytest ...`. Argumentos relativos al hijo, no prefijar dos veces. Para operaciones humanas, setup, Git y comandos no cubiertos, usa una terminal independiente con cwd del hijo. Nunca cambies el directorio de la sesión Claude. No ejecutes comandos legacy de generación externa en una instancia vinculada. Si el cliente cambia, extrae otro ZIP en otra carpeta. No se requiere Git ni wizard para iniciar o Discovery; CI/Git se eligen según requisitos reales.

### Cómo utilizar esta guía

| Situación | Ruta |
|---|---|
| Cliente nuevo, plataforma o alcance no decidido | §0 → §2 → §3 → §4 → §5–16 |
| Plataforma y alcance ya conocidos | §2 → §4.1 → §4.2 → §5–16 |
| Repositorio RC4/RC5 existente | §4.4, sin sobrescribir ni migrar automáticamente |
| Ya hay un incremento en marcha | §18 y el capítulo del gate/historia actual |
| Sin acceso a cloud | §17 (SQLite) y, para Azure, §17.1 (Knowledge Foundation local) |
| Incorporar una reunión, email o decisión nueva al conocimiento del proyecto | §3.2.1, §22 y `/kb-ingest` |
| SharePoint, datos estructurados y búsqueda | Assessment en §3–§8 y recorrido opcional §17.1–17.3 |

### Referencias y alcance de esta revisión

- [Enterprise CI/CD — RC5](enterprise-cicd-guide.md): selección DevOps, repositorios, CI, artefactos y publicación controlada.
- [Incremental DEV contract](incremental-dev-guide.md): workpacks, registro de ambientes, autorización, broker, QA y gates. Aunque conserva el encabezado RC3, sigue vigente en RC9.
- [Microsoft Data & AI Foundation — RC5](microsoft-data-ai-foundation-guide.md): activos opcionales Azure, laboratorio, adaptadores y Search CD.
- [Project Knowledge Management — RC6](project-knowledge-guide.md): ingesta local, agentes, skills, evidencia, búsqueda, revisión y sincronización.
- `artifact-catalog.md`, `CLAUDE.md` y las guías de plataforma generadas: consultar dentro de la distribución para esquemas y procedimientos específicos.

Esta edición acompaña RC9 sobre la distribución RC8 suministrada. Conserva los contratos previos y documenta los comandos de `scripts.project_kb`. Los ejemplos son sintéticos. Consulta `docs/agentic/validation-v1.0.0-rc9.md` en la factory para resultados locales observados y limitaciones; no es una certificación de runtime cloud ni de Claude Code. Los paths con `rc3` se conservan cuando son identificadores técnicos de los activos existentes.

## 1. Qué hace cada parte

- Instancia: distribución del Accelerator extraída para un único cliente; inicializa un hijo neutral y proyecta las capacidades nativas seleccionadas en la raíz exterior.
- Proyecto: carpeta interna de trabajo privada y autorizada. Git es opcional; si se usa, solo conserva código y especificaciones sanitizadas autorizadas.
- Project Knowledge Base RC6: ledger local privado por proyecto con fuentes normalizadas, candidatos, conflictos, decisiones y propuestas de cambios. Claude interpreta; Python registra, verifica y busca; el humano confirma, aplica parches autorizados y revisa gates.
- CI: GitHub Actions, Azure Pipelines o el CI existente del cliente. Comprueba y construye artefactos; no aprueba gates ni despliega automáticamente la solución.
- CD/publicación: operador autorizado o CD existente del cliente; RC5 añade un flujo opcional limitado a un índice Search DEV sintético. Infraestructura apply es una operación separada.
- Release binding: manifiesto que vincula hashes de artefactos con una revisión Git; no es una firma ni una prueba de equivalencia con lo desplegado.
- Operador y QA: separados del proceso de Claude, con identidad y permisos corporativos. El primero publica y ejecuta; el segundo revisa datos y evidencia. Los YAML y hooks locales no sustituyen IAM/RBAC.
- Claude Code: ayuda a analizar, diseñar, programar, probar y corregir. No decide aprobaciones humanas ni recibe credenciales cloud.
- Incremento: parte funcional que podemos terminar y entregar de punta a punta. Por ejemplo Customer Analytics.
- Historia: unidad de trabajo pequeña, por ejemplo cargar Customers en Bronze.
- Gate: revisión humana de una etapa. Un validador PASS comprueba requisitos estructurales y evidencias declaradas, no aprueba por sí mismo.
- DEV: plataforma real de desarrollo, disponible durante G4. El operador autorizado publica los artefactos revisados y ejecuta los workloads. QA verifica los datos físicos. LOCAL sirve para comprobar código y lógica sin depender de cloud.

```mermaid
flowchart TD
  S[Proyecto nuevo: sin plataforma ni incrementos] --> D0[Discovery global y casos de uso]
  KB[KB: ingestar y revisar conocimiento] -. contexto .-> D0
  KB -. contexto por alcance .-> A
  KB -. cambios aprobados y revalidación .-> B
  D0 --> P[Evaluar plataforma y configuración DevOps]
  P --> T[Revisión humana y activación de perfil]
  T --> G[Git privado y CI aprobado]
  G --> F[Foundation: arquitectura y seguridad compartidas]
  F --> A[G0-G3: un incremento]
  A --> R[DEV listo y autorizado]
  R --> B[G4: feature branch e implementar historia]
  B --> C[Tests locales, PR, CI y revisión]
  C --> V[Artefacto y revisión Git verificados]
  V --> D[Operador o CD autorizado publica en DEV]
  D --> X[Operador ejecuta workload registrado con broker]
  X --> E[QA inspecciona datos reales]
  E -->|error| B
  E -->|correcto| H[Revisar historia y siguiente dependencia]
  H -->|otra historia| B
  H -->|incremento completo| I[G5: aceptación y UAT si aplica]
  I --> J[G6: release readiness]
  J --> K[Promoción con autorización separada]
```

## 2. Preparar tu equipo

En Windows necesitarás Python 3.11 y Claude Code; VS Code y Git son opcionales según el flujo y CI/CD. Python 3.11–3.14 es el rango declarado de la factory; para los laboratorios físicos mantenemos Python 3.11, Java 17 y las versiones Spark/Delta de cada perfil. No hace falta Java ni Spark para inicializar o ejecutar el motor SQLite. Instala Claude Code siguiendo su documentación oficial. Comprueba `git --version`, `python --version`, `claude --version`. No uses una sesión con credenciales productivas. En macOS/Linux adapta la activación del venv a `source .venv/bin/activate` y las rutas.

Descomprime RC9 en una carpeta nueva, sin sobrescribir instalaciones anteriores. Abre PowerShell:

```powershell
cd C:\dev\miproyecto\data-engineering-accelerator
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install "PyYAML>=6,<7"
python -m scripts.instance doctor
```

Si la validación falla, corrige el problema antes de generar proyectos. Para comprobar toda la factory puedes instalar `python -m pip install -e ".[verification]"` y ejecutar `python -m pytest -ra`. Un skip no equivale a un test pasado. No necesitas la matriz completa para cada historia.

### 2.1 Herramientas adicionales según el trabajo

Para CI de los perfiles físicos, prepara Python 3.11 y Java 17 en los runners, además de acceso autorizado a dependencias. Terraform y acceso a proveedores se necesitan cuando se valida o prepara la infraestructura; no son necesarios para Discovery. Enterprise CI/CD documenta Terraform 1.10.5 con SHA-256 verificado para Azure Pipelines Linux x64; no es una instrucción para instalar esa versión en todos los portátiles. Para publicaciones Azure autorizadas, el operador prepara Azure CLI u otras herramientas del perfil y acceso a la red privada. Claude no debe heredar las credenciales de esa sesión.

Antes de trabajar, confirma autorización de IA, IP, datos permitidos, propietario del repositorio y entornos. Usa carpetas nuevas y no almacenes datos sensibles, tokens ni estado Terraform en Git.

## 3. Arrancar un cliente nuevo cuando todavía no sabemos qué construir

Imagina que hoy tienes tu primera reunión con un cliente: quiere mejorar sus análisis, pero no sabes cuáles son las fuentes, la plataforma, los casos de uso ni la arquitectura. **No crees todavía `INC-001-customers`.** Ese nombre es un ejemplo de aprendizaje, no una regla del framework. Tampoco selecciones Databricks por defecto. RC5 conserva el Discovery neutral de RC4 y permite dejar pendientes también las decisiones de CI/CD e infraestructura.

### 3.1 Crear el espacio de Discovery

Ruta recomendada: utiliza §0 (`/dea-init`, misma sesión). Si ya lo hiciste, no vuelvas a generar la carpeta; pasa a §3.2. Desde la raíz exterior, alternativa CLI:

```powershell
python -m scripts.instance preview --name client-analytics --project-type greenfield --delivery-mode standard --cicd-provider pending --infrastructure-strategy pending
python -m scripts.instance create --name client-analytics --project-type greenfield --delivery-mode standard --cicd-provider pending --infrastructure-strategy pending --confirm-plan '<hash-real>'
python -m scripts.instance start
python -m scripts.instance run scripts.profile validate
python -m scripts.instance run scripts.inception status
python -m scripts.instance run scripts.context_plan --global-discovery
```

`--project-type` distingue greenfield, evolution, migration y assessment-only; no automatiza migraciones. `standard` es punto de partida. No necesitas Java, Spark ni Terraform para Discovery. El inicializador externo `scripts.init_project --discovery` y el wizard son solo compatibilidad en una distribución no vinculada, no crearán un proyecto interno RC9.

Qué esperar: `workspace: discovery`, `profile: null`, `increments: 0`. Hay skills comunes, agentes e instrucciones de Discovery, pero no hay notebooks, infraestructura ni workflow activo. Consulta `python -m scripts.devops show` para inspeccionar la configuración; no exijas que un Discovery aún pendiente esté listo para activación. `scripts.profile run build` no está disponible todavía. `scripts.increment create` se rechaza por diseño.

### 3.2 Depositar los documentos iniciales

En el proyecto Discovery, guarda material autorizado (no copies credenciales, secretos, datos sensibles o documentos cuyo uso con IA no esté aprobado):

```text
client-analytics/
  config/devops.yaml              # configuración DevOps; edición humana
  docs/discovery/inputs/         # documentos originales
  docs/discovery/meetings/       # notas y transcripciones
  docs/discovery/assessments/    # resultados de análisis
  docs/project/foundation/
    inception.yaml              # catálogo global de decisiones propuestas
    inception-review.yaml       # solo escribe el responsable humano
    platform-candidates.yaml    # referencia de perfiles, no decisión
    discovery.md                # hechos, alcance, dudas
    architecture.md             # estado actual y alternativas
    security.md                 # clasificación y restricciones
    environments.yaml           # no configurado
  docs/project/project-status.md
  docs/project/roadmap.md
  docs/project/increments/      # vacío
```

**Para practicar el resto de esta guía**, vamos a usar un caso ficticio conocido: crea tú mismo `docs/discovery/inputs/brief.md` con este texto sintético (no son requerimientos reales de ningún cliente):

> El equipo comercial quiere conocer cuántos clientes válidos tiene en cada país. Dispone de un CSV de seis registros de clientes con duplicados y errores. Debe conservar los seis registros originales en Bronze, validar y deduplicar en Silver (tres válidos, tres rechazados) y obtener el conteo por país en Gold (ES=2, UY=1). El procesamiento debe ser reproducible. El entorno de práctica dispone de Databricks autorizado para un futuro laboratorio; evaluar si es adecuado. No se utilizarán datos de clientes reales ni producción. El dueño ficticio del caso es el responsable comercial del laboratorio.

En un proyecto real el documento será el brief, las actas de reuniones y los requisitos de tu cliente. Puede que solo tengas una frase de contexto; eso basta para comenzar preguntas, no para aprobar un alcance definitivo.

### 3.2.1 RC6 — Incorporar el conocimiento desde la primera reunión

Crea `knowledge/inbox/` en el Discovery o proyecto generado. Guarda una copia autorizada del transcript, email `.eml`, documento o chat exportado. No copies credenciales, archivos sin autorización ni información de otros clientes. Desde Claude Code invoca:

```text
/kb-ingest knowledge/inbox/workshop.txt
```

Autoriza explícitamente el uso del modelo y la clasificación. Claude debe normalizar el archivo a través de `scripts.project_kb`, extraer candidatos con citas exactas, identificar conflictos e impactos y presentar propuestas. No debe declarar aprobaciones ni editar los documentos afectados directamente. Si solo tienes una conversación, invoca `/kb-ingest` y proporciona el texto autorizado. Para revisar el estado o recuperar decisiones usa `/kb-status`, `/kb-search` y `/kb-context`.

La KB no sustituye los artefactos formales de Inception ni las referencias `SRC-001` y `UC-001` de los workpacks. Vincula sus registros al análisis y conserva los contratos originales. Los IDs de la KB son `SRC-<sha256>`, `KB-<sha256>` y `CHG-<sha256>`. El ledger es privado, no forma parte del baseline Git. Ver §22 y [guía técnica](project-knowledge-guide.md).

### 3.3 Abrir Claude Code por primera vez

En el espacio Discovery, ejecuta `claude` después del preflight. Este es el prompt inicial correcto, **sin un ID de incremento**:

> Actúa como Lead Data Architect y coordinador. Estamos iniciando un proyecto desde cero y aún no hemos decidido los casos de uso, incrementos ni tecnología. Lee CLAUDE.md, el plan de contexto global y únicamente documentos autorizados de discovery. Utiliza discovery-assessment, Business Analyst, Data Architect, Security Reviewer y las skills pertinentes. Identifica objetivos, stakeholders, fuentes, estado actual, restricciones, riesgos, preguntas y posibles casos de uso. Pregunta por organización Git, CI/CD del cliente, runners, red privada, infraestructura existente, DEV/UAT/PROD, aprobaciones e identidades. Evalúa por separado la plataforma de datos, el proveedor CI/CD, la estrategia de infraestructura y delivery. Si hay fuentes Microsoft y necesidad de búsqueda, evalúa Knowledge Foundation como opción, sin imponerla. Propón valores para config/devops.yaml, pero no edites ese archivo protegido. Separa hechos con localizadores, supuestos y propuestas. Completa foundation/inception.yaml, discovery.md, architecture.md, security.md, roadmap.md y project-status.md (todos bajo docs/project donde corresponda). Propón preguntas para el cliente y no inventes respuestas. No implementes, no crees incrementos, no apruebes decisiones. Detente para mi revisión.

Claude propone. Tú revisas. Si hay dudas, realiza más reuniones y agrega sus notas autorizadas. Repite el análisis hasta disponer de una primera entrega con sentido. No hace falta resolver todo el roadmap de doce meses para empezar.

### 3.4 Identificar casos de uso y seleccionar tecnología

Pide a Claude: **«Consulta las capacidades de referencia de todos los Technology Profiles, compáralas con nuestros requisitos y recomiéndame una arquitectura, separando hechos de supuestos».** Claude ejecuta internamente `python -m scripts.instance run scripts.inception options` y utiliza los roles adecuados; no tienes que ejecutar ese comando. Completa con Claude las tres narrativas de foundation, aunque aún falte información. Los perfiles no certifican adecuación, licencias, capacidad ni conectividad.

Un caso de uso es una necesidad de negocio (por ejemplo, conocer clientes válidos por país). Un incremento es una entrega funcional acotada (Customer Analytics). Una historia es una unidad de desarrollo comprobable (cargar Customers en Bronze). No los confundas. Pide a Claude:

> Con los hechos confirmados, propón casos de uso con ID UC, objetivo, responsable, fuentes, prioridad y justificación. Evalúa las alternativas tecnológicas considerando la plataforma existente, capacidad, coste, seguridad, skills, requisitos y operación. Separa una recomendación de una decisión aprobada. Propón un primer incremento vertical con resultado medible, historias futuras y dependencias, sin crear el workpack todavía. Actualiza el catálogo y el roadmap. Detente para revisión.

En el ejemplo de aprendizaje una propuesta podría ser esta. **Es el formato de Inception heredado de RC4 y documentado en la guía activa, no una aprobación real.** La configuración DevOps se registra por separado. El usuario revisa las declaraciones de fuente y la evaluación, las opciones no constituyen una validación de licencias, capacidad o conectividad. En un proyecto nuevo Claude debe completar las referencias desde tus propias fuentes.

```yaml
schema_version: 1
project_type: greenfield
client: "Synthetic retail lab"
description: "Customer Analytics learning exercise"
objectives:
  - "Count valid customers by country"
stakeholders:
  - "Synthetic commercial owner"
sources:
  - id: SRC-001
    path: docs/discovery/inputs/brief.md
    locator: "Paragraph 1"
    authorized: true
gaps: []
use_cases:
  - id: UC-001
    title: "Customer distribution"
    objective: "Count valid customers by country"
    owner: "Synthetic commercial owner"
    priority: 1
    priority_reason: "First small vertical slice"
    source_refs: [SRC-001]
technology:
  options:
    - profile: azure-databricks
      fit: "Spark and Delta fit the synthetic scenario"
      constraints: "Authorized DEV access must be verified"
      tradeoffs: "Compute and Unity Catalog need setup"
    - profile: azure-fabric
      fit: "Alternative Spark and Delta implementation"
      constraints: "No Fabric workspace confirmed"
      tradeoffs: "Requires separate capacity and validation"
  selected: azure-databricks
  rationale: "Use the declared Databricks practice platform; verify readiness before DEV"
increments:
  - id: INC-001-customers
    title: "Customer Analytics"
    outcome: "Validated Bronze, Silver and Gold customer counts"
    use_case_refs: [UC-001]
    depends_on: []
```

**Aquí aparece por primera vez `INC-001-customers`:** surge de la necesidad UC-001 y de la propuesta de roadmap. Si tu cliente quiere analizar producción minera, quizá la propuesta sea `INC-001-production`; no uses el nombre Customers. Para otro incremento que dependa del anterior, agrega al catálogo un registro con `depends_on: [INC-001-customers]` y sus verdaderos `use_case_refs`. El sistema valida dependencias y ciclos. Para un gap registra `id: GAP-001`, `description`, `owner`, `blocking: true/false`, `status: open/resolved`; si está resuelto, indica `resolution`. Los bloqueantes abiertos impiden el handoff. Puedes seguir investigando con el catálogo incompleto; no es necesario pasar el check mientras estás explorando.

### 3.4.1 Decidir Source control & CI/CD e infraestructura

No confundas la plataforma de datos con el lugar donde vive el código. Un proyecto AWS Glue puede utilizar Azure Repos; uno Databricks puede utilizar GitHub. El CI de la factory en GitHub no obliga a los proyectos cliente a usar GitHub.

| Dimensión | Valores RC5 | Qué revisar con el cliente |
|---|---|---|
| Data platform | `aws/glue`, `azure/databricks`, `azure/fabric`, `azure/native` | Requisitos, capacidad, datos, operación, coste y seguridad |
| `provider` | `github`, `azure-devops`, `existing`, `pending` | Organización Git, licencias, runners, PR y aprobaciones; pending solo Discovery |
| `infrastructure` | `terraform`, `existing`, `pending` | Dueño de IaC, estado remoto protegido, red, plan/apply separados |
| `delivery` | `controlled`, `manual`, `existing` | Operador, CD corporativo, revisión de artefactos; controlled habilita solo el CD Search sintético opcional en Azure con proveedor soportado |
| `environments` | `[dev, uat, prod]` | Nombres lógicos; mapear a recursos reales mediante foundation y autorización |

Terraform de referencia puede conservarse incluso con `existing`; validar no significa aplicar. Bicep puede ser una decisión del arquitecto del cliente, pero RC5 no genera Bicep. No crees un repo ni credenciales sin permiso. Estas decisiones de configuración no equivalen a aprobación de arquitectura G2.

Para el laboratorio, suponemos GitHub, infraestructura Databricks existente y delivery manual. El responsable humano edita `config/devops.yaml` antes de revisar/activar, no Claude:

```yaml
schema_version: 1
provider: github
infrastructure: existing
delivery: manual
environments: [dev, uat, prod]
```

Si el cliente usa Azure Repos, cambia `provider` a `azure-devops` tras revisar su entorno. Para un pipeline propio utiliza `existing`; RC5 no sustituye el pipeline del cliente. Los nombres DEV/UAT/PROD no demuestran que los recursos existan ni que haya permisos.

```powershell
python -m scripts.devops show
python -m scripts.devops validate
```

El hash de Inception incorpora `config/devops.yaml`. Si cambia después de la revisión, genera de nuevo el borrador y solicita aprobación. Para un Discovery RC4 sin ese archivo existe compatibilidad legacy con GitHub; registra explícitamente la nueva decisión y obtén una revisión nueva antes de activar. No inventes un esquema de migración.

Si la necesidad incluye SharePoint, bases de datos y AI Search, pregunta además por tenant, regiones, licencias, site/drive, propietarios, motor de base de datos y CDC, volúmenes, retención, ACL y revocación. Distingue keyword, semantic, hybrid y RAG. No impongas Databricks/Fabric/ADF si bastan una ingesta sencilla y Search (ver §17.1).

### 3.5 Revisar el Discovery con el responsable

**RC6:** pide a Claude que compruebe el estado y audite la KB antes de revisar Inception (referencia interna: `scripts.project_kb status` y `scripts.project_kb audit` vía runner). Si existe el ledger privado, el snapshot incorpora sus bytes exactos. Revisa y autoriza su transferencia; un cambio posterior del ledger invalida la revisión. Resuelve los parches aprobados/aplicados pendientes. En RC9 el inbox y el índice SQLite permanecen en la misma carpeta privada; el activador legado no los transfería.

Pide a Claude: «Prepara la revisión de Inception; verifica estado, DevOps y snapshot». **Referencia de comandos que Claude ejecuta internamente** (desde el proyecto interno, vía runner en la raíz exterior):

```powershell
python -m scripts.inception status
python -m scripts.devops show
python -m scripts.devops validate
python -m scripts.inception review-draft
```

El comando `review-draft` comprueba las referencias, archivos, decisiones, prioridades, dependencias y gaps. Si falla, corrige el análisis; no relajes el validador. Si pasa, devuelve `snapshot_sha256`. El hash identifica los bytes de los documentos revisados, el proyecto, modo de entrega y configuración DevOps. No certifica que las decisiones sean correctas. Revisa con el cliente o responsable el alcance, el primer incremento, la plataforma, seguridad y el roadmap. Solo el humano, después de aceptar esa propuesta, completa `docs/project/foundation/inception-review.yaml`:

```yaml
decision: approved
reviewer: null
reviewed_at: null
snapshot_sha256: null
```

Reemplaza `null` por la identidad real del responsable, la fecha ISO 8601 con zona horaria (puedes obtenerla con `Get-Date -Format o`), y el hash exacto devuelto por `review-draft`. No copies valores inventados. Guarda la revisión; luego ejecuta:

```powershell
python -m scripts.inception check
```

Si modificas los documentos incluidos, la revisión queda obsoleta. Vuelve a obtener el hash y solicita revisión. Esto no es G0: es la revisión global, no aprueba ninguno de los siete gates de los incrementos. Un assessment-only puede terminar aquí con sus recomendaciones, incluso si la tecnología no está soportada; no se activa para desarrollo.

## 4. Activar la tecnología y preparar el primer incremento

La plataforma y la configuración DevOps ya fueron propuestas y revisadas. Desde Code invoca `/dea-activate`; humano cierra sesiones que escriben, crea backup privado de toda la instancia y ejecuta en terminal independiente de la **misma raíz exterior**:

```powershell
cd C:\dev\miproyecto\data-engineering-accelerator
.\.venv\Scripts\Activate.ps1
python -m scripts.instance run scripts.inception check
python -m scripts.instance activate
# Revisa perfil, snapshot, lista de cambios y hash real:
python -m scripts.instance activate --confirm-plan '<hash-real>'
```

El preview no cambia el proyecto (staging temporal). La ejecución agrega activos del perfil y workpacks borrador, actualiza selector y lock, conserva Git si existe, fuentes, ledger, inbox, índice, documentación y extensiones locales. Las skills seleccionadas se proyectan también en la raíz exterior. No aprueba gates ni crea cloud. Ante conflictos o revisión stale se detiene; ante fallo ordinario intenta rollback; si hay fallo entre etapas, el marcador bloquea uso y requiere revisión humana/backup. El antiguo activador `scripts.activate_profile --source ... --destination ...` es compatibilidad para una carpeta nueva; no es la ruta RC9. Reinicia Code en la misma raíz exterior, `/dea-doctor` y `/dea-start`.

Terminal humana en la raíz exterior con la misma venv:

```powershell
python -m pip install -e '.\client-analytics[test]'
python -m scripts.instance run scripts.profile validate
python -m scripts.instance run scripts.devops show
python -m scripts.instance run scripts.devops validate
python -m scripts.instance run scripts.profile run validate-metadata
python -m scripts.instance run scripts.profile run build
python -m scripts.instance run scripts.increment list
python -m scripts.instance run scripts.project_kb status
```

Para el laboratorio físico local instala dependencias del perfil y prepara Java 17 cuando corresponda. Usa la terminal humana independiente en el hijo para `scripts/setup.ps1` si se necesita; los checks offline no prueban conectividad real. Si falta DEV, registra el bloqueo. El ledger revisado de Discovery permanece en `knowledge/private/state.json` del hijo; el índice se puede reconstruir con `python -m scripts.instance run scripts.project_kb rebuild` cuando sea necesario.

### 4.1 ¿Y si ya conozco la plataforma y el alcance?

En RC9 incluso con plataforma conocida usa §0 y revisa Inception de manera abreviada; activa el perfil en la misma instancia. La ruta directa externa introducida en RC3 se mantiene únicamente como compatibilidad en un release sin vincular, con configuración DevOps explícita. Por ejemplo, si el cliente ya utiliza Databricks y ha definido Customer Analytics:

```powershell
python -m scripts.init_project --name customer-lab --cloud azure --platform databricks --delivery-mode standard --cicd-provider github --infrastructure-strategy existing --delivery-strategy manual --destination C:\dev\customer-lab
```

Después entra en la carpeta generada y prepara su entorno Python como se indicó arriba. En ese caso agrega documentos autorizados, revisa alcance y crea explícitamente el incremento **solo después de que se haya identificado**:

```powershell
python -m scripts.increment create --id INC-001-customers --title "Customer Analytics"
```

En la ruta neutral **no repitas create** para los incrementos ya creados al activar. Utiliza `scripts.increment list` para saber cuáles existen. Otros perfiles directos: `aws/glue`, `azure/fabric`, `azure/native`. No edites a mano el selector. Un proyecto directo no admite `--cicd-provider pending`. Selecciona los valores acordados, no dependas del default legacy GitHub.

### 4.2 Configurar el repositorio Git y el baseline

Solo si el cliente requiere Git o un sistema CI/CD que lo necesite, hazlo antes del desarrollo. En RC9 el hijo interno puede ser un repositorio Git, pero no es obligatorio y no se inicializa automáticamente. Nunca conviertas la raíz exterior completa en repositorio de entrega. Usa una organización y un repositorio privado aprobados por el cliente; para `existing`, respeta el sistema existente. El responsable verifica IP, licencias, uso de IA, datos que pueden versionarse y permisos. Nunca publiques automáticamente el espacio Discovery.

Desde la raíz de implementación y en sesión humana:

```powershell
git status --ignored
# Solo si la carpeta aún no es un repositorio:
git init -b main
git status --ignored
# Solo si origin aún no existe; sustituir por la URL aprobada:
git remote add origin <approved-url>
git remote -v
```

Si Git fue acordado y el primer `git status` indica que no hay repositorio, inicialízalo dentro del hijo y repite. En un flujo manual sin Git, documenta controles y evidencias equivalentes; no declares CI/PR ejecutado. Revisa `.gitignore` y las rutas concretas antes de hacer staging. No uses `git add .` indiscriminadamente ni fuerces archivos ignorados. No subas fuentes privadas, workpacks, receipts, credenciales, tokens, estado Terraform ni aprobaciones sin autorización. Las especificaciones sanitizadas se versionan según la política del cliente. El responsable registra el baseline revisado, realiza commit y push por el procedimiento permitido para inicializar `main`; configura las protecciones antes del desarrollo normal. Si la organización ya exige PR para el baseline, sigue su procedimiento, no desactives controles.

Flujo de trabajo: rama `feature/INC-...-US-...` desde main actualizado, cambio acotado, PR, revisión independiente y CI. Usa `.github/pull_request_template.md` o `.azuredevops/pull_request_template.md` según proveedor. No uses la cuenta del operador cloud en el agente ni en PR builds. Si el cliente utiliza un mecanismo existente, documenta las equivalencias de branch policies, CI, artefactos, trazabilidad y aprobaciones; no inventes un pipeline nuevo.

### 4.3 Configurar y comprobar Continuous Integration

| Elemento | GitHub | Azure DevOps |
|---|---|---|
| Repositorio | GitHub privado | Azure Repos privado |
| Definición CI | `.github/workflows/ci.yml` | `azure-pipelines.yml` |
| Trigger | PR y push a main | Push a main; PR por branch policy (`pr: none` en YAML) |
| Runtime | Python 3.11 / Java 17 | `UsePythonVersion@0` / `JavaToolInstaller@0` |
| Tests | Spark estricto, Delta en Azure, notebooks, metadata según perfil | Equivalentes traducidos al perfil |
| Terraform | Setup SHA-pinned; init sin backend y validate | Terraform Linux amd64 1.10.5 con SHA-256 comprobado; init sin backend y validate |
| Resultado | `engineering-build` GitHub artifact | `engineering-build` Pipeline Artifact |
| Binding | `dist/release-binding.json` | Igual |

**GitHub Actions — ruta del laboratorio**

1. En Settings → Actions, permite acciones aprobadas y fija permisos de token de workflow por defecto a lectura. Revisa los SHA pins. Configura protección/rulesets de main con PR, reviewers, check real `validate`, sin push directo ni force push, según disponibilidad del plan. Protege workflows, acceptance tests, IaC y seguridad con CODEOWNERS/revisión independiente.
2. Revisa el baseline y su CI en Actions → `Validate selected project`. Inspecciona todos los pasos y skips. No confundas skipped con passed. No omitas un fallo para desbloquear la historia.
3. Descarga `engineering-build` de la ejecución exitosa exacta. Verifica el artefacto con su commit (ver §11.1). La configuración adicional de environment `knowledge-dev` solo corresponde al flujo Search opcional de §17.3.

**Azure DevOps — alternativa equivalente**

1. En Pipelines → New pipeline selecciona Azure Repos Git, el repo y Existing Azure Pipelines YAML file → `azure-pipelines.yml`.
2. En Repos → Branches → main → Branch policies, requiere reviewers, build validation (selecciona el CI anterior), comment resolution y restricciones acordadas. El YAML `pr: none` no es un fallo: Azure Repos necesita la política de validación PR externa. Limita job authorization a proyecto/repositorio y usa pools autorizados.
3. Ejecuta el pipeline; revisa cada paso Bash y el Pipeline Artifact `engineering-build`. El agente necesita herramientas Python/Java, `curl`, `sha256sum`, `unzip` y acceso a dependencias aprobadas. La guía Enterprise CI/CD identifica el checksum oficial de Terraform; si no hay conectividad utiliza una imagen o mirror corporativo aprobado. Verifica el artefacto como en GitHub.

Ambos CI hacen controles acotados de secretos y pins, validaciones de referencia y publican `dist/` solo si hay éxito. La validación Terraform no hace apply; puede incluir IaC del perfil incluso con infraestructura existente, y el root Knowledge opcional cuando se selecciona Terraform. Las acciones GitHub se fijan a SHA; los majors de tareas Azure son gestionados por Azure DevOps. No es un escaneo integral de vulnerabilidades ni una cadena de suministro certificada. Define lockfiles, mirrors, SBOM y controles adicionales según política del cliente. No introduzcas credenciales cloud en PR builds ni expongas runners privados a PR no confiables.

Resultado esperado antes de G4: repositorio y PR policies operativos, CI del perfil ejecutado y artefacto identificado; cualquier skip, dependencia ausente o fallo queda documentado. La verificación del baseline no aprueba ningún gate.

### 4.4 Si ya existe un proyecto RC4/RC5

Como compatibilidad standalone, RC8 introdujo adopción estricta de RC7 con el release anterior exacto (`python -m scripts.workspace adopt --project <ruta> --previous-release <ruta-RC7>`, preview y confirmación humana). No fusiona Discovery e implementación RC7 ni importa automáticamente un workspace RC8 a una instancia RC9. Para repositorios con drift u otros releases no se ofrece migración automática. Mantén una copia o rama revisable; genera una referencia RC8 en carpeta scratch con el perfil y las estrategias acordadas y compara los cambios. Revisa configuración, CI, plantillas PR, scripts y esquemas, preservando código, historias, evidencias y aprobaciones históricas. Incorpora cambios mediante un PR autorizado, vuelve a validar los controles afectados y reobtén las revisiones que queden obsoletas. No sobrescribas el repositorio del cliente. La migración de implementación no es una segunda activación del catálogo Inception; si solo tienes un Discovery RC4, utiliza la ruta de §3.4.1.

## 5. Comenzar G0 del incremento real

**Pide a Claude:** «Analiza el alcance del incremento acordado y prepara G0 para revisión.» Los comandos de consulta/prueba que siguen son referencia para Claude; conserva los pasos humanos indicados.

En RC9 utiliza el contexto de la KB como evidencia complementaria. Para la historia o incremento real consulta `python -m scripts.project_kb context --gate G0 --increment INC-001-customers --query "customers source scope"`, cambiando el ID y términos según el proyecto. El contexto separa candidatos, disputas y hechos confirmados; nunca aprueba el gate. No cargues toda la KB en el modelo.

Desde implementación, comprueba los IDs existentes. En nuestro ejemplo, el listado contiene `INC-001-customers` y su `increment.yaml` enlaza `UC-001`. En otro proyecto aparecerá el ID acordado con el cliente. Reemplaza el ID en todos los comandos y prompts siguientes; no es una constante del framework.

```powershell
python -m scripts.increment list
python -m scripts.increment status --id INC-001-customers
python -m scripts.context_plan --increment INC-001-customers --gate G0
claude
```

Prompt:

> Actúa como Lead Data Architect y coordinador. Trabaja únicamente en el incremento real seleccionado (en este laboratorio, INC-001-customers), G0. Reutiliza el Discovery global revisado, la foundation, las referencias a UC-001 y los documentos originales autorizados. Usa discovery-assessment y los agentes pertinentes. Prepara sources.yaml, gaps.yaml, discovery-assessment.md y status.md del incremento, con alcance concreto, hechos, dudas y referencias. Para los registros locales de fuentes usa IDs DOC-001, etc., según el esquema del workpack; vincula el mismo archivo/localizador global SRC-001. No repitas el Discovery completo. No inventes datos, no implementes y no apruebes gates. Detente para mi revisión.

Ejecuta `python -m scripts.increment check --id INC-001-customers --gate G0`. Un G0 vacío inicialmente falla por diseño. Ahora estamos refinando el alcance de una entrega concreta, no descubriendo todo el proyecto otra vez. El check verifica mínimos estructurales. Revisa y aprueba el gate según el capítulo siguiente.

## 6. Cómo aprobar (lo repetirás siete veces)

Abre `docs/project/increments/INC-001-customers/gates.yaml`. El formato es una lista `gates`. Agrega una entrada por gate revisado, no reemplaces las anteriores. Ejemplo de forma, no aprobación real:

```yaml
gates:
  - id: G0
    status: approved
    reviewer: null
    decision_at: null
    evidence_ref: null
    scope: INC-001-customers
```

Sustituye los tres null por tu identidad autorizada, timestamp ISO 8601 con zona horaria y referencia real a la revisión. Solo después de comprobar el resultado. Si cambian requisitos o código, revisa qué gates y QA quedan obsoletos y retira/reemplaza decisiones afectadas, guardando el histórico. El software valida campos y consistencia, no autentica a la persona.

## 7. G1 — Qué quiere el negocio

**Pide a Claude:** «Define requisitos y reglas del incremento, con trazabilidad.» Los comandos de consulta/prueba que siguen son referencia para Claude; conserva los pasos humanos indicados.

> Trabaja en INC-001-customers, G1. Deriva requisitos, reglas de negocio y casos de uso a partir del Discovery aprobado. Incluye criterios medibles para Bronze, Silver, Gold y replay. Genera los YAML del incremento, usando artifact-catalog.md. Presenta dudas y detente para mi aprobación.

Revisa `requirements.yaml`, `rules.yaml`, `use-cases.yaml`. Por ejemplo, FR-001 preservar los datos en Bronze, FR-002 normalizar clientes, FR-003 calcular conteos, NFR de replay. IDs y criterios definitivos deben corresponder a tus fuentes. Si llegaste por activación, conserva en use-cases.yaml exactamente los IDs globales vinculados en increment.yaml; refina las condiciones y vincula historias/tests. Los casos de uso aprobados requieren `approved_by` y `approved_at` reales; tú decides sus estados. No permitas que Claude se autoapruebe. Ejecuta `python -m scripts.increment check --id INC-001-customers --gate G1`; revisa y aprueba G1.

## 8. G2 — Diseñar y comprobar factibilidad

**Pide a Claude:** «Diseña la arquitectura y contratos; identifica capacidades pendientes.» Los comandos de consulta/prueba que siguen son referencia para Claude; conserva los pasos humanos indicados.

Recupera decisiones, requisitos confirmados, restricciones y conflictos de la KB mediante `/kb-context`. Si llega una nueva decisión, usa `/kb-ingest`. Para modificar una narrativa existente, prepara el parche revisable del §22. Los contratos YAML, infraestructura y código siguen el change control normal. No sobrescribas aprobaciones ni confíes en que la KB detecte por sí sola todas las dependencias.

> Trabaja en G2 de INC-001-customers. Diseña los datasets, schemas, mappings, pipelines, contratos y tests. Usa el perfil Databricks. Identifica los requisitos de Unity Catalog, compute, acceso y permisos. Propón un technical spike si falta verificar conectividad. No despliegues ni ejecutes cloud. Registra las decisiones comunes que debamos revisar y detente para aprobación.

Revisa datasets, mappings, pipelines, test-cases, capacidades y arquitectura. Reutiliza las decisiones de infraestructura y CI/CD de Discovery por referencia, confirma que son adecuadas para la solución y registra identidad de runtime y publicación, aislamiento de ambientes, red, fuentes y destinos, versionado, operación y rollback. Si el caso necesita Knowledge Foundation, diseña ACL, cambios de permisos, borrado y revocación, así como el backend de consulta confiable (ver §17.1–17.2); no lo añadas al caso Customers por defecto. Usa `python -m scripts.capabilities --requirements docs/project/increments/INC-001-customers/capabilities.yaml`. Si el cliente dispone de DEV, pide acceso temprano; si no, un workstream de infraestructura aprobado puede prepararlo en paralelo. Después de G0/G1, un operador puede ejecutar un workload de conectividad previamente autorizado con `--level spike` sin `--story`, antes de G2. Este spike no constituye aceptación de una historia. Consulta el contrato `incremental-dev-guide.md` para registrarlo. No esperes a G6. Ejecuta el check G2 y registra la decisión humana.

## 9. G3 — Planificar un pequeño incremento

**Pide a Claude:** «Prepara historias, dependencias, plan de validación y readiness DEV.» Los comandos de consulta/prueba que siguen son referencia para Claude; conserva los pasos humanos indicados.

> Organiza únicamente INC-001-customers en historias pequeñas: US-001 Bronze, US-002 Silver y US-003 Gold e integración. Identifica dependencias, tests, paths autorizados y criterios de aceptación. Planifica una rama y PR acotados por historia, CI y artefacto, publicación DEV por el operador, evidencias de revisión y estrategia de rollback. Propón un validation-plan para DEV con unit, dev-story, dev-pipeline y dev-use-case; no lo apruebes tú. Documenta qué hace falta para preparar DEV y quién lo verifica.

El orden es Bronze → Silver → Gold. Cada historia tiene su propio conjunto de tests. No necesitas diseñar todavía todos los productos y pedidos del proyecto. El humano revisa `validation-plan.yaml` (ejemplo exacto en `incremental-dev-guide.md`), decide si UAT es obligatoria, identifica rutas de todos los archivos de ingeniería que deben quedar vinculados a la evidencia y añade reviewer/fecha. Para un incremento DEV se requieren los cuatro niveles de prueba en el conjunto de historias; una historia puede tener solo los aplicables. `target: local` sirve para un ejercicio local, no para certificar cloud. Las historias deben estar ready según los requisitos aprobados. Ejecuta check G3 y aprueba humanamente.

### 9.1 Ejemplo del plan de validación

Este es el ejemplo del contrato incremental, no una aprobación. Confirma los paths, IDs de tests y requisitos reales de cada historia antes de que el humano complete la revisión. Los archivos futuros pueden no existir hasta implementar la historia.

```yaml
target: dev
reviewer: null
reviewed_at: null
uat_required: false
uat_reason: Synthetic DEV-only lab, no business UAT required
stories:
  US-001:
    artifacts: [src/platform_runtime/dev_bronze_story.py, notebooks/platform/dev_customers_bronze.py]
    levels:
      unit: [TC-001]
      dev-story: [TC-002]
    replay_required: true
  US-002:
    artifacts: [src/datalake/customer_silver.py]
    levels:
      unit: [TC-003]
      dev-story: [TC-004]
    replay_required: true
  US-003:
    artifacts: [src/datalake/customer_gold.py]
    levels:
      unit: [TC-005]
      dev-story: [TC-006]
      dev-pipeline: [TC-007]
      dev-use-case: [TC-008]
    replay_required: true
```

No copies estos paths como si describiesen toda la solución. Añade los archivos realmente relevantes, incluidas dependencias que puedan cambiar el comportamiento. Los hashes solo cubren el conjunto declarado. El contrato exige unit por historia y cobertura de todos los TC planificados; para target DEV deben cubrirse los cuatro niveles en el conjunto del incremento. Si el negocio exige UAT, adapta `uat_required` y su motivo. Completa reviewer y fecha reales después de revisar.

## 10. DEV readiness: antes de ejecutar la primera historia

No necesitas repetir toda la infraestructura local. Necesitas un DEV autorizado, por ejemplo Databricks workspace, compute, Unity Catalog, storage/volume, identidad, permisos de fuente y destino, y límites de coste. El operador revisa `docs/project/foundation/environments.yaml`, registra las seis referencias de readiness y vincula cada alias a un job concreto. UAT y PROD permanecen sin configurar si no existen. Usa el ejemplo de configuración y las claves de cada plataforma en `incremental-dev-guide.md`.

El operador ejecuta `python -m scripts.dev_run environment-hash` y registra el hash en `dev-authorization.yaml`, junto con reviewer, fechas de vigencia, número máximo de intentos y alias/historia/nivel permitido. Las autorizaciones son independientes de los gates. Un cambio de ambiente invalida la autorización. No utilices tokens o datos sensibles en esos YAML. El perfil seleccionado no demuestra que la identidad ni los recursos pertenezcan a DEV; el administrador debe confirmarlo.

### 10.1 Registro y autorización: ejemplo Databricks

Ejemplo deliberadamente no listo; las referencias de readiness y valores de binding deben ser reales. No declares `ready` hasta comprobar todos los controles. Fuente: contrato Incremental DEV.

```yaml
schema_version: 1
LOCAL: {status: available}
DEV:
  status: not_ready
  profile: azure-databricks
  reviewer: null
  reviewed_at: null
  readiness:
    identity: null
    network: null
    compute: null
    source: null
    target: null
    cost: null
  resources:
    customers-bronze:
      binding:
        host: https://adb-<workspace-number>.<shard>.azuredatabricks.net
        job_id: 0
      sources: [approved-source-reference]
      targets: [approved-target-reference]
      deployment_ref: reviewed-job-configuration-reference
UAT: {status: unconfigured}
PROD: {status: unconfigured}
```

Los bindings admitidos dependen del perfil, no son URLs arbitrarias:

| Perfil | Claves exactas del binding |
|---|---|
| `aws-glue` | `account_id` (string de 12 dígitos), `region`, `job_name` |
| `azure-databricks` | `host` (workspace HTTPS Azure público en formato admitido), `job_id` entero positivo |
| `azure-fabric` | `workspace_id`, `item_id` GUID; `kind`: `notebook` o `pipeline` |
| `azure-native` | `subscription_id` GUID, `resource_group`, `factory`, `pipeline` |

El operador completa `environments.yaml` con los recursos existentes después de revisar identidad, red, compute, fuente, destino y coste. Confirma parámetros por defecto del workload, límites de concurrencia, timeouts, identidad runtime, presupuesto/cuotas y permisos de solo lectura en origen y escritura acotada en DEV. No cambies bindings mientras haya ejecuciones en vuelo.

Después calcula el hash real y completa `dev-authorization.yaml` del incremento. Ejemplo no válido hasta completar los campos humanos:

```yaml
reviewer: null
reviewed_at: null
expires_at: null
max_runs: 8
environment_sha256: null
workloads:
  customers-bronze:
    story: US-001
    levels: [dev-story]
```

El valor 8 es ilustrativo; el responsable elige un límite que contemple replay y correcciones. Para un spike autorizado registra su propio alias existente, `story: null`, `levels: [spike]`; exige G0/G1 y registros G1 revisados, no G2. Una historia exige G0–G3 aprobados, plan válido, estado ready/in-progress/done y dependencias aceptadas. Cambiar bytes del ambiente invalida el grant; renovar no reinicia intentos acumulados y una submission fallida o ambigua también consume cuota. No borres receipts para resetearla. `max_runs` no controla dinero. No inventes evidencia de conectividad ni nombres de recursos.

### 10.2 Readiness de ingeniería y publicación

Antes de la primera ejecución de historia, comprueba: Git/CI configurados (§4.2–4.3), G0–G3 y plan revisados, recursos DEV reales, red del operador/runner, separación de identidades runtime y publicación, procedimiento de revisión del artefacto y autorización para el alias. El readiness puede completarse de forma progresiva; por ejemplo, el job de US-001 se registra después de su publicación revisada en §11.2. No declares el broker listo hasta que exista el workload y su grant vigente. Un CI verde no acredita DEV ni sustituye el plan de infraestructura. Si falta DEV, continúa con tareas locales y registra el blocker.

## 11. G4 — Tu primera historia real: Customers Bronze

**Pide a Claude:** «Comprueba aprobaciones y desarrolla solo la historia autorizada; ejecuta pruebas permitidas.» Los comandos de consulta/prueba que siguen son referencia para Claude; conserva los pasos humanos indicados.

> Trabaja solo en INC-001-customers, US-001. Lee los requisitos, contratos y mappings aprobados. Revisa la implementación de referencia RC3 para Bronze; adapta únicamente los archivos autorizados si el alcance lo exige. Ejecuta tests unitarios aplicables; no declares pasados los omitidos. Prepara build, plan de ejecución DEV y resumen para PR con IDs, diff, tests ejecutados/omitidos, contratos, riesgos, migración y rollback. No implementes Silver todavía, no modifiques archivos protegidos, no hagas push, no apruebes y no uses credenciales. Detente para revisión humana; usa después los resultados de CI, operador y QA para corregir y repetir.

Los archivos de referencia Databricks son `src/platform_runtime/dev_bronze_story.py`, `notebooks/platform/dev_customers_bronze.py` y el notebook independiente `notebooks/platform/dev_customers_bronze_qa.py`. El primero mantiene la lógica, el segundo ejecuta, el tercero inspecciona datos físicos. Son ejemplos sintéticos acotados, no un componente productivo. El candidato conserva seis registros y añade `_batch_id`, `_source_file`, `_ingested_at`. Para la repetición usa el mismo lote y timestamp; no duplica filas lógicamente, aunque puede crear otro commit Delta.

### 11.1 Feature branch, Claude Code, PR y CI por historia

Antes de implementar, pide `/kb-context` con G4, el incremento y términos de la historia. Revisa los cambios pendientes. Los parches KB aprobados o aplicados sin revalidación bloquean el check del incremento, la aceptación de la historia y el prepare DEV por los checks existentes. No edites directamente `gates.yaml` desde Claude; el humano resuelve el impacto y revalida según §22.

Antes de pedir implementación, con un árbol limpio y tras comprobar el estado de las ramas, crea la rama desde main actualizado (comandos Git ilustrativos, ajusta a la política del cliente):

```powershell
git status --short
git switch main
git pull --ff-only
git switch -c feature/INC-001-customers-US-001
python -m scripts.context_plan --increment INC-001-customers --gate G4 --story US-001
claude
```

Si ya existe la rama, retómala en lugar de crearla nuevamente. Utiliza el prompt anterior. El agente implementa solo los paths autorizados, ejecuta tests y prepara el build offline y un resumen del diff. El humano revisa cambios y tests reales, selecciona archivos permitidos para commit/push y abre el PR. No incluyas evidencia privada en Git. La revisión de aceptación de QA no se reemplaza por la revisión de PR.

```mermaid
flowchart TD
  A[Story aprobada y rama feature] --> B[Claude implementa y prueba]
  B --> C[Humano revisa cambios y abre PR]
  C --> D[CI del proveedor]
  D -->|Fallo| B
  D -->|Éxito y revisión| E[Revisión Git y artefacto aprobados para DEV]
  E --> F[Operador publica versión revisada]
  F --> G[Prepare start observe verify]
  G --> H[QA independiente y replay]
  H -->|Fallo| B
  H -->|Cumple| I[Review draft y story check]
```

Identifica el commit exacto elegido para DEV y su CI exitoso. Si el merge genera otra revisión, no utilices sin comprobación el artefacto del PR: selecciona el CI y los hashes correspondientes a la revisión aprobada. En un checkout limpio de esa revisión y con el paquete descargado, ejecuta (sustituye ambos placeholders):

```powershell
python -m scripts.delivery_artifact verify --directory <download-folder> --revision <commit-sha>
```

El `release-binding.json` vincula bytes y revisión Git; un hash no es una firma ni atestación de ejecución cloud. Inspecciona archivos, resultados y skips. Para `existing`, aplica la verificación equivalente del cliente, sin asumir que emite `engineering-build`. Registra la referencia de CI y la versión de artefacto en la evidencia autorizada; esto es una práctica de trazabilidad recomendada, no un nuevo esquema obligatorio de YAML.

### 11.2 Preparar y publicar el job en DEV

El operador (no Claude) provisiona o utiliza un catálogo dedicado `dea_<project>_dev`, schemas `landing` y `bronze` y volumen `landing.input`, con compute autorizado. Deposita una copia congelada de los seis registros sintéticos en `/Volumes/<catalog>/landing/input/customers.csv`. No utiliza fuentes de producción. Usa el wheel de la revisión aprobada, vinculado al CI cuando corresponda; `python -m scripts.profile run build` permite preparar un build local. Si se reconstruye para publicar, compara su hash con el artefacto CI y trata cualquier diferencia como una nueva revisión a investigar. Revisa e instala el wheel autorizado en el compute del job. Importa el notebook source Python como notebook Databricks y crea un job de una tarea con ese notebook; configura defaults `catalog`, `batch_id`, `ingested_at` (ISO con zona), `confirm_synthetic=yes`. El destino es `<catalog>.bronze.rc3_bronze_customers`; usa un catálogo de prueba dedicado y asegúrate de que el destino no contiene datos ajenos. El notebook QA se ejecuta por separado con identidad de lectura. Registra el job ID real y la versión de despliegue revisada en environments.yaml antes de renovar el grant. No reutilices job IDs de otro ambiente. No hay publicación automática de este job por la factory ni por el broker en RC5. La publicación puede realizarse con el procedimiento manual del laboratorio o el CD autorizado del cliente. Para Bundle, el operador vincula workspace, catálogo, compute e identidad DEV, ejecuta `databricks bundle validate -t dev` y, con aprobación, `databricks bundle deploy -t dev`. El Bundle construye desde fuente revisada: compara el hash del wheel con CI; no afirmes atestación del proveedor. Para otros perfiles consulta §11.2.1.

### 11.2.1 Alternativas de publicación por perfil

| Perfil | Activos y publicación autorizada | Límites |
|---|---|---|
| AWS Glue | GitHub conserva workflow Terraform manual DEV/UAT; ADO genera CI y artefactos. Operador prepara y aplica bajo control del cliente. | PROD apply bloqueado en workflow existente; ADO no añade automatización AWS apply. Revisar plan exacto y fortalecer el workflow AWS para exigir revisión antes del apply. |
| Azure Databricks | Wheel + Bundle o importación/instalación y job dedicado por operador como arriba. | No hay atestación del wheel por el proveedor; comparar revisión y hashes. |
| Microsoft Fabric | REST definitions: Lakehouse → notebooks → pipeline, con IDs devueltos; operador comprueba workspace y LRO. | Referencia create-only; no hay update/rollback general seguro. Integración Git/deployment pipelines corporativos si disponibles. |
| Azure Native | Terraform y `scripts.azure_native_release` offline: definiciones Synapse notebooks, linked service y ADF pipeline; operador revisa destino y publica en orden documentado. | Riesgo PUT de reemplazo, verificar estado real. ARM export/validation de ADF mediante utilidades oficiales es posible trabajo del cliente, no CD universal implementado. |
| Azure AI Search opcional | `knowledge-dev` en GitHub/ADO para índice DEV sintético (ver §17.3). | No aplica a pipelines nativos, no alias switch ni promoción UAT/PROD. |

Terraform apply es separado de CI, broker y release de aplicación. Requiere plan exacto revisado, identidad privilegiada aislada y estado remoto protegido. Los nuevos workflows Azure no hacen apply. RC5 no proporciona un CD universal para cualquier código cliente. `controlled` no significa deploy por PR.

### 11.3 Preparar, ejecutar y observar

Desde el proyecto, sin credenciales, obtén el plan offline. Sustituye `reviewed-commit-or-release-id` por la referencia verdadera de la versión desplegada:

```powershell
$p = python -m scripts.dev_run prepare --increment INC-001-customers --workload customers-bronze --level dev-story --story US-001 --revision-ref reviewed-commit-or-release-id | ConvertFrom-Json
$p | ConvertTo-Json -Depth 10
```

Si hay error, detente. Revisa todos los campos (incluyendo hashes, source, target y job). Un operador usa el mismo código y configuración revisados en sesión aislada, con identidad AWS restringida o `DEA_DEV_ACCESS_TOKEN` de corta vida y audiencia adecuada al proveedor Azure, obtenido por el procedimiento corporativo. Comprueba identidad, workspace/job, defaults y versión desplegada; el broker no atestigua los bytes publicados. No pegues tokens en Claude ni en el repositorio. Revisa el plan allí y confirma su hash:

```powershell
python -m scripts.dev_run start --increment INC-001-customers --workload customers-bronze --level dev-story --story US-001 --revision-ref reviewed-commit-or-release-id --attempt RUN-001-bronze --confirm $p.confirmation_sha256
```

Se registra el intento y run ID. Después del intervalo indicado, consulta desde el operador:

```powershell
python -m scripts.dev_run observe --increment INC-001-customers --attempt RUN-001-bronze
python -m scripts.dev_run verify --increment INC-001-customers --attempt RUN-001-bronze
```

`observe` realiza una consulta; repetir después de un intervalo razonable si sigue running. Si aparece submission-unknown, revisa el proveedor antes de reintentar: podría haberse lanzado el job. No hay reintento automático. `succeeded` significa que el proveedor informó éxito, no que los datos estén correctos. `verify` comprueba la integridad del receipt local sin conexión; los receipts no están firmados y no demuestran autenticidad, equivalencia del artefacto cloud ni aprobación. Conserva logs y referencias confiables del proveedor por separado. El operador obtiene logs autorizados desde el proveedor y entrega extractos sanitizados a Claude. No hay lectura automática de logs o consultas arbitrarias.

### 11.4 Validar de verdad la tabla Bronze

Un QA independiente ejecuta el notebook `dev_customers_bronze_qa.py` con los mismos parámetros sobre la fuente congelada y el destino autorizado. Comprueba seis filas, esquema, multiset exacto de datos, campos de auditoría y digest lógico. Para replay, repite el candidato con nuevo `RUN-...` pero mismo batch/timestamp, ejecuta QA otra vez y compara digests. Esto prueba igualdad lógica del ejemplo, no ausencia de commits Delta. También puedes comprobar en SQL, sustituyendo el catálogo real:

```sql
SELECT COUNT(*) FROM dea_customer_lab_dev.bronze.rc3_bronze_customers;
```

Esperas 6. No es suficiente por sí solo: QA comprueba valores y multiplicidad. Si falla, entrega a Claude el error sanitizado, corrige solo la historia, repite tests, PR/CI y verificación del nuevo artefacto, vuelve a publicar la revisión y ejecuta con un nuevo intento. Repite hasta que los criterios se cumplan. No avances por suposición.

### 11.5 Cerrar US-001

El QA guarda reporte revisado bajo `docs/project/increments/INC-001-customers/qa/`, con evidencia de run y replay, y prepara registro de revisión:

```powershell
python -m scripts.increment review-draft --id INC-001-customers --story US-001 --level dev-story --artifact docs/project/increments/INC-001-customers/qa/bronze-qa.json --attempt RUN-002-bronze
```

Utiliza el intento final realmente observado y un archivo existente. El borrador no aprueba. El humano revisa el contenido, agrega el borrador bajo `reviews` de `qa-reviews.yaml` y completa `result: passed` solo si procede, `reviewer`, `reviewed_at` con zona horaria, `execution_environment` (LOCAL o DEV para unit; DEV para los demás), `checks` (unit: code-review, tests; DEV: physical-data, schema, reconciliation y replay si requerido). Mantén reportes fuera de permisos de escritura del agente y con evidencia sanitizada. Registra evidencia por cada TC en `evidence.yaml`; para el unit test utiliza review-draft `--level unit` con su propio reporte y sin attempt. Consulta el contrato para los campos exactos. Marca `status: done` de la historia después de la revisión. Ejecuta:

```powershell
python -m scripts.increment story-check --id INC-001-customers --story US-001
```

Debe pasar con evidencias válidas y vigentes. Si cambia un archivo declarado o hay otro intento de la misma historia/nivel, se requiere una nueva revisión. El comando exige hashes vigentes, checks y última evidencia passing; no evalúa por sí solo el significado del informe. No hay firma/autenticación QA en YAML. No cierres G4 todavía.

## 12. US-002 — Customers Silver

> Implementa solo US-002. Lee Bronze previamente validada. Aplica las reglas aprobadas de normalización, email, país, clave y deduplicación. Produce Silver y Quarantine. Ejecuta los tests y prepara el job DEV de esta historia. No avances a Gold hasta revisar los registros reales y los motivos de rechazo.

Abre la rama `feature/INC-001-customers-US-002` según §11.1, desde la revisión main que incorpore Bronze aceptada, y repite PR, CI, revisión y publicación autorizada. Claude reutiliza las skills y la lógica de referencia existente; debe generar los nuevos artefactos según tus contratos. El operador registra el workload, renueva el grant si cambió el ambiente, publica, ejecuta y observa. QA compara los tres clientes válidos y tres rechazados esperados para este ejemplo. Verifica los IDs y razones, no solo el total. Registra evidencia y revisiones como en US-001. Si se cambia Bronze, revisa las dependencias afectadas. La referencia Bronze heredada no suministra un job específico por cada historia Silver/Gold: debes construirlos durante el ejercicio o adaptar los activos anteriores.

## 13. US-003 — Gold y pruebas de integración

> Implementa US-003 usando Silver aceptada. Calcula conteos por país. Prepara las pruebas de historia, integración Bronze→Silver→Gold y caso de uso completo. Ejecuta tests y solicita al operador las ejecuciones DEV acordadas. Contrasta los datos reales con los criterios aprobados y presenta errores para corrección.

Abre `feature/INC-001-customers-US-003` y repite el ciclo de §11.1–11.5 para los niveles aplicables. Para el fixture se esperan ES=2 y UY=1. El plan puede tener alias de job para historia, otro para pipeline y otro para caso de uso; los niveles `dev-story`, `dev-pipeline`, `dev-use-case` tienen sus propios receipts y QA. En cada ejecución verifica no mezclar datos de otra prueba. Repite el flujo completo y valida replay. Cuando todas las historias estén done y revisadas, ejecuta `python -m scripts.increment check --id INC-001-customers --gate G4`. Revisa y registra G4. No era necesario esperar hasta este punto para trabajar en DEV.

## 14. G5 — Aceptación del incremento

**Pide a Claude:** «Evalúa evidencia de calidad y aceptación, sin aprobar G5.» Los comandos de consulta/prueba que siguen son referencia para Claude; conserva los pasos humanos indicados.

> Revisa INC-001-customers G5. Verifica la trazabilidad FR→BR→DS/MAP/PL→US→TC→EV, los registros físicos, los resultados funcionales y las revisiones independientes. Identifica cualquier evidencia obsoleta. No apruebes tú.

Si el plan requiere UAT, el operador realiza promoción autorizada fuera del broker, el negocio y QA revisan el incremento y se registra `uat-review.yaml` según el contrato técnico: `review` con result, reviewer, reviewed_at, source_sha256 (mapa de IDs de historia a mapas de hashes), artifact_ref dentro de qa/ y artifact_sha256. Mantén la evidencia vinculada a la revisión autorizada, no a otra versión. Si no es necesario por el alcance sintético, la decisión y motivo deben estar explícitos en el plan. Ejecuta check G5 y aprueba humanamente solo si corresponde. Una historia lista no equivale a aceptación de todo el incremento.

## 15. G6 — Preparar el release, no desplegar automáticamente

**Pide a Claude:** «Prepara revisión de release, riesgos y evidencias; no despliegues.» Los comandos de consulta/prueba que siguen son referencia para Claude; conserva los pasos humanos indicados.

> Trabaja en G6 de INC-001-customers. Prepara release notes, artefactos revisados, plan de despliegue y rollback, monitorización, permisos, evidencias de DEV/UAT, riesgos y dependencias. Separa lo que funciona de lo pendiente. No hagas un deploy ni apruebes el gate.

Ejecuta `python -m scripts.increment check --id INC-001-customers --gate G6`. La decisión de promoción es separada. No uses `dev_run` para UAT/PROD. Utiliza el procedimiento autorizado del cliente y las guías de plataforma. Git y CI deben versionar los artefactos; no publicar fuentes privadas, tokens, logs sensibles o aprobaciones sin permiso. RC5 incluye CI para GitHub/ADO y el CD opcional Search sintético; no hay promoción universal ni automática UAT/PROD. Los permisos de UAT/PROD permanecen fuera de Claude.

### 15.1 Release package y promoción autorizada

Antes de G6, prepara un expediente de release (estructura recomendada, no nuevo esquema de la factory):

| Elemento | Qué conservar |
|---|---|
| Código y build | SHA revisado, PR, ejecución CI exacta, `engineering-build` y binding verificado o equivalente del cliente |
| Publicación DEV | Artefacto y versión, IDs reales de assets, deployment_ref, identidad y referencias autorizadas |
| Aceptación | G4/G5 vigentes, TC/EV, QA, receipts, replay, UAT si aplica |
| Promoción | Bindings destino, configuración, plan de cambios/orden, aprobaciones y operador |
| Operación | Monitorización, alertas, runbook, costes, dueño y recuperación |
| Rollback | Versión anterior aprobada, compatibilidad de datos/esquema, checkpoints/watermarks, pruebas de recuperación |

El humano comprueba que la revisión que se pretende promover es la aceptada. Cambios de código, configuración o evidencia requieren revalidar el impacto. Revisa el resultado de G6 y registra la decisión. Luego solicita autorización de release separada, ejecuta la promoción mediante procedimiento corporativo y conserva evidencia de resultados. No reviertas ciegamente schemas, watermarks o estado de pipelines. Para Search conserva el índice previo hasta aprobar separadamente el cambio de alias o aplicación; no hay automatización de rollback incluida.

## 16. Iniciar otro incremento sin empezar de cero

Reutiliza el conocimiento global confirmado y busca decisiones de incrementos anteriores con `/kb-search`. No arrastres candidatos como requisitos ni reutilices aprobaciones. Incorpora las nuevas reuniones y definiciones mediante `/kb-ingest`; los documentos y el registro de decisiones evolucionan con el proyecto.

```powershell
python -m scripts.increment create --id INC-002-products --title "Product Analytics" --depends-on INC-001-customers
# En un proyecto activado, añade --use-case con el ID global revisado (p.ej. UC-002).
python -m scripts.increment list
python -m scripts.context_plan --increment INC-002-products --gate G0
```

El comando anterior es para la ruta directa; en la neutral usa un UC ya identificado y revisado, y no crees de nuevo incrementos existentes. El catálogo global activado conserva el hash original: el mecanismo heredado de RC4 no documenta automatización de cambios de catálogo ni una segunda activación. La dependencia aquí es ilustrativa; si Products no depende de Customers, omítela. Se puede analizar otro incremento en paralelo, pero G3+ requiere upstream G5 vigente para dependencias declaradas. Reutiliza decisiones comunes y contratos aprobados mediante referencias. No copies automáticamente las aprobaciones. Cada incremento tiene sus propios G0–G6. El framework no coordina conflictos entre editores ni despliegues concurrentes: asigna dueños de rutas y recursos y controla los jobs.

## 17. Laboratorio adicional sin cloud ni Spark

Desde una terminal humana en el proyecto interno (o usa el runner para los comandos compatibles), ejecuta el motor local SQLite con el manifest Retail. Sirve para entender incremental, SCD1/SCD2, upsert, watermark y replay; no reemplaza DEV.

```powershell
1..3 | ForEach-Object {
  python -m scripts.run_incremental --manifest pipelines/examples/retail-incremental.yaml --batch "data/samples/incremental/batch-$_.json" --state data/local/retail-rc3.sqlite
  if ($LASTEXITCODE -ne 0) { throw 'Batch failed' }
}
python -m scripts.inspect_incremental --state data/local/retail-rc3.sqlite --include-rows
python -m scripts.run_incremental --manifest pipelines/examples/retail-incremental.yaml --batch data/samples/incremental/batch-3.json --state data/local/retail-rc3.sqlite
```

Usa un estado nuevo para comenzar de cero (no borres otros datos). Espera tres pedidos, 42,50 euros, watermark 3, replay sin cambio lógico. El motor local no proporciona CDC o transacciones distribuidas; el adaptador Delta previo de Databricks necesita runtime real. No confundir desarrollo incremental (entregar por historias) con cargas incrementales (procesar cambios de datos).

### 17.1 Laboratorio opcional RC5: Microsoft Data & AI Foundation

Este recorrido es independiente de Customer Analytics. Está disponible como knowledge pack en los tres perfiles Azure (Databricks, Fabric, Native), no en AWS Glue. No requiere adoptar el pack en todos los proyectos. El caso ficticio es una empresa de tecnología del agua con SharePoint, datos estructurados y necesidad de búsqueda segura. No es alcance de un cliente real.

En Discovery, recoge el problema antes de seleccionar tecnología, como en §3.4.1. Si una ingesta sencilla con Search basta, no fuerces una plataforma Spark. Para practicar con el perfil Azure Native y Azure DevOps, extrae otra instancia y usa §0/§4 con Inception revisada. El siguiente comando de referencia es solo legacy externo en un release sin vincular:

```powershell
python -m scripts.init_project --name water-foundation --cloud azure --platform native --delivery-mode standard --cicd-provider azure-devops --infrastructure-strategy terraform --delivery-strategy controlled --destination C:\dev\water-native
```

Si aún no se conocen, utiliza Discovery neutral como en §3.1 y activa el perfil después de aprobar. Entra al nuevo proyecto, prepara la venv y valida el perfil/DevOps como en §4. No ejecutes apply ni el CD real por haber elegido `controlled`.

**Arquitectura de referencia, sujeta a G2:**

```mermaid
flowchart LR
  SP[SharePoint] --> G[Graph read adapter]
  DB[Database change feed] --> I[Ingestion]
  G --> I
  I --> L[Private landing storage]
  L --> P[Extraction and chunks]
  ACL[Reviewed identity and ACL mapping] --> P
  P --> S[Azure AI Search index]
  U[Authenticated user] --> Q[Trusted query backend]
  Q --> S
  S --> Q
  Q --> U
```

El backend confiable de consultas, la resolución de permisos reales y la autenticación por usuario requieren trabajo del proyecto: no son funcionalidades end-to-end implementadas. Conserva originales, IDs de fuente, checksums, watermarks y permisos. La identidad de ingesta no representa los permisos de un usuario final. El backend debe validar claims Entra, resolver usuarios/grupos efectivos y aplicar filtros de ACL; denegar si no puede hacerlo. No entregues claves de servicio a usuarios ni permitas que estos elijan los filtros. Los cambios de grupos, ACL y borrados requieren reindex/removal y revocación con frescura acotada; ante revocación conocida no sirvas un índice obsoleto sin control fail-closed. RC5 no resuelve ACL efectivos de SharePoint, grupos, invitados, sharing links, sensitivity labels ni validación de tokens por consulta. Search no equivale a RAG.

**Primer vertical slice local.** Desde el proyecto Azure generado con Python 3.11–3.14 (sin Java/Spark para este lab), en la venv:

```powershell
python -m pip install "pytest>=8,<9"
python -m pytest -q tests/unit/test_knowledge_foundation.py
python -m scripts.knowledge_foundation --destination C:\dev\water-knowledge-lab
```

Elige un directorio nuevo. El laboratorio escribe un fichero de texto sintético tipo SharePoint en `landing/` y una base SQLite real en `source.sqlite`. Procesa dos cambios estructurados, extrae y divide texto, prepara documentos del índice y reprocesa un cambio de permisos y un tombstone de base de datos. Revisa `documents.json`, `state.json`, `report.json` (hash) y los datos de entrada.

| Comprobación | Inicial | Final |
|---|---:|---:|
| Chunks | 3 | 2 |
| Watermark de base de datos | 2 | 3 |
| Items matching visibles para grupo A | 2 | 0 |
| Items matching visibles para grupo B | 1 | 2 |

Replay reproduce el payload exactamente. Inspecciona permisos y registros, no solo el test. Es búsqueda keyword local, no benchmark semántico ni ejecución cloud.

### 17.2 De referencia a proyecto real: infraestructura, integración y gates

Usa infraestructura autorizada existente antes de proponer otra. `infrastructure/knowledge-foundation/` es un root Terraform AzureRM separado para DEV: ADLS Gen2, Search Basic, Key Vault, private endpoints DFS/Blob/Search/Vault, RBAC y requisitos de red/DNS existente. No construye landing zone corporativa, VNet/hub, políticas tenant, Graph consent, servicio de embeddings, hosting, monitorización o DR. Confirma suscripción, RG, principals, conectividad privada y coste. Los nombres que terminan en dev son una salvaguarda local, no una frontera de seguridad.

Validación offline (requiere red para proveedores, no credenciales cloud):

```powershell
terraform -chdir=infrastructure/knowledge-foundation init -backend=false -input=false
terraform -chdir=infrastructure/knowledge-foundation validate
```

El operador, fuera de Claude, revisa plan exacto, estado remoto protegido, roles y apply por separado. Los runners privados necesitan resolver DNS y acceder a servicios; los PR hosted no necesitan cloud. La disponibilidad de servicios y el esquema real del provider requieren verificación en el proyecto.

| Activo | Referencia disponible y límites |
|---|---|
| `scripts/graph_source.py` | `GraphSource(token, drive, download_host)` lee Graph v1.0; delta acotado al drive, redirect a host tenant `.sharepoint.com` aprobado sin reenviar Authorization. No certificado contra Graph real; validar permisos/consent, paginación, throttling, carpetas, ACL y borrados. |
| `read_database(connection, after, limit, dialect='sqlite'\|'sqlserver')` | Change-feed fijo parametrizado con secuencia única monótona y tombstones. SQLite probado; SQL Server candidato no ejecutado. Confirmar vista, snapshot, red, read-only y semántica CDC/delete; otros motores requieren adaptador. |
| `scripts/knowledge_landing.py` | PUT raw content-addressed con token Storage externo e `If-None-Match: *`. Conflicto no prueba replay; verificar bytes. ADLS real y checkpoint transaccional pendientes. |
| `apply_changes` | Requiere registros normalizados (source, id, deleted, data bytes, ACL aprobada, filename). Rechaza ACL inválida/ausente, datos no soportados y duplicados en batch normalizado. Estado acotado en memoria; sin publicación atómica durable ni cuarentena individual. |
| Extracción | UTF-8 txt/md y texto XML DOCX. No fidelidad de tablas/imágenes; PDF, Excel, scans y etiquetas requieren parsers revisados. Chunk overlap fijo de referencia. |
| Search | `index_definition` (REST 2024-07-01), `index_documents`, `search_filter`; `query_body`, dimensiones y `attach_embeddings` preparan vector/hybrid y validan vectores. Embedding real debe ser suministrado y revisado. No llamadas LLM automáticas, benchmark semántico ni RAG completo. |

Para Graph, confirma scopes seleccionados y grants con tenant admin y dueño de la fuente; no pases tokens/cursors a Claude ni los registres en logs. Normaliza última ocurrencia de items repetidos; confirma cursores únicamente después de todas las páginas, contenido, ACL y commit downstream. Un batch fallido no debe publicar cursor ni contenido obsoleto. Para SQL, usa conexión autorizada y feed DBA; no aceptes SQL arbitrario. Para Search, valida filtros de autorización en backend, casos de acceso denegado, revocación y relevancia. Los tests locales de payload no prueban runtime vector/semantic real.

**Recorrido propuesto por gates (IDs de historias ilustrativos, no workpack generado automáticamente):**

| Gate | Trabajo del caso Knowledge | Evidencia esperada |
|---|---|---|
| G0 | Una biblioteca y una vista autorizadas, stakeholders, usuarios, gaps de permisos | Fuentes autorizadas y alcance acotado |
| G1 | Requisitos de consulta, ingesta, replay, borrado y revocación, criterios de calidad | Reglas medibles y dueños de aceptación |
| G2 | Tenant, perfil, red privada, storage, contrato de cambios, ACL y query backend | Diseño, límites, riesgos y spike si procede |
| G3 | Historias de conectividad, landing, extracción, indexación y consulta; plan de pruebas y publicación | Dependencias, paths reales, niveles de validación y aprobaciones |
| G4 | Spike tras G0/G1 si autorizado; una biblioteca en DEV, luego feed estructurado, update/delete y ACL | Unit/mocks, publicación autorizada, pruebas físicas, QA independiente, receipts donde proceda |
| G5 | Usuarios permitidos/denegados, revocación, reconciliación, borrado, calidad y recuperación | Aceptación independiente y UAT si aplica |
| G6 | Monitorización, retención, costes, límites de acceso, versión, recuperación/rollback | Release readiness y autorización separada |

Para workloads de datos registrados compatibles usa el broker según §10–11. El CD Search específico no es un workload nuevo del broker; no inventes un alias `search` ni receipts `dev_run` para ese flujo. Conserva evidencia real de CI, deployment y QA separadamente; no sustituyas por ella niveles obligatorios del plan de un incremento DEV. La guía no documenta una integración automática de Search con el esquema del broker: si no puedes satisfacerlo con workloads reales compatibles y el contrato vigente, registra el gap y no cierres G4.

Prompt de ejemplo para una historia real:

> Implementa una historia de lectura de una biblioteca de prueba SharePoint autorizada. Respeta el drive scope de Graph, procesa paginación y tombstones, persiste originales y metadatos, resuelve ACL según reglas aprobadas y valida conteo, hash y replay. Prepara unit/mocks y PR/CI. No utilices datos productivos ni credenciales, no hagas deployment; solicita al operador las pruebas DEV autorizadas. Detente si los permisos son inciertos.

### 17.3 Controlled CD: solo Azure AI Search DEV sintético

Para GitHub o Azure DevOps y cualquiera de los tres perfiles Azure, `controlled` habilita respectivamente `.github/workflows/knowledge-dev.yml` o `azure-pipelines-knowledge-dev.yml`. El flujo es manual, no se dispara por cada PR. No sustituye la publicación nativa de datos. Es una ruta de código con tests de transporte simulado, no una certificación real de cloud.

```mermaid
flowchart TD
  A[Revisión Git seleccionada y ejecución manual] --> B[Build sintético y tests sin credenciales]
  B --> C[Paquete index upload report manifest]
  C --> D[Artefacto exacto y aprobación knowledge-dev]
  D --> E[Job aislado verifica bytes y revisión]
  E --> F[Identidad federada Azure restringida]
  F --> G[Nuevo índice DEV por revisión]
  G --> H[Upload y verificación de documentos y filtros]
  H --> I[Evidencia para revisión independiente]
```

**Configuración humana previa:**

| GitHub Actions | Azure DevOps |
|---|---|
| Environment protegido `knowledge-dev`, rama main restringida y reviewer requerido. Runner self-hosted aislado, red privada. | Pipeline separado de `azure-pipelines-knowledge-dev.yml`, sin trigger automático. Environment `knowledge-dev`, Approvals and checks, branch control y exclusive lock cuando aplique. Pool privado dedicado `knowledge-dev` con Python 3.11/Azure CLI. |
| Identidad federada Entra acotada al repo/environment. Variables de environment `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`, `SEARCH_SERVICE`. | ARM service connection WIF `dea-knowledge-dev-wif`, autorizada solo para este pipeline; variable protegida `SEARCH_SERVICE`. Checks del environment configurados fuera de YAML. |

Comprueba DNS privado, acceso, roles mínimos, costes y clasificación real de DEV. Separa runtime y deployment; no guardes PAT, secretos o tokens en YAML. No concedas service connection a todos los pipelines. No uses runners privilegiados para PR no confiables.

Para inspeccionar un paquete local offline, desde checkout de revisión aprobada y con un directorio nuevo:

```powershell
$sha = git rev-parse HEAD
python -m scripts.knowledge_publish prepare --directory C:\dev\water-search-release --revision $sha
python -m scripts.knowledge_publish validate --directory C:\dev\water-search-release --revision $sha
```

El manifest vincula hashes del índice, upload y report; validate recomputa el payload sintético y rechaza manipulación. El CD transfiere ese paquete exacto a un job aprobado y verifica bytes nuevamente. Para publicación manual equivalente, solo un operador aislado y autorizado puede ejecutar el siguiente comando después de comprobar identidad, servicio DEV, aprobación y coste (sustituye placeholders; **es una escritura real**):

```powershell
python -m scripts.knowledge_publish publish --directory <reviewed-directory> --revision <full-sha> --service <approved-dea-name-dev> --confirm-dev
```

Usa token Azure CLI para Search, crea un índice nuevo por revisión con `If-None-Match: *`, sube documentos, comprueba status individual y visibilidad/filtros. Nunca sobreescribe índice existente ni cambia alias. La indexación puede ser eventualmente consistente. Si hay fallo o discrepancia, detente, conserva índice anterior e inspecciona el nuevo con el operador; no reintentes a ciegas ni borres automáticamente. No dirijas usuarios a un índice sintético. No ingiere SharePoint real, no automatiza UAT/PROD, no resuelve autorización de búsqueda real ni rollback. Para un índice cliente hace falta lifecycle de versión/permisos, QA independiente y aprobación de publicación específicos.

Fuentes técnicas y restricciones detalladas: [Microsoft Data & AI Foundation](microsoft-data-ai-foundation-guide.md) y [Enterprise CI/CD](enterprise-cicd-guide.md).

## 18. Retomar el trabajo mañana

**Pide a Claude:** «Retoma el proyecto y dime qué sigue, consultando el estado persistido.» Los comandos de consulta/prueba que siguen son referencia para Claude; conserva los pasos humanos indicados.

Abre una sesión Code local en el workspace correcto y ejecuta `/dea-start`. Consulta `/kb-status` y `/kb-context` para recuperar conocimiento y conflictos del alcance actual. La persistencia está en el ledger del proyecto, no en la conversación de Claude. El fichero de conocimiento no se comparte automáticamente por Git.

```powershell
git status --short
git branch --show-current
python -m scripts.increment status --id INC-001-customers
python -m scripts.context_plan --increment INC-001-customers --gate G4 --story US-002
```

> Continúa solo INC-001-customers, US-002. Lee status, gates, plan de validación y evidencias vigentes. Revisa rama, cambios pendientes, PR/CI, revisión del build publicado, autorización DEV y última revisión QA. Dime qué está aprobado, qué falta y cuál es el siguiente paso. No inventes aprobaciones ni repitas trabajo aceptado sin motivo.

No dependas de la conversación anterior. Los documentos y código son la memoria del proyecto. El context planner es una recomendación de lectura, no una garantía de aislamiento de contexto. Mantén roadmap y status actualizados. Los resultados privados y protegidos pueden vivir fuera de Git según política; conserva referencias autorizadas. No reinicies intentos ni repitas una submission incierta al cambiar de sesión.

## 19. Si algo falla

**Pide a Claude:** «Diagnostica el fallo y dime la intervención mínima necesaria sin eludir el guard.» Los comandos de consulta/prueba que siguen son referencia para Claude; conserva los pasos humanos indicados.

| Situación | Qué hacer |
|---|---|
| No existe DEV | Sigue con diseño y tests locales; registra blocker de integración, prepara infraestructura aprobada. No declares DEV verificado. |
| G0 vacío no pasa | Completa fuentes, gaps y discovery; no inventes entradas. |
| No se permite prepare | Revisa G0–G3, story ready, dependencias, plan, autorización y hash del ambiente. |
| Plan changed | Revisa los nuevos hashes y solicita autorización/revisión si corresponde. |
| Token o proveedor falla | Operador revisa identidad y logs. No compartas tokens ni reintentes una submission incierta. |
| Job succeeded pero datos incorrectos | Corrige historia y vuelve a probar; QA no acepta por exit code. |
| Review stale | Revisa cambios en los archivos declarados y en los runs; nueva evidencia y revisión. |
| Spark/Terraform ausente | No declares certificación física; instala en entorno aislado o usa plataforma real autorizada. |
| Discovery CLI asignó GitHub por defecto | Humano revisa config/devops.yaml, decide provider y repite review-draft y revisión antes de activar. |
| CI provider pending en ruta directa | Selecciona proveedor aprobado; pending solo Discovery. |
| Inception hash cambió | Revisa config/devops.yaml y documentos incluidos; repite review-draft, revisión humana y check. |
| Azure Repos PR no ejecuta CI | Configura Build validation de main; pr: none es esperado. |
| CI falla o contiene skips | Inspecciona resultados, dependencias, runner y cobertura; corrige y repite sin declarar skips como PASS. |
| Release binding no coincide | No publiques; descarga el artefacto exacto del run y verifica SHA desde el checkout revisado. Investiga diferencias. |
| Bundle reconstruye wheel diferente | Investiga hash y revisión; no declares equivalencia; nueva revisión si procede. |
| Runner privado no alcanza Search/Storage | Operador valida DNS, red, identidad y permisos; no deshabilites controles para desbloquear. |
| Search devuelve resultados inesperados o upload parcial | Detén publicación, verifica estados y eventual consistency; conserva índice anterior; no sobrescribas, no cambies alias. |
| ACL, revocación o cursor incierto | Deniega acceso cuando no se conozcan permisos; no avances cursor ni publiques batch fallido; revisión de fuente y QA. |

## 20. Checklist que debes recordar

### Project Knowledge Base (todos los perfiles)

- [ ] Fuentes y uso con IA autorizados; inbox, ledger e índice privados, nunca force-add.
- [ ] `/kb-ingest`: candidatos con cita literal, líneas, ámbito y fuente; duplicados y conflictos revisados.
- [ ] Decisiones confirmadas por humano; supersesión explícita y trazabilidad conservada.
- [ ] Parche narrativo aprobado con hash, sincronizado por humano; diff y gates afectados revisados y revalidados.
- [ ] Contratos, IaC, código y approvals fuera de sync automático; contexto recuperado por gate/incremento.

### Discovery y activación

- [ ] Factory y Discovery separados; objetivos, fuentes, casos de uso y tecnología revisados.
- [ ] Plataforma y CI/CD seleccionados de forma independiente; infraestructura y delivery acordados.
- [ ] Humano revisó `config/devops.yaml`; validación y hash Inception vigentes.
- [ ] Activación de perfil en el mismo workspace (o ruta directa con alcance y decisiones conocidas).
- [ ] Workpacks existentes identificados; no duplicar incrementos ni sobrescribir cliente RC4.

### Ingeniería y CI/CD

- [ ] Git privado autorizado, exclusiones y baseline revisados; sin secretos ni datos no autorizados.
- [ ] PR policies, CI de perfil o equivalente del cliente, runner y permisos revisados.
- [ ] G0–G3 revisados, DEV preparado desde G2/G3, validation plan aprobado.
- [ ] Identidad, red, compute, fuentes, destinos y coste revisados; autorización DEV acotada y operador separado.
- [ ] Una historia implementada, probada y revisada cada vez, con feature branch, PR y CI.
- [ ] Artefacto y revisión Git verificados; publicación autorizada del workload y deployment_ref real.
- [ ] Prepare/start/observe/verify y QA independiente de datos físicos, schema, reconciliación y replay según plan.
- [ ] Evidence, QA y story-check vigentes antes de continuar con dependencias.

### Aceptación y release

- [ ] Integración y caso de uso completos, G4.
- [ ] Aceptación G5, UAT si aplica, revisión vinculada a versión.
- [ ] G6, release package, rollback y autorización de promoción separada.
- [ ] Identidades UAT/PROD fuera de Claude; operación y recuperación acordadas.
- [ ] Siguiente incremento reutiliza referencias aprobadas, no aprobaciones copiadas.

### Knowledge Foundation, solo si corresponde

- [ ] Requisitos de fuentes Microsoft/DB y búsqueda evaluados; ACL y revocación diseñadas.
- [ ] Laboratorio local y replay inspeccionados; no se confunden con certificación cloud.
- [ ] Infraestructura y red DEV autorizadas; ninguna aplicación Terraform automática.
- [ ] Controlled Search CD opcional: solo datos sintéticos, índice nuevo por revisión, checks e identidad federada.
- [ ] Backend confiable y permisos reales, lifecycle, calidad, borrado/revocación y RAG (si se requiere) tratados como trabajo del proyecto; evidencias reales antes de aceptar.

**Para trabajar bien:** no pidas a Claude desarrollar todo el proyecto de golpe. Dale una historia con criterios claros, prueba en DEV cuanto antes y utiliza los resultados para corregir. CI verifica y construye; el operador publica y ejecuta; QA acepta evidencia; el responsable humano decide gates y promoción. Nunca confundas tests offline, mocks, receipts o hashes con certificación de la plataforma cloud.

## 21. Límites y cambios de esta edición

| Tema | Estado RC9 |
|---|---|
| Inception, G0–G6, workpacks y broker | Se conserva el contrato de RC4/RC3, actualizado en el recorrido. |
| GitHub / Azure DevOps | CI de referencia, elección en Discovery, build y binding; no certificación de servicios remotos. |
| Existing CI/CD | Se conserva el sistema del cliente; equivalencias y controles se diseñan y revisan. |
| Publicación de datos | Operador/CD cliente; no driver universal ni promoción automática UAT/PROD. |
| Knowledge Foundation | Referencias Azure, lab sintético y adaptadores; Graph, ADLS, SQL Server y Search real requieren validación autorizada. |
| Controlled CD | Solo índice Search sintético DEV, tests de transporte simulado; no alias switch ni promoción. |
| Seguridad y QA | IAM/RBAC y evidencia confiable externa imprescindibles; hashes/YAML no autentican personas ni bytes desplegados. |
| Project Knowledge Base RC6 | Ingesta local, candidatos trazables, revisión humana, FTS5, sync Markdown acotado y bloqueo de revalidación; no RAG, conectores vivos o certificación Claude/cloud. |

RC9 conserva Project Bootstrap y las correcciones KB RC6. Consulta el informe RC9 de la factory (`docs/agentic/validation-v1.0.0-rc9.md`). Las decisiones de ejemplo (GitHub/infra existente/manual para Customers, Knowledge Azure Native/ADO y expediente de release) siguen siendo ilustrativas. Consulta el [informe de validación RC6](validation-v1.0.0-rc6.md) para resultados observados; no se han certificado los servicios remotos, Claude Code nativo ni despliegues productivos. Los formatos, roles, skills y controles nuevos se explican a continuación.

## 22. Living Project Knowledge Base — de un transcript a una actualización de arquitectura

### 22.1 Qué añade RC6

```mermaid
flowchart LR
  S[Fuentes autorizadas] --> I[kb-ingest: hash y extracción]
  I --> C[Claude: candidatos con citas]
  C --> K[Ledger privado y conflictos]
  K --> P[Propuesta de cambio]
  P --> H[Revisión humana]
  H --> M[Sync Markdown autorizado]
  M --> R[Revalidación de gates]
  K --> Q[Búsqueda FTS5 y contexto]
  Q --> G[G0-G6 / siguiente incremento]
```

El subsistema es común a Discovery y los cuatro perfiles. Python implementa persistencia, hashes, deduplicación, búsqueda, revisión y parches. Claude Code interpreta semánticamente los textos usando tres agentes de solo lectura: `knowledge-ingestion`, `knowledge-curator` y `knowledge-impact-analyst`. No hay llamadas autónomas al modelo ni a cloud en el CLI. El ledger JSON es privado; las narrativas Markdown aprobadas pueden versionarse si el cliente lo autoriza.

| Skill | Cuándo usarla |
|---|---|
| `/kb-ingest` | Incorporar una reunión, email, chat, archivo o texto manual. |
| `/kb-search` | Localizar hechos y decisiones confirmados con procedencia. |
| `/kb-context` | Recuperar contexto relevante por gate e incremento. |
| `/kb-review` | Preparar paquetes de revisión de registros, conflictos y cambios. |
| `/kb-sync` | Presentar al humano el sync y la revalidación. |
| `/kb-status` | Ver estado, candidatos, conflictos y cambios. |
| `/kb-audit` | Verificar integridad y deriva documental. |
| `/kb-rebuild` | Reconstruir índice SQLite. |
| `/kb-export` | Preparar export privado autorizado; humano ejecuta. |

### 22.2 Laboratorio de ingesta (sin cloud)

En un proyecto generado, crea `knowledge/inbox/workshop.txt` con la línea `The proposed Bronze retention period is 365 days.`. Inicia Claude Code en la raíz y ejecuta `/kb-ingest knowledge/inbox/workshop.txt`. Confirma autorización y clasificación; Claude debe presentar candidatos, conflictos y posibles cambios sin aprobarlos. Si quieres reproducir solo la parte determinista:

```powershell
python -m scripts.project_kb status
python -m scripts.project_kb ingest --file knowledge/inbox/workshop.txt --kind transcript --classification internal --authorized
python -m scripts.project_kb source --id <SRC-ID>
```

Sustituye los placeholders por los IDs reales. Crea `knowledge/inbox/candidates.json` (normalmente lo genera Claude):

```json
[
  {"category":"requirement","key":"bronze.retention","statement":"Bronze retention proposed at 365 days","line_start":1,"line_end":1,"quote":"The proposed Bronze retention period is 365 days.","scopes":["global"]}
]
```

```powershell
python -m scripts.project_kb register --source <SRC-ID> --file knowledge/inbox/candidates.json
python -m scripts.project_kb search --query "bronze retention" --include-candidates
python -m scripts.project_kb status
```

Repetir la ingesta del mismo archivo no duplica la fuente. Repetir el JSON no duplica el registro. Si existe otra afirmación confirmada sobre `bronze.retention`, aparece un posible conflicto. El humano confirma, disputa o rechaza; para reemplazar un confirmado debe indicar cada `--supersedes <OLD-KB-ID>` con el mismo alcance. Las fuentes y citas siguen disponibles.

### 22.3 Revisión y living documentation

Terminal humana independiente, no Claude:

```powershell
python -m scripts.project_kb record-review --id <KB-ID> --decision confirmed --reviewer "Data Architect" --reason "Verified workshop decision"
```

Supongamos que la narrativa `docs/project/foundation/architecture.md` contiene exactamente una vez `Bronze retention: 90 days.`. Claude prepara un archivo `knowledge/inbox/patch.json` con este contenido (si no existe el texto, utiliza el contenido real):

```json
{"rel":"docs/project/foundation/architecture.md","old":"Bronze retention: 90 days.","new":"Bronze retention: 365 days.","reason":"Confirmed retention requirement; review storage cost and downstream impact"}
```

```powershell
python -m scripts.project_kb propose --id <KB-ID> --file knowledge/inbox/patch.json
python -m scripts.project_kb change --id <CHG-ID>
```

El humano revisa el parche, los documentos e incrementos afectados y su hash. Solo entonces:

```powershell
python -m scripts.project_kb change-review --id <CHG-ID> --decision approved --reviewer "Data Architect" --reason "Reviewed exact diff" --hash <REVIEW-SHA256>
python -m scripts.project_kb sync --id <CHG-ID>
```

El sync comprueba el hash y el contenido anterior exacto. Si se ha modificado el target, bloquea sin sobrescribir. La lista de destinos permitidos contiene solo narrativas Markdown existentes de Foundation y determinados documentos de incrementos; no YAML de requisitos, gates, evidencias, autorizaciones, ADRs aprobados, código, IaC ni CI/CD. Para dichos artefactos utiliza change control normal. Revisa el diff, los impactos y los gates previamente aprobados. El humano debe resetear las aprobaciones antiguas afectadas o registrar una revisión posterior válida; el script jamás altera sus registros. Mientras el cambio está aprobado/aplicado pendiente, se bloquean los checks y story acceptance afectados y DEV prepare por su gate check. Finalmente, el humano registra evidencia de la revisión:

```powershell
python -m scripts.project_kb acknowledge --id <CHG-ID> --reviewer "Data Architect" --reason "Impacts reviewed; stale approvals reset" --evidence "Architecture review and gate reset record"
python -m scripts.project_kb audit
```

Después ejecuta los checks G0–G6 normales y solicita las aprobaciones aplicables. `acknowledge` no aprueba un gate ni certifica que los datos sean correctos. Los hashes y campos de revisión son controles locales de integridad, no identidades firmadas.

### 22.4 Contexto y conservación del conocimiento

```powershell
python -m scripts.project_kb search --query "retention bronze"
python -m scripts.project_kb context --gate G2 --increment INC-001-customers --query "retention storage"
python -m scripts.project_kb status
python -m scripts.project_kb rebuild
python -m scripts.project_kb audit
```

`search` utiliza FTS5 sobre los registros y devuelve confirmados por defecto. Añade `--include-candidates` para incluir candidatos y disputas. `context` filtra global + incremento; añade un término de tarea y `--limit` para limitar el contenido. Para Discovery usa `--gate discovery --increment global`. El `context_plan` existente recomienda la consulta sin cargar contenido privado. Los agentes no se ejecutan automáticamente cada vez que cambia un archivo.

### 22.5 Formatos, seguridad y próximos pasos

TXT/MD/CSV/JSON/YAML/VTT/SRT/LOG y EML de texto se procesan con Python estándar. PDF textual, DOCX, XLSX y PPTX requieren los parsers opcionales documentados (`pip install -e ".[knowledge]"` en implementación; en Discovery instala los paquetes por separado según la guía técnica). No hay OCR, interpretación de diagramas como imágenes, MSG nativo, audio, vídeo ni adjuntos de emails. Exporta previamente texto autorizado. Los conectores MCP vivos, ingestas programadas, permisos documentales multiusuario y embeddings quedan fuera de esta edición. El subsistema permite fuentes exportadas manualmente; la integración Cloud Engineering/MCP no amplía los permisos de despliegue RC5.

Mantén `knowledge/inbox`, `knowledge/private` y `knowledge/.index` fuera de Git. La extracción local no implica inferencia local de Claude. Autoriza el tratamiento de datos, usa aislamiento OS/ACL, revisa los secretos y gestiona retención y backups según el cliente. La detección de secretos y el hook son heurísticos; no son sandbox ni DLP. El ledger de Discovery solo se transfiere con la revisión de Inception; los proyectos RC5 existentes requieren una migración independiente revisada, no sobrescritura.

Más detalle, contratos y ejemplos: [Project Knowledge Guide RC6](project-knowledge-guide.md).

## 24. Evolución del Accelerator durante el delivery (RC9.1)

Para una mejora específica usa `/dea-create-agent` o `/dea-create-skill`, revisa la propuesta del hijo y registra la extensión `local-` con `scripts.instance extension` (preview/hash, terminal humana). Para adaptar el texto de un agente/skill común existente en esta instancia usa `scripts.instance maintenance --proposal <json>` con aprobación humana; no cambia frontmatter, seguridad ni scripts. Para una mejora del producto usa `/dea-contribute` y un checkout oficial separado. Cada instancia adopta opcionalmente una distribución nueva con `scripts.instance update --release <nueva-ruta>`; `/dea-version` y `/dea-diff` leen pin y drift. Reconciliar overrides antes de actualizar, backup, revalidación humana de gates y DEV, reiniciar en la misma raíz. No se sobrescribe conocimiento ni se modifica automáticamente código de negocio. Ver [Self-Contained Instance Guide](self-contained-instance-guide.md) y [Shared Workspace Guide](shared-workspace-guide.md). No migración automática RC8 → instancia ni plugin.


### Actualización incremental RC9 → RC9.1 (humano)

Si tienes RC9 oficial, usa el paquete `data-engineering-accelerator-RC9.1-update.zip` fuera de tu instancia. Cierra las sesiones y conserva un backup completo privado. Desde PowerShell (ajusta ambas rutas):

```powershell
$update = 'C:\dev\updates\data-engineering-accelerator-RC9.1-update\update.ps1'
$target = 'C:\dev\miproyecto\data-engineering-accelerator'
& $update -Target $target -Preview
& $update -Target $target
```

Confirma `APLICAR` después del preview. El instalador reconstruye un candidato verificado, utiliza el motor de update RC9 para instancias vinculadas, guarda un backup incremental hermano y ejecuta el doctor. No necesitas otro ZIP completo, Git o Claude. `-Verify` comprueba la instalación; `-Rollback -Backup '<ruta-real>'` permite volver a RC9 si los archivos afectados no han cambiado, tras confirmar `RESTAURAR`. Si detecta drift, overrides locales, revisión anterior pendiente o una transacción interrumpida, se detiene: no fuerces ni edites los locks. Consulta README del paquete. En proyectos activos debes revisar impacto y evidencias antes de continuar; no se aprueba ningún Gate. Reabre la misma raíz y pide «Retoma el proyecto y dime dónde estamos». Las actualizaciones futuras requieren una distribución o delta compatible; este paquete es específico RC9→RC9.1.
