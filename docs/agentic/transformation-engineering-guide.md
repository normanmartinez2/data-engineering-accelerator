# Data Engineering con el accelerator v0.5 — manual práctico

## RC9.1 — Trabajar conversando con Claude

El flujo principal es lenguaje natural. Abre la misma raíz de la instancia y explica tu objetivo; Claude consulta el estado, elige agentes/skills y ejecuta los scripts permitidos mediante el runner del proyecto. Los bloques CLI son referencias técnicas, salvo los pasos señalados como humanos (aprobación, activación, sincronización, registro, actualización, publicación y DEV autorizado). No los memorices ni los ejecutes rutinariamente. Consulta [Conversational Playbook](conversational-playbook.md). Si el guard bloquea una acción, no lo eludas.

**Ejemplo de prompt:** «Diseña la transformación de esta historia con el grano, reglas y criterios de aceptación confirmados».


Complemento de la [guía de entrega punta a punta](end-to-end-delivery-guide.md). La v0.3 conserva íntegramente la implementación del demo original y añade una forma repetible de diseñar, programar y validar nuevas transformaciones. No es un motor autónomo ni una certificación de producción.

## 1. Preparar el entorno

En PowerShell, en la única raíz del repositorio:

```powershell
cd C:\dev\<project-name>
py -3.11 --version
java -version
.\scripts\setup.ps1
.\.venv\Scripts\Activate.ps1
python -c "import pyspark; print(pyspark.__version__)"
```

Python 3.11, Java 17, PySpark 3.5.4. `setup.ps1` instala los extras test, spark y notebook. Para profiling Parquet opcional: `python -m pip install -e ".[parquet]"`. No instalar software ni modificar políticas del equipo sin autorización. Selecciona el kernel `.venv` en VS Code; el kernel `python3` de ejecución automatizada debe corresponder al entorno. El setup, test y notebooks no necesitan cloud. Usa un runtime local compatible; el contenedor Glue solo existe en el perfil AWS.

## 2. Del alcance a un caso de uso

En G0 registra originales autorizados y gaps. Tras aprobación humana de G0, en G1 extrae FR/NFR y BR, agrúpalos con `create-use-case`. Ejemplo: UC-001 publica el número de clientes válidos por país. Crea `docs/project/use-cases.yaml` con IDs de requisitos, reglas, owner, valor y criterios. Mantén `status: draft`; cuando negocio apruebe, una persona registra `approved_by`, `approved_at` con zona horaria y `status: approved`. G1 necesita cobertura de todos los FR/NFR aprobados. En G2 completa DS/PL y TC, y en G3 historias. No apruebes manualmente con datos de ejemplo. Usa el workpack `docs/agentic/examples/synthetic-uc001` para aprendizaje: tiene casos, requisitos, reglas, contratos, mappings y TC en borrador, sin aprobaciones ni evidencia fabricada.

```powershell
python -m scripts.init_agentic --project docs/project
python -m scripts.increment check --id <INC-ID> --gate G1
python -m scripts.validate_agentic --project docs/agentic/examples/synthetic-uc001
```

El G1 de un proyecto vacío debe fallar. El ejemplo puede pasar estructura pero no readiness G1. Un workpack v0.2 existente sin use-cases.yaml continúa con los checks anteriores y una advertencia; para migrar, revisa el alcance, inicializa la plantilla que falta sin sobrescribir y reabre gates según autorización. No inventes aprobaciones.

## 3. Explorar y perfilar

```powershell
python -m scripts.profile_data data/samples/customers.csv --key customer_id --limit 10000 --output logs/customers-profile.json
```

El CLI devuelve una muestra acotada, filas, columnas, nulos, blancos, duplicados, cardinalidad y familias observadas; no copia valores de registros. CSV malformado se rechaza; JSON array tiene límite de 16 MiB, JSONL permite lectura acotada, Parquet usa batches y requiere pyarrow. `profile_rows` admite predicados aprobados y schema esperado por familias. `numeric_summary` requiere explícita autorización sobre atributos no sensibles. `profile_spark` usa una agregación distribuida con cardinalidad aproximada; no colecta registros. Reporta sesgo y límites y abre gaps, sin convertir inferencias en reglas. Ejemplo: un código de país con dos letras no demuestra que sea ISO válido. Las cifras de ejemplo pertenecen solo al fixture sintético.

## 4. Notebooks

