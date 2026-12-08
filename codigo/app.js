const $ = (id) => document.getElementById(id);
let recursos = [];
let personas = [];
let reservationToCancel = null;

function localDateString(date = new Date()) {
  const y = date.getFullYear();
  const m = String(date.getMonth() + 1).padStart(2, "0");
  const d = String(date.getDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}
function showMessage(message, isError = false) {
  $("mensaje").textContent = message;
  $("mensaje").className = isError ? "error" : "success";
}
async function api(url, options = {}) {
  const response = await fetch(url, {
    ...options,
    headers: { 
      "Content-Type": "application/json",
      ...options.headers
    }
});

if (response.status === 204) {
  return null;
}
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || "Ocurrió un error.");
  return data;
}
function fillSelect(select, rows, labelFn, placeholder) {
  select.replaceChildren();
  const first = document.createElement("option");
  first.value = "";
  first.textContent = placeholder;
  select.append(first);
  rows.forEach(row => {
    const option = document.createElement("option");
    option.value = row.id;
    option.textContent = labelFn(row);
    select.append(option);
  });
}
async function loadRooms() {
  recursos = await api("/api/recursos");
  const categories = [...new Set(recursos.map(r => r.categoria))].sort();
  const filter = $("filtro-categoria");
  filter.replaceChildren(new Option("Todas las categorías", ""));
  categories.forEach(category => filter.add(new Option(category, category)));
  await updateRoomOptions();
}
async function updateRoomOptions() {
  const category = $("filtro-categoria").value;
  const visibleRooms = recursos.filter(r => !category || r.categoria === category);
  fillSelect($("recurso"), visibleRooms,
    r => `${r.nombre} — ${r.categoria}`, "Selecciona una sala");
  await loadAvailability();
}
async function loadPeople() {
  personas = await api("/api/personas");
  fillSelect($("persona"), personas, p => `${p.nombre} (${p.email})`, "Selecciona una persona");
}
async function loadAvailability() {
  const roomId = $("recurso").value;
  const day = $("fecha").value;
  $("slots").replaceChildren();
  $("hora").replaceChildren(new Option("Selecciona una hora disponible", ""));
  if (!roomId || !day) return;
  try {
    const slots = await api(`/api/disponibilidad?fecha=${encodeURIComponent(day)}&recurso_id=${roomId}`);
    slots.forEach(slot => {
      const item = document.createElement("span");
      item.className = slot.disponible ? "slot free" : "slot busy";
      item.textContent = `${slot.hora} ${slot.disponible ? "Disponible" : "No disponible"}`;
      $("slots").append(item);
  const option = new Option(
    slot.disponible
      ? `${slot.hora} - Disponible`
      : `${slot.hora} - Ocupada`,
    slot.hora
  );   
  $("hora").add(option);
    });
  } catch (err) {
    showMessage(err.message, true);
  }
}
async function loadReservations() {
  const day = $("fecha").value;
  const rows = await api(`/api/reservas?fecha=${encodeURIComponent(day)}`);
  const target = $("lista-reservas");
  target.replaceChildren();
  if (!rows.length) {
    target.textContent = "No hay reservas para esta fecha.";
    return;
  }
  const table = document.createElement("table");
  const head = document.createElement("thead");
  const headerRow = document.createElement("tr");

  ["Hora", "Sala", "Persona", "Motivo", "Accion"].forEach(label => {
    const th = document.createElement("th");
    th.textContent = label;
    headerRow.appendChild(th);
  });
  head.appendChild(headerRow);
  table.appendChild(head);

  const body = document.createElement("tbody");
  rows.forEach(row => {
    const tr = document.createElement("tr");
    [row.hora, row.recurso, row.persona, row.motivo].forEach(value => {
      const td = document.createElement("td");
      td.textContent = value;
      tr.append(td);
    });
    const action = document.createElement("td");
    const button = document.createElement("button");
    button.className = "danger";
    button.textContent = "Cancelar";
    button.type = "button";
    button.addEventListener("click", () => {
      reservationToCancel = row;
      $("cancel-modal").hidden = false;
    });
    action.append(button);
    tr.append(action);
    body.append(tr);
  });
  table.append(body);
  target.append(table);
}
async function loadSummary() {
  const data = await api(`/api/resumen?fecha=${encodeURIComponent($("fecha").value)}`);
  const target = $("resumen");
  target.replaceChildren();
  const main = document.createElement("p");
  main.textContent = `${data.total_reservas} de ${data.capacidad_total} bloques reservados — ${data.porcentaje_ocupacion}% de ocupación`;
  target.append(main);
  data.por_sala.forEach(room => {
    const p = document.createElement("p");
    p.textContent = `${room.sala}: ${room.reservas} reserva(s), ${room.bloques_disponibles} bloque(s) libre(s)`;
    target.append(p);
  });
}
async function refreshAll() {
  await loadAvailability();
  await loadReservations();
  await loadSummary();
}
$("fecha").value = localDateString();
$("fecha").min = localDateString();
const maxDate = new Date();
maxDate.setDate(maxDate.getDate() + 30);
$("fecha").max = localDateString(maxDate);

$("fecha").addEventListener("change", refreshAll);
$("recurso").addEventListener("change", loadAvailability);
$("filtro-categoria").addEventListener("change", () => updateRoomOptions());
$("actualizar").addEventListener("click", refreshAll);

$("form-reserva").addEventListener("submit", async event => {
  event.preventDefault();
  try {
    const result = await api("/api/reservas", {
      method: "POST",
      body: JSON.stringify({
        persona_id: Number($("persona").value),
        recurso_id: Number($("recurso").value),
        fecha: $("fecha").value,
        hora: $("hora").value,
        motivo: $("motivo").value.trim()
      })
    });
    showMessage(result.mensaje);
    $("form-reserva").reset();
    await refreshAll();
  } catch (err) { showMessage(err.message, true); }
});

$("form-persona").addEventListener("submit", async event => {
  event.preventDefault();
  try {
    await api("/api/personas", {
      method: "POST",
      body: JSON.stringify({
        nombre: $("nombre-persona").value.trim(),
        email: $("email-persona").value.trim()
      })
    });
    $("form-persona").reset();
    await loadPeople();
    showMessage("Persona añadida correctamente.");
  } catch (err) { showMessage(err.message, true); }
});
//close custom confirmation modal
$("cancel-close").addEventListener("click", () => {
  $("cancel-modal").hidden = true;
  reservationToCancel = null;
});

//confirm reservation cancelation
$("cancel-confirm").addEventListener("click", async () => {
  if(!reservationToCancel) return;
  try {
    await api(`/api/reservas/${reservationToCancel.id}`, {
      method: "DELETE"
    });
    $("cancel-modal").hidden = true;
    reservationToCancel = null;

    await refreshAll();
    showMessage("Reserva cancelada correctamente.");
  } catch (err) {
    showMessage(err.message, true);
  }
});

(async function start() {
  try {
    await Promise.all([loadRooms(), loadPeople()]);
    await refreshAll();
  } catch (err) {
    showMessage(`No se pudo conectar con el servidor o la base de datos: ${err.message}`, true);
  }
})();
