---
name: implementation-discipline
description: "Construye cambios funcionales completos, incrementales y mantenibles; usar al implementar, corregir o refactorizar comportamiento no trivial."
---

<!-- Versión 0.2.0 | 2026-12-09 -->

# Implementación de extremo a extremo

Antes de editar, confirma objetivo, alcance, contratos, consumidores, convenciones y estado real de archivos. Preserva modificaciones del usuario y de otros agentes. No cambies ramas bajo escritores activos. Comprueba símbolos, APIs, versiones y comandos antes de depender de ellos.

Elige el incremento mínimo que cubra el criterio completo. Reutiliza capacidades existentes; añade dependencias o abstracciones solo por brecha concreta y compatibilidad demostrada. Para un defecto reproduce el fallo cuando sea viable, corrige la causa y comprueba la regresión; si no puedes reproducirlo, declara el límite. Evita refactorizaciones no relacionadas.

Implementa el flujo real desde entrada y validación hasta efecto, resultado, errores y consumidores. Trata permisos, transacciones, cancelación, concurrencia y estados de interfaz según el contrato. No declares finalizado un stub, mock, botón sin efecto o éxito ficticio. No desactives seguridad, ocultes excepciones ni uses credenciales embebidas para conseguir una prueba verde. Mantén cualquier alcance parcial explícito.

Edita solo recursos asignados; ante colisión inspecciona el delta y coordina. Actualiza consumidores y pruebas cuando cambie un contrato; verifica referencias antes de retirar código y preserva regresiones únicas. No elimines trabajo ajeno ni compatibilidad vigente por estética. Regenera artefactos mediante el mecanismo existente.

Antes y durante cada incremento, localiza y ejecuta pruebas focalizadas sobre garantías afectadas. Integra regresiones útiles en la suite existente y consolida equivalentes con evidencia según focused-testing. Revisa diff, archivos nuevos y consumidores; actualiza documentación canónica existente solo si cambia el contrato o estado material. Entrega evidencia real, decisiones, pendientes y pruebas no realizadas. Los cambios de producción, publicación, instalación global o ampliación de permisos requieren su autorización aplicable. La integración y aceptación corresponden al principal.