Abre `notebooks/examples/uc001_customer_analytics.ipynb` en VS Code y ejecuta en `.venv`. Este notebook utiliza `profile_file`, `profile_spark`, `transform_customers`, `execute_sql` y `validate_customer_frames`, no duplica la lógica. Para crear una nueva copia sin sobreescribir:

```powershell
python -m scripts.build_notebooks --output notebooks/local/my-customer-lab.ipynb
```

Edita la copia para adaptar la fuente, contrato, columnas y propósito. `notebooks/templates/exploration.ipynb` es una plantilla de partida sintética. Para ejecutar el ejemplo distribuido (sin cloud):

```powershell
python -m scripts.execute_notebook --output logs/uc001-executed.ipynb
```

Guarda resultados en logs ignorados y revisa PII antes de compartir. En datos grandes usa Spark distribuido en entorno autorizado; una Glue Interactive Session requiere configuración y aprobación externa de cuenta, IAM, red y costes. No viene activada por defecto. Un notebook validado por nbformat no necesariamente ejecutó las celdas.

## 5. Diseñar la transformación

Durante G2 acuerda input/output, grain, tipo y nulabilidad, claves, precedencia, formatos, tolerancia y cuarentena. Por ejemplo, BR-001 trim ID y rechazar vacío, BR-002 normalizar email, BR-003 país de dos letras, BR-004 timestamp UTC, BR-005 conservar último válido y cuarentena duplicados, BR-006 agrupar por país. La especificación del demo no cambia, incluye precedencia ID → timestamp → país → email. Prueba independiente de QA: C001 conserva el email más reciente, los tres rechazos son `duplicate`, `invalid_email`, `missing_customer_id`, resultado 6=3+3, ES=2/UY=1. Añade casos con empates, timestamps malformados y null. Ningún ejemplo está aprobado para un cliente real. A G3 pasa únicamente con DS/MAP/PL/TC y UC vinculados.

## 6. Implementar código productivo en G4

Ejemplo de prompt:

```text
Implement only approved US-<id> for UC-<id>. Read its FR/BR/DS/MAP/PL/TC
records and approved G0–G3. Use create-pyspark-transformation and/or
create-sql-transformation, preserving explicit mappings and business logic.
QA independently uses validate-transformation; then use the selected profile runtime skill for
runtime integration. No cloud write, no new architecture, no self-approval.
```

`src/datalake/customers.py` contiene la implementación original. `src/datalake/transformations/customer_analytics.py` reusa `silver_customers` en vez de escribir dos veces el mismo algoritmo. Para una transformación nueva, crea una función pura que reciba DataFrames y devuelva DataFrames; pon lógica de entrada/salida en los adaptadores. Ejemplo mínimo propuesto (no implica nueva regla aprobada):

```python
from pyspark.sql import DataFrame, functions as F

def normalize_email(df: DataFrame) -> DataFrame:
    return df.withColumn("email", F.lower(F.trim(F.col("email"))))
```

En production code aplica el mapping completo: manejo de nulos, errores de conversión, precisión, timezones, dedup determinista, cardinalidad y reconciliación. Para joins especifica si unmatched se conserva, rechaza o enriquece; no deduzcas la semántica. Evita collect/toPandas en datos grandes. Valida la estrategia incremental sólo cuando esté aprobada (el baseline es snapshot serializado).

## 7. Spark SQL

Ejemplo entregado: `src/sql/gold/customer_counts.sql`, un SELECT estático que agrupa clientes Silver por país. `python -m scripts.build_sql_bundle` genera `src/datalake/sql_bundle.py`, y `python -m scripts.build_sql_bundle --check` verifica sincronización. En el mismo SparkSession que contiene `clean`:

```python
from datalake.sql_executor import execute_sql
result = execute_sql(spark, "gold/customer_counts.sql", {"customers": clean})
```

El executor registra vistas temporales, no interpola valores externos y rechaza colisiones de nombres. Usa sólo consultas estáticas revisadas; no es un sandbox de SQL. El build regenera el bundle y lo incluye con las librerías en el artefacto seleccionado (`datalake.zip` para AWS y `application.zip` de fuentes para starters). Integra explícitamente el executor en el runtime autorizado y prueba equivalencia y empaquetado. No se aprovisiona un workflow cloud por ejecutar UC-001.

## 8. QA, reconciliación y prueba local

```powershell
$env:REQUIRE_SPARK = '1'
$env:SPARK_LOCAL_IP = '127.0.0.1'
python -m pytest -ra
python -m scripts.profile run run-local
python -m scripts.run_uc001
```

