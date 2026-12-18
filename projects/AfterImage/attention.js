// Paired initial observations. A .bin holds the two RGB views (224², uint8),
// followed by float32 arrays for target occupancy and two 10-step attention maps.
// Every grid has 16² cells. The unused third camera has been dropped.
const samples={
  pi0:[
    ['object_libero_10_0002_1','Put the yellow and white mug in the microwave and close it.'],
    ['noise_libero_10_1572_1','Turn on the stove and put the moka pot on it.'],
    ['object_libero_10_0009_0','Pick up the book and place it in the back compartment of the caddy.'],
    ['camera_libero_10_0764_0','Turn on the stove and put the moka pot on it.'],
    ['semantic_libero_10_0002_1','Place yellow and white mug in microwave and close door.'],
    ['semantic_libero_10_0009_0','Pick up the book and place in back compartment.']
  ],
  pi05:[
    ['object_libero_10_0007_0','Put the white mug on the left plate and put the yellow and white mug on the right plate.'],
    ['background_libero_object_0231_1','Pick up the salad dressing and place it in the basket.'],
    ['semantic_libero_goal_0004_1','Place the bowl on the stove.'],
    ['background_libero_object_0240_1','Pick up the tomato sauce and place it in the basket.'],
    ['semantic_libero_10_0007_1','Place white mug on left plate and yellow-white mug on right plate.'],
    ['object_libero_object_0008_1','Pick the salad dressing and place it in the basket.']
  ]
}
const colors=['#30123b','#4145ab','#4675ed','#39a2fc','#1bcfd4','#24eca6','#61fc6c','#a4fc3c','#d1e935','#f3c63a','#fe992c','#f36515','#dd3d08','#b41b01','#7a0403']
const difference=['#053061','#2365a8','#67a9cf','#bde0ed','#f7f7f7','#fac7b0','#d6604d','#b2182b','#67001f']
function palette(colors){
  const ctx=document.createElement('canvas').getContext('2d')
  ctx.canvas.width=256
  const ramp=ctx.createLinearGradient(0,0,256,0)
  colors.forEach((color,i)=>ramp.addColorStop(i/(colors.length-1),color))
  ctx.fillStyle=ramp
  ctx.fillRect(0,0,256,1)
  return ctx.getImageData(0,0,256,1).data
}
const hot=palette(colors),diff=palette(difference)
function quantile(values) {
  values.sort((a,b)=>a-b)
  const q=.99*(values.length-1), i=Math.floor(q)
  return Math.max(1e-12,values[i]+(q-i)*(values[i+1]-values[i]))
}
const pixels=224*224, size=512
function gridValue(data,x,y,base){
  const u=Math.max(0,Math.min(15,(x+.5)/14-.5)),v=Math.max(0,Math.min(15,(y+.5)/14-.5))
  const xi=Math.floor(u),yi=Math.floor(v), dx=u-xi,dy=v-yi
  const j=base+yi*16+xi,k=xi===15?j:j+1,offset=yi===15?0:16
  return (data[j]*(1-dx)+data[k]*dx)*(1-dy)+(data[j+offset]*(1-dx)+data[k+offset]*dx)*dy
}
function render(canvas,rgb,view,grid,mask,limit,signed){
  const ctx=canvas.getContext('2d')
  const dst=ctx.createImageData(224,224)
  const p=dst.data, ramp=signed?diff:hot
  const inside=mask?new Uint8Array(pixels):null
  for(let i=0;i<pixels;i++){
    const x=i%224,y=Math.floor(i/224),src=i*3+view*pixels*3
    if(mask) inside[i]=Number(gridValue(mask,x,y,view*256)>=.5)
    if(grid){
      const z=gridValue(grid,x,y,view*256)/limit
      const index=Math.round(255*Math.min(1,Math.max(0,signed ? .5+z*.5 : z)))*4
      const gray=rgb[src]*.299+rgb[src+1]*.587+rgb[src+2]*.114
      for(let c=0;c<3;c++)p[i*4+c]=ramp[index+c]*.72+(.35*rgb[src+c]+.65*gray)*.28
    }else{
      for(let c=0;c<3;c++)p[i*4+c]=rgb[src+c]
    }
    p[i*4+3]=255
  }
  if(mask) for(let i=0;i<pixels;i++){
    const x=i%224
    if((x&&inside[i]!==inside[i-1])||(x<223&&inside[i]!==inside[i+1])||
       (i>=224&&inside[i]!==inside[i-224])||(i<pixels-224&&inside[i]!==inside[i+224])){
      p.fill(inside[i]?255:40,i*4,i*4+3)
    }
  }
  ctx.putImageData(dst,0,0)
}
export function explorer({$,segment,error}){
  let family='pi0', sample=0, camera=0, step=0, current=null, request=0
  const cards=['Input','Stock','CORA','Difference']
  $('visuals').innerHTML=cards.map(k=>'<figure><figcaption>'+k+' <b></b></figcaption><canvas width="224" height="224" role="img" aria-label="'+k+'"></canvas></figure>').join('')
  $('heat-key').style.background='linear-gradient(90deg,'+colors.join(',')+')'
  $('diff-key').style.background='linear-gradient(90deg,'+difference.join(',')+')'
  function draw(){
    if(!current)return
    const rgb=new Uint8Array(current,0,pixels*6)
    const mask=new Float32Array(current,pixels*6,size)
    const grids=[0,1].map(m=>{
      const start=pixels*6+4*size*(1+10*m)
      if(step) return new Float32Array(current,start+4*size*(step-1),size)
      const data=new Float32Array(current,start,10*size)
      const avg=new Float32Array(size)
      for(let i=0;i<data.length;i++)avg[i%size]+=data[i]/10
      return avg
    })
    const [stock,cora]=grids
    const delta=cora.map((v,i)=>v-stock[i])
    const [a,b]=grids.map(arr=>100*arr.reduce((s,v,i)=>s+v*mask[i],0))
    const metrics=['',a.toFixed(2)+'%',b.toFixed(2)+'%',(b>=a?'+':'')+(b-a).toFixed(2)+' pp']
    const limit=quantile([...stock,...cora]), maxDiff=quantile(delta.map(Math.abs))
    ;[null,stock,cora,delta].forEach((grid,i)=>{
      const fig=$('visuals').children[i]
      fig.querySelector('b').textContent=metrics[i]
      render(fig.querySelector('canvas'),rgb,camera,grid,$('outline').checked?mask:null,i===3?maxDiff:limit,i===3)
    })
    $('mean').setAttribute('aria-pressed',!step)
    $('frame').textContent=step?String(step).padStart(2,'0')+'/10':'All 10'
  }
  async function load(){
    const latest=++request
    const [key,instruction]=samples[family][sample]
    $('visuals').setAttribute('aria-busy','true')
    try {
      const response=await fetch('assets/maps/'+family+'-'+key+'.bin')
      if(!response.ok)throw new Error(response.statusText)
      const data=await response.arrayBuffer()
      if(latest!==request)return
      current=data
      const group=key.split('_')[0]
      $('category').textContent=group[0].toUpperCase()+group.slice(1)+'  /  '+(family==='pi0'?'π₀':'π₀.₅')
      $('instruction').textContent=instruction
      $('counter').textContent='0'+(sample+1)+' / 06'
      draw()
    }catch(e){error(e)}
    finally{if(latest===request)$('visuals').removeAttribute('aria-busy')}
  }
  segment('family',key=>{family=key;sample=0;load()})
  segment('camera',k=>{camera=+k;draw()})
  $('next').onclick=()=>{sample=(sample+1)%6;load()}
  $('prev').onclick=()=>{sample=(sample+5)%6;load()}
  $('mean').onclick=()=>{$('denoise').value=0;step=0;draw()}
  $('denoise').oninput=()=>{step=+$('denoise').value;draw()}
  $('outline').onchange=draw
  load()
}
