const state = {
  orders: [],
  tokens: [],
  events: [],
  activeOrder: null,
  eventFilter: "all",
  basemap: "clean",
  pickMode: false,
  pendingPhotoEventId: null,
  mobileToolsSubtab: "tokens",
  map: null,
  tileLayers: {},
  targetLayer: null,
  eventLayer: null,
  eventMarkers: new Map(),
  ws: null,
  deferredInstallPrompt: null,
  qrScanner: null,
  qrScanBusy: false,
  currentLabelOrder: null,
};

const $ = (id) => document.getElementById(id);

function showToast(msg) {
  const el = $("toast");
  el.textContent = msg;
  el.classList.remove("hidden");
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => el.classList.add("hidden"), 2800);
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

function getTokenLabelByUid(uid) {
  if (!uid) return null;
  const tok = state.tokens.find((t) => String(t.uid).toUpperCase() === String(uid).toUpperCase());
  return tok ? tok.label : null;
}

async function apiJson(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const errObj = await res.json();
      detail = errObj.detail || detail;
    } catch {
      const errText = await res.text();
      if (errText) detail = errText;
    }
    throw new Error(detail);
  }
  return res.json();
}

/* ---------- Geolocation Helper ---------- */

function getPhoneGpsPosition() {
  return new Promise((resolve, reject) => {
    if (!navigator.geolocation) {
      reject(new Error("Browser tidak mendukung Geolocation GPS."));
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => resolve(pos.coords),
      (err) => {
        const msg =
          err.code === 1
            ? "Izin lokasi GPS ditolak di browser."
            : err.code === 2
              ? "Sinyal GPS HP belum tersedia."
              : "Waktu tunggu GPS HP habis.";
        reject(new Error(msg));
      },
      { enableHighAccuracy: true, timeout: 12000, maximumAge: 5000 }
    );
  });
}

async function useMyGpsForActiveOrder() {
  if (!state.activeOrder) {
    showToast("Belum ada order aktif.");
    return;
  }
  const btn = $("btn-my-gps");
  const prev = btn ? btn.textContent : "";
  if (btn) {
    btn.disabled = true;
    btn.textContent = "GPS...";
  }
  try {
    const coords = await getPhoneGpsPosition();
    const lat = Number(coords.latitude.toFixed(6));
    const lon = Number(coords.longitude.toFixed(6));
    await apiJson(`/api/orders/${state.activeOrder.id}/target`, {
      method: "PATCH",
      body: JSON.stringify({ target_lat: lat, target_lon: lon }),
    });
    await loadOrders();
    centerActiveOrder();
    showToast(`Target dipindah ke GPS HP (${lat}, ${lon} ±${Math.round(coords.accuracy)}m)`);
  } catch (err) {
    showToast(err.message);
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.textContent = prev || "My GPS";
    }
  }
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
    const { target_lat, target_lon, geofence_radius_m, order_code, recipient_name, expected_uid } =
      state.activeOrder;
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
          `Owner UID: <span class="mono">${escapeHtml(expected_uid || "Any Authorized")}</span><br>` +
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
          `Tapped UID: <span class="mono">${escapeHtml(ev.rfid_uid)}</span><br>` +
          (ev.expected_uid ? `Owner UID: <span class="mono">${escapeHtml(ev.expected_uid)}</span><br>` : "") +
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
  if (window.innerWidth <= 768) {
    switchMobileView("map");
  }
  setTimeout(() => {
    const marker = state.eventMarkers.get(ev.id);
    state.map.setView([ev.latitude, ev.longitude], Math.max(state.map.getZoom(), 16), {
      animate: true,
    });
    if (marker) marker.openPopup();
  }, 80);
}

/* ---------- Banner, KPIs & Rendering ---------- */

