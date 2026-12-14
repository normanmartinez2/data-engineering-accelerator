> RC4: if the platform or use cases are unknown, start with `scripts.init_project --discovery`, assess and review a global snapshot, then activate a supported profile into a new implementation repository. See `project-inception-guide.md`. The direct selected-profile workflow below remains for known platform/scope.

## RC9.1 — Trabajar conversando con Claude

El flujo principal es lenguaje natural. Abre la misma raíz de la instancia y explica tu objetivo; Claude consulta el estado, elige agentes/skills y ejecuta los scripts permitidos mediante el runner del proyecto. Los bloques CLI son referencias técnicas, salvo los pasos señalados como humanos (aprobación, activación, sincronización, registro, actualización, publicación y DEV autorizado). No los memorices ni los ejecutes rutinariamente. Consulta [Conversational Playbook](conversational-playbook.md). Si el guard bloquea una acción, no lo eludas.

**Ejemplo de prompt:** «Consulta el perfil activo y sus capacidades de referencia; compara con las restricciones del cliente».


> **RC9 instance mode:** client paths and project CLI examples below are relative to the internal project. Keep the outer Code workspace open; use `python -m scripts.instance run scripts.<module> ...` from Claude (tests: `python -m scripts.instance run pytest ...`). Human-only actions, setup and Git use an independent human terminal; no Git required to bootstrap. External generation and release verification examples are legacy/synthetic standalone routes, not the RC9 default. See [Self-Contained Instance Guide](self-contained-instance-guide.md).

# Selección e inicialización de perfiles — v1.0.0-rc1

## Modelo operativo
El producto es un único repositorio de factory, con un Core compartido y plantillas de perfiles aisladas. No tiene cloud activo. Un proyecto de cliente es un único repositorio independiente, generado una sola vez a partir de la factory; no contiene paquetes de versiones ni código de otros perfiles. La factory no se modifica al crear un proyecto. Si ya existe un proyecto, no lo regeneres encima: usa Git y cambios controlados.

## Selección

| Cloud | Plataforma (`--platform`) | ID | Nivel |
|---|---|---|---|
| `aws` | `glue` | `aws-glue` | Referencia original con IaC y pipeline; runtime pendiente |
| `azure` | `native` | `azure-native` | Reference ADF + Synapse Spark / ADLS / Delta / Terraform |
| `azure` | `fabric` | `azure-fabric` | Reference Microsoft Fabric / OneLake / Delta (runtime unverified) |
| `azure` | `databricks` | `azure-databricks` | Reference Azure Databricks / Delta / Unity Catalog / Lakeflow Jobs |

Fabric es un servicio SaaS de Microsoft; se agrupa bajo la elección Azure/Microsoft por comodidad, no porque sea un despliegue AzureRM tradicional. La elección define el perfil candidato y no determina las decisiones finales de red, identidad, capacidad, región o formato del cliente.

### Preparar solo el inicializador (Windows)
```powershell
cd C:\dev\data-engineering-accelerator
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install "PyYAML>=6,<7"
.\.venv\Scripts\python.exe -m scripts.profile list
.\.venv\Scripts\python.exe -m scripts.init_project
```
El wizard solicita cloud, plataforma, modo de entrega (Lightweight, Standard, Enterprise), nombre y ruta nueva (fuera de la factory), muestra el plan y pide confirmación. Sin selección explícita no hay AWS por defecto. Con argumentos completos no solicita interacción; añade `--dry-run` para revisar primero. Ejemplos:
```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -m scripts.init_project --name retail-fabric --cloud azure --platform fabric --destination C:\dev\retail-fabric --dry-run
& $py -m scripts.init_project --name retail-fabric --cloud azure --platform fabric --destination C:\dev\retail-fabric
```
Para AWS usa `--cloud aws --platform glue`, para Azure Native `--cloud azure --platform native`, para Databricks `--cloud azure --platform databricks`. Usa un nombre y destino distintos solo cuando sean proyectos reales distintos, no versiones. El destino no puede existir ni ser interior de la factory. La instalación de PyYAML puede requerir Internet; la generación es local y no conecta con cloud, no instala skills externas, no crea Git ni copia secretos, workpacks privados, cachés o artefactos generados.

### Configuración generada
```yaml
schema_version: 2
workspace: project
project: retail-fabric
cloud: azure
platform: fabric
profile: azure-fabric
```
El factory selector tiene `workspace: factory` y los otros campos null. El proyecto solo tiene el descriptor seleccionado. No cambies el selector manualmente para convertir un proyecto existente: una migración de plataforma requiere ADR, revisión, transformación de artefactos y pruebas.

### Entrar al nuevo proyecto
```powershell
cd C:\dev\retail-fabric
code .
.\scripts\setup.ps1
.\.venv\Scripts\Activate.ps1
python -m scripts.profile show
python -m scripts.profile validate
python -m scripts.profile skills --gate G0
python -m scripts.validate_agentic --project docs/project
```
Se crean los YAML de workpack vacíos desde plantillas y `status.md` sin aprobaciones. Una validación estructural correcta no permite avanzar G0. El primer commit se prepara después de revisar archivos y `.gitignore`; no publiques información privada. Claude Code utiliza este repositorio y sus instrucciones nativas.

