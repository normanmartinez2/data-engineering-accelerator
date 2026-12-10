# Selección e inicialización de perfiles — v0.5

## Modelo operativo
El producto es un único repositorio de factory, con un Core compartido y plantillas de perfiles aisladas. No tiene cloud activo. Un proyecto de cliente es un único repositorio independiente, generado una sola vez a partir de la factory; no contiene paquetes de versiones ni código de otros perfiles. La factory no se modifica al crear un proyecto. Si ya existe un proyecto, no lo regeneres encima: usa Git y cambios controlados.

## Selección

| Cloud | Plataforma (`--platform`) | ID | Nivel |
|---|---|---|---|
| `aws` | `glue` | `aws-glue` | Referencia original con IaC y pipeline; runtime pendiente |
| `azure` | `native` | `azure-native` | Starter ADF + Synapse Spark / ADLS |
| `azure` | `fabric` | `azure-fabric` | Starter Microsoft Fabric / OneLake / Delta |
| `azure` | `databricks` | `azure-databricks` | Starter Azure Databricks / Delta / Unity Catalog |

Fabric es un servicio SaaS de Microsoft; se agrupa bajo la elección Azure/Microsoft por comodidad, no porque sea un despliegue AzureRM tradicional. La elección define el perfil candidato y no determina las decisiones finales de red, identidad, capacidad, región o formato del cliente.

### Preparar solo el inicializador (Windows)
```powershell
cd C:\dev\data-engineering-accelerator
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install "PyYAML>=6,<7"
.\.venv\Scripts\python.exe -m scripts.profile list
.\.venv\Scripts\python.exe -m scripts.init_project
```
El wizard solicita cloud, plataforma, nombre y ruta nueva (fuera de la factory), muestra el plan y pide confirmación. Sin selección explícita no hay AWS por defecto. Con argumentos completos no solicita interacción; añade `--dry-run` para revisar primero. Ejemplos:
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
Se crean los YAML de workpack vacíos desde plantillas y `status.md` sin aprobaciones. Una validación estructural correcta no permite avanzar G0. El primer commit se prepara después de revisar archivos y `.gitignore`; no publiques información privada. Ambos asistentes utilizan este mismo repositorio y las mismas instrucciones.

## Separación de activos
La factory dispone de 25 skills comunes, 8 roles compartidos, y 11 skills propias de perfil (2 AWS, 3 Azure Native, 3 Fabric, 3 Databricks) guardadas en los packs. Cada proyecto recibe 25 + las de su plataforma (27 o 28). Los adaptadores Claude referencian las canónicas; no se duplican metodologías. `cloud-infrastructure` es el nombre genérico del antiguo rol. Workpacks anteriores pueden mantener referencias históricas, que se interpretan con esta equivalencia previa revisión humana.

`python -m scripts.profile skills --gate G4` devuelve candidatas, no ejecuta agentes. Los proyectos no tienen los otros descriptores, los assets de otros proveedores ni el generador de factory. No es un motor autónomo. Los controles del selector no sustituyen permisos de cloud.

## Acciones comunes locales
```powershell
python -m scripts.profile run validate-metadata
python -m scripts.profile run build
python -m scripts.profile run run-local
$env:REQUIRE_SPARK = '1'
python -m pytest -ra
```
AWS conserva la validación técnica, packaging Glue y demo Parquet completo. Azure starters validan el plan draft (no esquema de API), empaquetan `dist/application.zip` y ejecutan el ejemplo común local Spark/SQL. El ZIP de fuentes no es un wheel, un bundle Databricks ni un item Fabric listo para publicar. Para cada plataforma aprobar el runtime, preparar dependencias y construir el artefacto específico en G4. Las pruebas locales no validan Azure, Fabric, Delta remoto, catálogo o permisos. No hay workflows de despliegue activos para starters.

## Selección tecnológica y diseño
En G0/G1 el BA conserva requisitos/rules y evidencia sin asumir cloud. G2 revisa runtime, semántica Parquet/Delta, ownership, catálogo, identidad, cuotas/capacidad, privacidad, residencia, networking y coste; documenta en ADR. G3 crea historias pequeñas de implementación; G4 implementa código y adaptadores con la skill seleccionada. G5 exige reconciliación, replay y controles del runtime real. G6 requiere release readiness, plan exacto y autorización separada. El selector no acredita aprobación. El AWS reference conserva sus controles, incluido PROD bloqueado; no habilitar sin implementar aprobación post-plan y promoción inmutable.

## Databricks skills oficiales
El manifiesto `profiles/azure-databricks/external-skills.yaml` incluye candidatas oficiales del repositorio https://github.com/databricks/databricks-agent-skills. No se descargan ni ejecutan automáticamente. Antes de instalar, revisar origen, versión/commit exactos, hashes, licencia, permisos, hooks/telemetría, instrucciones y compatibilidad con los asistentes. Registrar aprobación humana y usar instalación acotada al proyecto según documentación del proveedor. Priorizar skills para Jobs, Pipelines, Bundles y Unity Catalog según el alcance. No confundir la skill local de integración con una skill oficial instalada. Terraform gestiona plataforma asignada y Bundles workloads asignados; no dos owners por recurso.

## Extender a otra nube
Añade descriptor y pack específico, nuevo mapeo cloud/plataforma y adaptador estático revisado, inventario de exportación, tests de aislamiento, routing y regresión, documentación y pruebas del runtime. El producto está diseñado para admitir más nubes (por ejemplo GCP), no las implementa actualmente. Ningún nuevo descriptor puede habilitar ejecución por cambio de YAML solamente. No dupliques el Core ni cambies la semántica de los casos de uso.
