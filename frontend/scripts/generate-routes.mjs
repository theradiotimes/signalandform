import { copyFile, mkdir, readFile } from 'node:fs/promises'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const scriptDir = path.dirname(fileURLToPath(import.meta.url))
const frontendDir = path.resolve(scriptDir, '..')
const projectDir = path.resolve(frontendDir, '..')

const distDir = path.join(frontendDir, 'dist')
const sourceHtml = path.join(distDir, 'index.html')
const collectionsFile = path.join(projectDir, 'app', 'collections.json')

const collections = JSON.parse(
  await readFile(collectionsFile, 'utf8'),
)

if (!Array.isArray(collections)) {
  throw new Error('Collections data must be an array')
}

const slugs = new Set()

for (const collection of collections) {
  const slug = collection.slug

  if (
    typeof slug !== 'string' ||
    !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug)
  ) {
    throw new Error(`Invalid collection slug: ${String(slug)}`)
  }

  if (slugs.has(slug)) {
    throw new Error(`Duplicate collection slug: ${slug}`)
  }

  slugs.add(slug)
}

const routes = [
  'collections',
  ...Array.from(slugs, (slug) => path.join('collections', slug)),
]

for (const route of routes) {
  const routeDir = path.join(distDir, route)

  await mkdir(routeDir, { recursive: true })
  await copyFile(sourceHtml, path.join(routeDir, 'index.html'))

  console.log(`Generated: ${path.join(route, 'index.html')}`)
}