## Separación de activos
La factory dispone de 25 skills comunes, 8 roles compartidos, y 11 skills propias de perfil (2 AWS, 3 Azure Native, 3 Fabric, 3 Databricks) guardadas en los packs. Cada proyecto recibe 25 + las de su plataforma (27 o 28). Las skills canónicas viven directamente en `.claude/skills/`; no hay adaptadores. `cloud-infrastructure` es el nombre genérico del antiguo rol. Workpacks anteriores pueden mantener referencias históricas, que se interpretan con esta equivalencia previa revisión humana.

`python -m scripts.profile skills --gate G4` devuelve candidatas, no ejecuta agentes. Los proyectos no tienen los otros descriptores, los assets de otros proveedores ni el generador de factory. No es un motor autónomo. Los controles del selector no sustituyen permisos de cloud.

## Acciones comunes locales
```powershell
python -m scripts.profile run validate-metadata
python -m scripts.profile run build
python -m scripts.profile run run-local
$env:REQUIRE_SPARK = '1'
python -m pytest -ra
```
AWS conserva la validación técnica, packaging Glue y demo Parquet completo. Databricks aporta wheel, IaC, Bundle y lab Delta local. Azure Native valida metadata y genera ZIP de fuentes y notebooks, definiciones REST offline y laboratorio Delta local. No valida APIs vendor. El ZIP de fuentes no es un wheel, un bundle Databricks ni un item Fabric listo para publicar. Para cada plataforma aprobar el runtime, preparar dependencias y construir el artefacto específico en G4. Las pruebas locales no validan Azure, Fabric, Delta remoto, catálogo o permisos. No hay workflows de despliegue activos para starters.

## Selección tecnológica y diseño
En G0/G1 el BA conserva requisitos/rules y evidencia sin asumir cloud. G2 revisa runtime, semántica Parquet/Delta, ownership, catálogo, identidad, cuotas/capacidad, privacidad, residencia, networking y coste; documenta en ADR. G3 crea historias pequeñas de implementación; G4 implementa código y adaptadores con la skill seleccionada. G5 exige reconciliación, replay y controles del runtime real. G6 requiere release readiness, plan exacto y autorización separada. El selector no acredita aprobación. El AWS reference conserva sus controles, incluido PROD bloqueado; no habilitar sin implementar aprobación post-plan y promoción inmutable.

## Databricks skills oficiales
El manifiesto `profiles/azure-databricks/external-skills.yaml` incluye candidatas oficiales del repositorio https://github.com/databricks/databricks-agent-skills. No se descargan ni ejecutan automáticamente. Usa el importador del perfil seleccionado descrito en su README. Antes de instalar, revisar origen, versión/commit exactos, hashes, licencia, permisos, hooks/telemetría, instrucciones y compatibilidad con Claude Code. Registrar aprobación humana y usar instalación acotada al proyecto según documentación del proveedor. Priorizar skills para Jobs, Pipelines, Bundles y Unity Catalog según el alcance. No confundir la skill local de integración con una skill oficial instalada. Terraform gestiona plataforma asignada y Bundles workloads asignados; no dos owners por recurso.

## Extender a otra nube
Añade descriptor y pack específico, nuevo mapeo cloud/plataforma y adaptador estático revisado, inventario de exportación, tests de aislamiento, routing y regresión, documentación y pruebas del runtime. El producto está diseñado para admitir más nubes (por ejemplo GCP), no las implementa actualmente. Ningún nuevo descriptor puede habilitar ejecución por cambio de YAML solamente. No dupliques el Core ni cambies la semántica de los casos de uso.

## Databricks v0.6

El perfil Databricks ya incluye referencia Terraform (AzureRM + Unity Catalog), Delta, Lakeflow Jobs, wheel y Bundle. Consulta el README del perfil para el lab local, validación independiente y el importador humano de skills oficiales por commit/hash. Azure Native dispone de referencia desde v0.9; Fabric desde v0.8. No certificación cloud ni ejecución de Claude registrada.

La cobertura del plan por capacidades se comprueba con `scripts.pipeline_plan`; `--target delta` añade requisitos de tablas transaccionales y MERGE. El estado reference no implica certificación cloud.


Fabric v0.8: OneLake Delta, notebooks Spark y Data Factory, solicitudes REST offline DEV/UAT. Consultar el README del perfil y la guía Fabric en el proyecto seleccionado. Sin certificación cloud.

Azure Native v0.9: ADLS Gen2, Synapse Spark 3.5 / Delta, ADF SynapseNotebook, AzureRM y renderer REST offline. Consulta `docs/agentic/azure-native-reference-guide.md` en el proyecto seleccionado. Sin certificación cloud.
