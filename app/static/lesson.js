(function(){
var root=document.getElementById("lesson"),M=root.dataset.m,L=root.dataset.l;
var $=function(i){return document.getElementById(i)};
var steps=JSON.parse($("steps").textContent),POS=JSON.parse($("pos").textContent),PREVIEW=root.dataset.preview==="1";
if(PREVIEW)steps=steps.slice(0,4);
function loadQuiz(){fetch("/api/examen/"+M+"/"+L).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(d){
 var q=$("quiz");q.innerHTML="";q.classList.remove("hide");
 var h=document.createElement("h2");h.textContent="Examen (mínimo "+d.pass_pct+"% para avanzar)";q.appendChild(h);
 d.questions.forEach(function(x,n){var b=document.createElement("div");b.className="q";b.id="q-"+x.id;var p=document.createElement("p");p.textContent=(n+1)+". "+x.q;b.appendChild(p);
  x.options.forEach(function(o){var l=document.createElement("label");l.className="opt";var i=document.createElement("input");i.type="radio";i.name=x.id;i.value=o;l.appendChild(i);l.appendChild(document.createTextNode(o));b.appendChild(l)});
  var e=document.createElement("div");e.className="exp";b.appendChild(e);q.appendChild(b)});
 var btn=document.createElement("button");btn.className="btn";btn.textContent="Enviar respuestas";q.appendChild(btn);var res=document.createElement("div");q.appendChild(res);
 btn.onclick=function(){var ans={},all=true;d.questions.forEach(function(x){var c=q.querySelector("input[name='"+x.id+"']:checked");if(c)ans[x.id]=c.value;else all=false});
  if(!all){res.innerHTML="<div class='res no'>Responde todas las preguntas antes de enviar.</div>";return}
  btn.disabled=true;
  fetch("/api/examen/"+M+"/"+L,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({answers:ans})}).then(function(r){return r.json()}).then(function(g){
   g.review.forEach(function(r){var b=$("q-"+r.id);b.className="q "+(r.correct?"ok":"bad");b.querySelector(".exp").textContent=(r.correct?"Correcto. ":"Incorrecto. ")+r.explanation;b.querySelectorAll("input").forEach(function(i){i.disabled=true})});
   if(g.passed){res.innerHTML="<div class='res ok'>Aprobado: "+g.score+"%. Se desbloqueó la siguiente clase.</div><a class='btn' style='margin-top:.8rem' href='/curso'>Volver al curso</a>"}
   else{res.innerHTML="<div class='res no'>"+g.score+"%. Necesitas "+d.pass_pct+"% para avanzar. Vuelve a ver la clase y repite el examen con preguntas nuevas.</div>";var rb=document.createElement("button");rb.className="btn";rb.style.marginTop=".8rem";rb.textContent="Volver a ver la clase";rb.onclick=function(){window.scrollTo(0,0);if($("vid")){$("vid").currentTime=0;$("vid").play()}else jump(0,0)};res.appendChild(rb)}
  })}
 q.scrollIntoView({behavior:"smooth",block:"start"})}).catch(function(){$("status").textContent="No se pudo cargar el examen. Recarga la página."})}

if($("vid")){$("vid").onended=function(){$("status").textContent="Clase terminada. Responde el examen.";loadQuiz()};return}

var run=0,si=0,sk=0,reach=0,paused=false,started=false,finished=false,timer=null,voices=[],lastSave=0,parts=[],items=[],itemCues=[],mt=null,SH=[1,2,0,3,1,2,1,0];
var vsel=$("voiceSel"),rsel=$("rateSel"),mainBtn=$("mainBtn"),prevBtn=$("prevBtn"),nextBtn=$("nextBtn"),repBtn=$("repBtn"),ol=$("idx");
var titles=steps.map(function(s,i){if(s.title)return s.title;var d=document.createElement("div");d.innerHTML=s.board;var b=d.querySelector(".big");return b?b.textContent:"Paso "+(i+1)});

/* avatar */
function talk(on){var a=$("avatar");a.classList.toggle("talk",on)}
function halt(){clearTimeout(timer);run++;try{speechSynthesis.cancel()}catch(e){}talk(false)}

/* voces: prioriza voces masculinas conocidas; si el dispositivo no informa género,
   usa la voz española disponible con un tono algo más grave. */
