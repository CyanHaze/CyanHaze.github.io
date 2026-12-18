// An orthographic point rendering of a posed Panda. The faded poses rotate
// around the base joint. This is an illustration, separate from the data views.
(async function () {
  const canvas = document.getElementById('arm')
  const ctx = canvas.getContext('2d')
  const file = await fetch('assets/panda.bin')
  if (!file.ok) return
  const points = new Int16Array(await file.arrayBuffer())
  const W = 600, H = 400, size = 522
  ctx.scale(2, 2)

  function render(angle, pitch) {
    ctx.clearRect(0, 0, W, H)
    const c = Math.cos(angle), s = Math.sin(angle)
    const a = Math.cos(pitch), b = Math.sin(pitch)
    function project(x, y, z) {
      return [450 - (x*c + y*s)*size, 339 + ((x*s - y*c)*b - z*a)*size]
    }
    const [cx,cy] = project(.698, 0, 0)
    const grid = ctx.createRadialGradient(292,330,30,292,330,310)
    grid.addColorStop(0,'rgba(254,236,179,.43)')
    grid.addColorStop(1,'rgba(254,236,179,0)')
    ctx.fillStyle = grid
    for (let i=-14;i<=46;i++) for (let j=-14;j<=14;j++) {
      const [x,y] = project(i*.025,j*.025,0)
      ctx.fillRect(x,y,1.15,1.15)
    }
    function shadow(x,y,w,h,color) {
      ctx.save()
      ctx.translate(x,y)
      ctx.scale(w,h)
      const g = ctx.createRadialGradient(0,0,0,0,0,1)
      g.addColorStop(0,color)
      g.addColorStop(1,'transparent')
      ctx.fillStyle = g
      ctx.fillRect(-1,-1,2,2)
      ctx.restore()
    }
    shadow(458,339,120,23,'#010e0db0')
    shadow(cx,cy,56,10,'#ffe28a66')
    shadow(cx,cy-24,76,66,'#e2a54029')
    // Orthographic visibility and directional light, in arm coordinates.
    const poses = [[-.98,3,.23,'#7dd7c4'],[-.68,2,.41,'#dbb464'],[-.36,2,.55,'#ffd67a'],[0,1,1,'#fffbe8']]
    for (const [turn,skip,alpha,ink] of poses) {
      const u = Math.cos(angle+turn), v = Math.sin(angle+turn)
      ctx.fillStyle=ink
      for(let i=0; i<points.length; i+=skip*4) {
        const bits = points[i+3]
        const nx=(bits&31)-15.5, ny=((bits>>5)&31)-15.5, nz=((bits>>10)&31)-15.5
        const face = (nx*v - ny*u)*a + nz*b
        if(face < -1) continue
        const x=points[i]/20000, y=points[i+1]/20000, z=points[i+2]/20000
        const px=450-size*(x*u + y*v), py=339+size*((x*v-y*u)*b-z*a)
        const shade = bits<0 ? 1 : Math.max(.18,Math.min(1,.55-(nx*.45-ny*.24+nz*.81)*.036 + .22*(1-face/16)))
        ctx.globalAlpha = alpha*shade
        const r = turn ? 1.52 : .74+.92*shade
        ctx.fillRect(px,py,r,r)
      }
    }
    ctx.globalAlpha=1
    // A turned mug with a loop handle. Its rim sits beneath the fingers.
    const width = 22, height = 45
    ctx.strokeStyle='#ffda7b'
    ctx.lineWidth=5
    ctx.beginPath()
    ctx.ellipse(cx-width+1,cy-23,12,13,0,0,Math.PI*2)
    ctx.stroke()
    const body=ctx.createLinearGradient(cx-width,0,cx+width,0)
    ;[[0,'#be8323'],[.26,'#fff1b3'],[.6,'#f7cd5d'],[1,'#9d6813']].forEach(([at,col])=>body.addColorStop(at,col))
    ctx.fillStyle=body
    ctx.beginPath()
    ctx.moveTo(cx-width,cy-height)
    ctx.lineTo(cx+width,cy-height)
    ctx.lineTo(cx+width-2,cy-3)
    ctx.bezierCurveTo(cx+width-3,cy+6,cx-width+3,cy+6,cx-width+2,cy-3)
    ctx.fill()
    ctx.beginPath()
    ctx.ellipse(cx,cy-height,width-1,b*width,0,0,Math.PI*2)
    ctx.fillStyle='#87521b'
    ctx.fill()
    ctx.lineWidth=2.2
    ctx.strokeStyle='#fff4bf'
    ctx.stroke()
    ctx.strokeStyle='#f6d577'
    ctx.lineWidth=1.2
    for(const dx of [-1,1]) for(const dy of [-1,1]) {
      let x=cx-6+dx*44, y=cy-22+dy*36
      ctx.beginPath()
      ctx.moveTo(x-dx*9,y);ctx.lineTo(x,y);ctx.lineTo(x,y-dy*9);ctx.stroke()
    }
  }
  const home = [.13,.26]
  render(...home)
  if (matchMedia('(prefers-reduced-motion: reduce), (pointer: coarse)').matches) return
  let frame = 0
  canvas.addEventListener('pointermove', e => {
    if (frame) return
    const box=canvas.getBoundingClientRect()
    const dx=(e.clientX-box.left)/box.width-.5, dy=(e.clientY-box.top)/box.height-.5
    frame=requestAnimationFrame(()=>{render(home[0]+dx*.31,home[1]-dy*.14);frame=0})
  })
  canvas.addEventListener('pointerleave',()=>{ cancelAnimationFrame(frame);frame=0;render(...home) })
})()
