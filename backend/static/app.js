const state = {
  orders: [],
  tokens: [],
  events: [],
  activeOrder: null,
  eventFilter: "all",
  basemap: "clean",
  pickMode: false,
  pendingPhotoEventId: null,
  map: null,
  tileLayers: {},
  targetLayer: null,
  eventLayer: null,
  eventMarkers: new Map(),
  ws: null,
  deferredInstallPrompt: null,
};

const $ = (id) => document.getElementById(id);

function showToast(msg) {
  const el = $("toast");
  el.textContent = msg;
  el.classList.remove("hidden");
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => el.classList.add("hidden"), 2600);
}

function decisionClass(decision = "") {
  if (decision.includes("ON-TIME")) return "badge-ok";
  if (decision.includes("DELAYED")) return "badge-warn";
  return "badge-danger";
}

function markerColor(decision = "") {
  if (decision.includes("ON-TIME")) return "#10b981";
  if (decision.includes("DELAYED")) return "#f59e0b";
  return "#ef4444";
}

function riskBadgeClass(risk = "") {
  if (risk === "LOW") return "badge-ok";
  if (risk === "MEDIUM") return "badge-warn";
  return "badge-danger";
}

function fmtTime(iso) {
  if (!iso) return "--";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toISOString().replace("T", " ").slice(0, 19);
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

async function apiJson(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  if (!res.ok) {
    const errText = await res.text();
    throw new Error(errText || `HTTP ${res.status}`);
  }
  return res.json();
}

/* ---------- Map ---------- */

function initMap() {
  state.map = L.map("map", { zoomControl: true }).setView([-6.2088, 106.8456], 16);

  state.tileLayers.osm = L.tileLayer(
    "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
    {
      maxZoom: 19,
      attribution: "&copy; OpenStreetMap contributors",
    }
  );
  state.tileLayers.sat = L.tileLayer(
    "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
    {
      maxZoom: 19,
      attribution: "Tiles &copy; Esri",
    }
  );

  state.tileLayers.osm.addTo(state.map);
  $("map").classList.add("map-muted");
  state.targetLayer = L.layerGroup().addTo(state.map);
  state.eventLayer = L.layerGroup().addTo(state.map);

  state.map.on("click", async (e) => {
    if (!state.pickMode || !state.activeOrder) return;
    try {
      const { lat, lng } = e.latlng;
      await apiJson(`/api/orders/${state.activeOrder.id}/target`, {
        method: "PATCH",
        body: JSON.stringify({
          target_lat: Number(lat.toFixed(6)),
          target_lon: Number(lng.toFixed(6)),
        }),
      });
      showToast(`Target moved to ${lat.toFixed(6)}, ${lng.toFixed(6)}`);
      await loadOrders();
    } catch (err) {
      showToast(`Target update failed: ${err.message}`);
    }
  });
}

function setBasemap(name) {
  if (!state.map) return;
  const mapEl = $("map");
  if (name === "sat") {
    if (state.map.hasLayer(state.tileLayers.osm)) state.map.removeLayer(state.tileLayers.osm);
    if (!state.map.hasLayer(state.tileLayers.sat)) state.tileLayers.sat.addTo(state.map);
    mapEl.classList.remove("map-muted");
  } else {
    if (state.map.hasLayer(state.tileLayers.sat)) state.map.removeLayer(state.tileLayers.sat);
    if (!state.map.hasLayer(state.tileLayers.osm)) state.tileLayers.osm.addTo(state.map);
    mapEl.classList.toggle("map-muted", name === "clean");
  }
  state.basemap = name;
  document.querySelectorAll("[data-layer]").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.layer === name);
  });
}

