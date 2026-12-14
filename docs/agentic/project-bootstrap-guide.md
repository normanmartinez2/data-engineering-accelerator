# DEA Project Bootstrap — RC9.1

> **RC9.1 — variante candidata Python 3.14:** se amplía el rango declarado para instalación, actualización, Bootstrap, doctor, Knowledge Base y herramientas estructurales. La ejecución real en Python 3.14.6/Windows todavía debe validarse. No se modifica la versión de Python del runtime físico Spark/Glue/Delta (3.11). Las dependencias opcionales pueden requerir su propio entorno. Las pruebas anteriores de RC9.1 corresponden a Python 3.13.5 y no certifican esta variante. Los proyectos ya generados conservan su propio `pyproject.toml` de negocio.

## RC9.1 — Trabajar conversando con Claude

El flujo principal es lenguaje natural. Abre la misma raíz de la instancia y explica tu objetivo; Claude consulta el estado, elige agentes/skills y ejecuta los scripts permitidos mediante el runner del proyecto. Los bloques CLI son referencias técnicas, salvo los pasos señalados como humanos (aprobación, activación, sincronización, registro, actualización, publicación y DEV autorizado). No los memorices ni los ejecutes rutinariamente. Consulta [Conversational Playbook](conversational-playbook.md). Si el guard bloquea una acción, no lo eludas.

**Ejemplo de prompt:** «Comprueba el entorno y guíame para crear un proyecto nuevo». Usa `/dea-init` explícitamente para iniciar, confirma el preview; luego «Retoma el proyecto».


## Objetivo

Usar el ZIP como entorno autocontenido por cliente. Una extracción, un proyecto interno, una carpeta abierta desde inicio a fin. No se requiere plugin, repositorio, wizard ni Factory externa. No usar `/init` nativo.

## 1. Extraer y preparar

