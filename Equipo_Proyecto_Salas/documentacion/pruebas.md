# Pruebas del proyecto — Sistema de reservas de salas

## 1. Objetivo

Este documento describe las pruebas automatizadas incluidas en `tests/test_app.py` para verificar el registro de personas, la creación y consulta de reservas, la disponibilidad, las restricciones de horario, la cancelación y el resumen diario.

## 2. Entorno de pruebas

- **Aplicación:** Flask
- **Base de datos de pruebas:** SQLite en memoria (`sqlite:///:memory:`)
- **Pruebas:** pytest
- **Datos iniciales por prueba:** una persona (`Ana Pérez`) y dos salas (`Sala A` y `Sala B`)
- **Aislamiento:** cada prueba crea sus tablas y elimina los datos al terminar.

Las pruebas automatizadas usan SQLite en memoria; no requieren conectarse a la base de datos MySQL configurada para el uso normal de la aplicación.

## 3. Cómo ejecutar las pruebas

Desde la carpeta raíz del proyecto:

```bash
pip install -r requirements.txt
pytest -q
```

Para ejecutar solamente este archivo:

```bash
pytest -q tests/test_app.py
```

## 4. Casos de prueba automatizados

Los siguientes casos están implementados en `tests/test_app.py`. La columna de resultado esperado describe lo que comprueban las aserciones del código; no representa una ejecución realizada al preparar este documento.

| ID | Funcionalidad | Prueba / escenario | Resultado esperado |
|---|---|---|---|
| P01 | Registro de personas | Crear una persona y consultarla en el listado | La creación responde `201` y la persona aparece en `GET /api/personas`. |
| P02 | Correo duplicado | Registrar dos correos que solo difieren en mayúsculas/minúsculas | El primer registro responde `201`; el segundo responde `409`. |
| P03 | Validación de persona | Enviar JSON inválido o un nombre de tipo incorrecto | La API responde `400`. |
| P04 | Crear reserva | Crear una reserva futura y consultar las reservas de ese día | La creación responde `201` y la reserva queda registrada. |
| P05 | Sala ocupada | Intentar reservar la misma sala a la misma hora dos veces | La primera reserva responde `201`; la segunda responde `409`. |
| P06 | Persona ocupada | Intentar que una persona reserve dos salas a la misma hora | La primera reserva responde `201`; la segunda responde `409`. |
| P07 | Hora inválida | Probar `09:30`, `07:00`, `17:00`, `9:00` y `25:00` | Cada solicitud responde `400`. |
| P08 | Longitud del motivo | Enviar un motivo de 4, 5 y 201 caracteres | Se rechazan 4 y 201 caracteres (`400`); se acepta 5 caracteres (`201`). |
| P09 | Rango de fechas | Intentar reservar ayer y una fecha a 31 días | Ambas solicitudes responden `400`. |
| P10 | Referencias inexistentes | Crear una reserva con una persona o sala inexistente | La API responde `404`. |
| P11 | Disponibilidad | Consultar una sala después de reservar uno de sus horarios | El horario reservado aparece con `disponible: false`. |
| P12 | Cancelación | Cancelar una reserva futura existente | La API responde `204` y la reserva deja de aparecer en el listado. |
| P13 | Reserva inexistente | Cancelar una reserva cuyo identificador no existe | La API responde `404`. |
| P14 | Resumen diario | Crear dos reservas y consultar el resumen | Se comprueban 2 reservas, capacidad de 18 bloques y ocupación de 11.1% en el escenario de prueba. |
| P15 | Formato de fecha | Consultar reservas con fechas que no usan `YYYY-MM-DD` | La API responde `400` para cada formato inválido. |
| P16 | Accesibilidad básica | Revisar etiquetas, viewport y anuncios de estado en el HTML | El documento contiene `label`, `name="viewport"`, `aria-live="polite"` y el elemento de estado esperado. |
| P17 | Renderizado seguro | Comprobar cómo se inserta el motivo en las filas de la tabla | Se usa `textContent` y no `innerHTML` en el bloque comprobado. |
| P18 | Recuperación tras conflicto | Crear una reserva, provocar un conflicto y luego crear otra en otra hora | Se obtienen `201`, `409` y `201`, respectivamente. |
![Imagen de las pruebas y sus codigos](image.png)


## 5. Reglas del sistema cubiertas

- Las reservas duran 60 minutos.
- El horario de inicio permitido es de 08:00 a 16:00; el último bloque termina a las 17:00.
- No se permiten fechas pasadas ni fechas que superen los próximos 30 días.
- La fecha de la API debe usar el formato `YYYY-MM-DD`.
- El motivo debe contener entre 5 y 200 caracteres.
- Una sala no puede tener dos reservas con la misma hora de inicio.
- Una persona no puede reservar dos salas con la misma hora de inicio.
- Solo se pueden cancelar reservas futuras.