function renderMap() {
  if (!state.map) return;
  state.targetLayer.clearLayers();
  state.eventLayer.clearLayers();
  state.eventMarkers.clear();

  if (state.activeOrder) {
    const { target_lat, target_lon, geofence_radius_m, order_code, recipient_name } = state.activeOrder;
    $("map-target-coord").textContent = `${target_lat.toFixed(6)}, ${target_lon.toFixed(6)} · r=${geofence_radius_m} m`;

    L.circle([target_lat, target_lon], {
      radius: geofence_radius_m,
      color: "#1d4ed8",
      weight: 1.75,
      fillColor: "#1d4ed8",
      fillOpacity: 0.08,
    }).addTo(state.targetLayer);

    L.circleMarker([target_lat, target_lon], {
      radius: 7,
      color: "#ffffff",
      weight: 2,
      fillColor: "#1d4ed8",
      fillOpacity: 1,
    })
      .bindPopup(
        `<strong>${escapeHtml(order_code)}</strong><br>` +
          `${escapeHtml(recipient_name)}<br>` +
          `Target: ${target_lat.toFixed(6)}, ${target_lon.toFixed(6)}<br>` +
          `Geofence radius: ${geofence_radius_m} m`
      )
      .addTo(state.targetLayer);
  } else {
    $("map-target-coord").textContent = "--";
  }

  for (const ev of state.events.slice(0, 60)) {
    const color = markerColor(ev.decision);
    L.polyline(
      [
        [ev.target_lat, ev.target_lon],
        [ev.latitude, ev.longitude],
      ],
      { color, weight: 1.5, dashArray: "4,4", opacity: 0.7 }
    ).addTo(state.eventLayer);

    const marker = L.circleMarker([ev.latitude, ev.longitude], {
      radius: 6.5,
      color: "#ffffff",
      weight: 1.75,
      fillColor: color,
      fillOpacity: 0.95,
    })
      .bindPopup(
        `<strong>${escapeHtml(ev.decision)}</strong><br>` +
          `Order: ${escapeHtml(ev.order_code || "--")}<br>` +
          `UID: <span class="mono">${escapeHtml(ev.rfid_uid)}</span><br>` +
          `Offset: <strong>${Number(ev.distance_m).toFixed(2)} m</strong><br>` +
          `GPS: ${escapeHtml(ev.gps_mode)} (Sat ${ev.satellites ?? 0}, HDOP ${ev.hdop ?? "--"})`
      )
      .addTo(state.eventLayer);

    state.eventMarkers.set(ev.id, marker);
  }
}

function centerActiveOrder() {
  if (!state.map || !state.activeOrder) return;
  state.map.setView([state.activeOrder.target_lat, state.activeOrder.target_lon], 16);
}

function focusEventOnMap(ev) {
  if (!state.map || !ev) return;
  const marker = state.eventMarkers.get(ev.id);
  state.map.setView([ev.latitude, ev.longitude], Math.max(state.map.getZoom(), 16), {
    animate: true,
  });
  if (marker) marker.openPopup();
}

/* ---------- KPIs & Rendering ---------- */

function updateKPIs() {
  const total = state.events.length;
  const onTime = state.events.filter((e) => e.decision === "VERIFIED ON-TIME").length;
  const delayed = state.events.filter((e) => e.decision === "VERIFIED DELAYED").length;
  const geoFail = state.events.filter((e) => e.decision.includes("GEOFENCE")).length;
  const authFail = state.events.filter((e) => e.decision.includes("AUTH FAILED")).length;
  const verified = onTime + delayed;
  const rejected = total - verified;
  const avgOffset =
    total > 0 ? state.events.reduce((sum, e) => sum + (Number(e.distance_m) || 0), 0) / total : 0;

  $("kpi-total").textContent = String(total);
  $("kpi-verified").textContent = String(verified);
  $("kpi-verified-sub").textContent = `${onTime} on-time · ${delayed} delayed`;
  $("kpi-rejected").textContent = String(rejected);
  $("kpi-rejected-sub").textContent = `${geoFail} geofence · ${authFail} auth`;
  $("kpi-avg-offset").textContent = `${avgOffset.toFixed(1)} m`;
}

function renderOrders() {
  const wrap = $("orders-list");
  wrap.innerHTML = "";
  state.activeOrder = state.orders.find((o) => o.is_active === 1) || state.orders[0] || null;
  $("pill-order").textContent = state.activeOrder ? state.activeOrder.order_code : "--";

  for (const order of state.orders) {
    const isActive = state.activeOrder && order.id === state.activeOrder.id;
    const card = document.createElement("div");
    card.className = `record-card${isActive ? " active" : ""}`;
    const riskHtml =
      order.ml_delay_prob != null
        ? `<span class="badge ${riskBadgeClass(order.ml_risk_level)}">ML ${order.ml_delay_prob.toFixed(0)}% ${escapeHtml(order.ml_risk_level)}</span>`
        : "";
    card.innerHTML = `
      <div class="record-main">
        <div class="record-title">${escapeHtml(order.order_code)} &middot; ${escapeHtml(order.recipient_name)}</div>
        <div class="record-sub">${escapeHtml(order.address)}</div>
        <div class="record-meta mono">${order.target_lat.toFixed(6)}, ${order.target_lon.toFixed(6)} &middot; r=${order.geofence_radius_m} m</div>
        <div class="record-tags">
          ${riskHtml}
          <span class="badge badge-neutral">${escapeHtml(order.status)}</span>
        </div>
      </div>
      <button class="btn btn-xs ${isActive ? "btn-primary" : ""}" type="button" ${isActive ? "disabled" : ""}>
        ${isActive ? "Active" : "Activate"}
      </button>
    `;
    const btn = card.querySelector("button");
    if (!isActive) {
      btn.addEventListener("click", async () => {
        await apiJson(`/api/orders/${order.id}/activate`, { method: "POST" });
        showToast(`Active order: ${order.order_code}`);
        await loadOrders();
        centerActiveOrder();
      });
    }
    wrap.appendChild(card);
  }
  renderMap();
}

