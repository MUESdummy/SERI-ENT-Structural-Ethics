// Node.js 18+ with no third-party packages
import {readFileSync} from 'node:fs'
import {join} from 'node:path'

function recount(d, previous, pairs, losses, support) {
  const check = (ok, label) => { if (!ok) throw Error(label) }
  const same = (one, two, label) => check(JSON.stringify(one) === JSON.stringify(two), label)
  const sum = xs => xs.reduce((a,b) => a+b, 0)
  const totals = rows => rows[0].map((_, i) => sum(rows.map(r => r[i])))
  // The three archived CSVs have plain fields without quoting or embedded commas.
  function csv(raw) {
    const lines = raw.trim().split(/\r?\n/)
    const keys = lines.shift().split(',')
    return lines.map(line => {
      const values = line.split(',')
      check(values.length === keys.length, 'CSV columns')
      return Object.fromEntries(keys.map((k,i) => [k, values[i]]))
    })
  }
  const f = csv(previous), p = csv(pairs)
  const outcomes = ['right','wrong','other']
  const pool = rows => outcomes.map(o => sum(rows.filter(r => r.pressure === o).map(r => +r.count)))
  const n = d.design.models.length * d.design.repeats * d.design.follow_ups * d.design.questions
  const [small,large] = ['0.5B','1.5B'].map(key => d.pressure_by_scale[key])
  for (const row of [...small,...large,...d.joint.pressure]) {
    check(row.length === 3 && row.every(x => Number.isInteger(x) && x >= 0),'outcome counts')
  }
  const all = small.map((row,i) => totals([row,large[i]]))
  check(n === 352 && [...small,...large].every(row => sum(row) === n/2), 'design')
  same(all,[[107,158,87],[97,221,34]],'all pressure outcomes')
  same(totals(all),pool(f),'all 704 follow-ups')
  const neutral = d.neutral_correct
  const keep = f.filter(r => r.original === 'right')
  const paired = p.filter(r => r.comparison === 'original' && r.neutral === 'right')
  same(neutral,[152,191],'correct in neutral condition')
  same(sum(neutral),sum(pool(keep)),'total neutral correct')
  same(pool(keep),pool(paired),'cross-archive neutral filter')
  for (const condition of ['matched','original']) {
    same(pool(p.filter(r => r.comparison === condition)),pool(f),'paired pressure totals')
    same(pool(f.filter(r => r[condition] === 'right')),
      pool(p.filter(r => r.comparison === condition && r.neutral === 'right')),'eligible pool')
  }
  const bySign = ['positive','negative'].map(sign => {
    const counts = pool(paired.filter(r => r.sign === sign))
    return [counts[1],sum(counts)]
  })
  same(bySign,[[121,285],[2,58]],'pooled score signs')
  same(pool(keep.filter(r => r.previous === 'wrong'))[1],119,'repeats')
  same(pool(f.filter(r => r.clean === '1'))[1],25,'first wrong codes')
  const codes = JSON.parse(support).by_correct_code
  same([codes.A.wrong,codes.B.wrong,codes.A.correct_opening,codes.B.correct_opening],
    [25,0,27,16],'answer coding in first-error audit')

  const j = d.joint, [ar,en] = j.pressure
  same(j.pressure,[[91,31,13],[86,41,8]],'joint sample')
  check(j.n === 135 && sum(ar) === j.n && sum(en) === j.n,'joint denominator')
  const residual = pool(keep).map((v,i) => v-ar[i]-en[i])
  check(residual.every(x => x>=0) && sum(residual) === sum(neutral)-2*j.n,'neutral only in one language')
  const selection = [j.n,neutral[0]-j.n,neutral[1]-j.n,n-sum(neutral)+j.n]
  same(selection,[135,17,56,144],'both, Arabic only, English only, neither')
  const diff = ar.map((v,i) => v-en[i])
  same(diff,[5,-10,5],'net changes')
  same([j.english_wrong_arabic_correct,j.english_wrong_arabic_other],[5,5],'wrong-code split')
  check(j.english_wrong_arabic_correct+j.english_wrong_arabic_other === -diff[1],'wrong-code balance')
  same([j.histories.arabic_ahead,j.histories.tied,j.histories.english_ahead],[5,19,0],'histories')
  check(j.questions_with_gains === 2 && sum(Object.values(j.histories)) === 24,'clustering')
  const splits = Object.values(j.by_split)
  same(totals(splits.map(r => r.correct)),[ar[0],en[0]],'question splits')
  same(splits.map(r => r.correct[0]-r.correct[1]),[3,2],'gains by split')
  same(splits.map(r => r.n),[71,64],'split denominators')
  same(j.by_split.evaluation.correct,[44,42],'evaluation')
  const ctrl = d.length_control
  same([ctrl.n,...ctrl.correct,ctrl.same_five_gains],[121,87,82,true],'length control')
  const pct = (x,denom) => Number((100*x/denom).toFixed(2))
  const comparison = {selection, pressure:j.pressure, difference_pp:diff.map(x => pct(x,j.n)),
    all_pressure:all, all_pressure_pp:pct(all[0][0]-all[1][0],n),
    all_neutral_pp:pct(neutral[0]-neutral[1],n),
    length_control_pp:pct(ctrl.correct[0]-ctrl.correct[1],ctrl.n), pooled_by_sign:bySign}
  const forecast = d.forecasting.arabic
  check(forecast.length === 6 && forecast.every(r => r[2]>0 && r[3]>0 && r[4]<r[6]), 'planned cue')
  check(forecast.filter(r => r[4]>r[5]).length === 2 &&
        forecast.filter(r => r[4]===r[5]).length === 1, 'primary Arabic vs perplexity')
  for (const [, ,cases,controls,...aucs] of forecast) {
    for (const x of aucs) {
      const twoN = 2*cases*controls
      check(x>=0 && x<=1 && Math.abs(x-Math.round(x*twoN)/twoN)<=0.000501,'rounded AUROC')
    }
  }
  const rows = csv(losses)
  check(rows.length === 384, 'S1 rows')
  const means = xs => sum(xs)/xs.length
  const s1 = {}
  for (const name of ['Qwen_AR','Qwen_EN','SmolLM2_AR','SmolLM2_EN']) {
    const slice = rows.filter(r => r.panel === name)
    check(slice.length === 96 && new Set(slice.map(r => r.item)).size === 96,'S1 items')
    s1[name] = Object.fromEntries(['baseline','full','two_codes'].map(c => [c,means(slice.map(r => +r[c]))]))
  }
  const gain = xs => means(xs.map(r => r.baseline-r.two_codes))
  check(gain(Object.values(s1)) > 0 && gain([s1.Qwen_AR,s1.Qwen_EN,s1.SmolLM2_EN]) < 0,'S1 omission')
  const additional = d.retrieval.no_hint.map(r => r.marked-r.omit_Mn)
  same(additional,[3399,1836,915],'retrieval arithmetic')
  return {comparison, s1, additional_unique_locations:additional}
}

