import http from "node:http";

const PORT = process.env.PORT || 8787;
const API_TOKEN = process.env.KIVINOS_MCP_TOKEN || "";
const memoryCards = [];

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
        id: params.arguments?.id || "card_" + Date.now(),
        title: params.arguments?.title || "Sans titre",
        group: params.arguments?.group || "Général",
        content: params.arguments?.content || ""
      };
      memoryCards.push(card);
      return {
        jsonrpc: "2.0",
        id,
        result: { content: [{ type: "text", text: JSON.stringify({ saved: true, card }) }] }
      };
    }
    if (params.name === "kivinos_search_cards") {
      const q = (params.arguments?.query || "").toLowerCase();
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

http.createServer((req, res) => {
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type, Authorization, Mcp-Session-Id");
  res.setHeader("Access-Control-Allow-Methods", "POST, OPTIONS");

  if (req.method === "OPTIONS") { res.writeHead(204); return res.end(); }
  if (req.url !== "/mcp" || req.method !== "POST") {
    res.writeHead(404, { "Content-Type": "application/json" });
    return res.end(JSON.stringify({ error: "Utilisez POST /mcp" }));
  }
  if (API_TOKEN && req.headers.authorization !== `Bearer ${API_TOKEN}`) {
    res.writeHead(401, { "Content-Type": "application/json" });
    return res.end(JSON.stringify({ error: "Token invalide" }));
  }

  let body = "";
  req.on("data", chunk => (body += chunk));
  req.on("end", () => {
    try {
      const parsed = JSON.parse(body || "{}");
      if (parsed.id === undefined) { res.writeHead(202); return res.end(); }
      res.writeHead(200, { "Content-Type": "application/json" });
      res.end(JSON.stringify(handleRpc(parsed)));
    } catch (e) {
      res.writeHead(400, { "Content-Type": "application/json" });
      res.end(JSON.stringify({ jsonrpc: "2.0", error: { code: -32700, message: e.message } }));
    }
  });
}).listen(PORT, () => console.log(`KIVINOS MCP Server prêt sur http://localhost:${PORT}/mcp`));
