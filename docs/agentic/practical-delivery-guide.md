# Guía práctica de desarrollo — v1.0-RC5

## RC9.1 — Trabajar conversando con Claude

El flujo principal es lenguaje natural. Abre la misma raíz de la instancia y explica tu objetivo; Claude consulta el estado, elige agentes/skills y ejecuta los scripts permitidos mediante el runner del proyecto. Los bloques CLI son referencias técnicas, salvo los pasos señalados como humanos (aprobación, activación, sincronización, registro, actualización, publicación y DEV autorizado). No los memorices ni los ejecutes rutinariamente. Consulta [Conversational Playbook](conversational-playbook.md). Si el guard bloquea una acción, no lo eludas.

**Ejemplo de prompt:** «Guíame por la siguiente historia del incremento real y revisa sus dependencias y pruebas».


> **RC9 instance mode:** client paths and project CLI examples below are relative to the internal project. Keep the outer Code workspace open; use `python -m scripts.instance run scripts.<module> ...` from Claude (tests: `python -m scripts.instance run pytest ...`). Human-only actions, setup and Git use an independent human terminal; no Git required to bootstrap. External generation and release verification examples are legacy/synthetic standalone routes, not the RC9 default. See [Self-Contained Instance Guide](self-contained-instance-guide.md).

## De cero a un proyecto Data Engineering con Claude Code y pruebas continuas en DEV

Esta guía incorpora Project Inception y Global Discovery antes de la implementación. Está pensada para seguirla mientras trabajas, no para memorizar el framework. El manual anterior se conserva en `docs/agentic/history/` dentro de la factory; las referencias técnicas y guías de plataforma siguen disponibles. **No necesitas terminar la solución para usar DEV.** Trabajaremos por historias y por casos de uso. La RC4 conserva los controles RC3 y adaptadores de ejecución; la certificación de los servicios cloud todavía requiere un ambiente real autorizado.

## 1. Qué hace cada parte

- Factory: plantilla que genera un espacio neutral de Discovery o un repositorio de implementación con perfil seleccionado.
- Proyecto: repositorio de trabajo independiente. Git conserva código y especificaciones.
- Claude Code: ayuda a analizar, diseñar, programar, probar y corregir. No decide aprobaciones humanas ni recibe credenciales cloud.
- Incremento: parte funcional que podemos terminar y entregar de punta a punta. Por ejemplo Customer Analytics.
- Historia: unidad de trabajo pequeña, por ejemplo cargar Customers en Bronze.
- Gate: revisión humana de una etapa. Un validador PASS comprueba requisitos estructurales y evidencias declaradas, no aprueba por sí mismo.
- DEV: plataforma real de desarrollo, disponible durante G4. El operador autorizado publica los artefactos revisados y ejecuta los workloads. QA verifica los datos físicos. LOCAL sirve para comprobar código y lógica sin depender de cloud.

```mermaid
flowchart TD
  S[Proyecto nuevo: sin plataforma ni incrementos] --> D0[Discovery global y casos de uso]
  D0 --> T[Revisión humana y activación de perfil]
  T --> F[Foundation: arquitectura y seguridad compartidas]
  F --> A[G0-G3: un incremento]
  A --> R[DEV listo y autorizado]
  R --> B[G4: implementar historia]
  B --> C[Tests locales o DEV]
  C --> D[Operador publica y ejecuta en DEV]
  D --> E[QA inspecciona datos reales]
  E -->|error| B
  E -->|correcto| H[Revisar historia y siguiente dependencia]
  H -->|otra historia| B
  H -->|incremento completo| I[G5: aceptación y UAT si aplica]
  I --> J[G6: release readiness]
  J --> K[Promoción con autorización separada]
```


> **Novedad RC5:** puedes usar el Project Setup Wizard en inglés para inicializar el proyecto y elegir GitHub Actions, Azure DevOps, CI/CD existente o decisión pendiente en Discovery. Antes de activar, el responsable debe seleccionar el proveedor y revisar `config/devops.yaml`. Sigue los capítulos 21–22 para configurar CI/CD temprano y utilizar la referencia Microsoft Data & AI Foundation. Los capítulos de Customer Analytics siguen siendo un ejercicio educativo, no requisitos del cliente.

## 2. Preparar tu equipo

En Windows necesitarás Git, VS Code, Python 3.11 y Claude Code. Python 3.11–3.14 es el rango declarado de la factory; para los laboratorios físicos mantenemos Python 3.11, Java 17 y las versiones Spark/Delta de cada perfil. No hace falta Java ni Spark para inicializar o ejecutar el motor SQLite. Instala Claude Code siguiendo su documentación oficial. Comprueba `git --version`, `python --version`, `claude --version`. No uses una sesión con credenciales productivas. En macOS/Linux adapta la activación del venv a `source .venv/bin/activate` y las rutas.

Descomprime RC5 en una carpeta nueva, sin sobrescribir RC4. Abre PowerShell:

```powershell
cd C:\dev\data-engineering-accelerator
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install "PyYAML>=6,<7"
python -m scripts.profile validate
```

Si la validación falla, corrige el problema antes de generar proyectos. Para comprobar toda la factory puedes instalar `python -m pip install -e ".[verification]"` y ejecutar `python -m pytest -ra`. Un skip no equivale a un test pasado. No necesitas la matriz completa para cada historia.

Antes de continuar, abre el Wizard con `.\.venv\Scripts\python.exe -m scripts.project_wizard` desde la factory. Puedes completar la inicialización sin memorizar comandos. En Discovery elige `Not decided yet` si la tecnología o DevOps no están decididos. Consulta el capítulo 21 antes de revisar/activar.

## 3. Arrancar un cliente nuevo cuando todavía no sabemos qué construir

