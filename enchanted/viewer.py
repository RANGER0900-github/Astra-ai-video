from pathlib import Path
import json, csv

rows = list(csv.DictReader(open("guide/timeline.csv")))
notes = Path("guide/directions.txt").read_text().splitlines()
lines = json.load(open("lines.json"))
shots = []
for k, note in enumerate(notes, 1):
    block = [r for r in rows if int(r["shot"]) == k]
    shots.append([int(block[0]["frame"]), int(block[-1]["frame"]), note.strip()])
doc = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>North Tower • screening room</title>
<style>
body{background:#100e19;color:#fffbef;font:16px/1.55 system-ui;margin:4vw auto;padding:0 4vw;max-width:1030px}
main{display:grid;grid-template-columns:minmax(200px,36%) 1fr;gap:4vw}
video,img,input,select{width:100%}video{max-height:79vh;background:black}h1{font:2.2rem Georgia;margin:.4em 0}
b,a{color:#ffce74}button,select{font:inherit;color:white;background:#302a42;padding:.45em;border:1px solid #645975;border-radius:7px;margin:.25em 0}button{cursor:pointer}blockquote{font:1.4rem Georgia;margin:.7em 0}#stamp{font-variant-numeric:tabular-nums}
@media(max-width:640px){main{display:block}video{height:46vh}h1{font-size:1.4rem}}
</style>
<b>ASTRA · DIRECTOR’S WORKSHOP</b><h1>The Bell of North Tower</h1><main>
<video id="movie" playsinline controls preload="metadata" src="study.mp4"></video>
<section><select id="choose" aria-label="Camera setup"></select>
<p id="stamp"></p><input id="scrub" aria-label="Frame" type="range" min="0" max="2009" value="0">
<div><button id="prev">− Frame</button> <button id="next">+ Frame</button> <button id="grip">Shared grip</button> <button id="slow">½ speed</button></div>
<blockquote id="quote"></blockquote><p id="note"></p><img id="plate" alt="Early, middle and late shot samples">
<p>Step with the arrow keys. Browser seeking is approximate. Use decoded frames for precise inspection. Open START.md for the exercises.</p></section></main>
<script>
const shots=SHOTS,lines=LINES,beats=BEATS;
const el=id=>document.getElementById(id),v=el('movie'),s=el('choose'),slider=el('scrub');
shots.forEach(([a,b,n],k)=>s.add(new Option((k+1)+' · '+(a/30).toFixed(2)+'s · '+n,k)));
function frame(){return Math.min(2009,Math.floor(v.currentTime*30+.0001))}
function show(){let j=frame(),k=shots.findIndex(x=>j<=x[1]),[a,b,n]=shots[k];slider.value=j;
if(el('plate').dataset.k!=k){s.value=k;el('plate').src='guide/shot'+String(k+1).padStart(2,'0')+'.jpg';el('plate').dataset.k=k;el('note').textContent=n}
el('stamp').textContent='Frame '+j+' / 2009   ·   '+(j/30).toFixed(3)+' s   ·   Setup '+(k+1)+'   ·   '+a+'–'+b;
el('quote').textContent=lines[beats[j]-1].text}
function go(j){v.pause();v.currentTime=(Math.max(0,Math.min(2009,j))+.1)/30;show()}
s.onchange=()=>go(shots[s.value][0]);slider.oninput=()=>go(+slider.value);
el('prev').onclick=()=>go(frame()-1);el('next').onclick=()=>go(frame()+1);el('grip').onclick=()=>go(125);
el('slow').onclick=()=>{v.playbackRate=v.playbackRate===1?.5:1;el('slow').textContent=v.playbackRate===1?'½ speed':'Full speed'};
document.onkeydown=e=>{if(['ArrowRight','ArrowLeft'].includes(e.key)&&!['SELECT','INPUT','VIDEO'].includes(e.target.tagName)){e.preventDefault();go(frame()+(e.key==='ArrowRight'?1:-1))}};
if(location.protocol==='http:'||location.protocol==='https:'){fetch('study.mp4').then(r=>r.blob()).then(blob=>{v.src=URL.createObjectURL(blob)})};v.ontimeupdate=show;v.onseeked=show;show()
</script>"""
Path("WATCH.html").write_text(
    doc.replace("SHOTS", json.dumps(shots))
    .replace("LINES", json.dumps(lines))
    .replace("BEATS", json.dumps([int(r["line"]) for r in rows]))
)
