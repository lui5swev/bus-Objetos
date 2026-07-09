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

const fieldsByOperation = {
  list: {
    create: [],
    insert: ["id", "value"],
    get: ["id", "index"],
    remove: ["id", "index"],
    size: ["id"],
    contains: ["id", "value"],
    clear: ["id"],
    destroy: ["id"],
  },
  stack: {
    create: [],
    push: ["id", "value"],
    pop: ["id"],
    peek: ["id"],
    is_empty: ["id"],
    destroy: ["id"],
  },
  tree: {
    create: [],
    insert: ["id", "value"],
    search: ["id", "value"],
    delete: ["id", "value"],
    inorder: ["id"],
    height: ["id"],
    destroy: ["id"],
  },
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

const inputFields = {
  id: objectId,
  value,
  index,
};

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
  refreshFieldAvailability();
}

function refreshFieldAvailability() {
  const requiredFields = fieldsByOperation[objectType.value][operation.value] || [];

  Object.entries(inputFields).forEach(([fieldName, input]) => {
    const enabled = requiredFields.includes(fieldName);
    input.disabled = !enabled;
    input.required = enabled;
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
    const summary = document.createElement("div");
    summary.className = "object-summary";

    const title = document.createElement("span");
    title.textContent = item.type;

    const code = document.createElement("code");
    code.textContent = item.id;
    title.append(" ", code);

    const state = document.createElement("small");
    state.textContent = formatObjectState(item);

    summary.append(title, state);
    li.append(summary);
    objectList.appendChild(li);
  });
}

function emptyStateFor(type) {
  if (["list", "stack", "tree"].includes(type)) {
    return [];
  }
  return null;
}

function findCreatedObject(type, id) {
  return createdObjects.find((item) => item.type === type && item.id === String(id));
}

function removeCreatedObject(type, id) {
  const indexToRemove = createdObjects.findIndex(
    (item) => item.type === type && item.id === String(id)
  );
  if (indexToRemove >= 0) {
    createdObjects.splice(indexToRemove, 1);
  }
}

function displayValue(rawValue) {
  const trimmed = String(rawValue).trim();
  if (trimmed !== "" && !Number.isNaN(Number(trimmed))) {
    return Number(trimmed);
  }
  return trimmed;
}

function compareValues(left, right) {
  if (typeof left === "number" && typeof right === "number") {
    return left - right;
  }
  return String(left).localeCompare(String(right), "es", { numeric: true });
}

function stateAsList(state) {
  return `[${state.map((item) => String(item)).join(", ")}]`;
}

function formatObjectState(item) {
  if (!Array.isArray(item.state)) {
    return "Estado no disponible";
  }

  if (item.type === "tree") {
    return `Inorden: ${stateAsList(item.state)}`;
  }

  if (item.type === "stack") {
    const top = item.state.length > 0 ? ` | tope: ${item.state[item.state.length - 1]}` : "";
    return `Contenido: ${stateAsList(item.state)}${top}`;
  }

  return `Contenido: ${stateAsList(item.state)}`;
}

function updateObjectState(type, op, payload, data) {
  if (op === "destroy") {
    removeCreatedObject(type, payload.id);
    return;
  }

  const item = findCreatedObject(type, payload.id);
  if (!item || !Array.isArray(item.state)) {
    return;
  }

  if (type === "list") {
    if (op === "insert") {
      item.state.push(displayValue(payload.value));
    } else if (op === "remove") {
      const removeIndex = Number(payload.index);
      if (Number.isInteger(removeIndex) && removeIndex >= 0 && removeIndex < item.state.length) {
        item.state.splice(removeIndex, 1);
      }
    } else if (op === "clear") {
      item.state = [];
    }
  }

  if (type === "stack") {
    if (op === "push") {
      item.state.push(displayValue(payload.value));
    } else if (op === "pop" && item.state.length > 0) {
      item.state.pop();
    }
  }

  if (type === "tree") {
    if (op === "insert") {
      const nextValue = displayValue(payload.value);
      if (!item.state.includes(nextValue)) {
        item.state.push(nextValue);
        item.state.sort(compareValues);
      }
    } else if (op === "delete") {
      item.state = item.state.filter((current) => current !== displayValue(payload.value));
    } else if (op === "inorder" && typeof data.result === "string") {
      item.state = data.result === "" ? [] : data.result.split(",").map(displayValue);
    }
  }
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
    createdObjects.unshift({ type, id: String(data.result), state: emptyStateFor(type) });
    objectId.value = data.result;
    refreshObjectList();
  } else if (response.ok) {
    updateObjectState(type, op, payload, data);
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
operation.addEventListener("change", refreshFieldAvailability);
window.addEventListener("pagehide", disconnectSession);

refreshOperations();
refreshObjectList();
connectSession();