function renderTokens() {
  const wrap = $("tokens-list");
  wrap.innerHTML = "";
  $("tokens-count").textContent = String(state.tokens.length);

  for (const tok of state.tokens) {
    const isAuth = Number(tok.is_authorized) === 1;
    const card = document.createElement("div");
    card.className = "record-card";
    card.innerHTML = `
      <div class="record-main">
        <div class="record-title mono">${escapeHtml(tok.uid)}</div>
        <div class="record-sub">${escapeHtml(tok.label)}</div>
        <div class="record-meta">${escapeHtml(tok.owner_name)} &middot; ${escapeHtml(tok.card_type)}</div>
      </div>
      <button class="btn btn-xs ${isAuth ? "btn-tint-ok" : "btn-tint-danger"}" type="button">
        ${isAuth ? "Authorized" : "Revoked"}
      </button>
    `;
    card.querySelector("button").addEventListener("click", async () => {
      await apiJson(`/api/tokens/${encodeURIComponent(tok.uid)}`, {
        method: "PATCH",
        body: JSON.stringify({ is_authorized: !isAuth }),
      });
      showToast(`${tok.uid} → ${!isAuth ? "Authorized" : "Revoked"}`);
      await loadTokens();
    });
    wrap.appendChild(card);
  }
}

function filteredEvents() {
  if (state.eventFilter === "verified") {
    return state.events.filter((e) => e.decision.startsWith("VERIFIED"));
  }
  if (state.eventFilter === "rejected") {
    return state.events.filter((e) => e.decision.startsWith("REJECTED"));
  }
  return state.events;
}

function renderEvents(flashTopId = null) {
  const tbody = $("events-tbody");
  const rows = filteredEvents();

  if (rows.length === 0) {
    const msg =
      state.events.length === 0
        ? "No handover events recorded yet. Tap a card on RC522 or use Simulate tap."
        : "No events match the current filter.";
    tbody.innerHTML = `<tr class="empty-row"><td colspan="7">${msg}</td></tr>`;
    updateKPIs();
    renderMap();
    return;
  }

  tbody.innerHTML = "";
  for (const ev of rows) {
    const tr = document.createElement("tr");
    tr.className = `event-row${flashTopId && ev.id === flashTopId ? " flash-new" : ""}`;
    const gpsBadge = ev.is_gps_lock
      ? `<span class="badge badge-ok">LOCK</span>`
      : `<span class="badge badge-warn">NO FIX</span>`;
    const photoHtml = ev.photo_url
      ? `<a href="${escapeHtml(ev.photo_url)}" target="_blank" rel="noopener" title="Open proof photo"><img class="photo-thumb" src="${escapeHtml(ev.photo_url)}" alt="PoD photo" /></a>`
      : `<button class="btn btn-xs" data-upload="${ev.id}" type="button">Upload</button>`;

    tr.innerHTML = `
      <td class="mono">${fmtTime(ev.received_at)}</td>
      <td class="mono">${escapeHtml(ev.order_code || "--")}</td>
      <td>
        <div class="mono">${escapeHtml(ev.rfid_uid)}</div>
        <div class="cell-sub">${escapeHtml(ev.token_label || "")}</div>
      </td>
      <td class="mono num tabular">${Number(ev.distance_m).toFixed(2)} m</td>
      <td>
        ${gpsBadge}
        <div class="cell-sub tabular">Sat ${ev.satellites ?? 0} &middot; HDOP ${ev.hdop ?? "--"}</div>
      </td>
      <td><span class="badge ${decisionClass(ev.decision)}">${escapeHtml(ev.decision)}</span></td>
      <td class="center">${photoHtml}</td>
    `;

    tr.addEventListener("click", (e) => {
      if (e.target.closest("button, a")) return;
      focusEventOnMap(ev);
    });

    const uploadBtn = tr.querySelector("[data-upload]");
    if (uploadBtn) {
      uploadBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        state.pendingPhotoEventId = ev.id;
        $("hidden-photo-input").click();
      });
    }
    tbody.appendChild(tr);
  }
  updateKPIs();
  renderMap();
}

