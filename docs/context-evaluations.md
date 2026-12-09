# Calidad y evaluación vigente

## Ciclo
Durante cada incremento, identificar garantías y suite existentes, ejecutar selección focalizada, corregir y conservar regresiones únicas. Al integrar, incorporar casos útiles en la suite mantenida, consolidar equivalentes solo con evidencia, ejecutar vecinos y gates obligatorios. Un registro vigente aquí; no crear certificados por fase. Conservar evidencias de CI/release/auditoría necesarias y enlazarlas. No confundir ejecución estática, instalación, invocación y efecto.

## Verificación y alcance
| Garantía | Comprobación |
|---|---|
| Catálogo y paquete | node tools/validate-catalog.mjs; python tools/package_plugin.py --output <destino nuevo> |
| Piloto y ciclo global | python -B tests/test_vscode_pilot.py -v (HOME temporal; no perfil real) |
| Inventario de skills y documentos | python -B tests/test_skill_inventory.py -v |
| IDE y continuidad | Protocolo [C05](vscode-pilot.md) |
| Fidelidad de contexto | Evaluación literal local y posterior evaluación semántica comparable |
| Proveedores/candidatos | Validadores locales; no instalación ni aprobación por checker |

CI Windows/Linux de C06.2 (f8174ee) PASS ([ejecución](https://github.com/hola675/NexoHarness-Codex/actions/runs/48291932534)). Optimización de descripciones e instrucciones (50f52b3 y d587462) PASS ([última ejecución](https://github.com/hola675/NexoHarness-Codex/actions/runs/48293056116)). Doctor ampliado y documentación C08.1 (577682b) PASS ([ejecución](https://github.com/hola675/NexoHarness-Codex/actions/runs/48293413695)). C08.2 completa (5f849a7) PASS ([ejecución](https://github.com/hola675/NexoHarness-Codex/actions/runs/48294530466)). C08.3 completa (0d3bd35) PASS ([ejecución](https://github.com/hola675/NexoHarness-Codex/actions/runs/48295308553)). La primera distribución global 0.11.0 requiere su propia CI. C05 runtime, evaluación de comportamiento de skills y C06 instalación real en perfil de usuario: NOT_RUN.

Antecedente recuperable: 2026-10-26, CLI 0.164.0-alpha.11.1, marketplace y paquete de tres skills (8 archivos, SHA-256 fuente/caché iguales) en CODEX_HOME aislado; dos ZIP de la misma fuente con hash local igual en Python 3.14.9. Doctor/catalog y parser PowerShell comprobados entonces. No transfiere PASS al plugin actual ni demuestra Desktop/IDE. Evidencia detallada en Git de la revisión 479b3bf, docs/codex-desktop-compatibility.md y docs/packaging.md.

## Distribución instalable
C06.3: el workflow construye el ZIP Windows a partir del commit de la rama validada, con inventario de blobs, SHA-256 por archivo y checksum exterior. No se incluyen credenciales, historiales, repositorio .git, hooks o ejecutables externos. El test de empaquetado usa la suite existente desde la extracción: instalación/retirada/reinstalación y fixture global, doctor estático y preview del lanzador CMD en HOME temporal. No acredita sesión real de Codex ni firma digital del paquete. Artefacto de CI retenido 30 días; no confundirlo con una release pública.

## Recuperación de instalación global
La suite existente prueba preview sin escritura, colisiones, instalación/retiro/reinstalación, drift, actualización de delta, no-op, interrupción simulada, reanudación, reversión y preservación de contenido inesperado. Se añadieron casos de alta/baja de componentes y reversión después de publicar manifiesto; resultado PASS en Windows/Linux (91a8be7, run 48291783401). El HOME sintético y la excepción inyectada no acreditan recuperación física de corte eléctrico ni configuración real de Codex. Comprobar filesystem NTFS, quiescencia y origen único en el equipo antes de usar el instalador.

## Contexto
```powershell
node tools/evaluate-context.mjs evals/fixtures/baseline.txt evals/fixtures/candidate.txt evals/fixtures/required-facts.txt --json
```
Lee UTF-8 (máximo 10 MiB por entrada), informa bytes, líneas y frases requeridas, falla si falta una frase en cualquiera de las entradas; sin red ni historial. Es cribado literal, no prueba de significado, calidad o tokens facturados. Fixtures sintéticas. Para una optimización real, comparar misma tarea, modelo, versión, entradas/permisos, resultado, fidelidad, errores, retrabajo y uso disponible. Preservar detalle recuperable. No afirmar ahorro sin medición.

## Compatibilidad nativa y presupuesto
El doctor --static --json informa tamaño UTF-8 y caracteres de metadatos fuente, longitud de descripciones y plantilla global; separa CLI e IDE PENDING y Desktop N/A; no ejecuta Codex, no mide tokens ni catálogo habilitado. Según documentación, lista inicial de skills usa hasta 2% de ventana o 8000 caracteres si desconocida; skills.max_context_tokens permite ajustar hasta 10000 tokens. Descripciones pueden truncarse y skills omitirse. No aumentar presupuesto sin medir. C08.1 revisó 49 descripciones, redujo 13 de 2095 a 1317 caracteres (incluye comillas YAML; -37,1% en ese subconjunto) y plantilla global de 3023 a 1897 caracteres (-37,2%), manteniendo cuerpos técnicos y referencias. Las otras 36 descripciones se conservaron. No equivale a reducción de tokens ni a calidad de activación acreditada. El doctor --global-discovery opcional detecta candidatos por nombre en carpetas directas de usuario/proyecto y ausencia de perfiles por archivo, no catálogo efectivo; prueba sintética read-only incorporada a test_skill_inventory.py. Validación runtime de activación positiva/negativa pendiente. Probar catálogo global visible, nombres duplicados, activación positiva/negativa y efecto. Comparar escenarios mínimos y completos sin instalar copias simultáneas ni duplicar suites. Medir modelo/esfuerzo, tarea, tiempo, tokens si expuestos y retrabajo. Mantener evidencia vigente por superficie (CLI e IDE), perfil y revisión; no trasladar PASS de uno a otro. Revisar /compact y reapertura preservando identidades/pendientes. Hook opcional solo si evidencia de brecha y pruebas de confianza, compatibilidad, timeout, fallo y ausencia de efectos inesperados; no certificar con log del hook.

## Goal y continuidad
C08.2 conserva 49 skills; cuatro procedimientos actualizados y cuatro escenarios especializados adicionales en la matriz existente. El test de inventario valida que todos los escenarios tengan entrada, criterio y NOT_RUN; no certifica comportamiento del modelo. El piloto contrasta Goal activo/cierre real, pausa/reanudación si observable, delegación, compactación, reapertura y huellas de archivos para detectar repetición de implementación. No activar hooks para simular cumplimiento. Se amplió test_vscode_pilot.py con actualización de AGENTS.md solo si es administrado y no tiene drift, y conservación de config/AGENTS ajenos; CI de ese incremento PASS. No se ha ejecutado Goal real ni instalado el harness en el perfil del usuario.

## Observabilidad selectiva C08.3
Sin hooks instalados, OTel habilitado por el harness ni nuevo servicio de registro. El piloto debe demostrar una carencia antes de introducir automatización. Preferir panel/estado nativo, diff, resultados de pruebas y CI. En CLI, el resumidor local procesa un flujo JSONL UTF-8 explícito de codex exec --json por invocación; no abre sesiones privadas ni retiene payloads. Limita la entrada a 32 MiB y cada línea a 1 MiB. Contabiliza turnos, errores, comandos observados y uso reportado por turnos completados; los campos ausentes permanecen desconocidos y se informa cobertura. No sumar caché o razonamiento otra vez a entrada/salida. Un flujo completo no acredita exit code de Codex, facturación, cobertura de subagentes ni éxito de pruebas. Un comando no cero puede ser una prueba negativa esperada. Un fallo observado o secuencia incompleta/ambigua no se certifica. La suite existente incluye casos sintéticos de métricas, privacidad, fallo, truncamiento lógico y entrada inválida. El consumo real en ambos clientes sigue NOT_RUN; el resumidor CLI no mide automáticamente VS Code.

## Evaluaciones de skills
Fuente: evals/skills/cases.json. Casos positivos, negativos y especializados son definiciones NOT_RUN, no certificados. Distinguir descubrimiento, invocación, consulta, aplicación y efecto real. Registrar resultados observados por criterio y revisión, no alterar definiciones para aprobar. Ver [catálogo](skills-migration.md).
