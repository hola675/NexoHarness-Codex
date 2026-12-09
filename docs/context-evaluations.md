# Calidad y evaluación vigente

## Ciclo
Durante cada incremento, identificar garantías y suite existentes, ejecutar selección focalizada, corregir y conservar regresiones únicas. Al integrar, incorporar casos útiles en la suite mantenida, consolidar equivalentes solo con evidencia, ejecutar vecinos y gates obligatorios. Un registro vigente aquí; no crear certificados por fase. Conservar evidencias de CI/release/auditoría necesarias y enlazarlas. No confundir ejecución estática, instalación, invocación y efecto.

## Verificación y alcance
| Garantía | Comprobación |
|---|---|
| Catálogo y paquete | node tools/validate-catalog.mjs; python tools/package_plugin.py --output <destino nuevo> |
| Piloto portable | python -B tests/test_vscode_pilot.py -v |
| Inventario de skills y documentos | python -B tests/test_skill_inventory.py -v |
| IDE y continuidad | Protocolo [C05](vscode-pilot.md) |
| Fidelidad de contexto | Evaluación literal local y posterior evaluación semántica comparable |
| Proveedores/candidatos | Validadores locales; no instalación ni aprobación por checker |

CI Windows/Linux del commit edc3b373665964bfc71bce475b38764369e0b91d: PASS ([ejecución](https://github.com/hola675/NexoHarness-Codex/actions/runs/48286525811)). Incluye catálogo, preparación portable, inventario de skills y documentos canónicos, y empaquetado. Consolidación documental 548e3a1: PASS (run 48286277969). Revisión 0.9.0 posterior requiere ejecución propia. C05 runtime, evaluación de comportamiento de skills y C06 instalación completa: NOT_RUN.

Antecedente recuperable: 2026-10-26, CLI 0.164.0-alpha.11.1, marketplace y paquete de tres skills (8 archivos, SHA-256 fuente/caché iguales) en CODEX_HOME aislado; dos ZIP de la misma fuente con hash local igual en Python 3.14.9. Doctor/catalog y parser PowerShell comprobados entonces. No transfiere PASS al plugin actual ni demuestra Desktop/IDE. Evidencia detallada en Git de la revisión 479b3bf, docs/codex-desktop-compatibility.md y docs/packaging.md.

## Contexto
```powershell
node tools/evaluate-context.mjs evals/fixtures/baseline.txt evals/fixtures/candidate.txt evals/fixtures/required-facts.txt --json
```
Lee UTF-8 (máximo 10 MiB por entrada), informa bytes, líneas y frases requeridas, falla si falta una frase en cualquiera de las entradas; sin red ni historial. Es cribado literal, no prueba de significado, calidad o tokens facturados. Fixtures sintéticas. Para una optimización real, comparar misma tarea, modelo, versión, entradas/permisos, resultado, fidelidad, errores, retrabajo y uso disponible. Preservar detalle recuperable. No afirmar ahorro sin medición.

## Evaluaciones de skills
Fuente: evals/skills/cases.json. Casos positivos, negativos y especializados son definiciones NOT_RUN, no certificados. Distinguir descubrimiento, invocación, consulta, aplicación y efecto real. Registrar resultados observados por criterio y revisión, no alterar definiciones para aprobar. Ver [catálogo](skills-migration.md).