En AWS `profile run run-local` ejecuta el pipeline original con Parquet; en los starters ejecuta el demo común en memoria; `run_uc001` prueba el flujo lógico independiente, usando transformación compartida y SQL, sin persistir outputs cloud. La validación comprueba 6 input, 3 clean, 3 rejected, Gold esperado, unicidad y atributos básicos. Los tests independientes verifican reglas y ganadores. `compare_schema` comprueba nombres, tipos y nulabilidad en orden. `reconcile_snapshot` es específica del modelo de filas de clientes; no aplicar ciegamente a joins o agregaciones. Crea TC de negocio antes del código, registra resultados reales y referencias en EV, y vuelve a correr regresión. `REQUIRE_SPARK=1` convierte ausencia de Spark/skips en fallo de la validación; ningún gate se aprueba automáticamente.

## 9. Optimización

Usa `optimize-spark-job` si el caso lo requiere, después de la corrección funcional. Examina `df.explain("formatted")`, joins, skew, shuffles, particiones, AQE, predicados, UDFs y pequeños ficheros. Para medir localmente:

```python
from datalake.benchmark import benchmark
stats = benchmark(lambda: result.count(), warmups=1, runs=3)
```

Una acción debe materializar el trabajo de interés; `count()` puede omitir columnas, así que para comparar transformaciones completas elige una acción apropiada y deja constancia. Registra input, commit, entorno y caché. No extrapoles duración o costes a un runtime gestionado. El informe sintético incluido marca las hipótesis **unmeasured**. Worker sizing, formato, particionamiento o semántica requieren revisión humana.

## 10. Packaging, CI y deploy

```powershell
python -m scripts.profile run validate-metadata
python -m scripts.profile run build
python -m scripts.build_sql_bundle --check
```

AWS genera los tres artefactos originales; Azure Native y Fabric generan ZIP de fuentes y notebooks, Databricks wheel y Bundle. Los ZIP de fuentes no son artefactos de despliegue autónomos. CI ejecuta pruebas comunes, perfil, UC-001, notebook y build; en AWS añade Terraform sin backend. En Azure Native valida AzureRM/ADF/Synapse y prepara solicitudes REST; Fabric valida Lakehouse, notebooks y pipeline; Databricks valida Terraform/UC y Bundles. No hay despliegue de starters ni certificación remota. Define artefactos de aplicación, infraestructura y promoción según perfil, revisa plan exacto y autorización humana; no cambies reglas de negocio al cambiar runtime.

## 11. Invocaciones para Claude Code

| Actividad | Claude Code | Resultado |
|---|---|---|
| G1 use case | `/create-use-case` | UC draft, links, criterios |
| G2 profiling | `/data-profiling` | métricas y gaps |
| G2 notebook | `/create-exploration-notebook` | notebook opcional |
| G4 PySpark | `/create-pyspark-transformation` | funciones y pruebas |
| G4 SQL | `/create-sql-transformation` | SQL, bundle y tests |
| G4/G5 QA | `/validate-transformation` | evidencia real |
| G4/G5 rendimiento | `/optimize-spark-job` | recomendaciones/medición |

Abre la raíz, inicia sesión nueva y comprueba la detección de skills. Si no se reconoce una, pide lectura explícita del SKILL.md canónico. La configuración de ambas herramientas no ha sido probada en sus runtimes. Usa `CLAUDE.md`/`CLAUDE.md` como contexto y conserva cada gate humano. La documentación y código de esta versión están juntos en un solo repositorio.

## Selección tecnológica v0.5
Inicializa un proyecto con cloud y plataforma explícitos antes de ejecutar acciones de perfil. El profiling y las transformaciones comunes no dependen de la plataforma. En G4 consulta las candidatas con `python -m scripts.profile skills --gate G4`; usa únicamente el adaptador seleccionado. AWS dispone del ejemplo Glue; Azure Native incluye Terraform, Delta notebooks y pipeline ADF de referencia; Fabric incluye notebooks Delta y pipeline de referencia. Databricks incluye código de referencia Delta, IaC y Bundle. `profile run build` genera paquetes locales, no autoriza el despliegue. Completa la implementación, artefactos de runtime y validación real en historias aprobadas.


Fabric v0.8: OneLake Delta, notebooks Spark y Data Factory, solicitudes REST offline DEV/UAT. Consultar el README del perfil y la guía Fabric en el proyecto seleccionado. Sin certificación cloud.