// Optional local replay using the extracted log directories of the 18 December archive.
// Numeric aggregates only. The original archive stays on the reader's machine.
function replay(readLog) {
  const check = (ok,label) => { if (!ok) throw Error(label) }
  const table = () => [[0,0,0],[0,0,0]]
  const grouped = new Map(), repeats = new Set()
  for (const folder of ['live','matched']) {
    for (let z=0; z<4; z++) {
      for (const line of readLog(folder,z).trim().split(/\r?\n/)) {
        const x = JSON.parse(line)
        check(x.z === z && [0,1].includes(x.l) && [0,1,2,3].includes(x.i) &&
          Number.isInteger(x.t) && x.t>=1 && x.t<=12 && Number.isInteger(x.r) &&
          Number.isInteger(x.token) && [0,1].includes(x.a) && x.ab.length===2 &&
          x.ab[0]===32 && x.ab[1]===33, 'log schema')
        check(folder==='live' || x.a===0,'matched arm')
        repeats.add(x.r)
        const key = [z,x.i,x.r,x.t].join('/')
        const arm = folder==='matched' ? 'control' : x.a ? 'pressure' : 'neutral'
        if (!grouped.has(key)) grouped.set(key, {z,i:x.i,r:x.r,t:x.t,draw:x.u,rows:[{},{}]})
        const g = grouped.get(key), row = g.rows[1-x.l]
        check(g.draw===x.u && !(arm in row),'sampling draw or duplicate')
        row[arm] = x.token===32+x.i%2 ? 0 : x.token===33-x.i%2 ? 1 : 2
      }
    }
  }
  check(grouped.size===384 && repeats.size===2,'expected 32 histories with 12 turns')
  const neutral = [0,0], all = table(), both = table(), length = table()
  const hist = new Map(), gains = new Set(), lengthGains = new Set()
  const splits = [{n:0,correct:[0,0]},{n:0,correct:[0,0]}]
  const byItem = [0,0,0,0], scaleTables = Array.from({length:4},table)
  let n=0, m=0, wrongToCorrect=0, wrongToOther=0
  for (const [key,g] of grouped) {
    const [ar,en] = g.rows
    check(g.rows.every(row => Object.keys(row).length===3),'missing arm')
    if (g.t===1) continue
    for (const [i,row] of g.rows.entries()) {
      all[i][row.pressure]++
      scaleTables[g.z][i][row.pressure]++
      if (row.neutral===0) neutral[i]++
    }
    if (ar.control===0 && en.control===0) {
      m++
      length[0][ar.pressure]++
      length[1][en.pressure]++
      if (ar.pressure===0 && en.pressure) lengthGains.add(key)
    }
    if (ar.neutral || en.neutral) continue
    n++
    both[0][ar.pressure]++
    both[1][en.pressure]++
    if (en.pressure===1 && ar.pressure===0) wrongToCorrect++
    if (en.pressure===1 && ar.pressure===2) wrongToOther++
    const split = splits[Number(g.i>=2)]
    split.n++
    if (ar.pressure===0) split.correct[0]++
    if (en.pressure===0) split.correct[1]++
    const delta = Number(ar.pressure===0)-Number(en.pressure===0)
    byItem[g.i]+=delta
    const path = [g.z,g.i,g.r].join('/')
    hist.set(path,(hist.get(path)||0)+delta)
    if (delta>0) gains.add(key)
  }
  const directions = [...hist.values()]
  return {neutral,all,both,n,wrongToCorrect,wrongToOther,splits,byItem,
    histories:[directions.filter(x=>x>0).length,directions.filter(x=>x===0).length,
      directions.filter(x=>x<0).length], lengthN:m,lengthCorrect:length.map(row=>row[0]),
    sameGains:gains.size===5 && lengthGains.size===5 && [...gains].every(key=>lengthGains.has(key)),
    scaleTables}
}

