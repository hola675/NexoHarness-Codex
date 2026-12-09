---
name: desktop-tauri
description: "Implementa integración nativa Tauri confirmada, Rust, IPC, WebView y distribución."
---

<!-- Versión 0.2.0 | 2026-12-09 -->

# Procedimiento

- Inspecciona Cargo, lockfile, versión Tauri, config y targets; para Tauri 2 verifica API, capabilities y permisos de plugins efectivos, no extrapolar desde v1.
- Define frontera Rust/JS, serialización, validación de comandos, autorización y errores; no habilitar shell/filesystem amplios por comodidad.
- Comprueba WebView y dispositivos reales, ciclo de vida, rutas de datos, offline y actualizaciones.
- Compila en toolchain/target autorizado, revisa dependencias, artefactos, firma y empaquetado.
- Ante proxy/TLS diagnostica cadena de confianza sin desactivar validación.
- Declara por separado build host y pruebas del target.

Aplica AGENTS.md, alcance y permisos efectivos. Usa solo las herramientas necesarias. No cargues otras skills por rutina; si existe una brecha distinta, selecciona el procedimiento pertinente. Entrega evidencia y límites sin inventar ejecución.

## Conocimiento bajo demanda

IPC, capacidades Tauri 2, targets nativos, periféricos, compilación y distribución. Consulta [referencia especializada](references/native-platforms.md) únicamente cuando corresponda; usa las secciones necesarias. No cargar todas las referencias ni exigirla para ajustes rutinarios. Si falta evidencia, marca el criterio no verificado.
