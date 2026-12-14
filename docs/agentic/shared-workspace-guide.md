# RC9 — Shared Capabilities, Self-Contained Project Workspace

## RC9.1 — Trabajar conversando con Claude

El flujo principal es lenguaje natural. Abre la misma raíz de la instancia y explica tu objetivo; Claude consulta el estado, elige agentes/skills y ejecuta los scripts permitidos mediante el runner del proyecto. Los bloques CLI son referencias técnicas, salvo los pasos señalados como humanos (aprobación, activación, sincronización, registro, actualización, publicación y DEV autorizado). No los memorices ni los ejecutes rutinariamente. Consulta [Conversational Playbook](conversational-playbook.md). Si el guard bloquea una acción, no lo eludas.

**Ejemplo de prompt:** «Comprueba versión, extensiones y drift; prepara el plan de actualización sin aplicarlo».


La arquitectura RC8 de proyecciones versionadas, lock, extensiones y activación in-place sigue vigente **dentro de la instancia RC9**. El nuevo punto de entrada es `scripts.instance`: una sola raíz abierta y un único hijo canónico. No es un Core remoto, plugin, workspace multi-cliente ni repositorio obligatorio. Consulta la [guía RC9 completa](self-contained-instance-guide.md) para el árbol, comandos y límites.

## Operaciones principales (terminal humana exterior)

| Operación | Preview/comando | Confirmación |
|---|---|---|
| Crear | `python -m scripts.instance preview --name mining-analytics` | `create` con las mismas opciones y `--confirm-plan` |
| Estado | `python -m scripts.instance start` / `status` / `doctor` | Solo lectura |
| Ejecutar scripts de proyecto | `python -m scripts.instance run scripts.<module> ...` | Según contrato original; acciones humanas fuera de Claude |
| Activar perfil revisado | `python -m scripts.instance activate` | Repetir con `--confirm-plan` |
| Registrar extensión | `python -m scripts.instance extension --kind agents --name local-mining --source <ruta>` | Repetir con hash |
| Mantenimiento local de Markdown | `python -m scripts.instance maintenance --proposal <json>` | Repetir con hash |
| Actualizar | `python -m scripts.instance update --release <release-nuevo-extraído>` | Repetir con hash |

Siempre usa el hash real generado. Cierra escritores, mantén backup completo y privado y reinicia Claude en la misma raíz exterior después de cambios nativos. No hay merge automático ni garantía contra interrupción abrupta. `scripts.instance status` muestra la versión del hijo y drift; el registro de versión contiene hashes de los componentes administrados. El inventario de distribución verifica bytes, no firma autenticidad. No edites `.dea/` directamente.

Los agentes locales y skills `local-` requieren revisión y registro; se materializan en el hijo y raíz. Un cambio local de texto común existente mantiene frontmatter y permisos, cambia la huella solo de esta instancia y debe reconciliarse antes de actualizar. Scripts Core y seguridad se mantienen en el producto oficial, con pruebas y publicación revisada; no se modifican por la sesión de delivery. Las mejoras reutilizables se proponen mediante `/dea-contribute` sin datos del cliente.

La actualización in-place usa un release nuevo separado como fuente, no un workspace de delivery. Preserva código, KB, configuraciones y extensiones; rechaza drift, colisiones y cambios de esquema/perfil incompatibles. Revalidación humana de gates/DEV/CI y dependencias tras cambios, sin aprobación automática. Los comandos externos RC8 de `scripts.workspace` se conservan para workspaces standalone y mantenimiento del producto, **no** para operar el hijo vinculado directamente salvo revalidación humana y herramientas documentadas. Para una importación RC8 a la nueva estructura, no hay migración automática: usa backup y revisión manual, o continúa el workspace RC8 standalone. El wizard es legacy.

## Referencia legacy standalone (no ejecutar dentro de una instancia vinculada)

La siguiente documentación describe el contrato RC8 preservado para proyectos externos, no el recorrido RC9 recomendado. Las rutas, versiones y comandos de ejemplo son históricos. Un checkout separado de mantenimiento sigue siendo el procedimiento de desarrollo del producto oficial.
# RC8 — Shared Core & Unified Project Workspace

## 1. Qué cambia y qué no

RC8 mantiene una única carpeta por cliente desde Discovery hasta implementación. La Factory se utiliza para crear proyectos y preparar releases, no para trabajar con documentos del cliente. El Core se comparte **como distribución versionada**, no mediante ejecución remota, symlinks, junctions o un directorio mutable común. Claude Code necesita definiciones nativas dentro de `.claude/`; RC8 materializa una proyección administrada de agentes, skills, scripts y metodología localmente. El mismo release puede servir a muchos proyectos, pero cada proyecto se actualiza solo mediante una operación humana explícita. No se ha implementado un plugin, un paquete Python independiente ni carga dinámica de agentes externos.

