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

CI Windows/Linux del commit 98c6ba788d7a603ca9968ba9e368af36d42f91a7 (0.9.0): PASS ([ejecución](https://github.com/hola675/NexoHarness-Codex/actions/runs/48286906768)). Catálogo, preparación portable, inventario y empaquetado. C08 (af15977) pasó CI Windows/Linux ([ejecución](https://github.com/hola675/NexoHarness-Codex/actions/runs/48288420124)); alcance CLI/IDE (1385539) PASS; instalador global y fixture sin copias (9e4e1cc) PASS ([ejecución](https://github.com/hola675/NexoHarness-Codex/actions/runs/48290785768)); actualización y recuperación inicial (e51fb79) PASS ([ejecución](https://github.com/hola675/NexoHarness-Codex/actions/runs/48291639446)). Los casos adicionales de frontera del manifiesto (91a8be7) y la revisión documental requieren su propia CI. C05 runtime, evaluación de comportamiento de skills y C06 instalación real en perfil de usuario: NOT_RUN.

Antecedente recuperable: 2026-10-26, CLI 0.164.0-alpha.11.1, marketplace y paquete de tres skills (8 archivos, SHA-256 fuente/caché iguales) en CODEX_HOME aislado; dos ZIP de la misma fuente con hash local igual en Python 3.14.9. Doctor/catalog y parser PowerShell comprobados entonces. No transfiere PASS al plugin actual ni demuestra Desktop/IDE. Evidencia detallada en Git de la revisión 479b3bf, docs/codex-desktop-compatibility.md y docs/packaging.md.

## Recuperación de instalación global
La suite existente prueba preview sin escritura, colisiones, instalación/retiro/reinstalación, drift, actualización de delta, no-op, interrupción simulada, reanudación, reversión y preservación de contenido inesperado. Se añadieron casos de alta/baja de componentes y reversión después de publicar manifiesto; resultado pendiente para esa revisión. El HOME sintético y la excepción inyectada no acreditan recuperación física de corte eléctrico ni configuración real de Codex. Comprobar filesystem NTFS, quiescencia y origen único en el equipo antes de usar el instalador.

## Contexto
```powershell
node tools/evaluate-context.mjs evals/fixtures/baseline.txt evals/fixtures/candidate.txt evals/fixtures/required-facts.txt --json
```
Lee UTF-8 (máximo 10 MiB por entrada), informa bytes, líneas y frases requeridas, falla si falta una frase en cualquiera de las entradas; sin red ni historial. Es cribado literal, no prueba de significado, calidad o tokens facturados. Fixtures sintéticas. Para una optimización real, comparar misma tarea, modelo, versión, entradas/permisos, resultado, fidelidad, errores, retrabajo y uso disponible. Preservar detalle recuperable. No afirmar ahorro sin medición.

## Compatibilidad nativa y presupuesto
El doctor --static --json informa tamaño UTF-8 de metadatos de skills fuente y separa CLI e IDE PENDING y Desktop N/A; no ejecuta Codex, no mide tokens ni catálogo habilitado. Según documentación, lista inicial de skills usa hasta 2% de ventana o 8000 caracteres si desconocida; skills.max_context_tokens permite ajustar hasta 10000 tokens. Descripciones pueden truncarse y skills omitirse. No aumentar presupuesto sin medir. Probar catálogo global visible, nombres duplicados, activación positiva/negativa y efecto. Comparar escenarios mínimos y completos sin instalar copias simultáneas ni duplicar suites. Medir modelo/esfuerzo, tarea, tiempo, tokens si expuestos y retrabajo. Mantener evidencia vigente por superficie (CLI e IDE), perfil y revisión; no trasladar PASS de uno a otro. Revisar /compact y reapertura preservando identidades/pendientes. Hook opcional solo si evidencia de brecha y pruebas de confianza, compatibilidad, timeout, fallo y ausencia de efectos inesperados; no certificar con log del hook.

## Evaluaciones de skills
Fuente: evals/skills/cases.json. Casos positivos, negativos y especializados son definiciones NOT_RUN, no certificados. Distinguir descubrimiento, invocación, consulta, aplicación y efecto real. Registrar resultados observados por criterio y revisión, no alterar definiciones para aprobar. Ver [catálogo](skills-migration.md).
