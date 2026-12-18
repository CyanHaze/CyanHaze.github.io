import { explorer } from './attention.js'

const $ = id => document.getElementById(id)
const nav = [...document.querySelectorAll('nav a')]
function trackSection() {
  const atBottom = scrollY + innerHeight >= document.documentElement.scrollHeight - 2
  const active = atBottom ? nav.at(-1) : nav.filter(a=>document.querySelector(a.hash).getBoundingClientRect().top<innerHeight*.38).pop()
  nav.forEach(link=>link.classList.toggle('active',link===active))
}
window.addEventListener('scroll',trackSection,{passive:true})
trackSection()
function segment(id, callback) {
  const list = [...$(id).children]
  list.forEach(btn => btn.onclick = () => {
    list.forEach(b => b.setAttribute('aria-pressed', b===btn))
    callback(btn.value)
  })
}
function error(e) {
  console.error(e)
  $('error').hidden = false
  $('error').textContent = 'Some measurements failed to load. Reload the page to retry.'
}

const pct = v => v.toFixed(2)+'%'
const pp = v => (v>0?'+':'')+v.toFixed(2)+' pp'
const count = n => n.toLocaleString('en-US')
const ids = ['baseline','all_qk_i','image_qk_i','action_qk_i','action_image_i','action_image_low','action_image_high']
const labels = [
  'Stock RoPE', 'All tokens', 'Image tokens',
  'Action tokens','Action → Image',
  'A → I · Low 24','A → I · High 24'
]
function select(name, options, update) {
  const node = document.createElement('select')
  node.setAttribute('aria-label', name)
  options.forEach((value,i)=>node.add(new Option(value,i)))
  node.onchange = () => update(+node.value)
  $('filters').append(node)
}
const svg = (height,s) => '<svg viewBox="0 0 300 '+height+'" aria-hidden="true">'+s+'</svg>'
function text(x,y,str,fill='var(--ink)',anchor='middle',size=16) {
  return '<text x="'+x+'" y="'+y+'" font-size="'+size+'" fill="'+fill+'" text-anchor="'+anchor+'">'+str+'</text>'
}
function matrix(active) {
  const kinds = ['Image','Text','Action']
  const sizes=[6,3,4], offset=[0,6,9,13]
  let el = text(177,15,'KEYS','var(--teal)','middle',14)
  el+='<g transform="translate(14 138) rotate(-90)">'+text(0,0,'QUERIES','var(--teal)','middle',14)+'</g>'
  kinds.forEach((name,i)=>{
    const mid=(offset[i]+sizes[i]/2)*13+3*i
    el+=text(90+mid,39,name,i===0&&active>=4?'var(--ochre)':undefined)
    el+=text(82,54+mid,name,i===2&&active>=4?'var(--ochre)':undefined,'end')
  })
  const kind = i => i<6?0:i<9?1:2
  for(let q=0;q<13;q++)for(let k=0;k<13;k++){
    const row=kind(q),col=kind(k)
    // A block-causal prefix cannot read the action suffix.
    const masked = col===2&&row<2
    const selected = active===1 || active===2&&(row===0||col===0) ||
      active===3&&(row===2||col===2) || active>=4&&row===2&&col===0
    const fill=masked?'#e3e2ce':selected?'var(--gold)':'#99b4a7'
    el+='<rect x="'+(91+k*13+3*col)+'" y="'+(49+q*13+3*row)+'" width="11" height="11" rx="1.6" fill="'+fill+'"/>'
  }
  $('scheme').innerHTML=svg(237,el)
  $('caption').textContent = ['Standard rotary positions','RoPE removed from all queries and keys','Image queries and image keys','Action queries and action keys','Action queries reading image keys','Action → Image · lowest 24 pairs','Action → Image · highest 24 pairs'][active]
}
function band(i){
  let el=text(150,23,'Action → Image','var(--ink)','middle',16)
  for(let k=0;k<128;k++){
    let on=i===1||i===2&&k<24
    const h=18+108*(k/127)**1.7
    el+='<rect x="'+(22+k*2)+'" y="'+(177-h)+'" width="1.45" height="'+h+'" fill="'+(on?'var(--gold)':'var(--teal)')+'"/>'
  }
  el+=text(22,198,'Low',undefined,'start')+text(278,198,'High',undefined,'end')
  el+=text(150,198,'Frequency →')
  $('scheme').innerHTML=svg(218,el)
  $('caption').textContent = ['All 128 rotation pairs intact','All 128 rotation pairs removed','Lowest 24 rotation pairs removed'][i]
}
function diagnostics(data) {
  function setup(key){
    const isLib = key==='libero'
    let task=0, mode=0, active=isLib?4:2
    const options=['All tasks',...Object.keys(data.dex).filter(k=>k!=='All tasks')]
    $('rope').querySelector('h2').innerHTML=isLib?
      'Why <span>action-to-image</span> attention?':
      'Why the lowest 24 pairs?'
    $('filters').replaceChildren()
    if(isLib)select('LIBERO suite',['All suites','LIBERO-10','Goal','Object','Spatial'],v=>{task=v;draw()})
    else{
      select('Randomization',['Rand Obj','Rand Full'],v=>{mode=v;draw()})
      select('DexJoCo task',options,v=>{task=v;draw()})
    }
    function choose(i) {
      active=i
      Array.from($('ablations').children).forEach(b=>b.setAttribute('aria-pressed',i===+b.dataset.mode))
      if(isLib) matrix(i)
      else band(i)
    }
    function draw(){
      const n = isLib?(task?1500:6000):(task?150:1650)
      const vals = isLib?ids.map(id=>100*data.libero[id][task]/n):data.dex[options[task]].slice(mode*3,mode*3+3)
      const number = i=>'<b>'+pct(vals[i])+'</b>'
      $('finding').innerHTML = isLib?
        'Success falls to '+number(2)+' without RoPE on image tokens. It stays at '+number(4)+' when only action queries read image keys without RoPE.':
        'Removing all 128 rotary pairs on this path gives '+number(1)+' success. Removing only the lowest 24 gives '+number(2)+'.'
      const names = isLib?labels:[labels[0],'A → I · Full 128',labels[5]]
      $('ablations').replaceChildren()
      const order = isLib ? [0,2,4,1,3,5,6] : [0,1,2]
      order.forEach(i=>{
        const v = vals[i]
        const btn = document.createElement('button')
        btn.className='abl'
        btn.dataset.mode=i
        btn.innerHTML='<span>'+names[i]+'</span><span class="track"><i style="--val:'+v+'%"></i></span><b>'+pct(v)+'</b>'
        btn.onclick=()=>choose(i)
        $('ablations').append(btn)
      })
      choose(active)
      $('protocol').textContent='Frozen '+(isLib?'π₀.₅':'policies')+' · '+count(n)+' episodes per condition · Select a row to see where RoPE is removed.'
    }
    draw()
  }
  setup('libero')
  segment('bench',setup)
}

