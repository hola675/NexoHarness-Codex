# Forja Linux Platform & Operational Resilience
Versión 0.1.0 | 2026-12-09

## Plataforma y restricciones
Identificar host, distro/versión, CPU/ABI, kernel/libc, shell/init, runtime, usuario, namespace, contenedor/VM, mounts, recursos, energía, conectividad y ventanas de mantenimiento. Distinguir declarado de observado. Comparar conservar, adaptar o sustituir con compatibilidad, aislamiento, recursos, mantenimiento y recuperación. Contenedor no resuelve automáticamente incompatibilidad de kernel/ABI ni acredita seguridad. No imponer cloud, systemd o Docker.

## Sistemas y automatización
Diagnosticar estado efectivo del servicio, binario, dependencias, identidad y configuración; si existe systemd, considerar unidad, drop-ins y logs acotados. Orden de arranque no garantiza readiness; activo no equivale a funcional. Inspeccionar espacio/inodos, I/O, memoria, CPU, límites cgroup, mounts, UID/GID, ACL y controles MAC/sandbox según síntoma. No aplicar chmod 777, root, deshabilitar SELinux/AppArmor ni borrar logs/datos a ciegas. Si contenedor existente, verificar digest, usuario, volumen, recursos, red y salud; no usar privilegiado para ocultar problema.
Scripts: contrato POSIX sh/Bash, quoting y estados de salida/pipelines; set -e no cubre todos los fallos. Validar entradas, destino, propiedad y enlaces. Plan sin efectos ocultos, cambio mínimo, respaldo/retorno, validación de configuración y fuente canónica. Reload/restart según soporte y autorización; no editar salida generada ni cambiar paquetes, mounts, privilegios o servicios por ensayo.

## Network Intelligence
Separar proceso/namespace, interfaz, ruta y retorno, DNS, transporte, proxy, TLS y protocolo de aplicación; distinguir acceso local, tránsito, NAT y cliente real. No inferir disponibilidad por ping o socket. Elegir inspección de menor impacto y conservar políticas de seguridad. Antes de mutar red, registrar configuración, impacto, propietario, autorización y retorno. En entorno OT respetar canales aprobados y no intervenir actuadores, watchdogs, interlocks ni lógica de control fuera de alcance.

## Resiliencia e incidentes
Definir funciones esenciales, dependencias críticas, estado persistente, normal/degradado/no disponible/recuperación y condición de retorno. Separar contención, diagnóstico, mitigación, recuperación y causa raíz. Priorizar acción reversible, conservar evidencia, evitar reintentos sin límite. Runbook mínimo: destino, responsable, autorización, precondición, pasos, postcondición, parada, retorno y escalado. Tras interrupción, reconciliar identidades y efectos con Nexo/Prisma; no relanzar si ejecutor anterior puede producir efecto sin protección efectiva.
Tras restaurar, verificar integridad, permisos/revocaciones actuales, bajas, retenciones, colas, operaciones inciertas y autoridad antes de reabrir tráfico o tareas. Health/readiness no libera esa barrera. Si falta garantía, mantener aislada función afectada. No provocar fallo físico ni ensayar producción por rutina.

## Evidencia
Comparar pre/post, configuración, proceso, logs, dependencia y objetivo funcional. En fixture autorizado probar caída de servicio, red, dependencia, disco insuficiente, respaldo inválido, interrupción y retorno fallido según impacto. Verificar degradación fiel, datos, ausencia de duplicados y recuperación. Registrar comandos/entorno, observaciones y tiempos solo medidos; NOT_RUN/BLOCKED si falta capacidad. Entregar a Codex alcance, riesgos y recuperación.