```text
C:\dev\dea-releases\rc8\data-engineering-accelerator\  # release revisado, no editar
C:\dev\dea-maintenance\data-engineering-accelerator\   # checkout Git separado
C:\dev\projects\mining-analytics\                      # único workspace cliente
    .claude/          # proyección nativa + extensiones local- registradas
    .dea/version.lock # versión, huella y hashes de archivos administrados
    .dea/extensions.json
    extensions/       # borradores locales, no activos
    knowledge/        # privado, aislado, no sale del proyecto
    docs/project/     # evidencias y aprobaciones
    src/              # se añade tras activación
```

La huella es SHA-256 del inventario explícito de release (incluye assets seleccionables, scripts de generación y archivos comunes), no firma digital. Conserva una copia separada e inmutable de cada release validado; no utilices tu checkout de desarrollo como distribución. `python -m scripts.workspace release` muestra versión y huella. No se descarga nada automáticamente. El lock protege contra drift accidental; no es una frontera de seguridad criptográfica ni reemplaza controles Git/IAM.

## 2. Inicialización y sesión de trabajo

En Claude Desktop Code local abre el release RC8. Ejecuta `/dea-doctor`, `/dea-init`, confirma preview. Elige un padre local existente fuera de la factory y Git. Se crea `C:\dev\projects\mining-analytics`, neutral y con lock. El CLI y wizard de creación RC8 también registran el release, salvo workspaces sintéticos creados desde un checkout marcado de mantenimiento (no válidos como distribución). Abre una nueva sesión Code en esa carpeta y ejecuta `/dea-doctor`, `/dea-start`. `/dea-version` y `/dea-diff` consultan la versión y los archivos administrados que no coinciden con el lock; `/dea-status` lee estado y `/dea-extensions` muestra las extensiones registradas. Ninguno repara ni aprueba. Si hay drift, para y revisa con el mantenedor; no edites el lock para ocultarlo.

## 3. Activación en la misma carpeta

Completa Discovery, selecciona tecnología soportada, resuelve los valores DevOps pendientes y registra la revisión humana de Inception con el hash real. Desde el workspace ejecuta `/dea-activate` para recibir instrucciones. Cierra las sesiones y procesos que estén escribiendo en el proyecto. Haz backup privado (incluido Git y KB) antes de cualquier transición. Desde PowerShell **independiente de Claude**, en el release original fijado:

```powershell
cd 'C:\dev\dea-releases\rc8\data-engineering-accelerator'
.\.venv\Scripts\Activate.ps1
python -m scripts.workspace activate --project 'C:\dev\projects\mining-analytics'
# Revisar cambios, perfil, snapshot y hash del preview. Solo tras confirmar:
python -m scripts.workspace activate --project 'C:\dev\projects\mining-analytics' --confirm-plan '<hash-real>'
```

El preview genera una implementación temporal de staging, utilizando el activador anterior y sus controles, sin escribir en el proyecto. En caso de colisión, revisión obsoleta, perfil no soportado, assessment-only, release distinto o drift, se detiene. La ejecución confirmada aplica cambios por archivo, conserva Git, fuentes, ledger, inbox, índice, documentación y extensiones existentes; agrega únicamente los activos del perfil y workpacks de borrador. Actualiza el selector y lock. No concede G0–G6, DEV ni cloud. El `README.md` del cliente se conserva; el estado fiable se consulta con `/dea-start`. Reinicia una sesión Code en **la misma carpeta**, no otra solución. Instala los extras del perfil y ejecuta `python -m scripts.profile validate`, `python -m scripts.devops validate`, `python -m scripts.increment list`, `/dea-doctor` y `/dea-start`.

El antiguo `scripts.activate_profile --source ... --destination ...` y el wizard de activación en carpeta nueva permanecen como compatibilidad explícita. No son el flujo RC8 recomendado.

## 4. Extensiones del proyecto

Para crear un agente minero, usa `/dea-create-agent` y prepara `extensions/mining.md`:

```markdown
---
name: local-mining
description: Mining domain expert
---
Review domain definitions against authorized evidence. Do not approve gates.
```

Para skills, usa `/dea-create-skill`, nombre `local-...`, y `disable-model-invocation: true`. No se admiten campos adicionales para herramientas, hooks, MCP, permisos, modelos o scripts. Los agentes locales reciben herramientas fijas de solo lectura (`Read, Glob, Grep`) y `permissionMode: default`; las skills manuales siguen sujetas a la política. El humano revisa toda la propuesta, no solo el YAML, antes de registrar. Desde el proyecto, en terminal independiente:

```powershell
python -m scripts.workspace extension --project 'C:\dev\projects\mining-analytics' --kind agents --name local-mining --source 'C:\dev\projects\mining-analytics\extensions\mining.md'
# Repetir exactamente con --confirm-plan '<hash-real>' tras revisión.
```

Para skills sustituye `--kind skills`. La operación publica una definición nativa local, registra su hash y valida el workspace. Para modificar una extensión existente, presenta una nueva propuesta con el mismo nombre y repite el procedimiento. No se admite override de agentes o skills oficiales ni instalación directa de extensiones de terceros; el prefijo `local-` es exclusivo. Reinicia Code para recargar definiciones. Las extensiones no se transfieren automáticamente al Core. `/dea-contribute` prepara un borrador genérico para que un humano elimine datos de cliente y revise su reutilización; no envía nada ni genera PR automáticamente.

## 5. Actualizar un proyecto a otro release

Conserva el release anterior. Extrae una nueva versión revisada en una carpeta independiente. Haz backup y cierra sesiones activas. En el proyecto, `/dea-version`, `/dea-diff`; en la nueva factory, `python -m scripts.workspace release`. Desde esta nueva factory en terminal humana:

```powershell
python -m scripts.workspace update --project 'C:\dev\projects\mining-analytics'
# Revisar el delta y copiar hash de confirmación real.
python -m scripts.workspace update --project 'C:\dev\projects\mining-analytics' --confirm-plan '<hash-real>'
```

Solo admite una versión posterior (formato de release numérico/rc), proyecta el Core/skills/scripts/metodología, comprueba los hashes anteriores y rechaza colisiones. No actualiza automáticamente código de negocio, IaC, tests del cliente, pipelines, dependencias/runtime o contratos de perfil; los cambios en contrato del perfil o config KB se rechazan y requieren migración manual. Una nueva release puede necesitar pasos de migración aunque no se detecten cambios en estos archivos: revisar changelog y compatibilidad. Un update no es una sustitución total de carpeta. No se sincronizan automáticamente proyectos ni se crean recursos. Las extensiones locales y su registro quedan intactos.

Si es implementación, queda `.dea/revalidation.json` y `scripts.increment check`/DEV prepare bloquean hasta revisión. El responsable verifica cambios, dependencias, gates afectados, validez de aprobaciones y autorizaciones DEV, evidencia QA, pruebas y CI; registra los cambios necesarios y su evidencia real. Después, desde el workspace en terminal humana:

```powershell
python -m scripts.workspace revalidate --project 'C:\dev\projects\mining-analytics' --reviewer 'RESPONSABLE REAL' --evidence 'REFERENCIA REAL DE REVISION'
# Repetir con --confirm-plan '<hash-real>' tras revisar el expediente.
```

La atestación no autentica al firmante ni valida automáticamente evidencia externa, no crea aprobaciones ni renueva autorización. Reabre Code y ejecuta `/dea-doctor`, `/dea-start`. Si la actualización afecta contratos o runtime, realiza la migración específica y revalida antes de usarla. No hay downgrade automático; recuperación mediante backup/PR revisado.

## 6. Adoptar un proyecto RC7 existente

No regeneres ni sobrescribas el proyecto. Conserva el release RC7 **exacto** que lo generó; no uses una versión RC7 modificada. Haz backup y trabaja en copia de prueba antes del original. Desde RC8 en terminal humana:

```powershell
python -m scripts.workspace adopt --project 'C:\dev\projects\mining-analytics' --previous-release 'C:\dev\dea-releases\rc7\data-engineering-accelerator'
# Revisar el plan; repetir con --confirm-plan '<hash-real>'
```

Reconstruye el inventario administrado de RC7 en staging; compara bytes con el proyecto y rechaza cambios locales, archivos faltantes o colisiones. Aplica la actualización a RC8 y crea el lock. Los datos del cliente no se vuelven a generar. La migración no fusiona dos repositorios RC7 de Discovery/implementación, no importa un proyecto arbitrario ni migra esquemas. Para drift, RC4–RC6 o una personalización no representada, requiere reconciliación manual bajo backup. Si ya hay implementación, sigue la revisión de §5. Si es Discovery, vuelve a revisar Inception antes de activar.

## 7. Factory Maintenance Mode (human-scoped)

Crea un checkout Git separado de desarrollo y usa Claude Code con permisos normales. Desde esa carpeta, en terminal humana:

```powershell
python -m scripts.workspace maintenance-open --project 'C:\dev\dea-maintenance\data-engineering-accelerator'
# Tras revisión, repetir con --confirm-plan '<hash-real>'
```

Se registra `.dea/maintenance.json` local; `workspace release` y Bootstrap bloquean su consumo como release. No desactiva hooks ni elimina denies. Claude puede preparar archivos de texto en `maintenance/`; el mantenedor define un manifiesto de alcance explícito:

```json
{".claude/agents/data-architect.md":"maintenance/data-architect-reviewed.md"}
```

Guárdalo como `maintenance/proposal.json`. La CLI humana lista hash anterior/nuevo y acepta solo archivos de texto en áreas permitidas; bloquea políticas de seguridad, guard, mecanismos de activación/gates/DEV y otros componentes sensibles. Cambios en esos archivos requieren un parche humano revisado fuera del mecanismo. Las modificaciones a Core pueden incluir un nuevo agente/skill, catálogo, manifest, documentación y tests en la misma propuesta. La propuesta debe contener todos los archivos coherentes; no hay borrado automático. Ejecuta:

```powershell
python -m scripts.workspace maintenance --project 'C:\dev\dea-maintenance\data-engineering-accelerator' --proposal 'C:\dev\dea-maintenance\data-engineering-accelerator\maintenance\proposal.json'
# Repetir con --confirm-plan '<hash-real>' solo tras revisar contenido y alcance.
python -m pytest -q -rs -p no:randomly --tb=short
```

El checkout permanece en mantenimiento. No elimines el marcador para convertirlo en release. Tras revisión y tests, el mantenedor sube versión, hace commit/PR autorizados y empaqueta un release limpio desde el commit aprobado, sin `.dea/maintenance.json`, borradores, `.git`, venv ni datos privados. No hay empaquetado/publicación remota automática. El modo no autentica al usuario; exige separación física y permisos organizativos. Los tests pueden generar workspaces sintéticos no vinculados desde el checkout marcado; no se deben entregar a clientes.

## 8. Fallos y recuperación

Las operaciones requieren exclusividad: cierra Claude y editores que escriban, detén procesos, no uses ejecuciones concurrentes. El motor crea un journal `.dea/transaction.json` y backup temporal privado hermano del proyecto, valida cambios y usa reemplazo atómico por archivo (no atomicidad de filesystem multiarchivo). Ante excepción ordinaria intenta revertir todos los cambios. Si hay terminación abrupta o falla la propia recuperación, conserva journal y backup; el hook bloquea herramientas, `/dea-doctor`/status detectan el journal. No elimines el journal a ciegas: responsable inspecciona el backup indicado y su inventario, restaura/verifica los archivos o vuelve al backup completo, luego elimina el journal solo tras verificar integridad. No hay recuperación automática tras apagado ni coordinación entre procesos externos; se requieren ACL privadas del SO y backup separado. El staging puede contener una copia temporal de evidencias revisadas/ledger (directorios temporales privados del usuario), no se publica ni copia a la Factory. Windows y macOS deben validarse en la matriz CI existente. No hay certificación nativa Claude Desktop ni cloud.


### Actualización incremental RC9 → RC9.1 (humano)

Si tienes RC9 oficial, usa el paquete `data-engineering-accelerator-RC9.1-update.zip` fuera de tu instancia. Cierra las sesiones y conserva un backup completo privado. Desde PowerShell (ajusta ambas rutas):

```powershell
$update = 'C:\dev\updates\data-engineering-accelerator-RC9.1-update\update.ps1'
$target = 'C:\dev\miproyecto\data-engineering-accelerator'
& $update -Target $target -Preview
& $update -Target $target
```

Confirma `APLICAR` después del preview. El instalador reconstruye un candidato verificado, utiliza el motor de update RC9 para instancias vinculadas, guarda un backup incremental hermano y ejecuta el doctor. No necesitas otro ZIP completo, Git o Claude. `-Verify` comprueba la instalación; `-Rollback -Backup '<ruta-real>'` permite volver a RC9 si los archivos afectados no han cambiado, tras confirmar `RESTAURAR`. Si detecta drift, overrides locales, revisión anterior pendiente o una transacción interrumpida, se detiene: no fuerces ni edites los locks. Consulta README del paquete. En proyectos activos debes revisar impacto y evidencias antes de continuar; no se aprueba ningún Gate. Reabre la misma raíz y pide «Retoma el proyecto y dime dónde estamos». Las actualizaciones futuras requieren una distribución o delta compatible; este paquete es específico RC9→RC9.1.