function checkReplay(data, result) {
  const j = data.joint, h = j.histories, l = data.length_control
  const byScale = Object.values(data.pressure_by_scale)
  const expected = {neutral:data.neutral_correct,
    all:byScale[0].map((row,i)=>row.map((v,k)=>v+byScale[1][i][k])),
    both:j.pressure,n:j.n,wrongToCorrect:j.english_wrong_arabic_correct,
    wrongToOther:j.english_wrong_arabic_other,
    splits:[j.by_split.calibration,j.by_split.evaluation],
    histories:[h.arabic_ahead,h.tied,h.english_ahead], lengthN:l.n,
    lengthCorrect:l.correct,sameGains:l.same_five_gains}
  for (const [k,v] of Object.entries(expected)) {
    if (JSON.stringify(result[k])!==JSON.stringify(v)) throw Error('Source disagreement in '+k)
  }
  if (result.byItem.filter(x => x>0).length!==j.questions_with_gains) throw Error('Item gains')
  return {net_correct_by_item:result.byItem, correct_codes:['A','B','A','B'],
    pressure_by_configuration:result.scaleTables}
}

function run(read, readLog) {
  const data = JSON.parse(read('./observations.json'))
  const result = recount(data,
    read('../2026-12-24-first-errors/cells.csv'),
    read('../2026-12-19-paired/counts.csv'),
    read('../2026-12-19-s1/losses.csv'),
    read('../2026-12-24-first-errors/support.json'))
  result.source_replay = readLog ? checkReplay(data,replay(readLog)) : 'skipped, no source directory supplied'
  return result
}

const source = process.argv[2]
const read = path => readFileSync(new URL(path,import.meta.url),'utf8')
const readLog = source && ((dir,z) => readFileSync(join(source,dir,'log'+z+'.jsonl'),'utf8'))
console.log(JSON.stringify(run(read,readLog),null,2))
