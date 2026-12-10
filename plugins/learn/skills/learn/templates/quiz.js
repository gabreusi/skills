// Quiz widget. Markup: <div class="q" data-answer="1" data-why="..."><p>Question</p><button>A</button>...</div>
// data-answer = 0-based index of the right button. Feedback is immediate; wrong answers stay open.
// Set <body data-level="easy|medium|hard"> to record the quiz level (default medium).
// A "Submit results" button is added after the last .q. It POSTs to /results (see serve.py);
// when the page is opened without the server (file://), it copies the JSON to the clipboard instead.
(()=>{
const qs=[...document.querySelectorAll('.q')];
const log=qs.map((q,i)=>({id:i+1,question:q.querySelector('p').textContent.trim(),attempts:0,wrong:[],correct:false}));
function score(){
  const n=log.filter(l=>l.correct).length,s=document.getElementById('score');
  if(s)s.textContent=n+' / '+qs.length+' answered correctly';
}
qs.forEach((q,qi)=>{
  const btns=[...q.querySelectorAll('button')],ans=+q.dataset.answer,l=log[qi];
  const fb=document.createElement('div');fb.className='fb';q.appendChild(fb);
  btns.forEach((b,i)=>b.addEventListener('click',()=>{
    if(l.correct)return;
    l.attempts++;
    if(i===ans){b.classList.add('ok');l.correct=true;fb.textContent='Correct. '+q.dataset.why}
    else{b.classList.add('no');b.disabled=true;l.wrong.push(b.textContent.trim());fb.textContent='Not quite. Try again.'}
    fb.classList.add('on');score();
  }));
});
if(qs.length){
const st=document.createElement('style');
st.textContent=`.submit{font:inherit;font-size:.95rem;color:var(--acc,#b5471b);background:none;border:1px solid var(--acc,#b5471b);border-radius:4px;padding:.45rem 1.1rem;cursor:pointer;transition:background .15s,color .15s}
.submit:hover,.submit:focus-visible{background:var(--acc,#b5471b);color:var(--bg,#fff);outline:none}
.submit-row{display:flex;align-items:center;justify-content:flex-end;gap:.8rem;margin-top:1.2rem}
.submit:disabled{opacity:.5;cursor:default}`;
document.head.appendChild(st);
  const wrap=document.createElement('div');
  const btn=document.createElement('button');btn.textContent='Submit results';
  btn.className='submit';
  const msg=document.createElement('span');msg.className='mute';
  wrap.className='submit-row';wrap.append(msg,btn);qs[qs.length-1].after(wrap);
  btn.addEventListener('click',async()=>{
    const body={lesson:location.pathname.split('/').pop(),level:document.body.dataset.level||'medium',submitted_at:new Date().toISOString(),questions:log};
    try{
      const r=await fetch('/results',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
      if(!r.ok)throw 0;msg.textContent='Saved. Your teacher will read it next session.';
    }catch(e){
      try{await navigator.clipboard.writeText(JSON.stringify(body));msg.textContent='No server: copied to clipboard, paste it in the chat.'}
      catch(_){msg.textContent='Could not save. Tell your teacher how it went.'}
    }
  });
}
})();
