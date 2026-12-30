import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';

const PORT = Number(process.env.PORT || 3000);
const HOST = '0.0.0.0';

function listTree(dir, prefix = '') {
  const entries = fs
    .readdirSync(dir, { withFileTypes: true })
    .filter((e) => !['.git', 'node_modules', '.venv', '__pycache__', '.pytest_cache'].includes(e.name))
    .sort((a, b) => Number(b.isDirectory()) - Number(a.isDirectory()) || a.name.localeCompare(b.name));

  const lines = [];
  for (const entry of entries) {
    lines.push(`${prefix}${entry.name}${entry.isDirectory() ? '/' : ''}`);
    if (entry.isDirectory()) {
      lines.push(...listTree(path.join(dir, entry.name), `${prefix}  `));
    }
  }
  return lines;
}

const server = http.createServer((req, res) => {
  if (req.url === '/health') {
    res.writeHead(200, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({ status: 'ok', service: 'vendor-due-diligence-mcp' }));
    return;
  }

  const tree = listTree(process.cwd()).join('\n');
  const html = `<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>vendor-due-diligence-mcp</title>
  <style>
    body { font-family: ui-sans-serif, system-ui, sans-serif; max-width: 760px; margin: 48px auto; padding: 0 20px; color: #111827; line-height: 1.6; }
    h1 { font-size: 1.5rem; margin-bottom: 0.25rem; }
    p { color: #4b5563; margin-top: 0; }
    pre { background: #f3f4f6; padding: 16px; border-radius: 8px; overflow-x: auto; font-size: 0.875rem; }
  </style>
</head>
<body>
  <h1>vendor-due-diligence-mcp</h1>
  <p>Permissioned multi-source MCP server workspace (Python project scaffold ready on port ${PORT}).</p>
  <pre>${tree.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')}</pre>
</body>
</html>`;

  res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
  res.end(html);
});

server.listen(PORT, HOST, () => {
  console.log(`Dev server listening on http://${HOST}:${PORT}`);
});