function renderHandoverBanner() {
  const order = state.activeOrder;
  const titleEl = $("hb-order-title");
  const ownerEl = $("hb-owner-info");
  const statusEl = $("hb-status-badge");
  const activeQrBtn = $("btn-active-qr");
  if (!titleEl || !ownerEl || !statusEl) return;

  if (!order) {
    titleEl.textContent = "Belum ada order aktif";
    ownerEl.textContent = "Scan QR resi paket untuk mengunci order.";
    statusEl.textContent = "Idle";
    statusEl.className = "badge badge-neutral";
    if (activeQrBtn) activeQrBtn.disabled = true;
    return;
  }

  if (activeQrBtn) activeQrBtn.disabled = false;
  titleEl.textContent = `${order.order_code} · ${order.recipient_name}`;

  if (order.expected_uid) {
    const lbl = getTokenLabelByUid(order.expected_uid);
    ownerEl.innerHTML = `Pemilik sah: <span class="mono">${escapeHtml(order.expected_uid)}</span>${lbl ? ` (${escapeHtml(lbl)})` : ""} · Radius ${order.geofence_radius_m} m`;
  } else {
    ownerEl.textContent = `Pemilik sah: Semua kartu Authorized · Radius ${order.geofence_radius_m} m`;
  }

  const latestEv = state.events.find((e) => e.order_code === order.order_code);
  if (latestEv) {
    statusEl.textContent = latestEv.decision;
    statusEl.className = `badge ${decisionClass(latestEv.decision)}`;
  } else {
    statusEl.textContent = "Menunggu tap RFID / e-KTP";
    statusEl.className = "badge badge-accent";
  }
}

function updateKPIs() {
  const total = state.events.length;
  const onTime = state.events.filter((e) => e.decision === "VERIFIED ON-TIME").length;
  const delayed = state.events.filter((e) => e.decision === "VERIFIED DELAYED").length;
  const geoFail = state.events.filter((e) => e.decision.includes("GEOFENCE")).length;
  const authFail = state.events.filter(
    (e) => e.decision.includes("AUTH FAILED") || e.decision.includes("WRONG RECIPIENT")
  ).length;
  const verified = onTime + delayed;
  const rejected = total - verified;
  const avgOffset =
    total > 0 ? state.events.reduce((sum, e) => sum + (Number(e.distance_m) || 0), 0) / total : 0;

  $("kpi-total").textContent = String(total);
  $("kpi-verified").textContent = String(verified);
  $("kpi-verified-sub").textContent = `${onTime} on-time · ${delayed} delayed`;
  $("kpi-rejected").textContent = String(rejected);
  $("kpi-rejected-sub").textContent = `${geoFail} geofence · ${authFail} auth/owner`;
  $("kpi-avg-offset").textContent = `${avgOffset.toFixed(1)} m`;
}

function buildOwnerOptionsHtml(selectedUid) {
  const norm = selectedUid ? String(selectedUid).toUpperCase() : "";
  const authorizedTokens = state.tokens.filter((t) => Number(t.is_authorized) === 1);
  let html = `<option value=""${norm === "" ? " selected" : ""}>Pemilik: Bebas (Authorized)</option>`;
  let matched = norm === "";
  for (const tok of authorizedTokens) {
    const uid = String(tok.uid).toUpperCase();
    const sel = uid === norm ? " selected" : "";
    if (sel) matched = true;
    html += `<option value="${escapeHtml(uid)}"${sel}>${escapeHtml(uid)} — ${escapeHtml(tok.label)}</option>`;
  }
  if (!matched && norm) {
    html += `<option value="${escapeHtml(norm)}" selected>${escapeHtml(norm)} (Custom)</option>`;
  }
  return html;
}

