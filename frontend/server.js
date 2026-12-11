import './env.js';
import http from 'node:http';
import analyzeHandler from './api/analyze.js';
import reAuditHandler from './api/re-audit.js';

const PORT = Number(process.env.API_PORT || 3001);

function hasConfiguredGeminiKey() {
  const key = process.env.GEMINI_API_KEY?.trim();
  return Boolean(key && key !== 'PASTE_YOUR_KEY_HERE');
}

function enhanceResponse(nodeRes) {
  nodeRes.status = (code) => {
    nodeRes.statusCode = code;
    return nodeRes;
  };
  nodeRes.json = (payload) => {
    if (!nodeRes.headersSent) {
      nodeRes.setHeader('Content-Type', 'application/json');
    }
    nodeRes.end(JSON.stringify(payload));
    return nodeRes;
  };
  return nodeRes;
}

function readJsonBody(req) {
  return new Promise((resolve, reject) => {
    let raw = '';
    req.on('data', (chunk) => {
      raw += chunk;
      if (raw.length > 2 * 1024 * 1024) {
        reject(new Error('Request payload too large'));
      }
    });
    req.on('end', () => {
      if (!raw.trim()) return resolve({});
      try {
        resolve(JSON.parse(raw));
      } catch {
        reject(new Error('Invalid JSON request body'));
      }
    });
    req.on('error', reject);
  });
}

const server = http.createServer(async (req, nodeRes) => {
  const res = enhanceResponse(nodeRes);

  // CORS for Vite dev server
  res.setHeader('Access-Control-Allow-Origin', 'http://localhost:5173');
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');

  if (req.method === 'OPTIONS') {
    return res.status(204).end();
  }

  const pathname = (req.url || '/').split('?')[0];

  if (req.method === 'GET' && pathname === '/api/health') {
    return res.status(200).json({
      status: 'ok',
      hasApiKey: hasConfiguredGeminiKey(),
    });
  }

  if (req.method === 'POST' && (pathname === '/api/analyze' || pathname === '/api/re-audit')) {
    try {
      req.body = await readJsonBody(req);
    } catch (err) {
      return res.status(400).json({ detail: err.message });
    }

    if (pathname === '/api/analyze') {
      return analyzeHandler(req, res);
    }
    return reAuditHandler(req, res);
  }

  return res.status(404).json({ detail: `Route ${req.method} ${pathname} not found` });
});

server.listen(PORT, '127.0.0.1', () => {
  console.log(`[BriefReady Proxy] Listening on http://127.0.0.1:${PORT}`);
  console.log(`[BriefReady Proxy] GEMINI_API_KEY loaded: ${hasConfiguredGeminiKey()}`);
});
