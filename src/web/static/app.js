const operations = {
  list: [
    "create",
    "insert",
    "get",
    "remove",
    "size",
    "contains",
    "clear",
    "destroy",
  ],
  stack: ["create", "push", "pop", "peek", "is_empty", "destroy"],
  tree: ["create", "insert", "search", "delete", "inorder", "height", "destroy"],
};

const objectType = document.querySelector("#object-type");
const operation = document.querySelector("#operation");
const objectId = document.querySelector("#object-id");
const value = document.querySelector("#value");
const index = document.querySelector("#index");
const log = document.querySelector("#log");
const statusEl = document.querySelector("#status");
const objectList = document.querySelector("#object-list");
const rawMessage = document.querySelector("#raw-message");

const createdObjects = [];
let sessionId = null;

function appendLog(title, payload) {
  const now = new Date().toLocaleTimeString();
  log.textContent = `[${now}] ${title}\n${JSON.stringify(payload, null, 2)}\n\n${log.textContent}`;
}

function refreshOperations() {
  operation.innerHTML = "";
  operations[objectType.value].forEach((name) => {
    const option = document.createElement("option");
    option.value = name;
    option.textContent = name;
    operation.appendChild(option);
  });
}

function refreshObjectList() {
  objectList.innerHTML = "";
  if (createdObjects.length === 0) {
    const empty = document.createElement("li");
    empty.textContent = "Sin objetos creados desde esta sesion.";
    objectList.appendChild(empty);
    return;
  }

  createdObjects.forEach((item) => {
    const li = document.createElement("li");
    const text = document.createElement("span");
    text.innerHTML = `${item.type} <code>${item.id}</code>`;
    const useButton = document.createElement("button");
    useButton.type = "button";
    useButton.className = "secondary";
    useButton.textContent = "Usar";
    useButton.addEventListener("click", () => {
      objectType.value = item.type;
      refreshOperations();
      objectId.value = item.id;
    });
    li.append(text, useButton);
    objectList.appendChild(li);
  });
}

function payloadForCurrentOperation() {
  const payload = {};
  const op = operation.value;

  if (op !== "create") {
    payload.id = objectId.value;
  }

  if (["insert", "contains", "push", "search", "delete"].includes(op)) {
    payload.value = value.value;
  }

  if (["get", "remove"].includes(op)) {
    payload.index = index.value;
  }

  return payload;
}

async function postJson(url, body = {}, includeSession = true) {
  const headers = { "Content-Type": "application/json" };
  if (includeSession && sessionId) {
    headers["X-Bus-Session"] = sessionId;
  }

  const response = await fetch(url, {
    method: "POST",
    headers,
    body: JSON.stringify(body),
  });
  const data = await response.json();
  return { response, data };
}

async function connectSession() {
  statusEl.className = "status";
  statusEl.textContent = "Conectando sesion";

  try {
    const { response, data } = await postJson("/api/session/connect", {}, false);
    if (!response.ok || !data.sessionId) {
      throw new Error(data.error || "No se pudo crear la sesion");
    }

    sessionId = data.sessionId;
    statusEl.className = "status ok";
    statusEl.textContent = "Sesion conectada";
    appendLog("session.connect", data);
    return true;
  } catch (error) {
    statusEl.className = "status bad";
    statusEl.textContent = "Sesion no conectada";
    appendLog("session.error", { error: error.message });
    return false;
  }
}

async function ensureSession() {
  if (sessionId) {
    return true;
  }
  return connectSession();
}

async function executeOperation() {
  if (!(await ensureSession())) {
    return;
  }

  const type = objectType.value;
  const op = operation.value;
  const payload = payloadForCurrentOperation();
  const { response, data } = await postJson(`/api/${type}/${op}`, payload);

  appendLog(`${type}.${op}`, data);

  if (response.ok && op === "create" && data.result) {
    createdObjects.unshift({ type, id: String(data.result) });
    objectId.value = data.result;
    refreshObjectList();
  }
}

async function sendRaw() {
  if (!(await ensureSession())) {
    return;
  }

  const { data } = await postJson("/api/raw", { message: rawMessage.value });
  appendLog("raw", data);
}

function disconnectSession() {
  if (!sessionId || !navigator.sendBeacon) {
    return;
  }

  const body = JSON.stringify({ sessionId });
  const blob = new Blob([body], { type: "application/json" });
  navigator.sendBeacon("/api/session/disconnect", blob);
  sessionId = null;
}

document.querySelector("#execute").addEventListener("click", executeOperation);
document.querySelector("#send-raw").addEventListener("click", sendRaw);
document.querySelector("#clear-log").addEventListener("click", () => {
  log.textContent = "";
});
document.querySelector("#clear-objects").addEventListener("click", () => {
  createdObjects.length = 0;
  refreshObjectList();
});
objectType.addEventListener("change", refreshOperations);
window.addEventListener("pagehide", disconnectSession);

refreshOperations();
refreshObjectList();
connectSession();