function setPill(id, online, label) {
  const el = $(id);
  el.classList.remove("online", "offline");
  el.classList.add(online ? "online" : "offline");
  el.querySelector("span:last-child").textContent = label;
}

/* ---------- Data Loaders ---------- */

async function loadHealth() {
  const h = await apiJson("/api/health");
  setPill("pill-mqtt", h.mqtt_connected, h.mqtt_connected ? "MQTT: Connected" : "MQTT: Offline");
  const devOnline = h.device_status && h.device_status.status === "ONLINE";
  setPill("pill-device", devOnline, `Node: ${devOnline ? "ONLINE" : h.device_status?.status || "Unknown"}`);
}

async function loadOrders() {
  state.orders = await apiJson("/api/orders");
  renderOrders();
}

async function loadTokens() {
  state.tokens = await apiJson("/api/tokens");
  renderTokens();
}

async function loadEvents() {
  state.events = await apiJson("/api/events?limit=200");
  renderEvents();
}

async function loadBenchmark() {
  try {
    const bench = await apiJson("/api/ml/benchmark");
    if (bench.dataset_size) {
      $("bench-meta").textContent = `n = ${bench.dataset_size.toLocaleString()} (${bench.train_set_size}/${bench.test_set_size})`;
    }
    const tbody = $("ml-bench-tbody");
    tbody.innerHTML = "";
    const primaryName = bench.primary_model || "Random Forest";
    for (const [name, m] of Object.entries(bench.model_comparison || {})) {
      const tr = document.createElement("tr");
      if (name === primaryName) tr.className = "primary-model";
      tr.innerHTML = `
        <td>${escapeHtml(name)}</td>
        <td class="num">${m.accuracy.toFixed(1)}%</td>
        <td class="num">${m.f1_score.toFixed(1)}%</td>
        <td class="num">${m.roc_auc.toFixed(3)}</td>
        <td class="num">${m.cv_accuracy_mean.toFixed(1)}%</td>
      `;
      tbody.appendChild(tr);
    }

    const impWrap = $("ml-importance-list");
    impWrap.innerHTML = "";
    const labels = bench.feature_labels || {};
    const entries = Object.entries(bench.feature_importance || {});
    const maxPct = Math.max(1, ...entries.map(([, pct]) => Number(pct) || 0));
    for (const [col, pct] of entries) {
      const div = document.createElement("div");
      div.className = "imp-row";
      const width = Math.min(100, (Number(pct) / maxPct) * 100);
      div.innerHTML = `
        <div class="imp-top">
          <span>${escapeHtml(labels[col] || col)}</span>
          <span class="mono tabular">${Number(pct).toFixed(1)}%</span>
        </div>
        <div class="imp-track"><div class="imp-fill" style="width:${width.toFixed(1)}%"></div></div>
      `;
      impWrap.appendChild(div);
    }
  } catch (err) {
    console.warn("Benchmark unavailable:", err);
  }
}

