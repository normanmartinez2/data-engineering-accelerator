# RC9 — Self-Contained Project Accelerator

> **RC9.1 — variante candidata Python 3.14:** se amplía el rango declarado para instalación, actualización, Bootstrap, doctor, Knowledge Base y herramientas estructurales. La ejecución real en Python 3.14.6/Windows todavía debe validarse. No se modifica la versión de Python del runtime físico Spark/Glue/Delta (3.11). Las dependencias opcionales pueden requerir su propio entorno. Las pruebas anteriores de RC9.1 corresponden a Python 3.13.5 y no certifican esta variante. Los proyectos ya generados conservan su propio `pyproject.toml` de negocio.

## RC9.1 — Trabajar conversando con Claude

El flujo principal es lenguaje natural. Abre la misma raíz de la instancia y explica tu objetivo; Claude consulta el estado, elige agentes/skills y ejecuta los scripts permitidos mediante el runner del proyecto. Los bloques CLI son referencias técnicas, salvo los pasos señalados como humanos (aprobación, activación, sincronización, registro, actualización, publicación y DEV autorizado). No los memorices ni los ejecutes rutinariamente. Consulta [Conversational Playbook](conversational-playbook.md). Si el guard bloquea una acción, no lo eludas.

**Ejemplo de prompt:** «Dime qué proyecto hay en esta instancia y qué fase tiene. Recupera el contexto y propón el siguiente paso».


## 1. Modelo de distribución

Una instancia extraída del ZIP = un proyecto interno = una carpeta abierta en Claude Code durante todo el SDLC. No existe una Factory externa necesaria para delivery, ni plugin, marketplace, servidor web, registro multi-cliente o repositorio Git obligatorio. El repositorio oficial sigue siendo el origen de las distribuciones, no un requisito para trabajar en un cliente.

```text
C:\dev\miproyecto\data-engineering-accelerator\  <- abre ESTA raíz
  .claude/                  agentes comunes + proyección nativa del cliente
  .dea/instance.json        vínculo local protegido (no editar)
  scripts/                  runner, inicializador y herramientas del release
  profiles/                 cuatro packs de referencia
  metadata/instance-release.json  inventario de distribución
  mining-analytics/         único proyecto interno; no abrir otra sesión aquí
    .claude/                proyección canónica seleccionada
    .dea/version.lock       versión/fingerprint de origen y hashes administrados
    config/                 perfil y decisiones del cliente
    docs/discovery/         inputs autorizados
    docs/project/           Inception, incrementos, gates, evidencias
    knowledge/              KB privada local
    extensions/             propuestas locales
    src/ pipelines/ infrastructure/ tests/  después de activar perfil
```

