# Forja Native Desktop & Mobile Engineering
Versión 0.1.0 | 2026-12-09

## Identidad de plataforma
Confirmar Tauri/CLI/Rust/Cargo efectivos, manifiestos, lockfiles, plugins, frontend, target triple o ABI, linker, toolchain y SDK. Separar Windows (arquitectura, WebView2, herramientas MSVC si aplican), Linux (distribución, libc, WebKitGTK y dependencias) y Android (minSdk, targetSdk, compileSdk, ABI, SDK/NDK/JDK, WebView y ciclo de vida). Verificar documentación primaria correspondiente a versiones reales. No deducir compatibilidad Android o de un WebView antiguo a partir de una compilación Windows. Para TPV con recursos escasos identificar RAM, espacio, entrada y periféricos reales. No seleccionar Tauri ni migrar otro framework sin decisión autorizada.

## IPC y capacidades
Separar interfaz y acceso nativo mediante comandos registrados y contratos tipados; validar entradas, rutas canónicas, tamaños, autorización por actor/ámbito y errores serializables del lado nativo. Revisar exposición efectiva de comandos propios, permisos de plugins, scopes y capacidades combinadas de ventanas/webviews, orígenes locales/remotos y CSP. Un permiso de plugin o CSP no sustituye autorización de negocio. No habilitar shell arbitrario, filesystem general o comodines para resolver errores. Mantener trabajo costoso fuera del hilo UI según runtime; tratar cancelación y resultados inciertos según dominio. No introducir plugins sin brecha, soporte del target, licencia y mantenimiento.

## Dispositivos y ciclo de vida
Seleccionar adaptadores por plataforma únicamente si hay diferencias reales de ABI, rutas, permisos, hardware o APIs. Para impresión, escáner u otro periférico, verificar fabricante, SDK/protocolo, versión y acceso autorizado. Un mock no demuestra impresión física. Conservar funcionamiento sin capacidad opcional mediante fallback explícito; no simular éxito en producción. Probar suspensión, reanudación, cierre, reinicio y persistencia de operaciones pendientes cuando afecten garantías. No modificar configuración de dispositivos, permisos o controles físicos sin autorización.

## Build y diagnóstico
Distinguir resolución, descarga, scripts, frontend, Cargo, compilación, linker, generación nativa, empaquetado e instalación. Identificar endpoint y error sanitizado; contrastar DNS, proxy por proceso, CA, reloj y TLS sin desactivar validación ni exponer credenciales. Lockfile fijado no implica caché disponible; modo offline solo funciona si las dependencias necesarias están presentes. No regenerar lockfiles, borrar cachés o reinstalar toolchain por rutina. Separar diagnóstico local de cambio global autorizado.

## Release nativo
Identificar formato soportado por versión y target: instalador Windows, paquete Linux, APK o AAB Android según canal (AAB no es un APK directamente instalable). Conservar identificador de aplicación, versión, rutas de datos, firma y canal. Distinguir firma de plataforma y del actualizador; comprobar paquete final, procedencia y digest. No generar claves, firmar, instalar ni publicar sin autorización aplicable. Actualización: probar versión soportada, proceso activo, bloqueo, poco espacio e interrupción cuando materiales. Coordinar esquema y retorno con Prisma; no desinstalar o borrar datos para ocultar fallo. Portable no equivale a cero escrituras. Distribución offline requiere prerrequisitos y prueba sin red.

## Evidencia
Matriz por target y versión: configuración, build frontend/Rust, IPC permitido/denegado, artefacto, instalación limpia, actualización, arranque y objetivo funcional. Probar ABI o firma incompatible, dependencia ausente y recuperación cuando pertinentes. Registrar comandos, revisión, artefacto/hash, entorno y resultado. Distinguir compilado de instalado y probado; NOT_RUN/BLOCKED si falta dispositivo o capacidad. Si el mismo agente construye y revisa, comprobación separada del delta.
