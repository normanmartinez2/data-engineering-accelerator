# Guía práctica de desarrollo — v1.0-RC3

## De cero a un proyecto Data Engineering con Claude Code y pruebas continuas en DEV

Esta guía reemplaza el recorrido operativo de RC2. Está pensada para seguirla mientras trabajas, no para memorizar el framework. El manual anterior se conserva en `docs/agentic/history/` dentro de la factory; las referencias técnicas y guías de plataforma siguen disponibles. **No necesitas terminar la solución para usar DEV.** Trabajaremos por historias y por casos de uso. La RC3 incluye controles y adaptadores de ejecución; la certificación de los servicios cloud todavía requiere un ambiente real autorizado.

## 1. Qué hace cada parte

- Factory: plantilla que genera un repositorio nuevo con el perfil seleccionado.
- Proyecto: repositorio de trabajo independiente. Git conserva código y especificaciones.
- Claude Code: ayuda a analizar, diseñar, programar, probar y corregir. No decide aprobaciones humanas ni recibe credenciales cloud.
- Incremento: parte funcional que podemos terminar y entregar de punta a punta. Por ejemplo Customer Analytics.
- Historia: unidad de trabajo pequeña, por ejemplo cargar Customers en Bronze.
- Gate: revisión humana de una etapa. Un validador PASS comprueba requisitos estructurales y evidencias declaradas, no aprueba por sí mismo.
- DEV: plataforma real de desarrollo, disponible durante G4. El operador autorizado publica los artefactos revisados y ejecuta los workloads. QA verifica los datos físicos. LOCAL sirve para comprobar código y lógica sin depender de cloud.

```mermaid
flowchart TD
  F[Foundation: arquitectura y seguridad compartidas] --> A[G0-G3: un incremento]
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

## 2. Preparar tu equipo

En Windows necesitarás Git, VS Code, Python 3.11 y Claude Code. Python 3.11–3.13 es el rango declarado de la factory; para los laboratorios físicos mantenemos Python 3.11, Java 17 y las versiones Spark/Delta de cada perfil. No hace falta Java ni Spark para inicializar o ejecutar el motor SQLite. Instala Claude Code siguiendo su documentación oficial. Comprueba `git --version`, `python --version`, `claude --version`. No uses una sesión con credenciales productivas. En macOS/Linux adapta la activación del venv a `source .venv/bin/activate` y las rutas.

Descomprime RC3 en una carpeta nueva, sin sobrescribir RC2. Abre PowerShell:

```powershell
cd C:\dev\data-engineering-accelerator
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install "PyYAML>=6,<7"
python -m scripts.profile validate
```

Si la validación falla, corrige el problema antes de generar proyectos. Para comprobar toda la factory puedes instalar `python -m pip install -e ".[verification]"` y ejecutar `python -m pytest -ra`. Un skip no equivale a un test pasado. No necesitas la matriz completa para cada historia.

## 3. Crear el primer proyecto

Usaremos Azure Databricks de ejemplo, Standard. AWS Glue, Fabric y Azure Native utilizan la misma metodología, con su propio runtime.

```powershell
python -m scripts.init_project --name customer-lab --cloud azure --platform databricks --delivery-mode standard --destination C:\dev\customer-lab
cd C:\dev\customer-lab
code .
```

Para otras plataformas cambia `--cloud`/`--platform`: `aws/glue`, `azure/fabric`, `azure/native`. No cambies el selector en un proyecto ya creado. Lightweight reduce ceremonia, Standard es habitual y Enterprise añade controles. Los siete gates se mantienen. En el proyecto crea un entorno virtual propio (no reutilices el de la factory):

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install "PyYAML>=6,<7" "pytest>=8,<9"
python -m scripts.profile validate
python -m scripts.profile run validate-metadata
python -m scripts.profile run build
python -m scripts.claude_preflight
```

Para ejecutar Spark local, usa el setup del perfil (`.\scripts\setup.ps1`) y comprueba Java 17. El preflight prueba el hook sintéticamente; no certifica el runtime nativo de Claude. Si faltan dependencias físicas, registra el bloqueo; no inventes un PASS.

## 4. Crear un incremento (no todo el proyecto)

```powershell
python -m scripts.increment create --id INC-001-customers --title "Customer Analytics"
python -m scripts.increment list
python -m scripts.increment status --id INC-001-customers
```