async function runMlPredict() {
  const fd = new FormData($("ml-form"));
  const payload = {
    distance_km: Number(fd.get("distance_km")),
    departure_hour: Number(fd.get("departure_hour")),
    is_rush_hour: Number(fd.get("is_rush_hour")),
    weather_code: Number(fd.get("weather_code")),
    courier_avg_speed_kmh: Number(fd.get("courier_avg_speed_kmh")),
    package_weight_kg: Number(fd.get("package_weight_kg")),
  };
  const pred = await apiJson("/api/ml/predict", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  $("ml-prob-value").textContent = `${pred.delay_probability.toFixed(1)}%`;
  const badge = $("ml-risk-badge");
  badge.textContent = pred.risk_level;
  badge.className = `badge ${riskBadgeClass(pred.risk_level)}`;

  const fill = $("ml-progress-fill");
  fill.style.width = `${Math.min(100, pred.delay_probability)}%`;
  fill.classList.remove("low", "medium", "high");
  fill.classList.add(String(pred.risk_level).toLowerCase());
}

/* ---------- WebSocket ---------- */

function connectWebSocket() {
  const proto = location.protocol === "https:" ? "wss" : "ws";
  const ws = new WebSocket(`${proto}://${location.host}/ws/live`);
  state.ws = ws;

  ws.onopen = () => setPill("pill-ws", true, "WS: Live");
  ws.onclose = () => {
    setPill("pill-ws", false, "WS: Reconnecting");
    setTimeout(connectWebSocket, 2500);
  };
  ws.onmessage = (msg) => {
    const packet = JSON.parse(msg.data);
    if (packet.type === "snapshot") {
      setPill("pill-mqtt", packet.data.mqtt_connected, packet.data.mqtt_connected ? "MQTT: Connected" : "MQTT: Offline");
      const devOnline = packet.data.device_status?.status === "ONLINE";
      setPill("pill-device", devOnline, `Node: ${devOnline ? "ONLINE" : packet.data.device_status?.status || "Unknown"}`);
    } else if (packet.type === "device_status") {
      const devOnline = packet.data.status === "ONLINE";
      setPill("pill-device", devOnline, `Node: ${packet.data.status}`);
    } else if (packet.type === "event_recorded") {
      state.events = [packet.data, ...state.events];
      renderEvents(packet.data.id);
      loadOrders();
      showToast(`${packet.data.rfid_uid} → ${packet.data.decision}`);
    } else if (packet.type === "photo_uploaded") {
      const idx = state.events.findIndex((e) => e.id === packet.data.id);
      if (idx >= 0) state.events[idx] = packet.data;
      renderEvents();
    } else if (packet.type === "order_changed") {
      state.orders = packet.data;
      renderOrders();
    } else if (packet.type === "tokens_changed") {
      state.tokens = packet.data;
      renderTokens();
    } else if (packet.type === "events_cleared") {
      state.events = [];
      renderEvents();
      loadOrders();
    }
  };
}

/* ---------- Events & Controls ---------- */

function getSimulatedEktpUid() {
  const ektp = state.tokens.find((t) => Number(t.is_authorized) === 1 && String(t.uid).length > 12);
  return ektp ? ektp.uid : "04:A1:B2:C3:D4:E5:00";
}

function switchOpsTab(tab) {
  document.querySelectorAll(".tab-btn").forEach((b) => {
    const active = b.dataset.tab === tab;
    b.classList.toggle("active", active);
    b.setAttribute("aria-selected", String(active));
  });
  document.querySelectorAll(".tab-pane").forEach((pane) => {
    pane.classList.toggle("active", pane.id === `tab-${tab}`);
  });
}

function switchMobileView(view) {
  const shell = document.querySelector(".shell");
  if (!shell) return;
  shell.setAttribute("data-mobile-view", view);
  document.querySelectorAll(".mobile-nav-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.mobileTab === view);
  });
  if (view === "orders") switchOpsTab("orders");
  if (view === "tools") switchOpsTab("tokens");
  if (view === "map" && state.map) {
    setTimeout(() => state.map.invalidateSize(), 60);
  }
}

