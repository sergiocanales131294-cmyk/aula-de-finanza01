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

var run=0,si=0,sk=0,reach=0,paused=false,started=false,finished=false,timer=null,lastSave=0,parts=[],items=[],itemCues=[];
var currentAudio=null,audioAttemptedKey="",audioUnavailableKey="",audioResumeTime=0,opening=false;
var nativeVoices=[];
var vsel=$("voiceSel"),rsel=$("rateSel"),mainBtn=$("mainBtn"),prevBtn=$("prevBtn"),nextBtn=$("nextBtn"),repBtn=$("repBtn"),ol=$("idx");
var titles=steps.map(function(s,i){if(s.title)return s.title;var d=document.createElement("div");d.innerHTML=s.board;var b=d.querySelector(".big");return b?b.textContent:"Paso "+(i+1)});

/* avatar */
function talk(on){var a=$("avatar");a.classList.toggle("talk",on)}
function halt(){clearTimeout(timer);run++;opening=false;if(currentAudio){try{audioResumeTime=currentAudio.currentTime||audioResumeTime;currentAudio.pause()}catch(e){}currentAudio=null}audioAttemptedKey="";if(window.speechSynthesis)window.speechSynthesis.cancel();talk(false)}

/* Clasifica las voces españolas disponibles para sincronizar el avatar con la voz elegida. */
function voiceKind(v){var name=((v.name||"")+" "+(v.voiceURI||"")).normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase(),gender=String(v.gender||"").toLowerCase();
 if(gender==="female"||/(female|femenin|woman|mujer|helena|monica|paulina|sabina|lucia|sofia|carmen|laura|elena|maria|alicia|victoria|penelope|isabel|marta|clara|alba|valentina|daniela|beatriz|natalia|ines|rocio|eva|patricia)/.test(name))return "female";
 if(gender==="male"||/(^|[^a-z])(male|masculino|hombre|man|jorge|pablo|raul|diego|enrique|miguel|juan|carlos|roberto|antonio|jose|manuel|alberto|alvaro|sergio|daniel|marcos|javier|luis|francisco|ricardo|pedro|mario|fernando|andres|gonzalo|hector|victor|alejandro|rafael|david|gabriel|mateo|lorenzo|bruno|nicolas|rodrigo|esteban|tomas|eduardo)([^a-z]|$)/.test(name))return "male";
 return "unknown"}
function chosenVoice(){if(!vsel||vsel.value==="")return null;var i=Number(vsel.value);return Number.isInteger(i)?nativeVoices[i]:null}
function updateInstructor(voice){var female=!!voice&&voiceKind(voice)==="female",img=$("instructorImage"),box=$("avatar"),label=$("instructorLabel");
 var src=female?root.dataset.instructorFemale:root.dataset.instructorMale;if(img&&src&&img.getAttribute("src")!==src)img.src=src;
 if(img)img.alt=female?"Instructora virtual elegante de Aula de Finanzas":"Instructor virtual de Aula de Finanzas";
 if(box)box.setAttribute("aria-label",female?"Instructora de la clase":"Instructor de la clase");
 if(label)label.textContent=female?"Instructora de Aula de Finanzas":"Instructor de Aula de Finanzas"}
function updateVoiceTest(){$("voiceTest").hidden=false;$("voiceTest").disabled=false}
function refreshNativeVoices(){if(!vsel)return;if(!window.speechSynthesis){vsel.disabled=true;vsel.innerHTML="<option value=''>Voz no disponible</option>";updateVoiceTest();return}
 var previous="";try{previous=localStorage.getItem("vozNavegador")||""}catch(e){}
 var all=window.speechSynthesis.getVoices();nativeVoices=all.filter(function(v){return v.localService!==false&&/^es([_-]|$)/i.test(v.lang||"")});
 function rank(v){return voiceKind(v)==="male"?0:voiceKind(v)==="female"?1:2}
 nativeVoices.sort(function(a,b){return rank(a)-rank(b)});vsel.innerHTML="";
 if(!nativeVoices.length){var empty=document.createElement("option");empty.value="";empty.textContent="No hay voz en español";vsel.appendChild(empty);vsel.disabled=true;
  updateVoiceTest();return}
 vsel.disabled=false;var placeholder=document.createElement("option");placeholder.value="";placeholder.textContent="Elige una voz";vsel.appendChild(placeholder);
 nativeVoices.forEach(function(v,i){var o=document.createElement("option");o.value=String(i);var kind=voiceKind(v);o.textContent=v.name+" · "+v.lang+(kind==="male"?" (masculina)":kind==="female"?" (femenina)":"");vsel.appendChild(o)});
 var idx=nativeVoices.findIndex(function(v){return v.voiceURI===previous});if(idx<0)idx=nativeVoices.findIndex(function(v){return voiceKind(v)==="male"});if(idx<0)idx=nativeVoices.findIndex(function(v){return voiceKind(v)==="female"});if(idx<0&&nativeVoices.length)idx=0;vsel.value=idx>=0?String(idx):"";
 updateVoiceTest();updateInstructor(chosenVoice());
}
refreshNativeVoices();if(window.speechSynthesis)window.speechSynthesis.addEventListener?window.speechSynthesis.addEventListener("voiceschanged",refreshNativeVoices):window.speechSynthesis.onvoiceschanged=refreshNativeVoices;
vsel.onchange=function(){var v=chosenVoice();if(v)try{localStorage.setItem("vozNavegador",v.voiceURI)}catch(e){}updateVoiceTest();updateInstructor(v);
 if(started&&!finished){halt();paused=true;setMain();$("status").textContent="Voz cambiada. Pulsa Continuar para seguir."}};