Para un segundo cliente extrae otro ZIP en `C:\dev\miproyecto2\data-engineering-accelerator\`. Las instancias no comparten estado, agentes modificados, KB, procesos ni configuraciones. No se crea un Git por proyecto ni en la raíz exterior. Si el cliente lo exige, configura Git solo en el hijo interno con autorización, exclusiones y revisión. Nunca publiques la raíz exterior que contiene la instancia y datos privados.

La raíz conserva los activos del release (incluidos ejemplos sintéticos que **no son datos del cliente**). El hijo interno es el workspace canónico de los motores RC8. Las capacidades comunes se exportan como proyección versionada; las skills del perfil y extensiones registradas se materializan también en `.claude` de la raíz para que el host pueda descubrirlas. No hay symlinks, dependencias hacia otra instancia ni carga dinámica. RC9 mantiene los 46 skills comunes, 11 roles y cuatro perfiles. No pretende ser una frontera de aislamiento OS.

## 2. Inicialización, en la misma carpeta

Prepara la instancia desde el ZIP oficial revisado. En PowerShell humano:

```powershell
cd 'C:\dev\miproyecto\data-engineering-accelerator'
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[verification]"
python -m scripts.instance doctor
```

En Linux/macOS, `python3.11 -m venv .venv` y `source .venv/bin/activate`. Python 3.11–3.14 estructural; 3.11 para runtime físico. Git y Claude CLI son opcionales para bootstrap; Claude Code nativo debe estar disponible y autenticado para trabajar con agentes. El Python en PATH del host debe coincidir con la venv. Comprueba versión de Claude Code compatible con hooks exec-form args y onFailure:block (>=2.1.295), confianza del directorio y permisos normales. No se usan opciones de bypass.

Abre Claude Desktop → Code local, o VS Code → Open Folder → extensión Claude Code (o `claude` en terminal integrada), o CLI desde esa misma raíz. Ejecuta `/dea-doctor`, `/dea-init`. Indica `mining-analytics`, tipo greenfield/evolution/migration/assessment-only, modalidad lightweight/standard/enterprise y decisiones provisionales. Defaults: greenfield, standard, CI/CD pending, infraestructura pending, delivery manual. Revisa y confirma el preview antes de crear. No se pide padre ni tecnología. El proyecto empieza neutral; no hay workpacks, aprobaciones, Git ni cloud. Permanece en el workspace abierto y ejecuta `/dea-start`.

CLI equivalente desde la raíz exterior (humano, sin LLM):

```powershell
python -m scripts.instance preview --name mining-analytics --project-type greenfield
python -m scripts.instance create --name mining-analytics --project-type greenfield --confirm-plan '<hash-real-del-preview>'
python -m scripts.instance start
```

Se rechaza un segundo proyecto, una colisión con un directorio existente, ruta enlazada/reparse, nombre inválido y creación en Git existente. El hash liga opciones, ruta y release; no autentica al humano. Ante interrupción o marcador de transacción, no repitas ni borres marcadores a ciegas: restaura backup o inspecciona el estado con el mantenedor. Un nuevo cliente requiere otra extracción.

## 3. Contrato de contexto y comandos

`/dea-start` retorna ruta del hijo, perfil, DevOps, estado persistido, cantidades KB, incrementos y gates registrados. No carga fuentes privadas completas, no aprueba y no reanuda trabajos. La misma raíz se usa siempre. Para Read/Write/Edit usa rutas explícitas del hijo; por ejemplo `mining-analytics/docs/project/foundation/discovery.md`. Los subagentes reciben la ruta. Para un comando Python de proyecto desde Claude o la raíz, usa el runner, que crea un subprocess con cwd del hijo, sin shell y sin cambiar la sesión:

```powershell
python -m scripts.instance run scripts.context_plan --global-discovery
python -m scripts.instance run scripts.project_kb status
python -m scripts.instance run scripts.inception status
# Tras activar:
python -m scripts.instance run scripts.increment list
python -m scripts.instance run pytest -q
```

Los argumentos de scripts y rutas de entrada son relativos al hijo (por ejemplo `knowledge/inbox/workshop.txt` para ingesta). No se prefija el código del hijo en argumentos del runner. No pasar `..`, rutas absolutas externas, shell chaining o interpolación. El guard exterior aplica las reglas del hijo a herramientas de archivo y a comandos del runner; bloquea scripts Python directos en la raíz, escrituras al Accelerator, operaciones humanas, acceso directo al ledger y búsquedas sin ruta explícita. Los agentes tienen límites nativos, y las aprobaciones siguen humanas. Los hooks son heurísticos y no un sandbox/DLP; código ejecutable local puede tener los permisos del OS. Usa OS/ACL, cuentas separadas, fuentes autorizadas, ausencia de credenciales de operador en Claude y revisión del código antes de ejecución. Los comandos no cubiertos (setup, Git, CLI cloud, ejecución aprobada, etc.) se ejecutan por el humano en terminal independiente, con cwd del hijo cuando corresponda. Nunca sortear un bloqueo mediante otro intérprete.

En las guías heredadas `python -m scripts.X` y rutas `docs/`, `src/`, etc. son **relativas al proyecto interno**. Desde Claude anteponer `python -m scripts.instance run` al módulo; para terminal humana, entrar al hijo o usar el runner cuando compatible. El directorio abierto en Claude no cambia. Las rutas de CLI externa están marcadas legacy. No uses `scripts.bootstrap preview --parent` ni el wizard de generación externa para el flujo RC9.

## 4. Inception y activación en el mismo workspace

Incorpora fuentes autorizadas al hijo, usa `/kb-ingest`, prepara Inception, revisa alternativas y decisiones DevOps. Humano registra revisión exacta (snapshot hash) en el hijo. Assessment-only no activa. En Claude `/dea-activate` prepara instrucciones, no modifica componentes protegidos. Detén sesiones que escriben, crea backup privado de toda la instancia y, desde terminal humana exterior:

```powershell
python -m scripts.instance run scripts.inception check
python -m scripts.instance activate
python -m scripts.instance activate --confirm-plan '<hash-real>'
```

Se conserva la carpeta interna y su KB, documentación, workpacks y configuraciones compatibles. El motor RC8 usa staging externo temporal, revisa conflictos y aplica perfil/draft increments in-place; luego RC9 materializa las skills nativas seleccionadas en la raíz. El marcador exterior bloquea el uso durante ambas etapas; si la segunda falla, no se declara éxito: recuperar con backup. No hay nuevos gates aprobados, despliegue o Git. Reinicia Claude Code en **la misma raíz exterior** para recargar definiciones. No abras una carpeta de implementación distinta. Instala dependencias del perfil en la venv de la instancia (terminal humana): por ejemplo `python -m pip install -e '.\mining-analytics[test]'`, o extras del perfil documentados. Java 17 y Spark/Delta según perfil para pruebas físicas. Comprueba `/dea-doctor`, `/dea-start`, `python -m scripts.instance run scripts.profile validate`.

## 5. Extensiones y modificaciones locales

`/dea-create-agent` y `/dea-create-skill` preparan Markdown en el hijo `extensions/`. Los nombres `local-...` no colisionan con componentes comunes. Agents registrados reciben Read/Glob/Grep y default permission mode; skills requieren invocación manual. No añadas secretos, hooks, MCP ni overrides de permisos. Desde terminal humana exterior:

```powershell
python -m scripts.instance extension --kind agents --name local-mining --source 'C:\dev\miproyecto\data-engineering-accelerator\mining-analytics\extensions\mining.md'
# repetir el mismo comando con --confirm-plan '<hash-real>'
```

Tras el registro, la definición está en el hijo y en la raíz nativa. Reinicia en la misma raíz. Para adaptar el texto de un agente/skill común existente a este cliente (sin cambiar frontmatter, herramientas ni permisos), crea una copia revisada en `mining-analytics/extensions/data-architect-reviewed.md` y un JSON bajo `extensions/`, por ejemplo `local-patch.json`:

```json
{".claude/agents/data-architect.md":"extensions/data-architect-reviewed.md"}
```

```powershell
python -m scripts.instance maintenance --proposal 'C:\dev\miproyecto\data-engineering-accelerator\mining-analytics\extensions\local-patch.json'
# revisar y repetir con --confirm-plan '<hash-real>'
```

El cambio humano se aplica a ambas proyecciones y actualiza la huella local; no afecta otro ZIP ni publica nada. Revisa impactos y evidencias antes de continuar. Para restaurar, prepara el archivo original verificado y usa el mismo procedimiento. El registro de overrides se elimina si todos los textos vuelven a la versión oficial. **No se permite modificar scripts, seguridad, manifests, contratos o frontmatter por este comando.** Las mejoras de Core Python requieren mantenimiento del producto oficial y un release validado; no se puede reparar arbitrariamente desde Claude. `/dea-contribute` prepara una propuesta genérica sanitizada; el humano la transfiere al repositorio oficial tras revisión de confidencialidad. No copies material del cliente.

## 6. Actualizar una instancia existente

### Actualización incremental RC9 → RC9.1 (humano)

Si tienes RC9 oficial, usa el paquete `data-engineering-accelerator-RC9.1-update.zip` fuera de tu instancia. Cierra las sesiones y conserva un backup completo privado. Desde PowerShell (ajusta ambas rutas):

```powershell
$update = 'C:\dev\updates\data-engineering-accelerator-RC9.1-update\update.ps1'
$target = 'C:\dev\miproyecto\data-engineering-accelerator'
& $update -Target $target -Preview
& $update -Target $target
```

Confirma `APLICAR` después del preview. El instalador reconstruye un candidato verificado, utiliza el motor de update RC9 para instancias vinculadas, guarda un backup incremental hermano y ejecuta el doctor. No necesitas otro ZIP completo, Git o Claude. `-Verify` comprueba la instalación; `-Rollback -Backup '<ruta-real>'` permite volver a RC9 si los archivos afectados no han cambiado, tras confirmar `RESTAURAR`. Si detecta drift, overrides locales, revisión anterior pendiente o una transacción interrumpida, se detiene: no fuerces ni edites los locks. Consulta README del paquete. En proyectos activos debes revisar impacto y evidencias antes de continuar; no se aprueba ningún Gate. Reabre la misma raíz y pide «Retoma el proyecto y dime dónde estamos». Las actualizaciones futuras requieren una distribución o delta compatible; este paquete es específico RC9→RC9.1.

### Actualización con distribución completa (otras releases)

No reemplaces el ZIP sobre la instancia. Conserva backup privado y cierra las sesiones que escriben. Extrae una versión oficial compatible más reciente en otra carpeta, solo como **fuente temporal de actualización**; no es una segunda sesión de trabajo. Desde la instancia existente:

```powershell
python -m scripts.instance status
python -m scripts.instance update --release 'C:\dev\dea-releases\rc10\data-engineering-accelerator'
# revisa inventario, cambios y confirmación; repite con --confirm-plan '<hash-real>'
```

El update usa el inventario del release, verifica versiones, drift y colisiones, y prepara un delta para ambas capas. El inventario no firma la procedencia; valida el origen del ZIP. Rechaza releases no compatibles, cambios de contratos de perfil/KB y overrides locales sin reconciliar. Preserva extensiones registradas, código/infra/documentación y KB del cliente; no migra esquemas ni dependencias. El delta se aplica con journal y rollback ante excepción ordinaria. En caso de corte abrupto o fallo entre etapas usa backup y recuperación humana; no hay garantía transaccional frente a fallos del OS. La implementación actualizada requiere revalidación de gates/DEV/CI, sin nueva aprobación automática. Usa `python -m scripts.instance run scripts.workspace revalidate --project <ruta-absoluta-hijo> --reviewer <responsable> --evidence <referencia>` solo en terminal humana y repite con hash real cuando corresponda. Reinstala dependencias revisadas y reinicia Code en la misma raíz.

## 7. Compatibilidad y validación

RC8 standalone continúa como modo legacy mediante `scripts.bootstrap`, `scripts.init_project`, `scripts.workspace` y el wizard externo; no fusiona ni importa automáticamente proyectos RC8 existentes dentro de una instancia RC9. En la nueva instancia usa exclusivamente `scripts.instance`. Control Center es opcional, de solo lectura y puede inspeccionar el hijo; no abre una segunda sesión de Claude. El wizard externo se conserva para compatibilidad en un release sin proyecto, no inicializa el modelo RC9. Para importación/migración revisa copia privada y manifiestos con el mantenedor, no regeneres cliente.

Comprueba estado y native hooks desde el host real antes de usar datos reales. La regresión local y los smoke tests no certifican Claude Desktop, VS Code, Windows/macOS, cloud o runtime Spark/Delta. No se implementan plugin, marketplace, MCP cloud, Git obligatorio ni distribución corporativa automática. Revisa `validation-v1.0.0-rc9.md` para resultados medidos.

## RC9.2 — Observability with Claude
Pide: «Utiliza Observability Engineer para revisar los requisitos confirmados, diseñar la solución de logging y preparar las actividades de la fase actual. No apruebes ni despliegues». Sigue `docs/agentic/observability-guide.md` (ruta desde la raíz). Los siete procedimientos son capacidades de diseño/ingeniería, no servicios cloud desplegados. Aplica gates y operaciones humanas existentes; evidencia autorizada únicamente.