function populateOrderOwnerSelect() {
  const sel = $("order-owner-select");
  if (!sel) return;
  const prev = sel.value;
  sel.innerHTML = buildOwnerOptionsHtml(prev || (state.tokens[0]?.uid ?? ""));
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
    const ownerBadge = order.expected_uid
      ? `<span class="badge badge-accent mono">Owner: ${escapeHtml(order.expected_uid)}</span>`
      : `<span class="badge badge-neutral">Owner: Any</span>`;

    card.innerHTML = `
      <div class="record-main">
        <div class="record-title">${escapeHtml(order.order_code)} &middot; ${escapeHtml(order.recipient_name)}</div>
        <div class="record-sub">${escapeHtml(order.address)}</div>
        <div class="record-meta mono">${order.target_lat.toFixed(6)}, ${order.target_lon.toFixed(6)} &middot; r=${order.geofence_radius_m} m</div>
        <div class="record-tags">
          ${ownerBadge}
          ${riskHtml}
          <span class="badge badge-neutral">${escapeHtml(order.status)}</span>
        </div>
      </div>
      <div class="order-controls-row">
        <select class="order-owner-select" aria-label="Bind owner UID for ${escapeHtml(order.order_code)}">
          ${buildOwnerOptionsHtml(order.expected_uid)}
        </select>
        <div class="order-btns">
          <button class="btn btn-xs btn-qr" type="button">QR</button>
          <button class="btn btn-xs btn-activate ${isActive ? "btn-primary" : ""}" type="button" ${isActive ? "disabled" : ""}>
            ${isActive ? "Active" : "Activate"}
          </button>
          <button class="btn btn-xs btn-danger-outline btn-del-order" type="button" title="Hapus order">Hapus</button>
        </div>
      </div>
    `;

    card.querySelector(".order-owner-select").addEventListener("change", async (e) => {
      const nextUid = e.target.value || null;
      try {
        await apiJson(`/api/orders/${order.id}/owner`, {
          method: "PATCH",
          body: JSON.stringify({ expected_uid: nextUid }),
        });
        showToast(`${order.order_code} pemilik → ${nextUid || "Any Authorized"}`);
        await loadOrders();
      } catch (err) {
        showToast(`Gagal ubah pemilik: ${err.message}`);
      }
    });

    card.querySelector(".btn-qr").addEventListener("click", () => openQrLabelModal(order));

    card.querySelector(".btn-del-order").addEventListener("click", async () => {
      if (!confirm(`Hapus order ${order.order_code}?`)) return;
      try {
        await apiJson(`/api/orders/${order.id}`, { method: "DELETE" });
        showToast(`Order ${order.order_code} dihapus.`);
        await loadOrders();
      } catch (err) {
        showToast(`Gagal hapus order: ${err.message}`);
      }
    });

    const actBtn = card.querySelector(".btn-activate");
    if (!isActive) {
      actBtn.addEventListener("click", async () => {
        await apiJson(`/api/orders/${order.id}/activate`, { method: "POST" });
        showToast(`Active order: ${order.order_code}`);
        await loadOrders();
        centerActiveOrder();
      });
    }
    wrap.appendChild(card);
  }
  renderHandoverBanner();
  renderMap();
}

