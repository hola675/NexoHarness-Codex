---
name: windows-powershell
description: "Construye o diagnostica PowerShell, CMD y conectividad Windows con efectos operativos."
---

<!-- Versión 0.1.0 | 2026-12-09 -->

# Procedimiento

- Confirma Windows, PowerShell 5.1/7, arquitectura, usuario y rutas; usa -LiteralPath y argumentos explícitos, respeta junctions/symlinks y ACL.
- Para scripts mutantes usa preview/ShouldProcess cuando pertinente, preflight y escrituras idempotentes; controla $ErrorActionPreference y $LASTEXITCODE de nativos.
- No eleves privilegios ni cambies proxy/firewall/TLS globalmente sin autorización.
- Diagnostica DNS, ruta, TCP, proxy y TLS por capas; un puerto abierto no prueba servicio correcto.
- Prueba con destino descartable, negativos, codificación y espacios en rutas; registra comandos y salidas relevantes.

Aplica AGENTS.md, alcance y permisos efectivos. Usa solo las herramientas necesarias. No cargues otras skills por rutina; si existe una brecha distinta, selecciona el procedimiento pertinente. Entrega evidencia y límites sin inventar ejecución.