var maleVoiceDetected=false;
function normalizedName(v){return (v.name||"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase()}
function isFemaleVoice(v){return /female|femin|mujer|helena|sabina|dalia|laura|monica|elvira|zira|paulina|sofia/.test(normalizedName(v))}
function isMaleVoice(v){var n=normalizedName(v);if(isFemaleVoice(v))return false;
 return /(^|[^a-z])(male|mascul|hombre|pablo|jorge|alvaro|raul|enrique|diego|carlos|antonio|juan|andres|sergio|miguel|david|manuel|roberto|joel|leonardo)([^a-z]|$)/.test(n)}
function loadVoices(){var all=speechSynthesis.getVoices().filter(function(v){return /^es/i.test(v.lang)}),men=all.filter(isMaleVoice);maleVoiceDetected=men.length>0;voices=men.length?men:all.filter(function(v){return !isFemaleVoice(v)});vsel.innerHTML="";
 voices.forEach(function(v,i){var o=document.createElement("option");o.value=i;o.textContent=v.name+(maleVoiceDetected?" · masculina":" · tono grave, género no informado");vsel.appendChild(o)});
 if(!voices.length){var none=document.createElement("option");none.value="";none.textContent="No hay voz masculina española detectada";vsel.appendChild(none);vsel.disabled=true;return}vsel.disabled=false;
 var sv=null;try{sv=localStorage.getItem("voz")}catch(e){}voices.forEach(function(v,i){if(v.name===sv)vsel.value=i})}
if("speechSynthesis" in window){loadVoices();speechSynthesis.onvoiceschanged=loadVoices}
vsel.onchange=function(){var v=voices[vsel.value];if(v)try{localStorage.setItem("voz",v.name)}catch(e){}};

/* progreso guardado en el servidor */
function save(done){if(PREVIEW)return;var b=JSON.stringify({step:si,sent:sk,reach:reach,done:!!done});
 try{navigator.sendBeacon("/api/posicion/"+M+"/"+L,new Blob([b],{type:"application/json"}))}catch(e){}lastSave=Date.now()}
window.addEventListener("pagehide",function(){if(started)save(finished)});
document.addEventListener("visibilitychange",function(){if(document.hidden&&started)save(finished)});

/* índice */
steps.forEach(function(s,i){var li=document.createElement("li"),b=document.createElement("button");b.innerHTML="<span class='n'></span><span class='t'></span>";
 b.querySelector(".n").textContent=i+1;b.querySelector(".t").textContent=titles[i];b.onclick=function(){jump(i,0)};li.appendChild(b);ol.appendChild(li)});
function paintIndex(){[].forEach.call(ol.children,function(li,i){li.classList.toggle("act",started&&!finished&&i===si);li.firstChild.disabled=i>reach})}
function setMain(){mainBtn.textContent=!started?"▶ Iniciar clase":finished?"↻ Ver otra vez":paused?"▶ Continuar":"⏸ Pausar";
 prevBtn.disabled=!started;repBtn.disabled=!started||finished;nextBtn.disabled=!started||si>=reach||finished;paintIndex()}

/* pizarra y subtítulo sincronizados con la voz */
function showStep(){var s=steps[si];$("board").innerHTML=s.board;
 parts=(s.say.match(/[^.!?]+[.!?]*/g)||[s.say]).map(function(x){return x.trim()}).filter(Boolean);
 items=[].slice.call($("board").querySelectorAll(".coins span,.bars>div"));
 var stop={"para":1,"como":1,"desde":1,"sobre":1,"entre":1,"tus":1,"sus":1,"todo":1,"cada":1,"porque":1,"cuando":1,"donde":1,"tambien":1,"hacia":1,"antes":1,"despues":1};
 var numberWords={"0":"cero","1":"uno una un","2":"dos","3":"tres","4":"cuatro","5":"cinco","6":"seis","7":"siete","8":"ocho","9":"nueve","10":"diez","12":"doce","15":"quince","20":"veinte","24":"veinticuatro","30":"treinta","50":"cincuenta","100":"cien ciento","200":"doscientos","250":"doscientos cincuenta","300":"trescientos","400":"cuatrocientos","800":"ochocientos","1000":"mil","1100":"mil cien","3000":"tres mil","3500":"tres mil quinientos"};
 function words(t){var raw=(t||"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().match(/[a-z0-9]+/g)||[];return raw.reduce(function(out,w){return out.concat(numberWords[w]?numberWords[w].split(" "):[w])},[])}
 itemCues=items.map(function(e,j){var explicit=parseInt(e.getAttribute("data-at"),10);if(Number.isFinite(explicit))return Math.max(0,Math.min(parts.length-1,explicit));
  var label=words(e.textContent).filter(function(w){return w.length>3&&!stop[w]}),best=-1,bscore=0;
  parts.forEach(function(p,k){var sentence=words(p),hits=label.filter(function(w){return sentence.indexOf(w)>=0}).length,score=label.length?hits/label.length:0;if(score>bscore){bscore=score;best=k}});
  return best>=0&&bscore>=.34?best:Math.floor(j*parts.length/Math.max(1,items.length))});
 items.forEach(function(e){e.classList.add("pend")});
 var tb=$("tbody");tb.innerHTML="";parts.forEach(function(p,k){var sp=document.createElement("span");sp.className="sn";sp.textContent=p+" ";sp.onclick=function(){jump(si,k)};tb.appendChild(sp)});
 if(sk>=parts.length)sk=0;$("status").textContent="Paso "+(si+1)+" de "+steps.length;setMain()}
function mark(){var n=parts.length;$("cap").textContent=parts[sk];
 [].forEach.call($("tbody").children,function(e,k){e.classList.toggle("now",k===sk);e.classList.toggle("past",k<sk)});
 items.forEach(function(e,j){e.classList.toggle("pend",sk<itemCues[j])});
 $("pbar").style.width=Math.round((si+(sk+1)/n)/steps.length*100)+"%";
 if(Date.now()-lastSave>5000)save(false)}

function speak(my){if(my!==run)return;
 if("speechSynthesis" in window&&!voices.length){talk(false);$("status").textContent="No se encontró una voz masculina en español en este dispositivo. Instala una voz masculina y recarga la clase.";return}
 if(sk>=parts.length){talk(false);timer=setTimeout(function(){next(my)},600);return}
 mark();
 if(!("speechSynthesis" in window)){talk(true);timer=setTimeout(function(){if(my!==run)return;talk(false);sk++;speak(my)},Math.max(2500,parts[sk].length*65));return}
 var u=new SpeechSynthesisUtterance(parts[sk]),v=voices[vsel.value];if(v){u.voice=v;u.lang=v.lang}else u.lang="es-ES";u.rate=parseFloat(rsel.value);u.pitch=maleVoiceDetected?0.94:0.78;
 u.onstart=function(){if(my===run)talk(true)};u.onend=function(){if(my===run){sk++;speak(my)}};u.onerror=function(){if(my===run){sk++;speak(my)}};speechSynthesis.speak(u)}
function next(my){if(my!==run)return;si++;if(si>=steps.length){si=steps.length-1;finish();return}
 reach=Math.max(reach,si);sk=0;showStep();save(false);speak(my)}
function finish(){finished=true;paused=false;reach=steps.length-1;talk(false);save(true);$("pbar").style.width="100%";
 $("cap").textContent=PREVIEW?"Fin del avance gratuito.":"Clase terminada. Responde el examen que aparece abajo.";$("status").textContent="Clase terminada.";setMain();if(PREVIEW)previewEnd();else loadQuiz()}

function previewEnd(){var q=$("quiz");q.innerHTML="";q.classList.remove("hide");
 var h=document.createElement("h2");h.textContent="Esto fue un avance de la clase 1";q.appendChild(h);
 var p=document.createElement("p");p.textContent="Así funciona cada clase: explicación con pizarra, un examen para comprobar que lo entendiste y el desbloqueo de la siguiente. El curso continúa con el resto de módulos y clases.";q.appendChild(p);
 var a=document.createElement("a");a.className="btn";a.href="/registro";a.textContent="Adquirir el curso";q.appendChild(a);
 var b=document.createElement("a");b.className="btn ghost";b.style.marginLeft=".6rem";b.href="/";b.textContent="Volver al inicio";q.appendChild(b);
 q.scrollIntoView({behavior:"smooth",block:"start"})}
/* navegación */
function jump(i,k){if(i<0||i>=steps.length||i>reach)return;var was=started&&paused;halt();si=i;sk=k||0;started=true;finished=false;paused=was;
 $("quiz").classList.add("hide");$("resume").classList.add("hide");showStep();mark();if(!paused)speak(run)}
function toggle(){if(!started||finished){jump(0,0);return}
 if(!paused){paused=true;halt();setMain();$("status").textContent="En pausa (paso "+(si+1)+" de "+steps.length+")";save(false)}
 else{paused=false;setMain();$("status").textContent="Paso "+(si+1)+" de "+steps.length;speak(run)}}
mainBtn.onclick=toggle;
prevBtn.onclick=function(){if(started)jump(sk>=2&&!finished?si:Math.max(0,si-1),0)};
nextBtn.onclick=function(){if(started&&si<reach)jump(si+1,0)};
repBtn.onclick=function(){if(started&&!finished)jump(si,sk)};

/* retomar donde se quedó */
function mk(t,cls,fn){var b=document.createElement("button");b.className="btn "+cls;b.textContent=t;b.onclick=fn;return b}
(function(){var r=$("resume"),m=document.createElement("span");m.className="t";
 if(POS&&POS.done){reach=steps.length-1;m.textContent="Ya viste esta clase completa.";r.appendChild(m);
  r.appendChild(mk("Ir al examen","",function(){r.classList.add("hide");loadQuiz()}));r.appendChild(mk("Ver la clase otra vez","ghost",function(){jump(0,0)}))}
 else if(POS&&(POS.step>0||POS.sent>0)){reach=Math.min(steps.length-1,Math.max(POS.reach||0,POS.step));
  m.textContent="Quedaste en el paso "+(POS.step+1)+" de "+steps.length+".";r.appendChild(m);
  r.appendChild(mk("Continuar donde quedé","",function(){jump(Math.min(POS.step,steps.length-1),POS.sent)}));r.appendChild(mk("Empezar desde el inicio","ghost",function(){jump(0,0)}))}
 else{setMain();return}
 r.classList.remove("hide");setMain()})();
})();
