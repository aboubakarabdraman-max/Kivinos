/* =========================================================
   KIVINOS — API Bridge Multi-Modèles & Outils Externes
   Stockage des clés : localStorage uniquement (jamais sur GitHub)
   ========================================================= */
(function (global) {
  const STORAGE_KEY = "kivinos_api_config_v1";

  const DEFAULT_CONFIG = {
    provider: "gemini", // "gemini" | "openai" | "custom"
    geminiKey: "",
    geminiModel: "gemini-2.5-flash",
    openaiKey: "",
    openaiBaseUrl: "[https://api.openai.com/v1](https://api.openai.com/v1)",
    openaiModel: "gpt-4o-mini",
    webhookUrl: "",
    webhookSecret: ""
  };

  function getConfig() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      return raw ? { ...DEFAULT_CONFIG, ...JSON.parse(raw) } : { ...DEFAULT_CONFIG };
    } catch {
      return { ...DEFAULT_CONFIG };
    }
  }

  function saveConfig(partial) {
    const next = { ...getConfig(), ...partial };
    localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
    emitAudit("CONFIG", "API Bridge mis à jour", { provider: next.provider });
    return next;
  }

  function emitAudit(type, detail, meta = {}) {
    if (typeof global.kivinosAuditLog === "function") {
      try { global.kivinosAuditLog({ actor: "API-Bridge", type, detail, meta }); } catch {}
    }
  }

  async function askGemini({ systemPrompt, userPrompt, config }) {
    if (!config.geminiKey) throw new Error("Clé API Gemini manquante dans Paramètres → API & MCP.");
    const url = `[https://generativelanguage.googleapis.com/v1beta/models/$](https://generativelanguage.googleapis.com/v1beta/models/$){encodeURIComponent(config.geminiModel)}:generateContent?key=${encodeURIComponent(config.geminiKey)}`;
    const body = {
      contents: [{ role: "user", parts: [{ text: userPrompt }] }]
    };
    if (systemPrompt) {
      body.systemInstruction = { parts: [{ text: systemPrompt }] };
    }
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data?.error?.message || `Erreur Gemini HTTP ${res.status}`);
    const text = data?.candidates?.[0]?.content?.parts?.map(p => p.text || "").join("\n") || "";
    return { provider: "gemini", model: config.geminiModel, text, raw: data };
  }

  async function askOpenAICompatible({ systemPrompt, userPrompt, config }) {
    if (!config.openaiKey) throw new Error("Clé API OpenAI/OpenRouter manquante.");
    const base = (config.openaiBaseUrl || "[https://api.openai.com/v1](https://api.openai.com/v1)").replace(/\/+$/, "");
    const messages = [];
    if (systemPrompt) messages.push({ role: "system", content: systemPrompt });
    messages.push({ role: "user", content: userPrompt });

    const res = await fetch(`${base}/chat/completions`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${config.openaiKey}`
      },
      body: JSON.stringify({ model: config.openaiModel, messages })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data?.error?.message || `Erreur OpenAI HTTP ${res.status}`);
    const text = data?.choices?.[0]?.message?.content || "";
    return { provider: "openai", model: config.openaiModel, text, raw: data };
  }

  async function askModel({ systemPrompt = "", userPrompt = "", contextCards = [], provider } = {}) {
    const config = getConfig();
    const activeProvider = provider || config.provider;
    const t0 = performance.now();

    const contextBlock = contextCards.length
      ? `\n\n[CONTEXTE KIVINOS]\n${JSON.stringify(contextCards, null, 2)}`
      : "";
    const fullPrompt = `${userPrompt}${contextBlock}`;

    try {
      let result;
      if (activeProvider === "gemini") {
        result = await askGemini({ systemPrompt, userPrompt: fullPrompt, config });
      } else {
        result = await askOpenAICompatible({ systemPrompt, userPrompt: fullPrompt, config });
      }
      const latencyMs = Math.round(performance.now() - t0);
      emitAudit("SORTIE", `Appel modèle ${result.provider}/${result.model}`, { latencyMs });
      return { ok: true, latencyMs, ...result };
    } catch (err) {
      const latencyMs = Math.round(performance.now() - t0);
      emitAudit("ERREUR", err.message, { provider: activeProvider, latencyMs });
      return { ok: false, provider: activeProvider, latencyMs, error: err.message };
    }
  }

  async function callToolWebhook(payload, customUrl) {
    const config = getConfig();
    const url = customUrl || config.webhookUrl;
    if (!url) return { ok: false, error: "Aucune URL de Webhook/Outil configurée." };
    const t0 = performance.now();
    try {
      const headers = { "Content-Type": "application/json" };
      if (config.webhookSecret) headers["X-Kivinos-Secret"] = config.webhookSecret;
      const res = await fetch(url, {
        method: "POST",
        headers,
        body: JSON.stringify({ source: "KIVINOS", timestamp: new Date().toISOString(), payload })
      });
      const text = await res.text();
      let data;
      try { data = JSON.parse(text); } catch { data = text; }
      const latencyMs = Math.round(performance.now() - t0);
      emitAudit("SORTIE", `Webhook envoyé (${res.status})`, { url, latencyMs });
      return { ok: res.ok, status: res.status, latencyMs, data };
    } catch (err) {
      return { ok: false, error: err.message };
    }
  }

  async function testConnection(provider) {
    return askModel({
      provider,
      systemPrompt: "Réponds uniquement par: KIVINOS_API_OK",
      userPrompt: "Test de connexion."
    });
  }

  global.KivinosAPI = {
    getConfig,
    saveConfig,
    askModel,
    callToolWebhook,
    testConnection
  };
})(window);
