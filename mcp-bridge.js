/* =========================================================
   KIVINOS — Client MCP (Model Context Protocol - JSON-RPC 2.0)
   Transport : Streamable HTTP / SSE compatible navigateur
   ========================================================= */
(function (global) {
  const SERVERS_KEY = "kivinos_mcp_servers_v1";
  let rpcCounter = 1;

  function listServers() {
    try {
      return JSON.parse(localStorage.getItem(SERVERS_KEY) || "[]");
    } catch {
      return [];
    }
  }

  function saveServers(servers) {
    localStorage.setItem(SERVERS_KEY, JSON.stringify(servers));
    return servers;
  }

  function addServer({ name, url, apiKey = "" }) {
    if (!name || !url) throw new Error("Nom et URL du serveur MCP obligatoires.");
    const servers = listServers();
    const item = {
      id: "mcp_" + Date.now(),
      name: name.trim(),
      url: url.trim(),
      apiKey: apiKey.trim(),
      sessionId: null,
      status: "HORS_LIGNE",
      tools: [],
      resources: [],
      lastSync: null
    };
    servers.push(item);
    saveServers(servers);
    return item;
  }

  function removeServer(id) {
    return saveServers(listServers().filter(s => s.id !== id));
  }

  function updateServer(id, patch) {
    const servers = listServers().map(s => (s.id === id ? { ...s, ...patch } : s));
    saveServers(servers);
    return servers.find(s => s.id === id);
  }

  async function rpc(server, method, params = {}, isNotification = false) {
    const headers = {
      "Content-Type": "application/json",
      "Accept": "application/json, text/event-stream"
    };
    if (server.apiKey) headers["Authorization"] = `Bearer ${server.apiKey}`;
    if (server.sessionId) headers["Mcp-Session-Id"] = server.sessionId;

    const payload = isNotification
      ? { jsonrpc: "2.0", method, params }
      : { jsonrpc: "2.0", id: rpcCounter++, method, params };

    const res = await fetch(server.url, {
      method: "POST",
      headers,
      body: JSON.stringify(payload)
    });

    const newSession = res.headers.get("Mcp-Session-Id");
    if (newSession) server.sessionId = newSession;

    if (isNotification) return { ok: res.ok };

    const contentType = res.headers.get("content-type") || "";
    let data;
    if (contentType.includes("text/event-stream")) {
      const raw = await res.text();
      const dataLines = raw
        .split("\n")
        .filter(l => l.startsWith("data:"))
        .map(l => l.slice(5).trim())
        .filter(Boolean);
      data = dataLines.length ? JSON.parse(dataLines[dataLines.length - 1]) : {};
    } else {
      data = await res.json();
    }

    if (!res.ok || data.error) {
      throw new Error(data?.error?.message || `Erreur MCP HTTP ${res.status}`);
    }
    return data.result;
  }

  async function connectServer(id) {
    const server = listServers().find(s => s.id === id);
    if (!server) throw new Error("Serveur MCP introuvable.");
    const t0 = performance.now();
    try {
      const init = await rpc(server, "initialize", {
        protocolVersion: "2024-11-05",
        capabilities: { roots: { listChanged: false } },
        clientInfo: { name: "KIVINOS", version: "1.0.0" }
      });
      await rpc(server, "notifications/initialized", {}, true).catch(() => {});
      const toolsRes = await rpc(server, "tools/list", {}).catch(() => ({ tools: [] }));
      const resourcesRes = await rpc(server, "resources/list", {}).catch(() => ({ resources: [] }));

      const latencyMs = Math.round(performance.now() - t0);
      const updated = updateServer(id, {
        sessionId: server.sessionId,
        status: "CONNECTÉ",
        serverInfo: init?.serverInfo || null,
        tools: toolsRes?.tools || [],
        resources: resourcesRes?.resources || [],
        lastSync: new Date().toISOString(),
        latencyMs
      });
      return { ok: true, server: updated };
    } catch (err) {
      updateServer(id, { status: "ERREUR", lastError: err.message });
      return { ok: false, error: err.message };
    }
  }

  async function callTool(serverId, toolName, args = {}) {
    const server = listServers().find(s => s.id === serverId);
    if (!server) return { ok: false, error: "Serveur MCP introuvable." };
    const t0 = performance.now();
    try {
      const result = await rpc(server, "tools/call", { name: toolName, arguments: args });
      return { ok: true, latencyMs: Math.round(performance.now() - t0), result };
    } catch (err) {
      return { ok: false, error: err.message };
    }
  }

  function exportCardsAsMCPResources(cards = []) {
    return {
      protocol: "mcp",
      version: "2024-11-05",
      source: "KIVINOS",
      exportedAt: new Date().toISOString(),
      resources: cards.map(c => ({
        uri: `kivinos://card/${c.id || "unknown"}`,
        name: c.title || c.titre || "Fiche KIVINOS",
        description: c.summary || c.resume || "",
        mimeType: "application/json",
        metadata: {
          group: c.group || c.specialite || "Général",
          score: c.qualityScore || null
        },
        text: JSON.stringify(c)
      }))
    };
  }

  global.KivinosMCP = {
    listServers,
    addServer,
    removeServer,
    connectServer,
    callTool,
    exportCardsAsMCPResources
  };
})(window);
