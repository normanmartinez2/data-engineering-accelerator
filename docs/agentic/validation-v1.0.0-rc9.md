# RC9 — Informe de validación local

Base: ZIP RC8 proporcionado por el usuario (654 archivos). Release RC9: 659 archivos, 61 módulos HTML, 46 skills comunes, 11 roles centrales y 4 perfiles. 371 tests recogidos (`pytest --collect-only`).

## Resultado de regresión

**Suite completa ejecutada en grupos independientes.** 365 passed, 0 failed, 6 skipped en grupos no solapados terminados.

Entorno: Linux, Python 3.13.5, pytest 9.0.2 (el extra de instalación documentado fija pytest 8.x; se utilizó el entorno disponible). PySpark y PyArrow no instalados. Las validaciones físicas de perfiles requieren Python 3.11 y dependencias de cada perfil.

| Grupo | Passed | Failed | Skipped | Tiempo |
|---|---:|---:|---:|---|
| unit-final | 179 | 0 | 6 | 82.69s (0:01:22) |
| profiles | 121 | 0 | 0 | 150.30s (0:02:30) |
| new | 9 | 0 | 0 | 341.38s (0:05:41) |
| lifecycle | 56 | 0 | 0 | 385.49s (0:06:25) |

La primera pasada de `test_rc9_instance.py` obtuvo 9 passed en 282.52 s antes del cierre final de documentación y fixtures. La primera pasada de los tests unitarios heredados obtuvo 165 passed, 14 failed y 6 skipped: los 14 fallos procedían de fixtures del guard sin `config/security-policy.json` en su workspace temporal. Se adaptó el fixture para proporcionar la política real; se conservaron todas las aserciones y no se relajó la política. La comprobación dirigida posterior obtuvo 34 passed. El resultado `unit-final` corresponde a la repetición del grupo completo con el fixture corregido. Los grupos se ejecutaron sobre copias aisladas de la distribución; no representan una única ejecución temporal. Los grupos bootstrap e interfaces solapan parte de lifecycle y no se suman si este último termina.

## Evidencias funcionales

- Primera suite RC9: inicialización neutral, preview/hash, un único hijo, colisión/traversal, ausencia de Git, dos instancias independientes, enrutamiento del guard, activación de AWS Glue, Databricks, Fabric y Azure Native, preservación de archivo privado, proyección nativa, agentes/skills locales, mantenimiento de Markdown, actualización sintética a RC10 de ambas capas, revalidación e interrupción fail-closed: 9 pruebas correctas.
- ZIP extraído en ruta con espacios: preview/create/start, runner KB y doctor exterior/interior correctos; no se creó otro workspace externo.
- Prueba adicional sobre ZIP extraído: ingesta autorizada de texto sintético, registro y revisión humana simulada, activación AWS Glue, búsqueda y auditoría correctas; 1 fuente/1 requisito confirmado y SHA-256 del ledger idéntico antes/después.
- `scripts/project_kb.py`, `tests/unit/test_project_kb.py`, `config/knowledge.yaml`: idénticos byte a byte a RC8.
- Política y settings coherentes (`python -m scripts.security_policy`), validación estructural de perfiles y doctor correctos. La ejecución directa de hooks comprueba allow/deny, no un host nativo Claude.
- HTML: sintaxis JS comprobada, 61 módulos; Chromium headless con `set_content` (apertura `file://` bloqueada por la política del entorno), navegación, configuración, generación de comandos Windows y Control Center conectado al hijo; sin errores JS observados. No se certifica apertura de archivo local en el navegador del usuario.
- ZIP: 659 entradas bajo `data-engineering-accelerator/`, sin niveles adicionales; comprobación CRC e inventario SHA-256. Parche para repositorio oficial, aplicado contra una copia del ZIP RC8; no se publicó ni actualizó el repositorio del usuario.

## Límites / decisiones

- RC9 conserva los motores RC8 en un hijo canónico y proyecta las definiciones nativas necesarias en la raíz exterior. No es un plugin, ni carga dinámicamente un Core remoto. El staging temporal no es un segundo workspace de trabajo. Una instancia solo admite un cliente; no hay Git obligatorio al bootstrap.
- El mantenimiento local soportado se limita a texto de agentes/skills comunes existentes sin cambios de frontmatter, y extensiones registradas. Cambios del Core Python, contratos, perfiles oficiales y seguridad requieren producto oficial/entrega revisada. No hay migración automática desde un proyecto RC8 existente ni actualización incompatible de esquemas/dependencias. Wizard externo permanece legacy; Control Center es opcional, de consulta.
- Las operaciones de ciclo de vida protegidas requieren terminal humana independiente y hashes reales. Las transacciones tienen rollback ordinario; el marcador exterior exige recuperación humana o backup ante interrupciones. Los hooks son controles heurísticos, no sandbox OS/DLP; los ejecutables locales tienen los permisos de la cuenta. No desactivar el guard, usar aislamiento OS y no entregar credenciales del operador a Claude.
- Claude Desktop Code, extensión VS Code, Claude CLI nativo, Windows/macOS y servicios cloud reales **no certificados** en este entorno. Se mantienen los requisitos de validación local física, aprobaciones y DEV/CI/CD. Git puede ser necesario por estrategia de entrega aunque no sea necesario para inicializar. Validar host y PATH, reiniciar Code en la misma raíz tras activación/registro/actualización.

## Repetición recomendada en Windows

Desde la raíz exterior extraída y antes de inicializar, con Python 3.11 y entorno virtual activo:

```powershell
python -m pip install -e ".[verification]"
python -m scripts.instance doctor
python -m pytest -q -rs -p no:randomly --tb=short
```

Después realiza `/dea-init`, `/dea-start` y la comprobación de permisos con datos sintéticos, primero en una instancia desechable. La regresión no autoriza gates ni despliegues reales.