Imagina que hoy tienes tu primera reunión con un cliente: quiere mejorar sus análisis, pero no sabes cuáles son las fuentes, la plataforma, los casos de uso ni la arquitectura. **No crees todavía `INC-001-customers`.** Ese nombre es un ejemplo de aprendizaje, no una regla del framework. Tampoco selecciones Databricks por defecto. RC5 permite comenzar en modo Discovery neutral.

### 3.1 Crear el espacio de Discovery

Desde la **factory** (no desde un proyecto generado):

```powershell
python -m scripts.init_project --discovery --name client-analytics --project-type greenfield --delivery-mode standard --cicd-provider pending --destination C:\dev\client-discovery
cd C:\dev\client-discovery
code .
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install "PyYAML>=6,<7"
python -m scripts.profile validate
python -m scripts.inception status
python -m scripts.context_plan --global-discovery
python -m scripts.claude_preflight
```

Sustituye `client-analytics` por el nombre interno del proyecto, no por una descripción de una solución que todavía no existe. Puedes utilizar `python -m scripts.init_project` sin argumentos para el asistente interactivo y seleccionar **Technology not decided yet**. `--project-type` distingue `greenfield` (desde cero), `evolution` (evolución existente), `migration` y `assessment-only` (solo assessment). Estas categorías orientan el análisis; no automatizan migraciones. `standard` es un punto de partida; Lightweight combina revisiones y Enterprise añade requisitos. No necesitas Java, Spark ni Terraform en este espacio.

Qué esperar: `workspace: discovery`, `profile: null`, `increments: 0`. Hay 25 skills comunes, 8 agentes e instrucciones, pero no hay notebooks, infraestructura ni proveedor activo. `scripts.profile run build` no está disponible todavía. `scripts.increment create` se rechaza por diseño.

### 3.2 Depositar los documentos iniciales

En el proyecto Discovery, guarda material autorizado (no copies credenciales, secretos, datos sensibles o documentos cuyo uso con IA no esté aprobado):

