const list = document.querySelector("#ticket-list");
const message = document.querySelector("#message");
let tickets = [];

async function loadTickets() {
  const params = new URLSearchParams();
  const priority = document.querySelector("#priority-filter").value;
  const status = document.querySelector("#status-filter").value;
  if (priority) params.set("priority", priority);
  if (status) params.set("status", status);
  try {
    const response = await fetch(`/api/tickets?${params}`);
    if (!response.ok) throw new Error("Could not load tickets.");
    tickets = await response.json();
    renderTickets();
  } catch (error) {
    message.textContent = error.message;
  }
}

function renderTickets() {
  const term = document.querySelector("#search").value.toLowerCase();
  const visible = tickets.filter(ticket =>
    `${ticket.subject} ${ticket.customer}`.toLowerCase().includes(term)
  );
  message.textContent = `${visible.length} ticket(s)`;
  list.replaceChildren();
  visible.forEach(ticket => {
    const card = document.createElement("article");
    card.className = "ticket";
    const top = document.createElement("div");
    top.className = "ticket-top";
    const title = document.createElement("h2");
    title.textContent = ticket.subject;
    const customer = document.createElement("p");
    customer.textContent = `${ticket.customer} · #${ticket.external_id}`;
    top.append(title);
    const meta = document.createElement("div");
    meta.className = "meta";
    const priority = document.createElement("span");
    priority.className = `pill ${ticket.priority}`;
    priority.textContent = `Suggested priority: ${ticket.priority}`;
    const status = document.createElement("select");
    ["open", "in_progress", "resolved"].forEach(value => {
      const option = document.createElement("option");
      option.value = value;
      option.textContent = value.replace("_", " ");
      option.selected = value === ticket.status;
      status.append(option);
    });
    status.addEventListener("change", () => updateTicket(ticket.id, {status: status.value}));
    meta.append(priority, status);
    card.append(top, customer, meta);
    list.append(card);
  });
}

async function updateTicket(id, changes) {
  const response = await fetch(`/api/tickets/${id}`, {
    method: "PATCH", headers: {"Content-Type": "application/json"},
    body: JSON.stringify(changes)
  });
  if (!response.ok) {
    message.textContent = "Ticket update failed.";
    return;
  }
  await loadTickets();
}

document.querySelector("#sync-button").addEventListener("click", async () => {
  message.textContent = "Syncing upstream tickets…";
  const response = await fetch("/api/sync", {method: "POST"});
  const result = await response.json();
  message.textContent = response.ok
    ? `Sync complete: ${result.created} created, ${result.updated} updated.`
    : (result.detail || "Sync failed.");
  if (response.ok) await loadTickets();
});
["#search", "#priority-filter", "#status-filter"].forEach(selector => {
  document.querySelector(selector).addEventListener("input", loadTickets);
});
loadTickets();