function renderTokens() {
  const wrap = $("tokens-list");
  wrap.innerHTML = "";
  $("tokens-count").textContent = String(state.tokens.length);

  for (const tok of state.tokens) {
    const isAuth = Number(tok.is_authorized) === 1;
    const card = document.createElement("div");
    card.className = "record-card token-card";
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
  populateOrderOwnerSelect();
  renderOrders();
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
  const mobileWrap = $("events-mobile-list");
  const rows = filteredEvents();

  if (rows.length === 0) {
    const msg =
      state.events.length === 0
        ? "No handover events recorded yet. Tap a card on RC522 or use Simulate Tap."
        : "No events match the current filter.";
    tbody.innerHTML = `<tr class="empty-row"><td colspan="7">${msg}</td></tr>`;
    if (mobileWrap) mobileWrap.innerHTML = `<div class="mobile-empty">${msg}</div>`;
    updateKPIs();
    renderHandoverBanner();
    renderMap();
    return;
  }

  tbody.innerHTML = "";
  if (mobileWrap) mobileWrap.innerHTML = "";

  for (const ev of rows) {
    const isFlash = flashTopId && ev.id === flashTopId;
    const ownerMismatch =
      ev.expected_uid && String(ev.expected_uid).toUpperCase() !== String(ev.rfid_uid).toUpperCase();
    const uidSubHtml = ownerMismatch
      ? `<div class="cell-sub text-danger">Owner: <span class="mono">${escapeHtml(ev.expected_uid)}</span></div>`
      : `<div class="cell-sub">${escapeHtml(ev.token_label || "")}</div>`;

    const gpsBadge = ev.is_gps_lock
      ? `<span class="badge badge-ok">LOCK</span>`
      : `<span class="badge badge-warn">NO FIX</span>`;
    const photoHtml = ev.photo_url
      ? `<a href="${escapeHtml(ev.photo_url)}" target="_blank" rel="noopener" title="Open proof photo"><img class="photo-thumb" src="${escapeHtml(ev.photo_url)}" alt="PoD photo" /></a>`
      : `<button class="btn btn-xs" data-upload="${ev.id}" type="button">Upload</button>`;

    const tr = document.createElement("tr");
    tr.className = `event-row${isFlash ? " flash-new" : ""}`;
    tr.innerHTML = `
      <td class="mono">${fmtTime(ev.received_at)}</td>
      <td class="mono">${escapeHtml(ev.order_code || "--")}</td>
      <td>
        <div class="mono">${escapeHtml(ev.rfid_uid)}</div>
        ${uidSubHtml}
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

    // Mobile vertical card
    if (mobileWrap) {
      const card = document.createElement("div");
      card.className = `ev-card${isFlash ? " flash-new" : ""}`;
      const mPhoto = ev.photo_url
        ? `<a href="${escapeHtml(ev.photo_url)}" target="_blank" rel="noopener"><img class="ev-photo-preview" src="${escapeHtml(ev.photo_url)}" alt="PoD photo" /></a>`
        : `<button class="btn btn-xs" data-m-upload="${ev.id}" type="button">Foto Bukti</button>`;
      card.innerHTML = `
        <div class="ev-card-top">
          <span class="badge ${decisionClass(ev.decision)}">${escapeHtml(ev.decision)}</span>
          <span class="ev-card-time mono">${fmtTime(ev.received_at)}</span>
        </div>
        <div class="ev-card-grid">
          <div class="ev-kv"><span>Order</span><strong class="mono">${escapeHtml(ev.order_code || "--")}</strong></div>
          <div class="ev-kv"><span>Offset</span><strong class="mono tabular">${Number(ev.distance_m).toFixed(2)} m</strong></div>
          <div class="ev-kv"><span>Tapped UID</span><strong class="mono">${escapeHtml(ev.rfid_uid)}</strong></div>
          <div class="ev-kv"><span>GPS / HDOP</span>${gpsBadge} <small class="tabular">Sat ${ev.satellites ?? 0} · ${ev.hdop ?? "--"}</small></div>
        </div>
        ${ownerMismatch ? `<div class="cell-sub text-danger">Pemilik seharusnya: <strong class="mono">${escapeHtml(ev.expected_uid)}</strong></div>` : ""}
        <div class="ev-card-actions">
          ${mPhoto}
          <button class="btn btn-xs" data-m-focus="${ev.id}" type="button">Lihat Peta</button>
        </div>
      `;
      const mUp = card.querySelector("[data-m-upload]");
      if (mUp) {
        mUp.addEventListener("click", () => {
          state.pendingPhotoEventId = ev.id;
          $("hidden-photo-input").click();
        });
      }
      card.querySelector("[data-m-focus]").addEventListener("click", () => focusEventOnMap(ev));
      mobileWrap.appendChild(card);
    }
  }

  updateKPIs();
  renderHandoverBanner();
  renderMap();
}

function setPill(id, online, label) {
  const el = $(id);
  el.classList.remove("online", "offline");
  el.classList.add(online ? "online" : "offline");
  el.querySelector("span:last-child").textContent = label;
}

/* ---------- QR Label Generator ---------- */

function openQrLabelModal(order) {
  if (!order) return;
  state.currentLabelOrder = order;
  const payload = `SMARTPOD:${order.order_code}`;
  const wrap = $("qr-label-canvas-wrap");
  if (typeof window.qrcode === "function") {
    const qr = window.qrcode(0, "M");
    qr.addData(payload);
    qr.make();
    wrap.innerHTML = qr.createSvgTag({ scalable: true, margin: 1 });
  } else {
    wrap.innerHTML = `<div class="mono" style="padding:20px">${escapeHtml(payload)}</div>`;
  }
  $("qr-label-code").textContent = order.order_code;
  $("qr-label-recipient").textContent = order.recipient_name;
  $("qr-label-addr").textContent = order.address;
  $("qr-label-owner").textContent = `Pemilik UID: ${order.expected_uid || "Any Authorized"}`;
  $("qr-label-geo").textContent = `Target: ${order.target_lat.toFixed(6)}, ${order.target_lon.toFixed(6)} · r=${order.geofence_radius_m} m`;
  $("qr-label-modal").classList.remove("hidden");
}

function closeQrLabelModal() {
  $("qr-label-modal").classList.add("hidden");
}

function downloadQrLabelPng() {
  const order = state.currentLabelOrder;
  if (!order || typeof window.qrcode !== "function") {
    showToast("QR generator belum siap.");
    return;
  }
  const payload = `SMARTPOD:${order.order_code}`;
  const qr = window.qrcode(0, "M");
  qr.addData(payload);
  qr.make();

  const canvas = document.createElement("canvas");
  canvas.width = 520;
  canvas.height = 640;
  const ctx = canvas.getContext("2d");

  ctx.fillStyle = "#ffffff";
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.strokeStyle = "#0f172a";
  ctx.lineWidth = 4;
  ctx.strokeRect(18, 18, canvas.width - 36, canvas.height - 36);

  ctx.fillStyle = "#1d4ed8";
  ctx.font = "bold 18px Inter, sans-serif";
  ctx.textAlign = "center";
  ctx.fillText("SMART PROOF-OF-DELIVERY", canvas.width / 2, 62);

  // Draw QR cells sharply
  const count = qr.getModuleCount();
  const qrSize = 320;
  const cell = qrSize / count;
  const ox = (canvas.width - qrSize) / 2;
  const oy = 90;
  ctx.fillStyle = "#0f172a";
  for (let r = 0; r < count; r++) {
    for (let c = 0; c < count; c++) {
      if (qr.isDark(r, c)) {
        ctx.fillRect(ox + c * cell, oy + r * cell, Math.ceil(cell), Math.ceil(cell));
      }
    }
  }

  ctx.fillStyle = "#0f172a";
  ctx.font = "bold 28px monospace";
  ctx.fillText(order.order_code, canvas.width / 2, 462);

  ctx.font = "bold 18px Inter, sans-serif";
  ctx.fillText(order.recipient_name.slice(0, 38), canvas.width / 2, 498);

  ctx.fillStyle = "#475569";
  ctx.font = "14px Inter, sans-serif";
  ctx.fillText(order.address.slice(0, 48), canvas.width / 2, 526);

  ctx.fillStyle = "#1d4ed8";
  ctx.font = "bold 15px monospace";
  ctx.fillText(`Owner UID: ${order.expected_uid || "ANY AUTHORIZED"}`, canvas.width / 2, 566);

  ctx.fillStyle = "#64748b";
  ctx.font = "12px monospace";
  ctx.fillText(
    `Geofence: ${order.target_lat.toFixed(6)}, ${order.target_lon.toFixed(6)} (r=${order.geofence_radius_m}m)`,
    canvas.width / 2,
    594
  );

  const link = document.createElement("a");
  link.download = `QR_${order.order_code}.png`;
  link.href = canvas.toDataURL("image/png");
  link.click();
  showToast(`QR ${order.order_code} berhasil didownload.`);
}

/* ---------- Camera QR Scanner ---------- */

async function stopQrScanner() {
  if (!state.qrScanner) return;
  try {
    await state.qrScanner.stop();
  } catch {}
  try {
    state.qrScanner.clear();
  } catch {}
  state.qrScanner = null;
}

async function closeQrScannerModal() {
  await stopQrScanner();
  $("qr-scanner-modal").classList.add("hidden");
  state.qrScanBusy = false;
}

async function handleQrPayload(rawText) {
  if (state.qrScanBusy) return;
  state.qrScanBusy = true;
  const statusEl = $("qr-scanner-status");
  if (statusEl) statusEl.textContent = `Memproses QR: ${rawText}...`;

  const body = { qr_payload: String(rawText).trim() };
  if ($("chk-scan-lock-gps")?.checked) {
    try {
      if (statusEl) statusEl.textContent = "Mengambil koordinat GPS HP...";
      const coords = await getPhoneGpsPosition();
      body.lock_lat = Number(coords.latitude.toFixed(6));
      body.lock_lon = Number(coords.longitude.toFixed(6));
    } catch (err) {
      showToast(`GPS HP gagal (${err.message}), memakai alamat asli paket.`);
    }
  }

  try {
    const res = await apiJson("/api/orders/scan-qr", {
      method: "POST",
      body: JSON.stringify(body),
    });
    await closeQrScannerModal();
    await loadOrders();
    if (window.innerWidth <= 768) {
      switchMobileView("map");
    }
    centerActiveOrder();
    const ord = res.order;
    const ownerStr = ord.expected_uid ? ` (pemilik: ${ord.expected_uid})` : "";
    const lockStr = res.geofence_locked_to_courier ? " · Geofence dikunci ke GPS HP" : "";
    showToast(`${ord.order_code} terkunci!${ownerStr}${lockStr}`);
  } catch (err) {
    state.qrScanBusy = false;
    if (statusEl) statusEl.textContent = `Error: ${err.message}`;
    showToast(err.message);
  }
}

async function openQrScannerModal() {
  const modal = $("qr-scanner-modal");
  const statusEl = $("qr-scanner-status");
  modal.classList.remove("hidden");
  state.qrScanBusy = false;
  statusEl.textContent = "Membuka kamera belakang...";

  if (typeof window.Html5Qrcode !== "function") {
    statusEl.textContent = "Kamera scanner tidak tersedia. Ketik kode order manual di bawah.";
    return;
  }

  await stopQrScanner();
  const scanner = new window.Html5Qrcode("qr-reader");
  state.qrScanner = scanner;
  try {
    await scanner.start(
      { facingMode: "environment" },
      { fps: 10, qrbox: { width: 220, height: 220 } },
      (decodedText) => {
        handleQrPayload(decodedText);
      },
      () => {}
    );
    statusEl.textContent = "Arahkan kamera belakang ke QR Resi paket.";
  } catch {
    statusEl.textContent = "Kamera tidak diizinkan / tidak ada. Ketik kode order manual di bawah.";
  }
}

async function scanQrFromGalleryFile(file) {
  if (!file) return;
  const statusEl = $("qr-scanner-status");
  if (typeof window.Html5Qrcode !== "function") {
    showToast("QR decoder belum siap. Coba refresh halaman.");
    return;
  }
  if (statusEl) statusEl.textContent = "Membaca QR dari gambar galeri...";
  await stopQrScanner();

  const fileScanner = new window.Html5Qrcode("qr-file-reader");
  try {
    const decodedText = await fileScanner.scanFile(file, false);
    await handleQrPayload(decodedText);
  } catch {
    state.qrScanBusy = false;
    if (statusEl) {
      statusEl.textContent =
        "QR tidak terbaca di gambar tersebut. Pastikan gambar QR jelas atau ketik kode order.";
    }
    showToast("QR tidak terbaca di gambar galeri.");
  } finally {
    try {
      fileScanner.clear();
    } catch {}
  }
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
    } else if (packet.type === "qr_scanned") {
      showToast(`QR Lock: ${packet.data.order_code} menunggu tap pemilik.`);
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

/* ---------- Navigation & Controls ---------- */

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

function switchMobileToolsSubtab(subtab) {
  state.mobileToolsSubtab = subtab;
  const shell = document.querySelector(".shell");
  if (shell) shell.setAttribute("data-tools-subtab", subtab);
  document.querySelectorAll(".mtool-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.toolsTab === subtab);
  });
  if (subtab === "tokens") switchOpsTab("tokens");
  if (subtab === "predict") switchOpsTab("predict");
}

function switchMobileView(view) {
  const shell = document.querySelector(".shell");
  if (!shell) return;
  shell.setAttribute("data-mobile-view", view);
  document.querySelectorAll(".mobile-nav-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.mobileTab === view);
  });
  if (view === "orders") switchOpsTab("orders");
  if (view === "tools") switchMobileToolsSubtab(state.mobileToolsSubtab);
  if (view === "map" && state.map) {
    setTimeout(() => state.map.invalidateSize(), 80);
  }
  window.scrollTo({ top: 0 });
}

function bindControls() {
  // Desktop right-panel tabs
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchOpsTab(btn.dataset.tab));
  });

  // Mobile bottom navigation
  document.querySelectorAll(".mobile-nav-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchMobileView(btn.dataset.mobileTab));
  });

  // Mobile Tokens & ML sub-tabs
  document.querySelectorAll(".mtool-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchMobileToolsSubtab(btn.dataset.toolsTab));
  });

  // QR Scanner triggers & modal
  ["btn-open-scanner", "btn-banner-scan", "btn-orders-scan"].forEach((id) => {
    const el = $(id);
    if (el) el.addEventListener("click", openQrScannerModal);
  });
  $("btn-close-scanner").addEventListener("click", closeQrScannerModal);
  $("qr-scanner-modal").addEventListener("click", (e) => {
    if (e.target.id === "qr-scanner-modal") closeQrScannerModal();
  });
  $("manual-qr-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const val = $("manual-qr-input").value.trim();
    if (!val) return;
    await handleQrPayload(val);
    $("manual-qr-input").value = "";
  });
  $("btn-scan-from-gallery").addEventListener("click", () => {
    $("qr-gallery-input").click();
  });
  $("qr-gallery-input").addEventListener("change", async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    await scanQrFromGalleryFile(file);
    e.target.value = "";
  });

  // QR Label modal
  $("btn-active-qr").addEventListener("click", () => {
    if (state.activeOrder) openQrLabelModal(state.activeOrder);
  });
  $("btn-close-label").addEventListener("click", closeQrLabelModal);
  $("qr-label-modal").addEventListener("click", (e) => {
    if (e.target.id === "qr-label-modal") closeQrLabelModal();
  });
  $("btn-download-qr").addEventListener("click", downloadQrLabelPng);
  $("btn-print-qr").addEventListener("click", () => window.print());

  // Phone GPS helpers
  $("btn-my-gps").addEventListener("click", useMyGpsForActiveOrder);
  $("btn-form-my-gps").addEventListener("click", async () => {
    try {
      const coords = await getPhoneGpsPosition();
      $("form-target-lat").value = coords.latitude.toFixed(6);
      $("form-target-lon").value = coords.longitude.toFixed(6);
      showToast(`GPS HP diisi (±${Math.round(coords.accuracy)} m).`);
    } catch (err) {
      showToast(err.message);
    }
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
    $("btn-toggle-pick").textContent = state.pickMode ? "Pick: ON" : "Pick Target";
    $("btn-toggle-pick").classList.toggle("btn-active-toggle", state.pickMode);
    if (state.pickMode) showToast("Tap map to move active order target.");
  });

  $("btn-clear-events").addEventListener("click", async () => {
    if (!confirm("Clear all handover event logs?")) return;
    await apiJson("/api/events", { method: "DELETE" });
    showToast("Audit logs cleared.");
  });

  $("btn-toggle-order-form").addEventListener("click", () => {
    populateOrderOwnerSelect();
    $("order-form").classList.toggle("hidden");
  });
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
        expected_uid: fd.get("expected_uid") || null,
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
        latitude: state.activeOrder ? state.activeOrder.target_lat : -6.2088,
        longitude: state.activeOrder ? state.activeOrder.target_lon : 106.8456,
        hdop: 1.12,
        satellites: 8,
        is_gps_lock: true,
      };
      if (mode === "ektp") body.rfid_uid = getSimulatedEktpUid();
      if (mode === "geofence") {
        body.latitude = (state.activeOrder ? state.activeOrder.target_lat : -6.2088) + 0.0031;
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
    navigator.serviceWorker
      .register("/sw.js", { updateViaCache: "none" })
      .then((reg) => reg.update())
      .catch((err) => {
        console.warn("Service worker registration skipped:", err);
      });
  }
}

bootstrap().catch((err) => {
  console.error("Dashboard bootstrap failed:", err);
  showToast("Init error: " + err.message);
});
