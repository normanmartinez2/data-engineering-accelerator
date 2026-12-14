# RC9.1 — Informe de validación local

Base: ZIP oficial RC9 suministrado en la conversación, inventario de 658 archivos más el manifiesto. Release RC9.1: `1.0.0rc9.post1`, con 661 archivos más el manifiesto. El delta contiene 65 rutas (62 reemplazos y 3 nuevas). Python 3.13.5 / Linux. Pruebas exclusivamente sintéticas y locales, sin llamadas a Claude ni a cloud.

## Suites completadas

| Grupo | Resultado |
|---|---:|
| Contrato conversacional, estructura de repositorio y Agent Guard, repetido sobre versión final | 39 passed |
| Enterprise release, technology profiles, DevOps y context planner | 93 passed |
| Knowledge Base, selección de pruebas locales | 19 passed, 5 deselected |
| Total de esas tres suites seleccionadas, sin sumar la repetición anterior | 151 passed, 0 failed |

Se inició también un grupo de 74 pruebas de bootstrap, RC8/RC9 lifecycle, Inception, Control Center y KB. Fue interrumpido voluntariamente tras observar 21 indicadores de pruebas correctas sin fallo, por duración; no generó un resumen final de pytest. No se suma al total. **No se ha completado la regresión global de RC9.1 (373 pruebas recolectadas)**; los resultados RC9 previos no son evidencia de esta release. La primera ejecución de la prueba adicional de preservación KB falló en su harness, al intentar leer un índice que aún no se había generado. Se corrigió el harness para realizar una búsqueda antes de medir los bytes y se repitió el recorrido completo satisfactoriamente; no se modificó el motor KB.

## Pruebas del actualizador (RC9 original)

- Distribución sin proyecto: preview sin modificaciones, cancelación, rechazo de drift de CLAUDE.md, aplicación, verify, rollback y verify RC9: PASS.
- Instancia vinculada Discovery: creación RC9, extensión local, preview, aplicación, pin y proyección nativa RC9.1, preservación de fuente privada, start/KB status, rollback y verify RC9: PASS.
- Instancia vinculada AWS Glue: activación revisada RC9, extensión local, código cliente, preview, aplicación, marker de revalidación, pin RC9.1, verify, start/KB status, rollback y verify RC9: PASS.
- Repetición sobre AWS Glue con actualizador endurecido y guía final: requisito confirmado y búsqueda SQLite, ledger/índice/gates/código/extensión idénticos inmediatamente después del update; consulta del requisito confirmado, verify, rollback, ledger/gates/código/extensión y lock preservados, verify RC9: PASS. El índice es regenerable por búsqueda; no se exige identidad de sus bytes después de esa operación.
- Payload deliberadamente corrupto: rechazado sin modificación del destino: PASS.
- Doctor final deliberadamente fallido por PATH inválido: rollback automático, RC9 intacta y verify posterior: PASS.
- Política central y settings coincidentes; validación estructural de factory: PASS.
- HTML: 62 módulos, navegación, prompt copiable, generador con proyecto/inc/historia, sin errores JavaScript en Chromium mediante `set_content`: PASS; no es certificación del navegador local del usuario.

## Preservación y decisiones

Idénticos byte por byte al RC9: `scripts/project_kb.py`, `tests/unit/test_project_kb.py`, `config/knowledge.yaml`, `scripts/agent_guard.py`, `config/security-policy.json`, `.claude/settings.json`, `scripts/dev_run.py`, `scripts/increment.py`, `scripts/inception.py` y `profiles/core.yaml`. Sin cambios de permisos de herramientas en los agentes. Diez skills de consulta pasan de invocación manual a disponible para selección del modelo; el resto de workflows sensibles conserva las restricciones. Los cambios funcionales son instrucciones, selección de skills y orden de versiones (PEP 440 post-release de RC9). El actualizador externo utiliza el motor RC9 de actualización coordinada y backup adicional; no es un servicio ni un plugin. El HTML mantiene su nombre RC9 dentro de la distribución por compatibilidad con el Control Center. El lock de release es la referencia de versión del Accelerator para el hijo ya generado; su `pyproject.toml` de negocio no se sobreescribe automáticamente.

## Límites / próximos pasos de validación

- Windows PowerShell y macOS no ejecutados nativamente; probado el motor Python en Linux. Bash syntax check y Python compile check pasan. Claude Desktop, VS Code y selección real de skills no ejecutados; no prometer selección automática infalible. Validar en una instancia sintética con prompts de la guía antes de utilizar fuentes reales.
- No validación Spark/Delta, PyArrow física, cloud, despliegue, aprobación de gates ni Git remoto. No certificación de runtime. Completar la regresión global cuando se disponga del entorno objetivo.
- Actualización específica de la distribución oficial RC9 exacta. Customización de archivos oficiales o overrides locales requieren conciliación humana; las extensiones registradas sí se preservan. No utilizar el parche Git sobre una instancia con proyecto interno. Backup incremental no sustituye backup completo. No garantía de recuperación automática ante apagón, corrupción externa o concurrencia; detener sesiones antes de actualizar y revisar cualquier marcador de transacción pendiente. El paquete no está firmado; el SHA-256 prueba integridad de bytes, no identidad del autor.
- Proyecto activo: revalidación de release pendiente antes de continuar operaciones dependientes; gates/evidencias existentes no se aprueban automáticamente. Sin publicación ni commit/push al GitHub del usuario.