Ejemplo Windows: extrae la carpeta `data-engineering-accelerator` en `C:\dev\miproyecto\`. Abre la raíz que contiene `CLAUDE.md`, `.claude`, `scripts`, `profiles` y `pyproject.toml` (no el padre `miproyecto`). No sobrescribas otra versión ni extraigas en un Git existente.

```powershell
cd 'C:\dev\miproyecto\data-engineering-accelerator'
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[verification]"
python -m scripts.instance doctor
```

Linux/macOS: `python3.11 -m venv .venv`, `source .venv/bin/activate`. Python 3.11 recomendado para runtime físico; 3.12–3.14 para tooling estructural (3.14 candidato pendiente de validación nativa). Venv + PyYAML 6 + SQLite FTS5; verification añade pytest, nbformat, boto3. Dependencias de runtime/parser según perfil. Claude Code actualizado (hooks exec-form args y onFailure:block, >=2.1.295), permisos normales, PATH del host igual al Python preparado. Git/CLI no son requisitos para crear proyecto; el host Claude debe estar autenticado y autorizado. No uses credenciales cloud del operador en Claude.

## 2. Abrir la instancia (elige tu interfaz)

- Claude Desktop: Code → sesión local → seleccionar exactamente `C:\dev\miproyecto\data-engineering-accelerator` (no Chat ni Claude Project de documentos).
- VS Code: File → Open Folder → misma raíz → extensión oficial Claude Code o terminal integrada con `claude`.
- CLI: terminal humana activada → raíz de instancia → `claude`.

Las tres rutas usan las definiciones nativas locales. No se ha certificado aún su comportamiento nativo; comprueba skills y hooks con datos sintéticos. Una venv activa en otro terminal no cambia automáticamente el PATH de Desktop.

## 3. Crear el proyecto

En Claude Code:

```text
/dea-doctor
/dea-init
```

Indica código `mining-analytics`, tipo greenfield (o evolution, migration, assessment-only), delivery mode standard (o lightweight, enterprise), opciones provisionales CI/CD pending, infra pending y delivery manual. Alias y descripción opcionales, no secretos. No solicita padre: el destino es `C:\dev\miproyecto\data-engineering-accelerator\mining-analytics`. Revisa preview (opciones, ruta, perfil null, huella) y confirma explícitamente en un mensaje posterior. Se crea la estructura neutral sin Git, cloud, perfil ni incrementos. Si falla, no reintentes sobre un destino parcial. La instancia se vincula a ese código y rechaza otro. Otro cliente = nueva extracción en `C:\dev\miproyecto2\`.

Alternativa sin LLM, desde raíz exterior:

```powershell
python -m scripts.instance preview --name mining-analytics --project-type greenfield
python -m scripts.instance create --name mining-analytics --project-type greenfield --confirm-plan '<hash-real>'
```

Usa exactamente las opciones del preview y el hash devuelto. El hash detecta cambios; no es firma del humano. El CLI no instala paquetes, inicia Git, llama a cloud ni autoriza gates.

## 4. Continuar SIN cambiar de carpeta

Desde la misma sesión Claude Code ejecuta `/dea-start`. Al día siguiente abre la misma raíz y ejecuta `/dea-start`. Obtiene project_path, configuración, KB counts, estado de Inception/incrementos/gates registrados, no todo el historial ni decisiones automáticas. Usa `/dea-status`, `/dea-version`, `/dea-diff`, `/dea-extensions` para consultas. Rutas de archivos siempre prefijadas con `mining-analytics/` o absolutas dentro del hijo. Para scripts usa el runner:

```powershell
python -m scripts.instance run scripts.context_plan --global-discovery
python -m scripts.instance run scripts.project_kb status
```

Los argumentos de los scripts son relativos al hijo; no a la raíz exterior. Mantén archivos del cliente dentro del hijo. No uses `cd` en Claude ni comandos directos de scripts de cliente en raíz. Las operaciones no cubiertas por el runner, aprobaciones y ejecución cloud se hacen en terminal humana independiente. Los procedimientos heredados usan rutas relativas al hijo.

## 5. Discovery → Inception → implementación

Incorpora material autorizado con `/kb-ingest`, usa planes de contexto y propón tecnología/roadmap. El humano revisa el snapshot exacto; assessment-only finaliza en recomendaciones. `/dea-activate` prepara el procedimiento. Tras backup, con sesiones que escriben cerradas, en terminal humana exterior:

```powershell
python -m scripts.instance run scripts.inception check
python -m scripts.instance activate
python -m scripts.instance activate --confirm-plan '<hash-real>'
```

La carpeta interna no cambia. Se incorporan perfil, workpacks en borrador y skills seleccionadas a ambas capas nativas. Reinicia Code en la **misma raíz exterior** (no el hijo). Instala dependencias revisadas del perfil, ejecuta doctor/start y continúa G0–G6 por incremento. No se aprueba ni despliega automáticamente. Ver [Self-Contained Instance Guide](self-contained-instance-guide.md) y [Shared Workspace Guide](shared-workspace-guide.md).

## 6. Diagnóstico y límites

Doctor comprueba Python, PATH, PyYAML, FTS5, inventario de perfil, policy/settings y cuatro probes directos del hook. En instancia inicializada añade binding, lock, proyecciones nativas y doctor del hijo. No repara, no instala ni certifica host nativo. Si detecta drift o transacción interrumpida, para, usa terminal independiente y backup. No relajes permisos ni edites locks. Un skip de test no es pass. Usa `python -m scripts.instance start` si el slash no aparece; verifica que abriste la raíz exacta y que Claude carga `.claude/skills`. Comprueba bloqueo de una edición protegida y consulta de un archivo autorizado en una instancia sintética. No pruebes mediante operaciones cloud.

Modo legacy externo: `scripts.bootstrap preview/create --parent` y `scripts.init_project` siguen disponibles en una distribución no vinculada para compatibilidad y pruebas, y generan un workspace independiente. En esos workspaces los comandos `scripts.X` funcionan directamente. No son el flujo RC9 por defecto. No hay importación automática de proyectos RC8, plugin ni runtime/cloud/native UI certificados.

Para actualizar RC9 existente, utiliza el instalador incremental descrito en [Self-Contained Instance Guide](self-contained-instance-guide.md#6-actualizar-una-instancia-existente), no descomprimas encima.