$("voiceTest").onclick=function(){
 if(started&&!finished){halt();paused=true;setMain()}else if(window.speechSynthesis)window.speechSynthesis.cancel();
 var testUrl=PREVIEW?"/api/audio/preview/1/1":"/api/audio/"+M+"/"+L+"/1/1";
 var testRun=run,audio=new Audio(testUrl),failed=false;currentAudio=audio;audio.preload="auto";audio.playbackRate=1;
 audio.onplay=function(){if(run!==testRun)return;$("status").textContent="Probando audio";talk(true)};
 audio.onended=function(){if(run!==testRun)return;if(currentAudio===audio)currentAudio=null;talk(false);$("status").textContent="Prueba de audio terminada."};
 audio.onerror=function(){if(run!==testRun||failed)return;failed=true;if(currentAudio===audio)currentAudio=null;talk(false);$("status").textContent="El audio de prueba todavía no está disponible. Inténtalo más tarde."};
 try{var promise=audio.play();if(promise&&promise.catch)promise.catch(function(){if(run===testRun&&!failed){failed=true;if(currentAudio===audio)currentAudio=null;talk(false);$("status").textContent="No se pudo reproducir el audio de prueba."}})}catch(err){audio.onerror()}}
function unlockAudio(){if(window.speechSynthesis)try{window.speechSynthesis.resume()}catch(e){}}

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
function showStep(){var s=steps[si];audioAttemptedKey="";audioUnavailableKey="";audioResumeTime=0;$("board").innerHTML=s.board;
 var narration=s.say.replace(/(\d)\.(?=\d)/g,"$1\u0000");parts=(narration.match(/[^.!?]+[.!?]*/g)||[narration]).map(function(x){return x.replace(/\u0000/g,".").trim()}).filter(Boolean);
 var live=document.createElement("div");live.className="board-live";live.hidden=true;live.setAttribute("aria-hidden","true");$("board").appendChild(live);
 items=[].slice.call($("board").querySelectorAll(".big,.coins span,.bars>div,.board>div:not(.big):not(.coins):not(.bars):not(.board-live)"));
 var stop={"para":1,"como":1,"desde":1,"sobre":1,"entre":1,"tus":1,"sus":1,"todo":1,"cada":1,"porque":1,"cuando":1,"donde":1,"tambien":1,"hacia":1,"antes":1,"despues":1};
 var numberWords={"0":"cero","1":"uno una un","2":"dos","3":"tres","4":"cuatro","5":"cinco","6":"seis","7":"siete","8":"ocho","9":"nueve","10":"diez","12":"doce","15":"quince","20":"veinte","24":"veinticuatro","30":"treinta","50":"cincuenta","100":"cien ciento","200":"doscientos","250":"doscientos cincuenta","300":"trescientos","400":"cuatrocientos","800":"ochocientos","1000":"mil","1100":"mil cien","3000":"tres mil","3500":"tres mil quinientos"};
 function words(t){var raw=(t||"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().match(/[a-z0-9]+/g)||[];return raw.reduce(function(out,w){return out.concat(numberWords[w]?numberWords[w].split(" "):[w])},[])}
 itemCues=items.map(function(e,j){var explicit=parseInt(e.getAttribute("data-at"),10);if(Number.isFinite(explicit))return Math.max(0,Math.min(parts.length-1,explicit));
  var label=words(e.textContent).filter(function(w){return w.length>3&&!stop[w]}),cue=-1;
  parts.forEach(function(p,k){var sentence=words(p),hits=label.filter(function(w){return sentence.indexOf(w)>=0}).length,score=label.length?hits/label.length:0;if(cue<0&&score>=.32)cue=k});
  return cue>=0?cue:Math.floor(j*parts.length/Math.max(1,items.length))});
 items.forEach(function(e){e.classList.toggle("pend",!e.classList.contains("big"));e.classList.remove("current")});
 if(sk>=parts.length)sk=0;$("status").textContent="Paso "+(si+1)+" de "+steps.length;setMain()}
function mark(){var n=parts.length;$("cap").textContent=parts[sk];var hasCue=false;
 items.forEach(function(e,j){var title=e.classList.contains("big"),active=sk===itemCues[j];e.classList.toggle("pend",!title&&!active);e.classList.toggle("current",active);if(!title&&active)hasCue=true});
 var live=$("board").querySelector(".board-live");if(live){live.hidden=hasCue;live.setAttribute("aria-hidden",hasCue?"true":"false");live.textContent=hasCue?"":parts[sk]}
 $("pbar").style.width=Math.round((si+(sk+1)/n)/steps.length*100)+"%";
 if(Date.now()-lastSave>5000)save(false)}

function speak(my){if(my!==run)return;
 if(sk>=parts.length){talk(false);timer=setTimeout(function(){next(my)},600);return}
 var audioKey=si+":"+sk;
 if(audioAttemptedKey!==audioKey&&audioUnavailableKey!==audioKey){
  audioAttemptedKey=audioKey;var audioUrl=PREVIEW?"/api/audio/preview/"+(si+1)+"/"+(sk+1):"/api/audio/"+M+"/"+L+"/"+(si+1)+"/"+(sk+1);
  var audio=new Audio(audioUrl),failed=false,resumeAt=audioResumeTime;currentAudio=audio;audio.preload="auto";audio.playbackRate=parseFloat(rsel.value)||1;
  function fallback(){if(failed||my!==run)return;failed=true;audioUnavailableKey=audioKey;audioResumeTime=0;if(currentAudio===audio)currentAudio=null;talk(false);$("status").textContent="El audio de esta frase no está disponible. Puedes volver a intentarlo más tarde."}
  audio.onloadedmetadata=function(){if(my!==run||currentAudio!==audio)return;if(resumeAt>0&&resumeAt<audio.duration){audio.currentTime=resumeAt;audioResumeTime=resumeAt}};
  audio.onplay=function(){if(my!==run)return;mark();talk(true);$("status").textContent="Reproduciendo audio de la clase"};
  audio.ontimeupdate=function(){if(my!==run||!isFinite(audio.duration)||audio.duration<=0)return;audioResumeTime=audio.currentTime;var fraction=Math.min(1,audio.currentTime/audio.duration);$("pbar").style.width=Math.round((si+(sk+fraction)/Math.max(1,parts.length))/steps.length*100)+"%";if(Date.now()-lastSave>5000)save(false)};
  audio.onended=function(){if(my!==run)return;if(currentAudio===audio)currentAudio=null;audioResumeTime=0;talk(false);sk++;audioAttemptedKey="";speak(my)};
  audio.onerror=fallback;
  try{var promise=audio.play();if(promise&&promise.catch)promise.catch(fallback)}catch(err){fallback()}
  return;
 }
 $("status").textContent="El audio de esta frase no está disponible. La clase se pausó; puedes volver a intentarlo más tarde.";
 talk(false);
}
function next(my){if(my!==run)return;si++;if(si>=steps.length){si=steps.length-1;finish();return}
 reach=Math.max(reach,si);sk=0;showStep();save(false);speak(my)}
function startWithOpening(){
 if(opening)return;
 halt();var my=run,title=root.dataset.title||"esta clase",objective=(root.dataset.objective||"").trim();
 if(objective)objective=objective.charAt(0).toLowerCase()+objective.slice(1).replace(/[.!?]+$/g,"");
 var greeting="Hola, qué gusto tenerte en esta clase. Hoy veremos "+title+"."+(objective?" Al terminar, podrás "+objective+".":"")+" Ten en mente una situación real; la analizaremos paso a paso.";
 var board=$("board");board.innerHTML="";
 function boardLine(cls,text){var node=document.createElement("div");node.className=cls;node.textContent=text;board.appendChild(node)}
 boardLine("big","Bienvenida");boardLine("opening-topic",title);
 if(objective)boardLine("opening-objective","Objetivo de hoy: "+objective+".");
 boardLine("opening-prompt","Piensa en un caso real; lo resolveremos paso a paso.");
 $("cap").textContent=greeting;$("status").textContent="Presentación de la clase";mainBtn.textContent="🔊 Presentación…";opening=true;talk(true);
 if(!window.speechSynthesis||typeof SpeechSynthesisUtterance==="undefined"){opening=false;talk(false);jump(0,0);return}
 var utterance=new SpeechSynthesisUtterance(greeting),voice=chosenVoice();
 if(voice){utterance.voice=voice;utterance.lang=voice.lang||"es-ES"}else utterance.lang="es-ES";
 utterance.rate=.95;
 function continueToLesson(){if(run!==my||!opening)return;opening=false;talk(false);jump(0,0)}
 utterance.onend=continueToLesson;utterance.onerror=continueToLesson;
 try{window.speechSynthesis.speak(utterance)}catch(e){continueToLesson()}
}
function finish(){finished=true;paused=false;reach=steps.length-1;talk(false);save(true);$("pbar").style.width="100%";
 $("cap").textContent=PREVIEW?"Fin del avance gratuito.":"Clase terminada. Responde el examen que aparece abajo.";$("status").textContent="Clase terminada.";setMain();if(PREVIEW)previewEnd();else loadQuiz()}

function previewEnd(){var q=$("quiz");q.innerHTML="";q.classList.remove("hide");
 var h=document.createElement("h2");h.textContent="Esto fue un avance de la clase 1";q.appendChild(h);
 var p=document.createElement("p");p.textContent="Así funciona cada clase: explicación con pizarra, un examen para comprobar que lo entendiste y el desbloqueo de la siguiente. El curso continúa con el resto de módulos y clases.";q.appendChild(p);
 var a=document.createElement("a");a.className="btn";a.href="/registro";a.textContent="Adquirir el curso";q.appendChild(a);
 var b=document.createElement("a");b.className="btn ghost";b.style.marginLeft=".6rem";b.href="/";b.textContent="Volver al inicio";q.appendChild(b);
 q.scrollIntoView({behavior:"smooth",block:"start"})}
/* navegación */
function jump(i,k){if(i<0||i>=steps.length||i>reach)return;unlockAudio();var was=started&&paused;halt();si=i;sk=k||0;started=true;finished=false;paused=was;
 $("quiz").classList.add("hide");$("resume").classList.add("hide");showStep();if(paused)mark();else speak(run)}
function toggle(){if(!started||finished){startWithOpening();return}
 if(!paused){paused=true;halt();setMain();$("status").textContent="En pausa (paso "+(si+1)+" de "+steps.length+")";save(false)}
 else{halt();paused=false;setMain();$("status").textContent="Paso "+(si+1)+" de "+steps.length;speak(run)}}
mainBtn.onclick=function(){unlockAudio();toggle()};
prevBtn.onclick=function(){if(started)jump(sk>=2&&!finished?si:Math.max(0,si-1),0)};
nextBtn.onclick=function(){if(started&&si<reach)jump(si+1,0)};
repBtn.onclick=function(){if(started&&!finished)jump(si,sk)};

/* retomar donde se quedó */
function mk(t,cls,fn){var b=document.createElement("button");b.className="btn "+cls;b.textContent=t;b.onclick=fn;return b}
(function(){var r=$("resume"),m=document.createElement("span");m.className="t";
 if(POS&&POS.done){reach=steps.length-1;m.textContent="Ya viste esta clase completa.";r.appendChild(m);
  r.appendChild(mk("Ir al examen","",function(){r.classList.add("hide");loadQuiz()}));r.appendChild(mk("Ver la clase otra vez","ghost",function(){r.classList.add("hide");startWithOpening()}))}
 else if(POS&&(POS.step>0||POS.sent>0)){reach=Math.min(steps.length-1,Math.max(POS.reach||0,POS.step));
  m.textContent="Quedaste en el paso "+(POS.step+1)+" de "+steps.length+".";r.appendChild(m);
  r.appendChild(mk("Continuar donde quedé","",function(){jump(Math.min(POS.step,steps.length-1),POS.sent)}));r.appendChild(mk("Empezar desde el inicio","ghost",function(){r.classList.add("hide");startWithOpening()}))}
 else{setMain();return}
 r.classList.remove("hide");setMain()})();
})();
