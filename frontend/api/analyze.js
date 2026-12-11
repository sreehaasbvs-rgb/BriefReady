import { callGeminiBriefAnalyzer } from './_lib/geminiBrief.js';

function setCorsHeaders(res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'POST, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
}

export default async function handler(req, res) {
  setCorsHeaders(res);

  if (req.method === 'OPTIONS') {
    return res.status(204).end();
  }

  if (req.method !== 'POST') {
    return res.status(405).json({ detail: 'Method not allowed. Use POST.' });
  }

  const rawText = req.body?.raw_text;
  if (typeof rawText !== 'string' || !rawText.trim()) {
    return res.status(400).json({ detail: 'raw_text must be a non-empty string.' });
  }

  try {
    const verified = await callGeminiBriefAnalyzer({ rawText });
    return res.status(200).json(verified);
  } catch (err) {
    const status = err?.message?.includes('GEMINI_API_KEY') ? 503 : 500;
    return res.status(status).json({
      detail: err?.message || 'Failed to analyze client brief.',
    });
  }
}
