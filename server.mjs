import { createServer } from 'node:http'
import { readdirSync, createReadStream } from 'node:fs'
import { join, relative, extname, sep } from 'node:path'

const root = join(import.meta.dirname, 'site')
const types = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json',
  '.jpg': 'image/jpeg',
  '.png': 'image/png',
  '.svg': 'image/svg+xml',
  '.webp': 'image/webp'
}

// Only serve known public files. Request paths never become filesystem paths.
const files = new Map()
for (const entry of readdirSync(root, { recursive: true, withFileTypes: true })) {
  if (!entry.isFile() || !types[extname(entry.name)]) continue
  const file = join(entry.parentPath, entry.name)
  files.set('/' + relative(root, file).split(sep).map(encodeURIComponent).join('/'), file)
}

const server = createServer((req, res) => {
  res.setHeader('Content-Security-Policy', [
    "default-src 'none'", "script-src 'self'", "style-src 'self'",
    "img-src 'self'", "connect-src 'self'", "base-uri 'none'",
    "form-action 'none'", "frame-ancestors 'none'"
  ].join('; '))
  res.setHeader('X-Content-Type-Options', 'nosniff')
  res.setHeader('X-Frame-Options', 'DENY')
  res.setHeader('Referrer-Policy', 'no-referrer')
  res.setHeader('Permissions-Policy', 'camera=(), microphone=(), geolocation=()')
  if (!['GET', 'HEAD'].includes(req.method)) {
    return res.writeHead(405, { Allow: 'GET, HEAD' }).end()
  }
  const path = req.url.split('?')[0]
  const file = files.get(path === '/' ? '/index.html' : path)
  if (!file) return res.writeHead(404).end()
  res.setHeader('Content-Type', types[extname(file)])
  res.setHeader('Cache-Control', 'no-cache')
  if (req.method === 'HEAD') return res.end()
  const stream = createReadStream(file)
  stream.on('error', () => res.headersSent ? res.destroy() : res.writeHead(500).end())
  res.on('close', () => stream.destroy())
  stream.pipe(res)
})

server.listen(Number(process.env.PORT || 10000), process.env.BIND_ADDRESS || '0.0.0.0', () => {
  console.log('Serving D Chill Spot on port', server.address().port)
})