```text
client-discovery/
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

### 3.3 Abrir Claude Code por primera vez

En el espacio Discovery, ejecuta `claude` después del preflight. Este es el prompt inicial correcto, **sin un ID de incremento**:

> Actúa como Lead Data Architect y coordinador. Estamos iniciando un proyecto desde cero y aún no hemos decidido los casos de uso, incrementos ni tecnología. Lee CLAUDE.md, el plan de contexto global y únicamente documentos autorizados de discovery. Utiliza discovery-assessment, Business Analyst, Data Architect, Security Reviewer y las skills pertinentes. Identifica objetivos, stakeholders, fuentes, estado actual, restricciones, riesgos, preguntas y posibles casos de uso. Separa hechos con localizadores, supuestos y propuestas. Completa foundation/inception.yaml, discovery.md, architecture.md, security.md, roadmap.md y project-status.md (todos bajo docs/project donde corresponda). Propón preguntas para el cliente y no inventes respuestas. No implementes, no crees incrementos, no apruebes decisiones. Detente para mi revisión.

Claude propone. Tú revisas. Si hay dudas, realiza más reuniones y agrega sus notas autorizadas. Repite el análisis hasta disponer de una primera entrega con sentido. No hace falta resolver todo el roadmap de doce meses para empezar.

### 3.4 Identificar casos de uso y seleccionar tecnología

Consulta `python -m scripts.inception options` para ver qué activos y capacidades de referencia tiene cada perfil (no significa que sean adecuados para el cliente ni certificados). Completa las tres narrativas de foundation, aunque la respuesta honesta sea que todavía no se conoce algo.

Un caso de uso es una necesidad de negocio (por ejemplo, conocer clientes válidos por país). Un incremento es una entrega funcional acotada (Customer Analytics). Una historia es una unidad de desarrollo comprobable (cargar Customers en Bronze). No los confundas. Pide a Claude:

> Con los hechos confirmados, propón casos de uso con ID UC, objetivo, responsable, fuentes, prioridad y justificación. Evalúa las alternativas tecnológicas considerando la plataforma existente, capacidad, coste, seguridad, skills, requisitos y operación. Separa una recomendación de una decisión aprobada. Propón un primer incremento vertical con resultado medible, historias futuras y dependencias, sin crear el workpack todavía. Actualiza el catálogo y el roadmap. Detente para revisión.

En el ejemplo de aprendizaje una propuesta podría ser esta. **Es el formato real del YAML de RC4, no una aprobación real.** El usuario revisa las declaraciones de fuente y la evaluación, las opciones no constituyen una validación de licencias, capacidad o conectividad. En un proyecto nuevo Claude debe completar las referencias desde tus propias fuentes.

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

### 3.5 Revisar el Discovery con el responsable

Desde el espacio Discovery:

```powershell
python -m scripts.inception status
python -m scripts.inception review-draft
```

El segundo comando comprueba las referencias, archivos, decisiones, prioridades, dependencias y gaps. Si falla, corrige el análisis; no relajes el validador. Si pasa, devuelve `snapshot_sha256`. El hash identifica los bytes de los documentos revisados, el proyecto y modo de entrega. No certifica que las decisiones sean correctas. Revisa con el cliente o responsable el alcance, el primer incremento, la plataforma, seguridad y el roadmap. Solo el humano, después de aceptar esa propuesta, completa `docs/project/foundation/inception-review.yaml`:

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

Antes de generar `review-draft`, revisa también `config/devops.yaml` (capítulo 21); para implementación, CI/CD no puede quedar pending. Si modificas los documentos incluidos o esta configuración, la revisión queda obsoleta. Vuelve a obtener el hash y solicita revisión. Esto no es G0: es la revisión global, no aprueba ninguno de los siete gates de los incrementos. Un assessment-only puede terminar aquí con sus recomendaciones, incluso si la tecnología no está soportada; no se activa para desarrollo.

## 4. Activar la tecnología y preparar el primer incremento

La plataforma ya fue propuesta y revisada. RC5 crea un nuevo repositorio de implementación del mismo proyecto lógico; preserva la carpeta Discovery original. **No tienes que copiar manualmente los documentos ni volver a iniciar el análisis.** Ejecuta desde la factory original en una terminal humana (no desde Claude):

```powershell
cd C:\dev\data-engineering-accelerator
.\.venv\Scripts\Activate.ps1
python -m scripts.activate_profile --source C:\dev\client-discovery --destination C:\dev\client-analytics --dry-run
python -m scripts.activate_profile --source C:\dev\client-discovery --destination C:\dev\client-analytics
```

El primer comando no escribe nada; revisa perfil, hash y lista de incrementos. El segundo crea la carpeta nueva, agrega únicamente las skills, scripts, notebooks e infraestructura del perfil elegido, copia los documentos revisados byte por byte y prepara los workpacks de los incrementos propuestos, todavía **en borrador**. No copia `.git`, entorno virtual, credenciales, scripts arbitrarios ni aprueba gates. Conserva Discovery como referencia privada de la revisión original; trabaja a partir de ahora en implementación. No hay merge automático posterior entre los dos espacios. La activación no hace un despliegue. Si ya existe el destino, no lo sobreescribe.

```powershell
cd C:\dev\client-analytics
code .
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install "PyYAML>=6,<7" "pytest>=8,<9"
python -m scripts.profile validate
python -m scripts.profile run validate-metadata
python -m scripts.profile run build
python -m scripts.increment list
python -m scripts.claude_preflight
```

Para el laboratorio físico local instala dependencias con `scripts/setup.ps1` y prepara Java 17 cuando corresponda. En Windows, usa una sesión de terminal que tenga la venv correcta. Los checks offline no prueban conectividad real. Si falta DEV, sigue refinando diseño y registra el bloqueo.

### 4.1 ¿Y si ya conozco la plataforma y el alcance?

Se mantiene la ruta directa de RC3. Por ejemplo, si el cliente ya utiliza Databricks y ha definido Customer Analytics:

```powershell
python -m scripts.init_project --name customer-lab --cloud azure --platform databricks --delivery-mode standard --cicd-provider github --destination C:\dev\customer-lab
```

Después entra en la carpeta generada y prepara su entorno Python como se indicó arriba. En ese caso agrega documentos autorizados, revisa alcance y crea explícitamente el incremento **solo después de que se haya identificado**:

```powershell
python -m scripts.increment create --id INC-001-customers --title "Customer Analytics"
```

En la ruta neutral **no repitas create** para los incrementos ya creados al activar. Utiliza `scripts.increment list` para saber cuáles existen. Otros perfiles directos: `aws/glue`, `azure/fabric`, `azure/native`. No edites a mano el selector.

## 5. Comenzar G0 del incremento real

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

> Trabaja en INC-001-customers, G1. Deriva requisitos, reglas de negocio y casos de uso a partir del Discovery aprobado. Incluye criterios medibles para Bronze, Silver, Gold y replay. Genera los YAML del incremento, usando artifact-catalog.md. Presenta dudas y detente para mi aprobación.

Revisa `requirements.yaml`, `rules.yaml`, `use-cases.yaml`. Por ejemplo, FR-001 preservar los datos en Bronze, FR-002 normalizar clientes, FR-003 calcular conteos, NFR de replay. IDs y criterios definitivos deben corresponder a tus fuentes. Si llegaste por activación, conserva en use-cases.yaml exactamente los IDs globales vinculados en increment.yaml; refina las condiciones y vincula historias/tests. Los casos de uso aprobados requieren `approved_by` y `approved_at` reales; tú decides sus estados. No permitas que Claude se autoapruebe. Ejecuta `python -m scripts.increment check --id INC-001-customers --gate G1`; revisa y aprueba G1.

## 8. G2 — Diseñar y comprobar factibilidad

> Trabaja en G2 de INC-001-customers. Diseña los datasets, schemas, mappings, pipelines, contratos y tests. Usa el perfil Databricks. Identifica los requisitos de Unity Catalog, compute, acceso y permisos. Propón un technical spike si falta verificar conectividad. No despliegues ni ejecutes cloud. Registra las decisiones comunes que debamos revisar y detente para aprobación.

Revisa datasets, mappings, pipelines, test-cases, capacidades y arquitectura. Usa `python -m scripts.capabilities --requirements docs/project/increments/INC-001-customers/capabilities.yaml`. Si el cliente dispone de DEV, pide acceso temprano; si no, un workstream de infraestructura aprobado puede prepararlo en paralelo. Después de G0/G1, un operador puede ejecutar un workload de conectividad previamente autorizado con `--level spike` sin `--story`, antes de G2. Este spike no constituye aceptación de una historia. Consulta el contrato `incremental-dev-guide.md` para registrarlo. No esperes a G6. Ejecuta el check G2 y registra la decisión humana.

## 9. G3 — Planificar un pequeño incremento

> Organiza únicamente INC-001-customers en historias pequeñas: US-001 Bronze, US-002 Silver y US-003 Gold e integración. Identifica dependencias, tests, paths autorizados y criterios de aceptación. Propón un validation-plan para DEV con unit, dev-story, dev-pipeline y dev-use-case; no lo apruebes tú. Documenta qué hace falta para preparar DEV y quién lo verifica.

El orden es Bronze → Silver → Gold. Cada historia tiene su propio conjunto de tests. No necesitas diseñar todavía todos los productos y pedidos del proyecto. El humano revisa `validation-plan.yaml` (ejemplo exacto en `incremental-dev-guide.md`), decide si UAT es obligatoria, identifica rutas de todos los archivos de ingeniería que deben quedar vinculados a la evidencia y añade reviewer/fecha. Para un incremento DEV se requieren los cuatro niveles de prueba en el conjunto de historias; una historia puede tener solo los aplicables. `target: local` sirve para un ejercicio local, no para certificar cloud. Las historias deben estar ready según los requisitos aprobados. Ejecuta check G3 y aprueba humanamente.

## 10. DEV readiness: antes de ejecutar la primera historia

No necesitas repetir toda la infraestructura local. Necesitas un DEV autorizado, por ejemplo Databricks workspace, compute, Unity Catalog, storage/volume, identidad, permisos de fuente y destino, y límites de coste. El operador revisa `docs/project/foundation/environments.yaml`, registra las seis referencias de readiness y vincula cada alias a un job concreto. UAT y PROD permanecen sin configurar si no existen. Usa el ejemplo de configuración y las claves de cada plataforma en `incremental-dev-guide.md`.

El operador ejecuta `python -m scripts.dev_run environment-hash` y registra el hash en `dev-authorization.yaml`, junto con reviewer, fechas de vigencia, número máximo de intentos y alias/historia/nivel permitido. Las autorizaciones son independientes de los gates. Un cambio de ambiente invalida la autorización. No utilices tokens o datos sensibles en esos YAML. El perfil seleccionado no demuestra que la identidad ni los recursos pertenezcan a DEV; el administrador debe confirmarlo.

## 11. G4 — Tu primera historia real: Customers Bronze

> Trabaja solo en INC-001-customers, US-001. Lee los requisitos, contratos y mappings aprobados. Revisa la implementación de referencia RC3 para Bronze; adapta únicamente los archivos autorizados si el alcance lo exige. Ejecuta tests unitarios aplicables; no declares pasados los omitidos. Prepara build y plan de ejecución DEV. No implementes Silver todavía, no apruebes y no uses credenciales. Espera los resultados del operador y QA para corregir y repetir.

Los archivos de referencia Databricks son `src/platform_runtime/dev_bronze_story.py`, `notebooks/platform/dev_customers_bronze.py` y el notebook independiente `notebooks/platform/dev_customers_bronze_qa.py`. El primero mantiene la lógica, el segundo ejecuta, el tercero inspecciona datos físicos. Son ejemplos sintéticos acotados, no un componente productivo. El candidato conserva seis registros y añade `_batch_id`, `_source_file`, `_ingested_at`. Para la repetición usa el mismo lote y timestamp; no duplica filas lógicamente, aunque puede crear otro commit Delta.

### 11.1 Preparar el job en DEV

El operador (no Claude) provisiona o utiliza un catálogo dedicado `dea_<project>_dev`, schemas `landing` y `bronze` y volumen `landing.input`, con compute autorizado. Deposita una copia congelada de los seis registros sintéticos en `/Volumes/<catalog>/landing/input/customers.csv`. No utiliza fuentes de producción. Prepara `python -m scripts.profile run build`, revisa e instala el wheel generado en el compute del job. Importa el notebook source Python como notebook Databricks y crea un job de una tarea con ese notebook; configure defaults `catalog`, `batch_id`, `ingested_at` (ISO con zona), `confirm_synthetic=yes`. El destino es `<catalog>.bronze.rc3_bronze_customers`; usa un catálogo de prueba dedicado y asegúrate de que el destino no contiene datos ajenos. El notebook QA se ejecuta por separado con identidad de lectura. Registra el job ID real y la versión de despliegue revisada en environments.yaml antes de renovar el grant. No reutilices job IDs de otro ambiente. No hay publicación automática en RC3.

### 11.2 Preparar, ejecutar y observar

Desde el proyecto, sin credenciales, obtén el plan offline. Sustituye `reviewed-commit-or-release-id` por la referencia verdadera de la versión desplegada:

```powershell
$p = python -m scripts.dev_run prepare --increment INC-001-customers --workload customers-bronze --level dev-story --story US-001 --revision-ref reviewed-commit-or-release-id | ConvertFrom-Json
$p | ConvertTo-Json -Depth 10
```

Si hay error, detente. Revisa todos los campos (incluyendo hashes, source, target y job). Un operador usa el mismo código y configuración revisados en sesión aislada, con token de corta vida obtenido por el procedimiento corporativo. No pegues tokens en Claude ni en el repositorio. Revisa el plan allí y confirma su hash:

```powershell
python -m scripts.dev_run start --increment INC-001-customers --workload customers-bronze --level dev-story --story US-001 --revision-ref reviewed-commit-or-release-id --attempt RUN-001-bronze --confirm $p.confirmation_sha256
```

Se registra el intento y run ID. Después del intervalo indicado, consulta desde el operador:

```powershell
python -m scripts.dev_run observe --increment INC-001-customers --attempt RUN-001-bronze
python -m scripts.dev_run verify --increment INC-001-customers --attempt RUN-001-bronze
```

`observe` realiza una consulta; repetir después de un intervalo razonable si sigue running. Si aparece submission-unknown, revisa el proveedor antes de reintentar: podría haberse lanzado el job. No hay reintento automático. `succeeded` significa que el proveedor informó éxito, no que los datos estén correctos. El operador obtiene logs autorizados desde el proveedor y entrega extractos sanitizados a Claude. No hay lectura automática de logs o consultas arbitrarias.

### 11.3 Validar de verdad la tabla Bronze

Un QA independiente ejecuta el notebook `dev_customers_bronze_qa.py` con los mismos parámetros sobre la fuente congelada y el destino autorizado. Comprueba seis filas, esquema, multiset exacto de datos, campos de auditoría y digest lógico. Para replay, repite el candidato con nuevo `RUN-...` pero mismo batch/timestamp, ejecuta QA otra vez y compara digests. Esto prueba igualdad lógica del ejemplo, no ausencia de commits Delta. También puedes comprobar en SQL, sustituyendo el catálogo real:

```sql
SELECT COUNT(*) FROM dea_customer_lab_dev.bronze.rc3_bronze_customers;
```

Esperas 6. No es suficiente por sí solo: QA comprueba valores y multiplicidad. Si falla, entrega a Claude el error sanitizado, corrige solo la historia, repite tests, vuelve a publicar la revisión y ejecuta con un nuevo intento. Repite hasta que los criterios se cumplan. No avances por suposición.

### 11.4 Cerrar US-001

El QA guarda reporte revisado bajo `docs/project/increments/INC-001-customers/qa/`, con evidencia de run y replay, y prepara registro de revisión:

```powershell
python -m scripts.increment review-draft --id INC-001-customers --story US-001 --level dev-story --artifact docs/project/increments/INC-001-customers/qa/bronze-qa.json --attempt RUN-002-bronze
```

Utiliza el intento final realmente observado y un archivo existente. El borrador no aprueba. El humano revisa el contenido, añade resultado, reviewer, fecha, entorno y checks en `qa-reviews.yaml`. Registra evidencia por cada TC en `evidence.yaml`; para el unit test utiliza review-draft `--level unit` con su propio reporte y sin attempt. Consulta el contrato para los campos exactos. Marca `status: done` de la historia después de la revisión. Ejecuta:

```powershell
python -m scripts.increment story-check --id INC-001-customers --story US-001
```

Debe pasar con evidencias válidas y vigentes. Si cambia un archivo declarado o hay otro intento, la revisión anterior puede quedar obsoleta. No cierres G4 todavía.

## 12. US-002 — Customers Silver

> Implementa solo US-002. Lee Bronze previamente validada. Aplica las reglas aprobadas de normalización, email, país, clave y deduplicación. Produce Silver y Quarantine. Ejecuta los tests y prepara el job DEV de esta historia. No avances a Gold hasta revisar los registros reales y los motivos de rechazo.

Claude reutiliza las skills y la lógica de referencia existente; debe generar los nuevos artefactos según tus contratos. El operador registra el workload, renueva el grant si cambió el ambiente, publica, ejecuta y observa. QA compara los tres clientes válidos y tres rechazados esperados para este ejemplo. Verifica los IDs y razones, no solo el total. Registra evidencia y revisiones como en US-001. Si se cambia Bronze, revisa las dependencias afectadas. No se suministra en RC3 un job nuevo por cada historia Silver/Gold: debes construirlos durante el ejercicio o adaptar los activos anteriores.

## 13. US-003 — Gold y pruebas de integración

> Implementa US-003 usando Silver aceptada. Calcula conteos por país. Prepara las pruebas de historia, integración Bronze→Silver→Gold y caso de uso completo. Ejecuta tests y solicita al operador las ejecuciones DEV acordadas. Contrasta los datos reales con los criterios aprobados y presenta errores para corrección.

Para el fixture se esperan ES=2 y UY=1. El plan puede tener alias de job para historia, otro para pipeline y otro para caso de uso; los niveles `dev-story`, `dev-pipeline`, `dev-use-case` tienen sus propios receipts y QA. En cada ejecución verifica no mezclar datos de otra prueba. Repite el flujo completo y valida replay. Cuando todas las historias estén done y revisadas, ejecuta `python -m scripts.increment check --id INC-001-customers --gate G4`. Revisa y registra G4. No era necesario esperar hasta este punto para trabajar en DEV.

## 14. G5 — Aceptación del incremento

> Revisa INC-001-customers G5. Verifica la trazabilidad FR→BR→DS/MAP/PL→US→TC→EV, los registros físicos, los resultados funcionales y las revisiones independientes. Identifica cualquier evidencia obsoleta. No apruebes tú.

Si el plan requiere UAT, el operador realiza promoción autorizada fuera del broker, el negocio y QA revisan el incremento y se registra `uat-review.yaml` (contrato técnico). Si no es necesario por el alcance sintético, la decisión y motivo deben estar explícitos en el plan. Ejecuta check G5 y aprueba humanamente solo si corresponde. Una historia lista no equivale a aceptación de todo el incremento.

## 15. G6 — Preparar el release, no desplegar automáticamente

> Trabaja en G6 de INC-001-customers. Prepara release notes, artefactos revisados, plan de despliegue y rollback, monitorización, permisos, evidencias de DEV/UAT, riesgos y dependencias. Separa lo que funciona de lo pendiente. No hagas un deploy ni apruebes el gate.

Ejecuta `python -m scripts.increment check --id INC-001-customers --gate G6`. La decisión de promoción es separada. No uses `dev_run` para UAT/PROD. Utiliza el procedimiento autorizado del cliente y las guías de plataforma. Git y CI deben versionar los artefactos; no publicar fuentes privadas, tokens, logs sensibles o aprobaciones sin permiso. Los workflows incluidos verifican localmente y están preparados para runtime; RC5 incluye CI para dos proveedores y CD optativo del índice Search sintético; el deployment de pipelines cloud sigue mediado por operador.

## 16. Iniciar otro incremento sin empezar de cero

```powershell
python -m scripts.increment create --id INC-002-products --title "Product Analytics" --depends-on INC-001-customers
# En un proyecto activado, añade --use-case con el ID global revisado (p.ej. UC-002).
python -m scripts.increment list
python -m scripts.context_plan --increment INC-002-products --gate G0
```

El comando anterior es para la ruta directa; en la neutral usa un UC ya identificado y revisado, y no crees de nuevo incrementos existentes. El catálogo global activado conserva el hash original: RC4 no automatiza cambios de catálogo ni una segunda activación. La dependencia aquí es ilustrativa; si Products no depende de Customers, omítela. Se puede analizar otro incremento en paralelo, pero G3+ requiere upstream G5 vigente para dependencias declaradas. Reutiliza decisiones comunes y contratos aprobados mediante referencias. No copies automáticamente las aprobaciones. Cada incremento tiene sus propios G0–G6. El framework no coordina conflictos entre editores ni despliegues concurrentes: asigna dueños de rutas y recursos y controla los jobs.

## 17. Laboratorio adicional sin cloud ni Spark

Desde un proyecto generado, ejecuta el motor local SQLite con el manifest Retail. Sirve para entender incremental, SCD1/SCD2, upsert, watermark y replay; no reemplaza DEV.

```powershell
1..3 | ForEach-Object {
  python -m scripts.run_incremental --manifest pipelines/examples/retail-incremental.yaml --batch "data/samples/incremental/batch-$_.json" --state data/local/retail-rc3.sqlite
  if ($LASTEXITCODE -ne 0) { throw 'Batch failed' }
}
python -m scripts.inspect_incremental --state data/local/retail-rc3.sqlite --include-rows
python -m scripts.run_incremental --manifest pipelines/examples/retail-incremental.yaml --batch data/samples/incremental/batch-3.json --state data/local/retail-rc3.sqlite
```

Usa un estado nuevo para comenzar de cero (no borres otros datos). Espera tres pedidos, 42,50 euros, watermark 3, replay sin cambio lógico. El motor local no proporciona CDC o transacciones distribuidas; el adaptador Delta previo de Databricks necesita runtime real. No confundir desarrollo incremental (entregar por historias) con cargas incrementales (procesar cambios de datos).

## 18. Retomar el trabajo mañana

```powershell
python -m scripts.increment status --id INC-001-customers
python -m scripts.context_plan --increment INC-001-customers --gate G4 --story US-002
```

> Continúa solo INC-001-customers, US-002. Lee status, gates, plan de validación y evidencias vigentes. Dime qué está aprobado, qué falta y cuál es el siguiente paso. No inventes aprobaciones ni repitas trabajo aceptado sin motivo.

No dependas de la conversación anterior. Los documentos y código son la memoria del proyecto. El context planner es una recomendación de lectura, no una garantía de aislamiento de contexto. Mantén roadmap y status actualizados.

## 19. Si algo falla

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

## 20. Checklist que debes recordar

- [ ] Factory y Discovery separados; objetivos, fuentes, casos de uso y tecnología revisados.
- [ ] Activación de perfil en un nuevo repositorio (o ruta directa si ya conocemos tecnología y alcance).
- [ ] Incremento creado y documentos de negocio identificados.
- [ ] G0–G3 revisados, DEV preparado desde G2/G3.
- [ ] Autorización DEV acotada y operador separado.
- [ ] Una historia implementada, probada y revisada cada vez.
- [ ] Datos físicos verificados antes de continuar con dependencias.
- [ ] Integración y caso de uso completos, G4.
- [ ] Aceptación G5, UAT si aplica.
- [ ] G6 y promoción separada.

**Para trabajar bien:** no pidas a Claude desarrollar todo el proyecto de golpe. Dale una historia con criterios claros, prueba en DEV cuanto antes y utiliza los resultados para corregir. La RC5 no ha sido certificada contra servicios cloud reales; los controles implementados y su evidencia local se detallan en el informe de validación.


## 21. CI/CD desde el primer incremento — GitHub o Azure DevOps

CI significa comprobar automáticamente lo que cambias. CD significa preparar y publicar una versión revisada en un ambiente. Ninguno de los dos sustituye las pruebas de datos o la autorización humana. No esperes a G6 para configurarlos: durante Discovery elige la herramienta del cliente, durante G2/G3 diseña los ambientes y permisos, y en G4 utiliza CI y DEV cada vez que implementes una historia.

### 21.1 Elegir el proveedor y utilizar el Wizard

Desde la carpeta del accelerator, inicia el Wizard (interfaz inglesa). Si ya tienes venv preparado:

```powershell
.\.venv\Scripts\python.exe -m scripts.project_wizard
```

También puedes usar `.\Start_Project_Wizard.cmd` (PowerShell) o `./start_project_wizard.sh` (macOS/Linux). No abras `project-wizard.html` directamente: necesita el servidor Python local para crear archivos. Completa el formulario: Start with Global Discovery / Technology already selected / Activate a reviewed Discovery. En DevOps configuration elige **GitHub + GitHub Actions**, **Azure Repos + Azure Pipelines**, **Existing customer CI/CD**, o **Not decided yet** en Discovery. Elige Terraform / Customer-managed infrastructure / Not decided yet y la estrategia de entrega. Revisa el preview y confirma. No se crea un remoto ni se accede a Azure. Los templates de infraestructura se conservan como referencia aunque el cliente ya disponga de recursos.

Si todavía no conoces el sistema DevOps, selecciona pending. Antes de revisar y activar Discovery, el responsable actualiza `config/devops.yaml` (no el agente) al acuerdo real:

```yaml
schema_version: 1
provider: azure-devops  # o github, existing
infrastructure: terraform  # o existing, pending
delivery: controlled  # o manual, existing
environments: [dev, uat, prod]
```

`python -m scripts.devops show` permite comprobar lo que has elegido. El hash de Discovery incluye ese archivo; si cambias la decisión, vuelve a generar el snapshot y solicita revisión. La activación incorpora los workflows seleccionados, no ambos. Si no pasas `--cicd-provider` en comandos antiguos, el default de compatibilidad es GitHub. No implica una decisión de arquitectura. Para inicialización directa especifica `--cicd-provider azure-devops` o `--cicd-provider github` en el comando del perfil. RC5 no migra automáticamente repositorios RC4 existentes; prepara una referencia temporal y aplica cambios mediante Git revisado.

### 21.2 Crear el repositorio del cliente

Antes de desarrollar código, confirma que tienes autorización para usar Claude, almacenar documentos y publicar código. Crea un repositorio privado vacío en la organización del cliente (GitHub o Azure Repos), no en el repositorio público del accelerator. Desde el proyecto generado, si no existe `.git`, `git init -b main`. Inspecciona `git status --ignored`. Añade explícitamente los archivos aprobados: código, scripts, metadata, notebooks, IaC, `.claude`, configuración no secreta, tests y workflows seleccionados. No subas inputs originales, workpacks privados, credenciales, estado Terraform ni datos de pruebas reales. Revisa `git diff --cached` antes del commit. Configura el remoto privado y publica mediante un operador autorizado.

### 21.3 Ruta GitHub Actions

El proyecto generado contiene `.github/workflows/ci.yml`. Configura PR obligatorios, revisión independiente, checks requeridos por nombre real, prohibición de force push y eliminación de `main`, y permisos mínimos de Actions. Abre un PR desde una rama `feature/INC-...-US-...`. GitHub Actions ejecutará los checks al PR y push a main. En Actions revisa logs, tests y artefacto `engineering-build`. Si falla, corrige el código, haz otro commit y repite. No desactives tests para avanzar.

### 21.4 Ruta Azure DevOps

El proyecto generado contiene `azure-pipelines.yml`, no workflows GitHub activos. En Azure DevOps → Pipelines → New pipeline selecciona Azure Repos Git, el repo y Existing Azure Pipelines YAML file. Elige `azure-pipelines.yml`. En Repos → Branches → main → Branch policies, configura Build validation obligatorio con esa pipeline y revisores. Azure Repos necesita esta política: `pr: none` en YAML no habilita por sí solo las pruebas en PR. Ejecuta un primer run y revisa `engineering-build` en Artifacts. Los runners Linux x64 necesitan Python 3.11, Java 17 y acceso a paquetes; Terraform se descarga con checksum fijo de HashiCorp cuando procede. Si la empresa exige agentes privados/mirror, adapta los pasos bajo revisión. No introduzcas identidad cloud en la pipeline de PR.

### 21.5 Qué valida CI y qué recibes

Ambos proveedores ejecutan las validaciones del perfil, metadata, tests, notebooks, build y Terraform init/validate cuando corresponde, incluyendo el root opcional de Knowledge Foundation cuando has elegido Terraform. Se comprueba un conjunto limitado de patrones de secretos y pins de acciones. El artefacto de CI queda vinculado al commit mediante `dist/release-binding.json`. No es una firma ni un sello de producción. Descarga el artefacto del run correcto; verifica en la revisión revisada:

```powershell
$sha = git rev-parse HEAD
python -m scripts.delivery_artifact verify --directory C:\dev\downloaded-build --revision $sha
```

La ruta `downloaded-build` debe contener los archivos de `dist` y `release-binding.json`. No reconstruyas o sustituyas archivos después de aprobarlos. Si tu cliente tiene CI/CD existente (`existing`), incorpora estas validaciones y artifact binding a su proceso aprobado; RC5 no genera YAML de pipeline en ese modo. El CI de la factory es independiente. Las pipelines remotas de RC5 no se han ejecutado aún.

### 21.6 Continuous Delivery según perfil

| Plataforma | Cómo publicar en DEV | Qué falta configurar |
|---|---|---|
| AWS Glue | GitHub conserva el workflow manual de Terraform; ADO: operador usa plan revisado y artefactos | backend, federación OIDC, revisión exacta de plan, permisos; PROD apply bloqueado |
| Azure Databricks | Operador valida/deploy Bundle a DEV, usando variables de catálogo, compute e identidad | CLI, target y binding reales; comparar wheel con el CI; sin CD genérico automatizado |
| Fabric | Render Lakehouse → notebooks → pipeline con IDs reales; operador envía REST | permisos, capacidad, LRO y ciclo update/rollback; alternativamente Git/Deployment Pipelines del cliente |
| Azure Native | Render REST notebooks Synapse, linked service y pipeline ADF; operador revisa PUT, publica y comprueba | ARM/REST, identidades, conectividad, versiones, rollback y validación de los artefactos |
| Azure Knowledge Search (opcional) | Workflow manual de CD en GitHub o ADO crea un nuevo índice DEV sintético a partir de artefacto revisado | ambiente protegido, Entra federation, runner privado, Search DEV, autorización |

No automatices apply Terraform desde Claude. Para un cambio real de infra diseña plan separado, revisión del plan exacto y apply bajo identidad restringida, estado remoto protegido y locks. El workflow AWS histórico no garantiza revisión posterior a plan, por eso no habilites apply sin reforzar ese proceso. Para la aplicación, registra commit y hash, destino, run ID, versión efectiva, pruebas y rollback. CI verde no significa que el workload desplegado esté ejecutando ese commit.

### 21.7 Configurar CD para la referencia de Search

Si la estrategia es `controlled` y el perfil es Azure, existe un flujo optativo manual para el laboratorio de búsqueda. No publica datos reales ni ejecuta pipelines de ingesta; crea un índice nuevo por revisión (DEV). En GitHub: `.github/workflows/knowledge-dev.yml`; crea Environment `knowledge-dev` con reviewers y branch `main`, configura federación Entra y variables `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`, `SEARCH_SERVICE`. Restringe runner `self-hosted, linux, knowledge-dev` al flujo protegido y red privada. En ADO crea pipeline desde `azure-pipelines-knowledge-dev.yml`, pool `knowledge-dev`, ambiente con Approvals and checks y service connection WIF `dea-knowledge-dev-wif`, solo para ese pipeline. Define `SEARCH_SERVICE` como variable protegida. Ambas rutas necesitan autorización de ejecución, acceso privado y roles mínimos Search Service Contributor + Search Index Data Contributor en servicio DEV específico. No uses claves ni tokens en YAML. El pipeline prepara el índice y valida artefactos en build sin credenciales; el job de publicación aprobado revalida el hash y publica con identidad federada. Si falla, no cambia alias; inspecciona el nuevo índice y conserva el anterior. No reintentes a ciegas. G5/G6 y promoción UAT/PROD siguen siendo decisiones separadas.

## 22. Ejemplo complementario: Water Technology Data & AI Foundation

Este caso hipotético se parece a un proyecto donde el cliente quiere mapear sus datos de SharePoint y una base de datos, crear un almacenamiento seguro y añadir búsqueda por IA. No asumas Databricks: la arquitectura depende de los servicios Microsoft existentes, licencias, datos, permisos y volumen. Podría ser Azure Native, Fabric, Databricks, o una solución más pequeña utilizando servicios administrados. El módulo Knowledge Foundation se exporta como referencia opcional para los tres perfiles Azure.

### 22.1 Discovery y diseño

Preguntas para el cliente: ¿qué sites de SharePoint, qué tipos de archivo y quién los puede leer? ¿Qué base de datos (motor, versión, tabla/vista, acceso de red), cómo se detectan cambios y borrados? ¿Qué busca el usuario y quién tiene derecho a ver los resultados? ¿Se requiere búsqueda clásica, semántica/vectorial o RAG? ¿Qué tenant, suscripción, identidad, landing zone, entornos, coste y política de IA? ¿Usa GitHub o Azure DevOps? No inventes respuestas. Pide a Claude que registre objetivos, casos de uso, riesgos y gaps, y proponga una arquitectura solo después de revisar los datos. Mantén documentos privados y utiliza fuentes sintéticas para probar.

### 22.2 Desarrollar una primera historia vertical

Empieza con un documento de prueba autorizado. Obtén alcance de Graph y conexión aprobada, lee el contenido, guarda bytes originales y metadata en Landing, extrae texto, crea chunks, asigna ACL verificadas, crea el índice de búsqueda y valida que un usuario autorizado encuentra el documento y otro no. Solo después amplía a una tabla o vista de la base de datos. En G2 puedes hacer Technical Spikes de conectividad; en G4 desarrolla historia a historia y prueba en DEV. No confíes en que la identidad de ingestión tiene los mismos permisos que el usuario final.

### 22.3 Laboratorio local real

Desde cualquier proyecto Azure RC5 (no AWS, ni Discovery), sin cuenta cloud y sin Spark:

```powershell
python -m pip install "pytest>=8,<9"
python -m pytest -q tests/unit/test_knowledge_foundation.py
python -m scripts.knowledge_foundation --destination C:\dev\water-knowledge-lab
```

El laboratorio crea un archivo sintético, una base SQLite física, documentos indexables y un reporte. Reproduce una revocación y un borrado; el watermark de base de datos avanza de 2 a 3, los chunks de 3 a 2. El grupo A pasa de dos coincidencias a cero; B pasa de una a dos. Replay conserva el payload. Abre `report.json`, `state.json`, `documents.json` y consulta la base. No se conecta a SharePoint ni Azure Search. El objetivo es aprender el contrato, no certificar permisos reales.

### 22.4 Conectores y seguridad

`graph_source.py` ofrece lectura Graph delta y descarga en host tenant aprobado. `knowledge_landing.py` prepara escritura de blobs inmutables por hash; `read_database` incluye SQLite y patrón SQL Server DB-API; `knowledge_foundation.py` extrae TXT/MD/DOCX, genera chunks y filtros ACL, permite preparar esquema vectorial/híbrido con embeddings suministrados por un proveedor autorizado. El procesamiento de PDF/Excel, permisos efectivos de SharePoint/Entra (incluyendo grupos, invitados y sharing links), persistencia duradera de cursores, throttling, conectividad real, embedding service y la app segura de búsqueda necesitan desarrollo y validación específicos del cliente. El índice por sí mismo no implementa autenticación del usuario: un backend de confianza debe verificar identidad y aplicar filtro, sin acceso directo no autorizado. No expongas resultados tras revocación conocida. No hay RAG certificado.

### 22.5 Infraestructura y entrega

Si el cliente no dispone de recursos, revisa `infrastructure/knowledge-foundation/`: root Terraform DEV separado con ADLS, Search, Key Vault, private endpoints y RBAC, presupone RG, subnet, DNS e identidades existentes. No es una Landing Zone empresarial completa. Revisa costes y permisos y valida proveedores antes de plan. Si el cliente ya dispone de ellos, no dupliques infraestructura. Usa el CI/CD del capítulo 21 para validar la referencia y el flujo de Search sintético; para la solución real publica únicamente código y configuraciones revisadas, valida fuentes y datos físicos en DEV, añade QA de relevancia, seguridad, revocación, replay y recuperación. Completa G5/G6 según el plan, nunca avances a PROD sin aceptación y aprobación separadas.

Para más detalle: `docs/agentic/enterprise-cicd-guide.md` y `docs/agentic/microsoft-data-ai-foundation-guide.md` (en inglés). En cualquier plataforma, el helper opcional `python -m scripts.drawio_reference --manifest pipelines/examples/retail-incremental.yaml --destination C:\dev\retail-dag.drawio` genera un diagrama editable del DAG de referencia; abre en Draw.io y revisa visualmente. No es un motor general de HLD ni un render validado.