Verás `docs/project/foundation/` para las decisiones compartidas, `project-status.md`, `roadmap.md` y `increments/INC-001-customers/` para este trabajo. Dentro hay archivos YAML vacíos de requisitos, reglas, datasets, historias, tests, evidencias y gates. También `validation-plan.yaml`, `dev-authorization.yaml`, `qa-reviews.yaml`, `uat-review.yaml`. Los YAML antiguos de la raíz de `docs/project/` se conservan por compatibilidad, pero **no son el lugar donde apruebas los gates RC3**.

En `docs/discovery/inputs/` crea un documento de alcance sintético autorizado con esta idea: leer el fixture `data/samples/customers.csv` de seis registros, conservar los seis en Bronze con auditoría, normalizar y validar en Silver, entregar conteo por país en Gold. Silver debe conservar tres válidos y separar tres rechazados; Gold ES=2, UY=1. Escribe que no hay datos reales de cliente ni producción. Decide con Claude los criterios de replay, esquema, claves y errores. El notebook Bronze RC3 es una prueba de referencia de esta primera historia, no todo el proyecto.

## 5. Iniciar Claude y trabajar con G0

Desde el proyecto, `claude` después del preflight. Puedes pegar:

> Actúa como Lead Data Architect y coordinador. Trabaja únicamente en INC-001-customers, G0. Lee CLAUDE.md, los documentos autorizados de discovery y el contexto del incremento. Usa la skill discovery-assessment y los agentes pertinentes. Prepara fuentes, gaps, assessment y status. Separa hechos de dudas. No inventes datos, no implementes y no apruebes gates. Detente para mi revisión.

Consulta tú mismo:

```powershell
python -m scripts.context_plan --increment INC-001-customers --gate G0
python -m scripts.increment check --id INC-001-customers --gate G0
```

El G0 vacío inicialmente falla por diseño. Claude debe registrar fuentes reales con sus localizadores y dudas. Revisa sus propuestas, aclara gaps bloqueantes y repite. Cuando el check esté listo, registra tu decisión. No copies aprobaciones ficticias del ejemplo.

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

Revisa `requirements.yaml`, `rules.yaml`, `use-cases.yaml`. Por ejemplo, FR-001 preservar los datos en Bronze, FR-002 normalizar clientes, FR-003 calcular conteos, NFR de replay. IDs y criterios definitivos deben corresponder a tus fuentes. Los casos de uso aprobados requieren `approved_by` y `approved_at` reales; tú decides sus estados. No permitas que Claude se autoapruebe. Ejecuta `python -m scripts.increment check --id INC-001-customers --gate G1`; revisa y aprueba G1.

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

Ejecuta `python -m scripts.increment check --id INC-001-customers --gate G6`. La decisión de promoción es separada. No uses `dev_run` para UAT/PROD. Utiliza el procedimiento autorizado del cliente y las guías de plataforma. Git y CI deben versionar los artefactos; no publicar fuentes privadas, tokens, logs sensibles o aprobaciones sin permiso. Los workflows incluidos verifican localmente y están preparados para runtime; RC3 no automatiza cloud deployment en CI.

## 16. Iniciar otro incremento sin empezar de cero

```powershell
python -m scripts.increment create --id INC-002-products --title "Product Analytics" --depends-on INC-001-customers
python -m scripts.increment list
python -m scripts.context_plan --increment INC-002-products --gate G0
```

La dependencia aquí es ilustrativa; si Products no depende de Customers, omítela. Se puede analizar otro incremento en paralelo, pero G3+ requiere upstream G5 vigente para dependencias declaradas. Reutiliza decisiones comunes y contratos aprobados mediante referencias. No copies automáticamente las aprobaciones. Cada incremento tiene sus propios G0–G6. El framework no coordina conflictos entre editores ni despliegues concurrentes: asigna dueños de rutas y recursos y controla los jobs.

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

- [ ] Factory y proyecto separados, perfil elegido.
- [ ] Incremento creado y documentos de negocio identificados.
- [ ] G0–G3 revisados, DEV preparado desde G2/G3.
- [ ] Autorización DEV acotada y operador separado.
- [ ] Una historia implementada, probada y revisada cada vez.
- [ ] Datos físicos verificados antes de continuar con dependencias.
- [ ] Integración y caso de uso completos, G4.
- [ ] Aceptación G5, UAT si aplica.
- [ ] G6 y promoción separada.

**Para trabajar bien:** no pidas a Claude desarrollar todo el proyecto de golpe. Dale una historia con criterios claros, prueba en DEV cuanto antes y utiliza los resultados para corregir. La RC3 no ha sido certificada contra servicios cloud reales; los controles implementados y su evidencia local se detallan en el informe de validación.
