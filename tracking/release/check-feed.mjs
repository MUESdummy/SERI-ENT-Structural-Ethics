// Node 22+. This reads only the public edition. Run from either project checkout.
import { readFileSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import assert from 'node:assert/strict'
import { join } from 'node:path'
const [seri,ent,live] = process.argv.slice(2)
if (!seri || !ent) throw Error('Expected SERI checkout, ENT checkout and optionally a captured public directory')
const raw = readFileSync(new URL('./tracker-3.json',import.meta.url))
assert.equal(createHash('sha256').update(raw).digest('hex'),'7994812c0b5c963a2a87b82707f5bd3d10b6a37d70fb30edc35e6d3b4fec8aa9')
const lock = JSON.parse(raw)
const bytes = (repo,sha,path) => execFileSync('git',['--no-replace-objects','-C',repo,'cat-file','blob',sha+':'+path],
  {maxBuffer:4000000,env:{PATH:process.env.PATH,GIT_NO_LAZY_FETCH:'1',GIT_CONFIG_NOSYSTEM:'1',GIT_CONFIG_GLOBAL:'/dev/null'}})
const sha = v => createHash('sha256').update(v).digest('hex')
const feed = bytes(ent,lock.ent,'seri-tracker-feed.json')
assert.equal(sha(feed),lock.feed_sha256)
const report = JSON.parse(feed)
assert.equal(report.revision,2)
const expected = report.fingerprints
assert.equal(Object.keys(expected).length,31)
for (const [id,path] of Object.entries(lock.sources)) {
  assert.equal(sha(bytes(seri,lock.seri,path)),expected[id],id)
}
assert.equal(Object.keys(lock.sources).length,13)
if(live) assert.equal(sha(readFileSync(join(live,'seri-tracker-feed.json'))),lock.feed_sha256,'live feed changed')
function entries(html,applyPublishedRoutes) {
  const part=html.match(/<main\b[^>]*>([\s\S]*?)<\/main>/i)?.[1]
  assert.ok(part && part.includes('SERI'))
  const clean=s=>s.replace(/<[^>]*>/g,' ').replace(/&nbsp;/gi,' ').replace(/&amp;/g,'&').replace(/\s+/g,' ').trim()
  return [...part.matchAll(/<section\b[^>]*?\bid=["']([\w-]+)["'][^>]*>([\s\S]*?)<\/section>/gi)].map(([,id,raw])=>{
    const links=[...raw.matchAll(/href=["']([^"']+)["']/g)].map(m=>applyPublishedRoutes && Object.hasOwn(lock.routes,m[1])?lock.routes[m[1]]:m[1])
    return {id,heading:clean(raw.match(/<h2[^>]*>([\s\S]*?)<\/h2>/i)?.[1]||id),hash:sha(clean(raw)+' '+links.join(' '))}
  })
}
for(const lang of ['en','ar']){
  const page=lang==='en'?'seri':'seri-ar'
  const source=bytes(ent,lock.ent,page+'.html')
  assert.equal(sha(source),lock.html_sha256[lang])
  const sections=entries(source.toString('utf8'),true)
  assert.deepEqual(sections.map(s=>s.id),lock.sections)
  for(const s of sections) assert.equal(s.hash,expected[lang+'.'+s.id],lang+'.'+s.id)
  assert.equal(sha(JSON.stringify(sections)),expected[lang],lang)
  if(live) assert.deepEqual(entries(readFileSync(join(live,page),'utf8'),false),sections)
}
console.log('31/31 public fingerprints verified at revision 2.'+(live?' Captured pages and feed agree.':' Historical sources only.'))
