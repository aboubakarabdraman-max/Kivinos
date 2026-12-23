/* Exemple de serveur MCP local pour KIVINOS.
   Réglages (variables d'environnement) :
   - KIVINOS_MCP_TOKEN    jeton attendu (Authorization: Bearer …). Sans lui, un jeton est tiré au sort à chaque démarrage.
   - KIVINOS_MCP_ORIGINS  sites autorisés à appeler ce serveur depuis un navigateur, séparés par des virgules.
   - HOST                 127.0.0.1 par défaut : le serveur n'est pas joignable depuis le réseau.
   - PORT                 8787 par défaut. */
import http from "node:http";
import { createHash, randomBytes, timingSafeEqual } from "node:crypto";

const PORT = Number(process.env.PORT) || 8787;
const HOST = process.env.HOST || "127.0.0.1";
const GENERATED = !process.env.KIVINOS_MCP_TOKEN;
const API_TOKEN = process.env.KIVINOS_MCP_TOKEN || randomBytes(24).toString("hex");
const ORIGINS = (process.env.KIVINOS_MCP_ORIGINS || "https://aboubakarabdraman-max.github.io")
  .split(",").map(s => s.trim().replace(/\/+$/, "")).filter(Boolean);
const MAX_BODY = 1_000_000;  // octets par message
const MAX_CARDS = 2000;
const memoryCards = [];

const isLocalOrigin = (o) => /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o);
const originAllowed = (o) => ORIGINS.includes(o) || isLocalOrigin(o);

/* Un site piégé peut faire pointer son propre nom vers 127.0.0.1 (« DNS rebinding ») :
   en écoute locale, seul un nom d'hôte local est accepté. */
function hostAllowed(host) {
  if (HOST !== "127.0.0.1" && HOST !== "localhost") return true;
  return /^(localhost|127\.0\.0\.1)(:\d+)?$/i.test(host || "");
}

/* Comparaison à durée constante : la durée de la réponse ne renseigne pas sur le jeton. */
function tokenOk(header) {
  const h = (v) => createHash("sha256").update(v).digest();
  return timingSafeEqual(h(String(header || "")), h(`Bearer ${API_TOKEN}`));
}

const TOOLS = [
  {
    name: "kivinos_search_cards",
    description: "Recherche une fiche de savoir dans la mémoire KIVINOS.",
    inputSchema: {
      type: "object",
      properties: { query: { type: "string" } },
      required: ["query"]
    }
  },
  {
    name: "kivinos_upsert_card",
    description: "Ajoute ou met à jour une fiche distillée KIVINOS.",
    inputSchema: {
      type: "object",
      properties: {
        id: { type: "string" },
        title: { type: "string" },
        group: { type: "string" },
        content: { type: "string" }
      },
      required: ["title", "content"]
    }
  }
];

function handleRpc(reqBody) {
  const { id, method, params = {} } = reqBody;
  if (method === "initialize") {
    return {
      jsonrpc: "2.0",
      id,
      result: {
        protocolVersion: "2024-11-05",
        capabilities: { tools: {}, resources: {} },
        serverInfo: { name: "kivinos-mcp-server", version: "1.0.0" }
      }
    };
  }
  if (method === "tools/list") {
    return { jsonrpc: "2.0", id, result: { tools: TOOLS } };
  }
  if (method === "resources/list") {
    return {
      jsonrpc: "2.0",
      id,
      result: {
        resources: memoryCards.map(c => ({
          uri: `kivinos://card/${c.id}`,
          name: c.title,
          mimeType: "application/json"
        }))
      }
    };
  }
  if (method === "tools/call") {
    if (params.name === "kivinos_upsert_card") {
      const card = {
        id: String(params.arguments?.id || "card_" + Date.now()),
        title: String(params.arguments?.title || "Sans titre"),
        group: String(params.arguments?.group || "Général"),
        content: String(params.arguments?.content || "")
      };
      const at = memoryCards.findIndex(c => c.id === card.id);
      if (at >= 0) memoryCards[at] = card;
      else memoryCards.push(card);
      if (memoryCards.length > MAX_CARDS) memoryCards.shift();
      return {
        jsonrpc: "2.0",
        id,
        result: { content: [{ type: "text", text: JSON.stringify({ saved: true, card }) }] }
      };
    }
    if (params.name === "kivinos_search_cards") {
      const q = String(params.arguments?.query || "").toLowerCase();
      const hits = memoryCards.filter(
        c => c.title.toLowerCase().includes(q) || c.content.toLowerCase().includes(q)
      );
      return {
        jsonrpc: "2.0",
        id,
        result: { content: [{ type: "text", text: JSON.stringify({ count: hits.length, hits }) }] }
      };
    }
  }
  return { jsonrpc: "2.0", id, error: { code: -32601, message: `Méthode inconnue: ${method}` } };
}

function send(res, status, obj) {
  res.writeHead(status, { "Content-Type": "application/json" });
  res.end(JSON.stringify(obj));
}

http.createServer((req, res) => {
  const origin = req.headers.origin;
  res.setHeader("Vary", "Origin");
  if (!hostAllowed(req.headers.host)) return send(res, 403, { error: "Nom d'hôte refusé" });
  if (origin && !originAllowed(origin)) return send(res, 403, { error: "Site non autorisé (voir KIVINOS_MCP_ORIGINS)" });
  if (origin) {
    res.setHeader("Access-Control-Allow-Origin", origin);
    res.setHeader("Access-Control-Allow-Headers", "Content-Type, Authorization, Mcp-Session-Id");
    res.setHeader("Access-Control-Allow-Methods", "POST, OPTIONS");
    // Chrome : un site en ligne qui appelle un serveur local doit y être invité explicitement.
    if (req.headers["access-control-request-private-network"] === "true") res.setHeader("Access-Control-Allow-Private-Network", "true");
  }

  if (req.method === "OPTIONS") { res.writeHead(204); return res.end(); }
  if (req.url !== "/mcp" || req.method !== "POST") return send(res, 404, { error: "Utilisez POST /mcp" });
  if (!tokenOk(req.headers.authorization)) return send(res, 401, { error: "Jeton absent ou invalide" });

  const chunks = [];
  let size = 0;
  let refused = false;
  req.on("data", chunk => {
    if (refused) return;
    size += chunk.length;
    if (size > MAX_BODY) {
      refused = true;
      res.setHeader("Connection", "close");
      send(res, 413, { error: "Message trop volumineux" });
      return;
    }
    chunks.push(chunk);
  });
  req.on("end", () => {
    if (refused) return;
    let parsed;
    try {
      parsed = JSON.parse(Buffer.concat(chunks).toString("utf8") || "{}");
      if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) throw new Error("Message JSON-RPC attendu.");
    } catch (e) {
      return send(res, 400, { jsonrpc: "2.0", id: null, error: { code: -32700, message: e.message } });
    }
    if (parsed.id === undefined) { res.writeHead(202); return res.end(); }
    try {
      send(res, 200, handleRpc(parsed));
    } catch {
      send(res, 500, { jsonrpc: "2.0", id: parsed.id, error: { code: -32603, message: "Erreur interne" } });
    }
  });
}).listen(PORT, HOST, () => {
  console.log(`KIVINOS MCP Server prêt sur http://${HOST}:${PORT}/mcp`);
  if (GENERATED) console.log(`Jeton pour cette session (à coller dans KIVINOS) : ${API_TOKEN}\nPour un jeton fixe, définissez KIVINOS_MCP_TOKEN.`);
});
