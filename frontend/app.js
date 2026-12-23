import {movements,poseAt,limits} from "./artmotion.mjs";
const $=id=>document.getElementById(id);
const axes=[['Slide (cm)',0,90],['Pan (deg)',-90,90],['Tilt (deg)',-45,45],['Jib (deg)',-20,70]];
const shots=await fetch('../presets/shots.json').then(r=>{if(!r.ok)throw Error('Preset load failed');return r.json()});
shots.forEach((s,i)=>$('preset').add(new Option(s.name,i)));
axes.forEach(([name,min,max],i)=>{const box=document.createElement('div');box.innerHTML='<strong>'+name+'</strong><label>Start<input type="number" id="a'+i+'" min="'+min+'" max="'+max+'"></label><label>End<input type="number" id="b'+i+'" min="'+min+'" max="'+max+'"></label>'; $('axes').append(box)});
Object.keys(movements).forEach(m=>$('movement').add(new Option(m[0].toUpperCase()+m.slice(1),m))); $('movement').value="flowing";
let frame=0;
function config(){const read=(prefix)=>axes.map((a,i)=>{const el=$(prefix+i);if(!el.checkValidity()||el.value==='')throw Error('Invalid axis');return Number(el.value)});if(!$('duration').checkValidity()||!$('duration').value)throw Error('Invalid duration');return {name:shots[+$('preset').value].name,start:read('a'),end:read('b'),duration:Number($('duration').value),movement:$('movement').value,seed:Number($('seed').value)}}
function draw(actual){let c;try{c=config()}catch(e){$('pose').textContent=e.message;return}const t=+$('timeline').value/1000;let p;try{p=actual??poseAt(c,t)}catch(e){$('pose').textContent=e.message;return} $('intent').textContent=movements[c.movement];drawCurves(c,t);const ctx=$('view').getContext('2d');ctx.clearRect(0,0,800,420);function line(x,y,X,Y,color,w){ctx.strokeStyle=color;ctx.lineWidth=w;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(X,Y);ctx.stroke()}line(30,370,770,370,'#64748b',8);const x=150+p[0]*4,y=260,j=p[3]*Math.PI/180,X=x+180*Math.cos(j),Y=y-180*Math.sin(j);line(x,370,x,y,'#94a3b8',16);line(x-75*Math.cos(j),y+75*Math.sin(j),X,Y,'#8dcbd9',12);ctx.fillStyle='#64748b';ctx.fillRect(x-75*Math.cos(j)-15,y+75*Math.sin(j)-15,30,30);ctx.save();ctx.translate(X,Y);ctx.rotate(-p[2]*Math.PI/180);ctx.fillStyle='#dbeafe';ctx.fillRect(-20,-12,40,24);ctx.fillRect(20,-7,12,14);ctx.restore();ctx.fillStyle='#dbeafe';ctx.font='18px system-ui';ctx.fillText('Pan: '+p[1].toFixed(1)+'° (orientation)',20,30);$('pose').textContent=p.map((v,i)=>axes[i][0]+': '+v.toFixed(1)).join(' | ')}
function drawCurves(c,t){const cv=$('curves'),ctx=cv.getContext('2d');ctx.clearRect(0,0,800,180);const colors=['#60a5fa','#c084fc','#fb923c','#34d399'];for(let j=0;j<4;j++){ctx.beginPath();ctx.strokeStyle=colors[j];ctx.lineWidth=2;for(let i=0;i<=100;i++){const p=poseAt(c,i/100),y=165-150*(p[j]-limits[j][0])/(limits[j][1]-limits[j][0]);if(i===0)ctx.moveTo(10,y);else ctx.lineTo(10+i*7.8,y)}ctx.stroke()}ctx.strokeStyle='#ffffff';ctx.beginPath();ctx.moveTo(10+t*780,0);ctx.lineTo(10+t*780,180);ctx.stroke()}
$('movement').onchange=()=>{pause();draw()};
function pause(){cancelAnimationFrame(frame)}
function load(){pause();const c=shots[+$('preset').value];c.start.forEach((v,i)=>$('a'+i).value=v);c.end.forEach((v,i)=>$('b'+i).value=v);$('duration').value=c.duration;$('timeline').value=0;draw()}
$('preset').onchange=load;document.querySelectorAll('input').forEach(el=>el.oninput=()=>{pause();draw()});$('pause').onclick=pause;$('play').onclick=()=>{pause();let c;try{c=config()}catch(e){$('pose').textContent=e.message;return}const start=performance.now();function tick(now){const t=Math.min(1,(now-start)/(c.duration*1000));$('timeline').value=t*1000;draw();if(t<1)frame=requestAnimationFrame(tick)}frame=requestAnimationFrame(tick)};$('export').onclick=()=>{try{const url=URL.createObjectURL(new Blob([JSON.stringify(config(),null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='cinemotion-shot.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}catch(e){$('pose').textContent=e.message}};load();

// CMCP owns both the pose and the playhead during a rehearsal.
const notice = text => $('status').textContent = text;
const controls = document.querySelectorAll('input,select,#play,#pause,#run,#prepare');
let active = null;
function busy(running) {
  controls.forEach(el => el.disabled = running);
  $('stop').disabled = $('estop').disabled = !running;
}
$('prepare').onclick = () => {
  pause();
  $('movement').value = 'flowing';
  $('b3').value = $('a3').value;
  $('timeline').value = 0;
  draw();
  notice('Flowing selected. The jib stays at its starting angle.');
};
async function request(body) {
  const response = await fetch('/cmcp', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body:JSON.stringify(body), signal:AbortSignal.timeout(1500)
  });
  if (!response.headers.get('content-type')?.includes('application/json'))
    throw Error('Start Studio with python3 -m simulator.studio');
  const result = await response.json();
  if (!response.ok) throw Error(result.error);
  return result;
}
async function advance(run, action) {
  if (active !== run) return;
  try {
    const r = await request({action, token:run.token, config:action==='start'?run.config:undefined});
    if (active !== run) return;
    run.token = r.token;
    if (run.cancel && action !== run.cancel && r.state === 'RUNNING')
      return advance(run, run.cancel);
    const [x,pan,tilt] = r.pose;
    $('timeline').value = r.elapsed/run.config.duration;
    draw([x/10000,pan/1000,tilt/1000,run.config.start[3]]);
    if (r.state === 'RUNNING') {
      notice('RUNNING · '+(r.elapsed/1000).toFixed(1)+' / '+run.config.duration+' s');
      run.timer = setTimeout(() => {run.timer=null; advance(run,'pulse')}, 80);
      return;
    }
    notice(r.fault ? r.state+' · '+r.fault+' · Rehearsal ended' :
      action==='stop' ? 'Stopped · Shot cleared' : 'Complete · Controller idle');
  } catch (e) {
    notice(({E006:'Outside controller travel limits.', E007:'Movement too fast. Increase the duration.',
      E008:'Heartbeat lost. Rehearsal halted.'})[e.message] || e.message);
  }
  active = null;
  busy(false);
}
$('run').onclick = () => {
  pause();
  try {
    const c = config();
    poseAt(c,0);
    active = {config:c};
    busy(true);
    notice('Validating shot…');
    advance(active,'start');
  } catch (e) { notice(e.message); }
};
function cancelShot(action) {
  if (!active) return;
  active.cancel = action;
  if (active.timer) {
    clearTimeout(active.timer);
    active.timer = null;
    advance(active,action);
  }
}
$('stop').onclick = () => cancelShot('stop');
$('estop').onclick = () => cancelShot('estop');