function bindControls() {
  // Right panel tabs
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchOpsTab(btn.dataset.tab));
  });

  // Mobile bottom navigation
  document.querySelectorAll(".mobile-nav-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchMobileView(btn.dataset.mobileTab));
  });

  // PWA Install button
  const installBtn = $("btn-install-pwa");
  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    state.deferredInstallPrompt = e;
    if (installBtn) installBtn.classList.remove("hidden");
  });
  if (installBtn) {
    installBtn.addEventListener("click", async () => {
      if (!state.deferredInstallPrompt) return;
      state.deferredInstallPrompt.prompt();
      await state.deferredInstallPrompt.userChoice;
      state.deferredInstallPrompt = null;
      installBtn.classList.add("hidden");
    });
  }
  window.addEventListener("appinstalled", () => {
    if (installBtn) installBtn.classList.add("hidden");
    showToast("Smart PoD installed as app!");
  });

  // Basemap switcher
  document.querySelectorAll("[data-layer]").forEach((btn) => {
    btn.addEventListener("click", () => setBasemap(btn.dataset.layer));
  });

  // Audit log filter
  document.querySelectorAll("[data-filter]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.eventFilter = btn.dataset.filter;
      document.querySelectorAll("[data-filter]").forEach((b) => {
        b.classList.toggle("active", b.dataset.filter === state.eventFilter);
      });
      renderEvents();
    });
  });

  $("btn-center-map").addEventListener("click", centerActiveOrder);

  $("btn-toggle-pick").addEventListener("click", () => {
    state.pickMode = !state.pickMode;
    $("btn-toggle-pick").textContent = state.pickMode ? "Pick Target: ON" : "Pick Target";
    $("btn-toggle-pick").classList.toggle("btn-active-toggle", state.pickMode);
    if (state.pickMode) showToast("Click on the map to move the active order target.");
  });

  $("btn-clear-events").addEventListener("click", async () => {
    if (!confirm("Clear all handover event logs?")) return;
    await apiJson("/api/events", { method: "DELETE" });
    showToast("Audit logs cleared.");
  });

  $("btn-toggle-order-form").addEventListener("click", () => $("order-form").classList.toggle("hidden"));
  $("btn-toggle-token-form").addEventListener("click", () => $("token-form").classList.toggle("hidden"));

  $("order-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    const deadline = new Date(Date.now() + Number(fd.get("deadline_offset_min")) * 60_000).toISOString();
    await apiJson("/api/orders", {
      method: "POST",
      body: JSON.stringify({
        order_code: fd.get("order_code"),
        recipient_name: fd.get("recipient_name"),
        address: fd.get("address"),
        target_lat: Number(fd.get("target_lat")),
        target_lon: Number(fd.get("target_lon")),
        scheduled_deadline: deadline,
        distance_km: Number(fd.get("distance_km")),
        departure_hour: Number(fd.get("departure_hour")),
        is_rush_hour: Number(fd.get("is_rush_hour")),
        weather_code: Number(fd.get("weather_code")),
        courier_avg_speed_kmh: Number(fd.get("courier_avg_speed_kmh")),
        package_weight_kg: Number(fd.get("package_weight_kg")),
        is_active: true,
      }),
    });
    e.target.reset();
    e.target.classList.add("hidden");
    showToast("Order created and activated.");
    await loadOrders();
    centerActiveOrder();
  });

  $("token-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    await apiJson("/api/tokens", {
      method: "POST",
      body: JSON.stringify({
        uid: fd.get("uid"),
        label: fd.get("label"),
        owner_name: fd.get("owner_name"),
        is_authorized: fd.get("is_authorized") === "true",
      }),
    });
    e.target.reset();
    e.target.classList.add("hidden");
    showToast("RFID token saved.");
    await loadTokens();
  });

  $("ml-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    await runMlPredict();
  });

  document.querySelectorAll("[data-sim]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const mode = btn.dataset.sim;
      const body = {
        rfid_uid: "EB:9E:63:53",
        latitude: -6.2088,
        longitude: 106.8456,
        hdop: 1.12,
        satellites: 8,
        is_gps_lock: true,
      };
      if (mode === "ektp") body.rfid_uid = getSimulatedEktpUid();
      if (mode === "geofence") {
        body.latitude = -6.2057;
        body.longitude = 106.8456;
      }
      if (mode === "auth") body.rfid_uid = "1B:97:E4:CB";
      await apiJson("/api/events/simulate", { method: "POST", body: JSON.stringify(body) });
    });
  });

  $("hidden-photo-input").addEventListener("change", async (e) => {
    const file = e.target.files?.[0];
    const eventId = state.pendingPhotoEventId;
    if (!file || !eventId) return;
    const fd = new FormData();
    fd.append("file", file);
    const res = await fetch(`/api/events/${eventId}/photo`, { method: "POST", body: fd });
    showToast(res.ok ? "Photo proof uploaded." : "Photo upload failed.");
    e.target.value = "";
    state.pendingPhotoEventId = null;
  });
}

async function bootstrap() {
  initMap();
  bindControls();
  await Promise.all([loadHealth(), loadOrders(), loadTokens(), loadEvents(), loadBenchmark()]);
  await runMlPredict();
  centerActiveOrder();
  connectWebSocket();
  setInterval(loadHealth, 10_000);
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/sw.js").catch((err) => {
      console.warn("Service worker registration skipped:", err);
    });
  }
}

bootstrap().catch((err) => console.error("Dashboard bootstrap failed:", err));
