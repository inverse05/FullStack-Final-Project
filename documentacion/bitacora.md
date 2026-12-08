# Bitácora del proyecto — Reserve Rooms

## 1. Información general

- **Proyecto:** Sistema de reservas de salas (Reserve Rooms)
- **Tipo de aplicación:** Aplicación web para registrar personas, consultar salas y disponibilidad, crear/cancelar reservas y consultar un resumen diario.
- **Tecnologías identificadas en el proyecto:** Python, Flask, Flask-SQLAlchemy, MySQL/MariaDB, HTML, CSS y JavaScript (Fetch/AJAX).
- **Base de datos:** `fullstack_salas`
- **Integrantes:** [Yaniel Concepcion suarez]
- **Curso / sección:** [Comp 2053 Full-Stack]
- **Fecha de entrega:** [7-Dic-2026]

## 2. Registro de actividades

| Fecha | Actividad | Trabajo realizado / por verificar | Evidencia que se debe adjuntar |
|---|---|---|---|
| [27/Nov/2026] | Preparación del proyecto | Se revisó la estructura del proyecto y los archivos de la aplicación Flask. | ![Imagen de la estructura de carpeta del proyecto](image.png)|
| [27/Nov/2026] | Diseño de la base de datos | Se definió la base `fullstack_salas` y las tablas `personas`, `recursos` y `reservas`, con claves primarias, foráneas y restricciones únicas. |![Imagen del codigo del script del baso de dato salas.sql](image-1.png). |
| [27/Nov/2026] | Configuración del entorno | Se documentó la configuración de conexión MySQL/MariaDB mediante variables de entorno y la instalación de dependencias. | ![Imagen de installacion de dependencias y iniciando el servidor](image-2.png) |
| [27/Nov/2026] | Desarrollo de la interfaz | Se preparó la página web y los recursos estáticos HTML, CSS y JavaScript. |![Imagen de la pantalla de la pagina web](image-3.png) |
| [27/Nov/2026] | Registro y consulta de personas | La API contempla registrar y listar personas; el correo debe ser único y se normaliza para evitar duplicados por mayúsculas/minúsculas. |![Imagen de registrar una persona correctamente](image-4.png) ![Imagen de prevencion del duplicado](image-5.png)|
| [28/Nov/2026] | Consulta de salas y disponibilidad | La aplicación permite consultar recursos y bloques disponibles para una fecha y sala. | ![Imagen de la disponibilidad de una sala](image-6.png) |
| [29/Nov/2026] | Creación de reservas | La API permite crear reservas con persona, recurso, fecha, hora y motivo, aplicando validaciones. | ![Capturas de una reserva valida](image-7.png)(image-8.png)(image-9.png)|
| [29/Nov/2026] | Prevención de conflictos | La base de datos impide reservar el mismo recurso a la misma hora y que una persona tenga dos reservas a la misma hora. | ![Captura de un conflicto y su repuestas](image-10.png) |
| [29/Nov/2026] | Cancelación de reservas | La API contempla cancelar reservas futuras y responder con HTTP 204 cuando la cancelación es correcta. | ![captura antes de cancelar](image-11.png)![Capturas despues](image-12.png)(image-13.png) |
| [30/Nov/2026] | Resumen diario | La aplicación calcula total de reservas, capacidad total y porcentaje de ocupación para una fecha. | ![Captura del resumen y calculacion de comprobacion](image-14.png) |
| [31/Nov/2026] | Pruebas automatizadas | El repositorio incluye `tests/test_app.py`, con pruebas sobre personas, reservas, validaciones, disponibilidad, cancelación, resumen y accesibilidad básica. |![Captura de las pruebas exitosas](image-15.png)|
| [1/Dic/2026] | Pruebas manuales e integración | Se debe comprobar el funcionamiento integrado con MySQL/MariaDB y la interfaz en navegador. | ![Capture de reserva en localhost](image-16.png)![Captura de la reserva](image-17.png)![Captura de phpmyadmin](image-18.png)|
| [2-7/Dic/2026] | Documentación y entrega | Se preparan el diagrama, esta bitácora, presentación y video. | Captura de la carpeta final y del repositorio/ZIP. |

## 3. Decisiones técnicas registradas

1. Utilizar Flask para implementar el servidor y la API.
2. Utilizar MySQL/MariaDB como base de datos relacional.
3. Utilizar las tablas `personas`, `recursos` y `reservas`.
4. Relacionar `reservas.persona_id` con `personas.id` y `reservas.recurso_id` con `recursos.id`.
5. Aplicar restricciones únicas para impedir conflictos de recurso/hora y persona/hora.
6. Utilizar HTML, CSS y JavaScript para la interfaz, y Fetch/AJAX para las solicitudes al servidor.
7. Mantener la configuración sensible en `.env`; no compartir contraseñas ni publicar ese archivo.

## 4. Reglas funcionales documentadas en el proyecto

- Cada reserva corresponde a un bloque de 60 minutos.
- El horario de operación documentado es de 08:00 a 17:00; el último inicio permitido es 16:00.
- Las reservas comienzan en horas exactas.
- Se aceptan fechas desde el día actual hasta los próximos 30 días.
- Una sala no puede tener dos reservas a la misma hora.
- Una persona no puede reservar dos salas a la misma hora.
- El correo electrónico debe ser único.
- El motivo debe contener entre 5 y 200 caracteres.
- Solo se cancelan reservas futuras.
- La ocupación se calcula como reservas del día divididas entre salas × 9 bloques, multiplicado por 100.

## 5. Incidencias y soluciones

| Incidencia / riesgo a comprobar | Solución implementada o comprobación requerida | Estado / evidencia |
|---|---|---|
| Correo repetido | Restricción única y validación del correo sin distinguir mayúsculas/minúsculas. |[](image-29.png)|
| Dos reservas para la misma sala y hora | Restricción `uq_sala_hora` sobre `recurso_id` e `inicio`. |[](image-30.png)[](image-31.png) |
| Una persona con dos reservas a la misma hora | Restricción `uq_persona_hora` sobre `persona_id` e `inicio`. |[](image-32.png)[](image-33.png)|
| Datos o fechas inválidas | Validaciones de entrada en la API. |[](image-34.png)|

## 6. Evidencias que debe completar el equipo

- [](image-1.png) Captura de la base de datos y sus tres tablas.
- [](image-19.png) Captura de la aplicación ejecutándose.
- [](image-20.png) Captura de registro de persona.
- [](image-21.png)[](image-22.png)Captura de una reserva válida.
- [](image-23.png)[](image-24.png)Captura de intento de reserva duplicada y su respuesta.
- [](image-26.png)[](image-25.png) Captura de cancelación.
- [](image-27.png) Captura del resumen diario.
- [](image-28.png) Captura de la ejecución real de las pruebas automatizadas.
- [] Capturas de pruebas manuales de integración.

## 7. Reflexión final

**Observaciones del equipo:** [En este proyecto aprendi sobre las relaciones entre base de datos, el desarollo del backend con Flask, la comunicacion mediante API y la funcionalidad del frontend utilizando javascript. Uno de las cosas mas importante que aprendi fue como prevenir errores y conflictos en las reservaciones mediante validaciones. Tambien aprendi que desarollar una applicacion require mas que simplemente hacer que funciona sino require planificacion, pruebas y tomar decisiones basadas en como los usuarios van a interactuar al sistema. En el futuro me gustaria crear funciones como editar o borrar usuarios y editar reservaciones. ]