// A normalized toy distribution, kept separate from the measured maps.
function budget() {
  const weights=[]
  for(let y=0;y<8;y++)for(let x=0;x<10;x++){
    const patch=document.createElement('i')
    const target=x>=6&&x<9&&y>=2&&y<6
    const weight=target ? .5+Math.exp(-((x-7)**2+(y-3.5)**2)*.44) : .13+Math.exp(-((x-2)**2+(y-2)**2)*.17)+.7*Math.exp(-((x-4)**2+(y-6)**2)*.35)
    weights.push({patch,target,weight})
    $('patches').append(patch)
  }
  function update(){
    const a = Math.round(5+.45*$('shift').value)
    for(const {patch,target,weight} of weights){
      const power=target ? a*weight/67 : (60-a)*weight/58
      patch.style.background='rgba('+(target?'195,135,26':'14,76,70')+','+Math.min(1,.055+power)+')'
    }
    const [obj,other]=$('mass').children
    obj.style.width=$('obj-share').textContent=a+'%'
    other.style.width=$('other-share').textContent=(60-a)+'%'
    $('shift').setAttribute('aria-valuetext','Target '+a+'%')
  }
  $('reset').onclick=()=>{$('shift').value=0;update()}
  $('shift').oninput=update
  update()
}

function results(data){
  const families=['π₀','π₀.₅']
  $('tar').innerHTML='<table><thead><tr><th>'+'Policy'+'</th>'+['Camera','Background','Noise','Semantic','Object'].map(k=>'<th>'+k+'</th>').join('')+'</tr></thead><tbody>'+
    data.tar.map((row,i)=>'<tr><td>'+families[i>>1]+(i%2?' CORA':' Stock')+'</td>'+row.map(v=>'<td>'+pct(v*100)+'</td>').join('')+'</tr>').join('')+'</tbody></table>'
  const pairs = Object.values(data.plus)
  const peak = Math.max(...pairs.flatMap(scores => Object.entries(scores)
    .filter(([group])=>group!=='Total').flatMap(([,v])=>v.slice(3))))
  $('paired-charts').innerHTML = pairs.map((scores,i)=>{
    const rows=Object.entries(scores).filter(([group])=>group!=='Total').map(([group,[,,,c,s]])=>
      '<div class="pair-row"><span>'+group+'</span><b>'+s+'</b>'+
      '<div><i style="width:'+100*s/peak+'%"></i></div><div><i style="width:'+100*c/peak+'%"></i></div><b>'+c+'</b></div>')
    return '<div><h3>'+families[i]+'</h3>'+rows.join('')+'</div>'
  }).join('')
  function draw(key){
    const plus=key==='plus'
    $('pairs').hidden=!plus
    $('result-note').textContent=plus?'Both policies improve overall. The biggest gains come from background changes for π₀ and camera shifts for π₀.₅.':
      'Both policies improve on semantic and object changes. For π₀.₅, lower success on position and task changes offsets those gains.'
    $('comparison').innerHTML=['pi0','pi05'].map((model,i)=>{
      const scores=data[key][model]
      const [s,c,n,coraOnly,stockOnly]=scores.Total
      let body='<div class="chart-head"><h3>'+families[i]+'</h3><div class="legend"><i></i>Stock<i></i>CORA</div></div>'+
        '<div class="totals">'+pct(100*s/n)+' → <b>'+pct(100*c/n)+'</b><span>'+pp(100*(c-s)/n)+'</span></div>'
      for(const [group,[s,c,n]] of Object.entries(scores)){
        if(group==='Total') continue
        const a=s*100/n,b=c*100/n
        body+='<div class="group">'+group+'<div><i style="width:'+a+'%"></i><i style="width:'+b+'%"></i></div><span>'+pct(a)+'</span><span>'+pct(b)+'</span></div>'
      }
      if(plus) body+='<p class="paired">'+'<strong>'+count(coraOnly)+'</strong> trials succeeded only with CORA. '+count(stockOnly)+' succeeded only with Stock.'+'</p>'
      return '<div class="result">'+body+'</div>'
    }).join('')
    const n=plus?'10,030':'8,000'
    $('result-protocol').textContent='Success rates over '+n+' matched simulation episodes per policy. One training seed, 20K checkpoints. Differences use unrounded counts.'
  }
  segment('benchmark',draw)
  draw('plus')
}
function citation() {
  const entry = $('bib-entry')
  const value = entry.textContent.trim()
  const download = $('download-bib')
  download.href = URL.createObjectURL(new Blob([value + '\n'], { type: 'application/x-bibtex' }))
  download.hidden = false

  const copy = $('copy-bib')
  const status = copy.querySelector('span')
  let timer
  copy.onclick = async () => {
    clearTimeout(timer)
    try {
      await navigator.clipboard.writeText(value)
      status.textContent = 'Copied'
    } catch {
      // File previews and embedded browsers may restrict the Clipboard API.
      const selection = window.getSelection()
      selection.selectAllChildren(entry)
      let copied = false
      try { copied = document.execCommand('copy') } catch {}
      if (copied) selection.removeAllRanges()
      status.textContent = copied ? 'Copied' : 'Text selected'
    }
    timer = setTimeout(() => { status.textContent = 'Copy' }, 2400)
  }
}
citation()
budget()
explorer({$,segment,error})
fetch('assets/results.json').then(r=>r.json()).then(data=>{diagnostics(data);results(data);trackSection()}).catch(error)
