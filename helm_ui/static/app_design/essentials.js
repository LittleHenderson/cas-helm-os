window.HelmApps.register("essentials", function essentials() {
(() => {
  "use strict";
  const id = document.documentElement.dataset.helmApp;
  const titles = {
    app_w_01_pomodoro_timer: ["Pomodoro Study Timer", "Focus", "#bca8ff"],
    app_w_02_tip_splitter: ["Restaurant Tip Splitter", "Dining", "#ffb89b"],
    app_w_03_habit_checklist: ["Daily Water Tracker", "Hydration", "#74d8ff"],
    app_w_04_budget_tracker: ["Quick Budget Ledger", "Cash flow", "#83eac4"],
    app_w_05_countdown_clock: ["Sourdough Fold Timer", "Baking", "#f9c790"],
    app_w_06_habit_checklist: ["Packing Checklist", "Travel", "#8dd5ff"],
    app_w_07_calculator: ["Unit Price Calculator", "Shopping", "#9edbff"],
    app_w_08_habit_checklist: ["Morning Routine Board", "Habits", "#ffbe91"],
    app_w_09_timer: ["Workout Rest Clock", "Training", "#c4ef89"],
    app_w_10_budget_tracker: ["Savings Share Estimator", "Planning", "#90ead5"],
    app_r153_arcade_game: ["Pixel Dodge", "Arcade", "#79e2ff"],
    app_r153_gravity_lab: ["Gravity Lab", "N-body simulation", "#bab5ff"],
    app_r153_pelican_bike: ["Pelican Cycling", "Vintage cruiser", "#ffc19b"],
    fwsp_live_learned_app_14: ["Live-Learned Countdown", "FWSP", "#87eaca"],
    game_snake: ["Neural Snake", "Arcade", "#91efb5"],
    game_brick_breaker: ["Neural Brick Breaker", "Arcade", "#ffb1a6"],
    game_memory_match: ["Neural Memory Match", "Puzzle", "#cabafa"],
  };
  if (!Object.hasOwn(titles, id)) return;
  const [title, group, color] = titles[id];
  document.title = title;
  const make = (tag, cls, text, parent) => {
    const el = document.createElement(tag);
    if (cls) el.className = cls;
    if (text != null) el.textContent = text;
    if (parent) parent.append(el);
    return el;
  };
  const box = (parent, cls = "buttons") => make("div", cls, null, parent);
  const note = (p, t) => make("p", "note", t, p);
  const btn = (p, label, action, cls, key) => {
    const b = make("button", cls, label, p);
    b.type = "button";
    if (key) b.id = key;
    b.onclick = action;
    return b;
  };
  const input = (p, key, label, value, min = 0, step = 1, max = 1e9) => {
    const wrap = make("label", "field", label, p);
    const el = make("input", "", "", wrap);
    Object.assign(el, {type:"number", id:key, min, max, step, defaultValue:value, required:true});
    return el;
  };
  // The isolated stage does not grant permission to submit HTML forms.
  function localFields(parent, cls){
    const fields=box(parent,cls);
    fields.setAttribute("role","group");
    fields.addEventListener("keydown",e=>{
      if (e.key==="Enter" && !e.isComposing && e.target.tagName==="INPUT"){
        e.preventDefault();
        fields.querySelector(".primary").click();
      }
    });
    return fields;
  }
  const announce = (p, t) => {
    const out = make("div", "status", t, p);
    out.setAttribute("role","status");
    return out;
  };
  const clamp = (n, low, high) => Math.max(low, Math.min(high, n));
  const money = n => n.toLocaleString("en-US",{style:"currency",currency:"USD"});
  const style = make("style", "", null, document.head);
  style.textContent = [
    "*{box-sizing:border-box}",
    "html,body{min-height:100%;height:auto;margin:0;overflow:auto;color-scheme:dark}",
    "body{--a:"+color+";--wash:color-mix(in srgb,var(--a) 13%,transparent);background:radial-gradient(ellipse at 78% 0,var(--wash),transparent 56%),#090e1a;color:var(--ink);padding:clamp(14px,4vw,56px);display:grid;align-items:safe center;min-height:100dvh}",
    ".desk{width:min(100%,960px);margin:auto;display:grid;align-items:center;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(24px,6vw,76px)}",
    ".desk.play{width:min(100%,1140px);grid-template-columns:minmax(242px,.78fr) minmax(0,1.75fr);gap:clamp(16px,4vw,50px)}",
    ".controls,.visual{display:grid;gap:18px;min-width:0;align-content:center;text-align:left}",
    ".visual{position:relative;border-radius:30px;background:linear-gradient(145deg,var(--wash),transparent 85%),var(--surface);padding:clamp(22px,3vw,40px);border:1px solid var(--line);overflow:hidden;font-variant-numeric:tabular-nums}",
    ".visual.scene{padding:0;border-radius:24px;display:block}",
    ".eyebrow{display:flex;gap:9px;align-items:center;color:var(--a);font-weight:700;font-size:11px;letter-spacing:.18em;text-transform:uppercase}",
    ".eyebrow:before{content:'';width:23px;height:2px;background:var(--a)}",
    ".desk h1{font-size:clamp(30px,4.2vw,55px);line-height:1.04;font-weight:620;letter-spacing:-.048em;text-align:left;text-wrap:balance;margin:0;color:var(--ink)}",
    ".play h1{font-size:clamp(28px,3.5vw,44px)}",
    ".desk .note,.desk .status{margin:0;color:var(--muted);font-size:14px;line-height:1.55;overflow-wrap:anywhere}",
    ".desk .status{color:var(--a);font-variant-numeric:tabular-nums;font-weight:600}",
    ".desk .status:empty{display:none}",
    ".buttons{display:flex;flex-wrap:wrap;gap:9px;align-items:end}",
    ".fields{display:grid;gap:14px}",
    ".desk .field{display:grid;gap:7px;min-width:0;color:var(--muted);font-size:13px;font-weight:550;text-align:left}",
    ".buttons>.field{flex:1 1 100px}",
    ".desk input:not([type=checkbox]):not([type=range]),.desk textarea{border-radius:13px;background:#090e1aa8;color:var(--ink);border:1px solid #9fb3df42;width:100%;font:inherit;font-size:17px;min-width:0;padding:13px 15px;min-height:46px;box-shadow:none}",
    ".desk :is(button,input,textarea):focus-visible,.desk canvas:focus-visible{outline:2px solid var(--a);outline-offset:3px}",
    ".desk button{height:auto;line-height:1.3;font-size:14px;font-weight:600;background:#ffffff09;color:var(--ink);border:1px solid var(--line);padding:11px 16px;min-height:44px;border-radius:13px;cursor:pointer;width:auto;margin:0;transition:background .15s,transform .15s}",
    ".desk button:enabled:hover,.desk button[aria-pressed=true]{background:var(--wash);border-color:var(--a)}",
    ".desk button:enabled:active{transform:translateY(1px)}",
    ".desk button.primary{background:var(--a);border-color:transparent;color:#10172b;padding-inline:23px}",
    ".desk button.primary:hover{background:color-mix(in srgb,var(--a) 80%,white)}",
    ".desk button:disabled{opacity:.48;cursor:default}",
    ".metric{font-size:clamp(34px,4.6vw,62px);font-weight:580;line-height:1.08;letter-spacing:-.05em;color:var(--ink);overflow-wrap:anywhere}",
    ".statline,.task,.entry{display:flex;gap:12px;justify-content:space-between;align-items:center;min-width:0;overflow-wrap:anywhere;font-size:15px}",
    ".statline{border-top:1px solid var(--line);padding-top:16px;color:var(--muted);flex-wrap:wrap}",
    ".statline strong{font-size:17px;color:var(--ink)}",
    ".ring{width:min(100%,335px);aspect-ratio:1;margin:auto;position:relative;border-radius:50%;background:conic-gradient(var(--a) var(--fill,100%),#ffffff12 0);padding:9px;box-shadow:0 0 55px var(--wash);container-type:inline-size}",
    ".dial{width:100%;height:100%;border-radius:50%;background:radial-gradient(circle at 50% 15%,var(--wash),transparent 65%),#101525;display:grid;align-content:center;justify-items:center;gap:10px;box-shadow:inset 0 0 0 9px #101525,inset 0 0 0 10px #ffffff12}",
    ".dial .metric{font-size:21cqw;letter-spacing:-.045em}.dial .note{font-size:clamp(12px,5cqw,16px)}",
    ".track{height:10px;border-radius:8px;background:#ffffff14;overflow:hidden}.track>div{height:100%;background:linear-gradient(90deg,var(--a),var(--violet));border-radius:8px;transition:width .3s}",
    ".tank{height:clamp(190px,36vh,340px);max-width:175px;width:100%;margin:auto;border:3px solid #9fdcff88;border-top-width:1px;border-radius:16px 16px 46px 46px;position:relative;overflow:hidden;background:linear-gradient(90deg,#a8e2ff21,transparent 24%,#a8e2ff05 70%,#a8e2ff21)}",
    ".tank:after{content:'';position:absolute;inset:1px auto 1px 10px;width:24px;background:repeating-linear-gradient(0deg,#e0fbff83 0 1px,transparent 1px 12.5%)}",
    ".water{position:absolute;bottom:0;left:0;width:100%;border-radius:47% 53% 0 0 / 9px 12px 0 0;background:linear-gradient(#79e7ff,#3987d5);border-top:4px solid #b5fbff;transition:height .35s}",
    ".items{display:grid;gap:10px}.task,.entry{border-bottom:1px solid var(--line);padding:6px 0 12px}",
    ".task label{display:flex;align-items:center;gap:12px;cursor:pointer;flex:1;min-height:42px;min-width:0}.task label:has(:checked){text-decoration:line-through;color:var(--muted)}",
    ".desk input[type=checkbox]{margin:0;accent-color:var(--a);width:22px;height:22px;flex:none}.desk .remove{padding:6px;width:38px;min-height:37px;color:var(--muted);flex:none}",
    ".entry :first-child{flex:1}.entry .in{color:#8ff0cf}.entry .out{color:#ffc3bd}",
    ".scene canvas{display:block;width:100%;height:auto;touch-action:none}.scene.square{width:min(100%,65vh,500px);margin:auto}",
    ".desk input[type=range]{width:100%;accent-color:var(--a);height:30px;margin:0;padding:0}",
    ".grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:clamp(6px,1.2vw,12px);padding:clamp(10px,2vw,22px)}",
    ".desk .tile{aspect-ratio:1;padding:0;width:100%;color:var(--a);background:linear-gradient(140deg,#cbb7ff24,#8aa9ff09);font-size:clamp(24px,4vw,38px);border-radius:16px}",
    ".desk .tile[data-face=up]{background:var(--a);color:#111735}.desk .tile[data-face=matched]{opacity:1;color:#9beed9;border-color:#9beed988;background:#9beed916}",
    ".desk .pad{display:grid;grid-template-columns:repeat(3,48px);gap:6px}.desk .pad button{padding:6px;font-size:20px}.pad button:first-child{grid-column:2}.pad button:nth-child(2){grid-column:1}",
    "@media(max-width:720px){body{align-items:start;padding:18px}.desk,.desk.play{grid-template-columns:minmax(0,1fr);gap:20px;max-width:520px}.desk .controls{gap:12px}.desk .visual{gap:14px}.desk h1{font-size:30px}.desk .note{font-size:13px}.ring{width:min(100%,245px)}.desk button{padding-inline:12px}.desk .pad{display:flex;flex-wrap:wrap}.desk .pad button{width:48px}.scene.square{width:min(100%,48vh,400px)}}",
    "@media(prefers-reduced-motion:reduce){.desk *{transition:none!important}}"
  ].join("\n");
  const desk = make("main","desk",null,document.body);
  const left = box(desk,"controls");
  const view = box(desk,"visual");
  make("div","eyebrow",group,left);
  make("h1","",title,left);
  const stat = label => {
    const row = box(view,"statline");
    make("span","",label,row);
    return make("strong","","",row);
  };
  const number = (tag, key) => {
    const el = make("div", "metric", "", tag);
    el.id = key;
    return el;
  };
  const meter = () => {
    const bar = box(box(view,"track"),"progress");
    return ratio => { bar.style.width = clamp(ratio*100,0,100)+"%"; };
  };
  const timerMode = {
    Focus:["Study in short sessions with a break between rounds.",[25,5,15],"minutes","timer","Study session complete."],
    Baking:["Time the rest between each stretch and fold.",[10,20,30],"minutes","timer","Ready for the next fold."],
    Training:["Recover between sets. Pick a rest interval in seconds.",[60,30,90],"seconds","display","Ready for the next set."],
    FWSP:["Choose a countdown length and start when you’re ready.",[25,10,45],"mins","disp","Countdown complete."],
  }[group];
  if (timerMode) {
    const [hint,presets,key,display,done] = timerMode;
    const secs = key === "seconds", scale = secs ? 1000 : 60000;
    note(left,hint);
    const field = input(left,key,secs?"Seconds":"Minutes",presets[0],1,1,secs?3600:group==="Baking"?60:180);
    const choices = box(left);
    const commands = box(left);
    const status = announce(left,"");
    const dial = box(box(view,"ring"),"dial");
    const label = note(dial,"Ready");
    const face = number(dial,display);
    face.setAttribute("role","timer");
    const rounds = stat(group==="Baking"?"Folds due":"Completed rounds");
    let count=0, total=0, leftMs=0, deadline=0, interval=null;
    const start = btn(commands,"Start",() => {
      if (interval || !field.reportValidity()) return;
      if (leftMs <= 0) reset();
      deadline = Date.now()+leftMs;
      interval = setInterval(tick,120);
      render();
    },"primary",key==="mins"?"startBtn":"start");
    const pause = btn(commands,"Pause",() => {
      if (interval) tick();
      clearInterval(interval); interval=null; render();
    },"",key==="mins"?"pauseBtn":"pause");
    btn(commands,"Reset",reset,"",key==="mins"?"resetBtn":"reset");
    for(const amount of presets) btn(choices,amount+(secs?" sec":" min"),() => { field.value=amount; reset(); });
    function tick(){
      leftMs = Math.max(0,deadline-Date.now());
      if (!leftMs) { clearInterval(interval); interval=null; count++; }
      render();
    }
    function render(){
      const n=Math.ceil(leftMs/1000);
      face.textContent = total ? String(Math.floor(n/60)).padStart(2,"0")+":"+String(n%60).padStart(2,"0") : "–:––";
      dial.parentElement.style.setProperty("--fill",(total?100*leftMs/total:0)+"%");
      const paused = !interval && leftMs>0 && leftMs<total;
      start.disabled=!!interval || !total;
      start.textContent=paused?"Resume":total && !leftMs?"Start again":"Start";
      pause.disabled=!interval;
      field.disabled=!!interval;
      for (const b of choices.children) {
        b.disabled=!!interval;
        b.setAttribute("aria-pressed",String(parseInt(b.textContent,10)===Number(field.value)));
      }
      label.textContent=interval?"Running":paused?"Paused":total && !leftMs?"Finished":"Ready";
      status.textContent=!total?"Enter a whole number from 1 to "+field.max+".":!leftMs?done:"";
      rounds.textContent=String(count);
    }
    function reset(){
      clearInterval(interval); interval=null;
      total=leftMs=field.validity.valid ? Number(field.value)*scale : 0;
      render();
    }
    field.oninput=reset;
    field.onkeydown=e=>{ if(e.key==="Enter") start.click(); };
    document.addEventListener("visibilitychange",()=>{if(interval) tick();});
    reset();
    return;
  }
  if (group === "Hydration") {
    note(left,"Track glasses as you go. Set a goal for this session.");
    const goal=input(left,"goal","Glass goal",8,1,1,99);
    const actions=box(left);
    const status=announce(left,"");
    const water=box(box(view,"tank"),"water");
    const value=number(view,"glasses");
    let count=0;
    btn(actions,"Add Glass",()=>{ count++; draw(); },"primary","add");
    const undo=btn(actions,"Undo",()=>{ count--; draw(); },"","undo");
    btn(actions,"Reset",()=>{ count=0; draw(); },"","reset");
    function draw(){
      undo.disabled=!count;
      const target=goal.validity.valid?Number(goal.value):0;
      value.textContent=count+" "+(count===1?"glass":"glasses");
      water.style.height=(target?Math.min(100,100*count/target):0)+"%";
      status.textContent=!target?"Set a goal between 1 and 99.":count>=target?"Goal reached":(target-count)+" to go";
    }
    goal.oninput=draw; draw();
    return;
  }
  if (group==="Travel" || group==="Habits") {
    const travel=group==="Travel";
    note(left,travel?"Check each essential as it goes into your bag.":"Build a morning rhythm, one step at a time.");
    const form=localFields(left,"buttons");
    const field=make("input","","",make("label","field",travel?"Add to packing list":"Add a habit",form));
    field.id="newTask"; field.maxLength=100; field.placeholder=travel?"Phone charger":"Read for 10 minutes";
    const add=btn(form,"Add",null,"primary","add");
    const actions=box(left);
    const status=announce(left,"");
    const count=number(view,"count");
    const progress=meter();
    const list=box(view,"items"); list.id="checklist";
    const output=make("textarea","","",left);
    output.hidden=true; output.readOnly=true; output.rows=6;
    output.setAttribute("aria-label","Checklist to copy");
    const names=travel?["Passport","Luggage","Toiletries","Clothing","Travel Documents"]:["Drink water","Morning exercise","5 minutes meditation"];
    const ids=travel?["passport","luggage","toiletries","clothing","documents"]:["water","exercise","meditation"];
    let seq=0;
    const checks=()=>Array.from(list.querySelectorAll("input"));
    function update(){
      const length=list.children.length, done=checks().filter(x=>x.checked).length;
      count.textContent=done+" / "+length;
      progress(length?done/length:0);
      status.textContent=!length?"Add your first item.":length===done?(travel?"All packed":"Routine complete"):(length-done)+" remaining";
      output.hidden=true;
    }
    function task(text,key){
      const row=box(list,"task");
      const label=make("label","","",row);
      const check=make("input","habit","",label);
      check.type="checkbox"; check.id=key;
      make("span","",text,label);
      check.onchange=update;
      const remove=btn(row,"×",()=>{row.remove(); update(); field.focus();},"remove");
      remove.setAttribute("aria-label","Remove "+text);
    }
    add.onclick=()=>{
      const text=field.value.trim();
      if(!text){ field.focus(); return; }
      task(text,"custom-"+(++seq)); field.value=""; update(); field.focus();
    };
    names.forEach((name,i)=>task(name,ids[i]));
    btn(actions,"Uncheck all",()=>{checks().forEach(x=>x.checked=false); update();},"","reset");
    btn(actions,"Copy list",()=>{
      output.value=[title,...checks().map(x=>(x.checked?"[x] ":"[ ] ")+x.parentElement.textContent)].join("\n");
      output.hidden=false; output.focus(); output.select();
      status.textContent="Copy the selected text to keep a list after closing.";
    },"","copy");
    update();
    return;
  }
  if (group==="Cash flow") {
    note(left,"Log income and expenses. Entries stay here until the app closes.");
    const form=localFields(left,"fields");
    const description=make("input","","",make("label","field","Description",form));
    description.id="description"; description.maxLength=80; description.required=true; description.placeholder="e.g. Grocery run";
    const amount=input(form,"amount","Amount ($)","",.01,.01,1e7);
    amount.placeholder="0.00";
    const actions=box(form);
    btn(actions,"Add Income",()=>submit(false),"primary","addIncome");
    btn(actions,"Add Expense",()=>submit(true),"","addExpense");
    const status=announce(left,"");
    note(view,"Balance");
    const balance=number(view,"total");
    const incoming=stat("Income"), outgoing=stat("Expenses");
    const ledger=box(view,"items"); ledger.id="ledger";
    const entries=[];
    function render(){
      ledger.replaceChildren();
      let income=0,expense=0;
      if (!entries.length) note(ledger,"Your entries will appear here.");
      entries.forEach(({name,cents},idx)=>{
        if (cents>0) income+=cents; else expense-=cents;
        const line=box(ledger,"entry");
        make("span","",name,line);
        make("strong",cents>0?"in":"out",money(cents/100),line);
        btn(line,"×",()=>{entries.splice(idx,1); render(); status.textContent="Entry removed."; description.focus();},"remove").setAttribute("aria-label","Remove "+name);
      });
      balance.textContent=money((income-expense)/100);
      incoming.textContent=money(income/100); outgoing.textContent=money(expense/100);
    }
    function submit(expense){
      const name=description.value.trim();
      if (!name){status.textContent="Enter a description."; description.focus(); return;}
      if (!amount.validity.valid){status.textContent="Enter a positive amount with up to two decimal places.";amount.focus();return;}
      entries.unshift({name,cents:Math.round(Number(amount.value)*100)*(expense?-1:1)});
      description.value=""; amount.value=""; render(); description.focus();
      status.textContent=(expense?"Expense":"Income")+" added. Balance "+balance.textContent;
    }
    render();
    return;
  }
  if (["Dining","Shopping","Planning"].includes(group)) {
    const tip=group==="Dining", price=group==="Shopping";
    note(left,tip?"Split the bill and tip evenly among your guests.":price?"Compare packages by the pound or ounce.":"See how much of your monthly income your goal takes.");
    const form=localFields(left,"fields");
    const first=tip?input(form,"bill-amount","Bill amount ($)",0,0,.01):price?input(form,"totalPrice","Package price ($)","",0,.01):input(form,"income","Monthly income ($)",3000,.01,.01);
    const second=tip?input(form,"tip-percent","Tip (%)",15,0,.01,1000):price?input(form,"packageWeight","Package weight (lb)","",.0001,.0001):input(form,"goal","Monthly savings goal ($)",1000,0,.01);
    first.placeholder="29.99"; second.placeholder=price?"5.5":"0";
    const people=tip?input(form,"num-ppl","People",2,1,1,10000):null;
    const preset=box(form);
    if (tip) [15,18,20,25].forEach(n=>btn(preset,n+"%",()=>{second.value=n; update();}));
    if (!tip && !price) [10,20,30].forEach(n=>btn(preset,n+"%",()=>{second.value=(Number(first.value)*n/100).toFixed(2);update();}));
    if (price) preset.remove();
    const actions=box(form);
    const calculate=btn(actions,tip?"Calculate Tip":price?"Calculate Unit Price":"Estimate",null,"primary","calculate");
    btn(actions,"Reset",()=>{
      for (const field of form.querySelectorAll("input")) field.value=field.defaultValue;
      update();
    },"","reset");
    const status=announce(left,"");
    make("div","eyebrow",tip?"Per person":price?"Per pound":"Savings share",view);
    const result=number(view,"result");
    const progress=!price && !tip ? meter() : null;
    const detail=stat(tip?"Tip per person":price?"Per ounce":"Left each month");
    const total=stat(tip?"Full bill with tip":price?"Package size":"Annual goal");
    const split=note(view,"");
    function update(){
      const a=Number(first.value), b=Number(second.value), p=Number(people?.value || 1);
      status.textContent=""; split.textContent="";
      if(![first,second,people].every(el=>!el || el.validity.valid)){
        result.textContent=detail.textContent=total.textContent="—"; progress?.(0);
        status.textContent=price?"Enter a price and a weight greater than zero.":tip?"Check the amounts and enter at least one person.":"Enter an income above zero and a nonnegative goal.";
        return;
      }
      if(tip){
        const gratuity=Math.round(Math.round(a*100)*b/100);
        const cents=Math.round(a*100)+gratuity;
        const base=Math.floor(cents/p), extra=cents%p;
        result.textContent=money(base/100);
        detail.textContent=money(gratuity/100/p);
        total.textContent=money(cents/100);
        if (extra) split.textContent=extra+" of "+p+" pay "+money((base+1)/100)+" to cover the extra cents.";
      }else if(price){
        result.textContent=money(a/b); detail.textContent=money(a/b/16);
        total.textContent=b+" lb";
        split.textContent="1 lb equals 16 oz.";
      }else{
        result.textContent=(b/a*100).toFixed(2)+"%";
        detail.textContent=money(a-b); total.textContent=money(b*12); progress(b/a);
        if (b>a) split.textContent="The goal exceeds the monthly income by "+money(b-a)+".";
      }
    }
    form.oninput=update;
    calculate.onclick=()=>{
      update();
      if(result.textContent!=="—")status.textContent=result.textContent+(tip?" per person":price?" per pound":" of income");
    };
    update(); return;
  }

  desk.classList.add("play");
  view.classList.add("scene");
  if (id==="game_memory_match") {
    view.classList.add("square");
    note(left,"Turn over two tiles at a time. Find all eight pairs in as few moves as possible.");
    const status=announce(left,""); status.id="sc";
    const tiles=box(view,"grid"); tiles.id="grid";
    const symbols=["✶","☾","◆","♧","≈","△","♡","⊕"];
    const labels=["star","moon","diamond","clover","waves","triangle","heart","compass"];
    let pending=null;
    function shuffle(){
      clearTimeout(pending); pending=null;
      const cards=Array.from({length:16},(_,i)=>i%8);
      for (let i=15;i>0;i--){
        const j=Math.floor(Math.random()*(i+1));
        [cards[i],cards[j]]=[cards[j],cards[i]];
      }
      tiles.replaceChildren();
      let open=null, moves=0, found=0;
      function display(){
        status.textContent=found===8?"Solved in "+moves+" moves":"Pairs "+found+" / 8 · Moves "+moves;
      }
      cards.forEach((n,i)=>{
        const tile=btn(tiles,"",()=>{
          if (pending || tile.dataset.face!=="down") return;
          reveal("up");
          if (!open) {open={n,reveal}; return;}
          moves++; display();
          pending=setTimeout(()=>{
            const same=open.n===n;
            if (same) found++;
            open.reveal(same?"matched":"down");
            reveal(same?"matched":"down");
            open=null; pending=null; display();
          },600);
        },"tile");
        function reveal(face){
          tile.dataset.face=face;
          tile.textContent=face==="down"?"?":symbols[n];
          tile.setAttribute("aria-label","Tile "+(i+1)+", "+(face==="down"?"face down":labels[n]+" "+face));
        }
        reveal("down");
      });
      display();
    }
    btn(box(left),"Shuffle Board",shuffle,"primary","st");
    shuffle(); return;
  }

  const snake=id==="game_snake", bricks=id==="game_brick_breaker", dodge=id==="app_r153_arcade_game";
  const gravity=id==="app_r153_gravity_lab", bike=id==="app_r153_pelican_bike";
  const W=snake?480:bricks?630:840, H=snake?480:bricks?420:500;
  const canvas=make("canvas","","",view);
  canvas.width=W*2; canvas.height=H*2; canvas.id=snake || bricks?"g":"c";
  canvas.tabIndex=0;
  canvas.setAttribute("aria-label",title+" play area");
  if(snake) view.classList.add("square");
  const ctx=canvas.getContext("2d");
  ctx.scale(2,2);
  const tau=2*Math.PI;
  const circle=(x,y,r,fill)=>{
    ctx.beginPath();ctx.arc(x,y,r,0,tau);ctx.fillStyle=fill;ctx.fill();
  };
  const rect=(x,y,w,h,r,fill)=>{
    ctx.beginPath();ctx.roundRect(x,y,w,h,r);ctx.fillStyle=fill;ctx.fill();
  };
  const line=(coords,stroke,width=2)=>{
    ctx.beginPath();ctx.moveTo(coords[0],coords[1]);
    for(let i=2;i<coords.length;i+=2)ctx.lineTo(coords[i],coords[i+1]);
    ctx.lineWidth=width;ctx.strokeStyle=stroke;ctx.lineJoin="round";ctx.lineCap="round";ctx.stroke();
  };
  const gradient=(y,h,colors)=>{
    const paint=ctx.createLinearGradient(0,y,0,y+h);
    colors.forEach((v,i)=>paint.addColorStop(i/(colors.length-1),v)); return paint;
  };
  const bloom=(x,y,r,tint)=>{
    const paint=ctx.createRadialGradient(x,y,0,x,y,r);
    paint.addColorStop(0,tint);paint.addColorStop(1,"transparent");circle(x,y,r,paint);
  };
  const starfield=Array.from({length:132},()=>[Math.random()*W,Math.random()*H,.4+Math.random()*1.25]);
  function backdrop(){
    ctx.fillStyle=gradient(0,H,["#141e38","#0b1020","#11182b"]);ctx.fillRect(0,0,W,H);
    if (!snake) {
      for(const [x,y,r] of starfield) circle(x,y,r,"#ccdeff60");
    }
  }
  const instructions={
    game_snake:"Eat the glowing fruit and avoid your tail. Use arrow keys or the direction pad. The edges wrap around.",
    game_brick_breaker:"Break all 28 bricks. Move the paddle with the arrow keys or drag across the board.",
    app_r153_arcade_game:"Collect the cyan and green lights. Avoid red blocks. Use the arrows, WASD, or drag to steer.",
    app_r153_gravity_lab:"Tap anywhere around the sun to add an orbiting body. Watch how the planets pull on each other.",
    app_r153_pelican_bike:"Follow a white pelican along the waterfront. Adjust the pace to see the pedal movement.",
  };
  note(left,instructions[id]);
  const status=announce(left,""); status.id="sc";
  const controls=box(left);
  const keys=new Set();
  const reduced=window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const demo=gravity || bike;
  let frameId=0, previous=0, accumulator=0, speed=1, running=false, end="", elapsed=0;
  let setup, update, draw, keyAction=()=>{};
  const start=btn(controls,demo?"Play":"Start",()=>{
    if (end) reset();
    if(running) pause(); else play();
  },"primary","st");
  btn(controls,"Reset",reset,"","reset");
  const speedEl=make("label","field","",left);
  const speedLabel=make("span","","",speedEl);
  const slider=make("input","","",speedEl);
  Object.assign(slider,{type:"range",min:.5,max:2,step:.25,value:1,id:"speed"});
  slider.oninput=()=>{
    speed=Number(slider.value);
    speedLabel.textContent=(bike?"Cycling pace":gravity?"Time scale":"Game speed")+" · "+speed+"×";
  };
  slider.oninput();
  function runState(){
    start.textContent=running?"Pause":end?"Play again":elapsed?"Resume":demo?"Play":"Start";
    canvas.dataset.state=running?"running":end?"finished":elapsed?"paused":"ready";
  }
  function pause(){
    cancelAnimationFrame(frameId); running=false;
    previous=0; keys.clear(); runState();
  }
  function play(){
    running=true; previous=0; runState();
    frameId=requestAnimationFrame(step);
  }
  function reset(){
    pause(); end=""; elapsed=0; accumulator=0;
    setup(); draw(); runState();
  }
  function step(now){
    if(!running) return;
    accumulator+=previous?Math.min(.10,(now-previous)/1000)*speed:0;
    previous=now;
    while(accumulator>=1/120 && !end){
      update(1/120); elapsed+=1/120; accumulator-=1/120;
    }
    draw();
    if(end){pause(); status.textContent=end; return;}
    frameId=requestAnimationFrame(step);
  }
  function point(e){
    const r=canvas.getBoundingClientRect();
    return [(e.clientX-r.left)*W/r.width,(e.clientY-r.top)*H/r.height];
  }
  window.addEventListener("keydown",e=>{
    if (e.target===slider) return;
    if (e.code==="Space" && e.target.tagName!=="BUTTON"){
      e.preventDefault(); if(!e.repeat) start.click(); return;
    }
    if (!/^(Arrow(Left|Right|Up|Down)|[WASDwasd])$/.test(e.key) || e.metaKey || e.ctrlKey || e.altKey) return;
    e.preventDefault();
    const k=e.key.toLowerCase(); keys.add(k); if (!e.repeat) keyAction(k);
  });
  window.addEventListener("keyup",e=>keys.delete(e.key.toLowerCase()));
  window.addEventListener("blur",()=>keys.clear());
  document.addEventListener("visibilitychange",()=>{ if(document.hidden)pause(); });
  const xdir=()=>Number(keys.has("arrowright")||keys.has("d"))-Number(keys.has("arrowleft")||keys.has("a"));
  const ydir=()=>Number(keys.has("arrowdown")||keys.has("s"))-Number(keys.has("arrowup")||keys.has("w"));
  function drag(handler){
    canvas.onpointerdown=e=>{
      canvas.setPointerCapture(e.pointerId);
      handler(...point(e)); draw();
    };
    canvas.onpointermove=e=>{if(e.pointerType==="mouse" || e.buttons){ handler(...point(e)); if(!running)draw(); }};
  }
  if(snake){
    let trail,food,dir,next,score,wait;
    const report=()=>{status.textContent="Score "+score+" · Length "+trail.length;};
    setup=()=>{
      trail=[133,132,131]; food=139; dir=next=[1,0];score=wait=0; report();
    };
    const directions={arrowup:[0,-1],arrowleft:[-1,0],arrowdown:[0,1],arrowright:[1,0]};
    keyAction=k=>{
      const choice=directions[k] || directions[({w:"arrowup",a:"arrowleft",s:"arrowdown",d:"arrowright"})[k]];
      if(!choice || choice[0]===-dir[0] && choice[1]===-dir[1])return;
      next=choice;
      if(!running && !end) play();
    };
    const pad=box(left,"pad");
    Object.keys(directions).forEach((name,i)=>{
      const b=btn(pad,["↑","←","↓","→"][i],()=>keyAction(name),"",["u","l","d","r"][i]);
      b.setAttribute("aria-label","Move "+name.slice(5));
    });
    update=dt=>{
      wait+=dt;
      if(wait < .13)return;
      wait-=.13; dir=next;
      const x=(trail[0]%16+dir[0]+16)%16,y=(Math.floor(trail[0]/16)+dir[1]+16)%16;
      const pos=y*16+x;
      if(pos!==food)trail.pop();
      if(trail.includes(pos)){end="Tail collision · Score "+score;return;}
      trail.unshift(pos);
      if(pos===food){
        score+=10;
        const free=Array.from({length:256},(_,i)=>i).filter(i=>!trail.includes(i));
        report();
        if(!free.length){end="Board cleared · Score "+score;food=-1;return;}
        food=free[Math.floor(Math.random()*free.length)];
      }
    };
    draw=()=>{
      backdrop();
      for(let i=0;i<16;i++)for(let j=0;j<16;j++)circle(i*30+15,j*30+15,1.7,"#b2cfff30");
      if(food>=0){
        const fx=food%16*30+15,fy=Math.floor(food/16)*30+15;
        bloom(fx,fy,45,"#ff77917d");circle(fx,fy,10,"#ff8c9b");circle(fx-3,fy-3,3,"#ffd4bb");
      }
      trail.forEach((pos,i)=>{
        const x=pos%16*30+15,y=Math.floor(pos/16)*30+15;
        rect(x-13,y-13,26,26,9,i?"hsl("+(170-30*i/trail.length)+" 62% "+(44+21*(1-i/trail.length))+"%)":"#bfffd6");
        if(!i) for(const sign of [-1,1]) circle(x+dir[0]*5+sign*dir[1]*5,y+dir[1]*5+sign*dir[0]*5,2.8,"#0d2533");
      });
    };
  } else if(bricks){
    let paddle,x,y,vx,vy,blocks,score;
    const palette=["#f99db6","#ffc693","#bda9ff","#80dfff"];
    setup=()=>{
      paddle=W/2;x=W/2;y=H-62;vx=143;vy=-255;score=0;
      blocks=Array.from({length:28},(_,i)=>({x:22+(i%7)*85,y:34+Math.floor(i/7)*33,row:Math.floor(i/7),on:true}));
      status.textContent="Score 0 · 28 bricks";
    };
    const move=v=>{paddle=clamp(v,62,W-62);};
    drag(move);
    keyAction=k=>move(paddle+((k==="arrowright"||k==="d")?14:(k==="arrowleft"||k==="a")?-14:0));
    update=dt=>{
      move(paddle+xdir()*450*dt);
      const lastY=y;
      x+=vx*dt; y+=vy*dt;
      if(x<8 || x>W-8){vx=-vx;x=clamp(x,8,W-8);}
      if(y<8){vy=Math.abs(vy);y=8;}
      if(vy>0 && lastY<=H-42 && y>=H-42 && Math.abs(x-paddle)<=66){
        const angle=clamp((x-paddle)/66,-1,1)*1.14;
        vx=305*Math.sin(angle);vy=-305*Math.cos(angle); y=H-42;
      }
      if(y>H+8)end="Round over · Score "+score;
      for(const b of blocks){
        if(!b.on || x<b.x-8 || x>b.x+83 || y<b.y-8 || y>b.y+31)continue;
        b.on=false;
        if(lastY<=b.y-8 || lastY>=b.y+31)vy=-vy; else vx=-vx;
        score+=10;status.textContent="Score "+score+" · "+(28-score/10)+" bricks";
        if(score===280)end="All clear · Score 280";
        break;
      }
    };
    draw=()=>{
      backdrop();
      blocks.filter(b=>b.on).forEach(b=>{
        rect(b.x,b.y,75,23,7,palette[b.row]);rect(b.x+5,b.y+2,65,3,2,"#ffffff50");
      });
      bloom(x,y,28,"#ffe59988");circle(x,y,8,"#fff7d5");
      rect(paddle-60,H-34,120,14,7,"#8ef4db");
      rect(paddle-40,H-31,80,3,2,"#ffffff9c");
    };
  } else if(dodge){
    let player,drops,score,best=0;
    function report(){
      best=Math.max(best,score);
      status.textContent="Score "+score+" · Best "+best;
    }
    function spawn(i){
      return {x:25+Math.random()*(W-50),y:-Math.random()*110-20,v:85+Math.random()*90,type:i%4};
    }
    setup=()=>{
      player={x:W*.5,y:H-65};score=0;report();
      drops=Array.from({length:20},(_,i)=>({...spawn(i),x:38+i%10*82,y:38+Math.floor(i/10)*115+Math.sin(i*3)*69}));
      drops[1].x=W/2; drops[1].y=H-163;
    };
    function move(x,y){player.x=clamp(x,16,W-16);player.y=clamp(y,H/3,H-18);}
    drag(move);
    update=dt=>{
      move(player.x+xdir()*420*dt,player.y+ydir()*420*dt);
      drops.forEach((d,i)=>{
        if (end) return;
        d.y+=d.v*dt*(1+Math.min(1.5,elapsed/80));
        if(Math.hypot(d.x-player.x,d.y-player.y)<24){
          score+=d.type===0?-50:d.type===1?100:25;
          if(score<0)end="Round over · Score "+score+" · Best "+best;
          report();drops[i]=spawn(i);
        } else if(d.y>H+20)drops[i]=spawn(i);
      });
    };
    draw=()=>{
      backdrop();
      for(const d of drops){
        const fill=["#ff6c8e","#85f5ad","#77dbff","#77dbff"][d.type];
        bloom(d.x,d.y,28,fill+"50");
        if(d.type)circle(d.x,d.y,d.type===1?10:6,fill);
        else rect(d.x-12,d.y-12,24,24,5,fill);
      }
      ctx.save();ctx.translate(player.x,player.y);bloom(0,0,52,"#96d4ff66");
      ctx.beginPath();ctx.moveTo(0,-18);ctx.lineTo(15,15);ctx.lineTo(0,8);ctx.lineTo(-15,15);ctx.closePath();ctx.fillStyle="#e4f7ff";ctx.fill();ctx.restore();
    };
    note(left,"Green +100 · Cyan +25 · Red −50. The round ends below zero.");
  } else if(gravity){
    const bodies=[];
    const center=[W/2,H/2];
    const colors=["#7fe5ff","#ffc88c","#c1a5ff","#80ffd3","#f993ae"];
    function add(x,y){
      if(bodies.length>=10)return;
      const angle=Math.atan2(y-center[1],x-center[0]);
      const distance=clamp(Math.hypot(x-center[0],y-center[1]),42,212);
      const v=Math.sqrt(530000/distance);
      bodies.push({x:Math.cos(angle)*distance,y:Math.sin(angle)*distance,vx:-Math.sin(angle)*v,vy:Math.cos(angle)*v,trail:[],color:colors[bodies.length%colors.length]});
      status.textContent="Bodies "+bodies.length+" / 10";
      addButton.disabled=bodies.length===10;
    }
    const addButton=btn(controls,"Add body",()=>{
      const angle=bodies.length*2.4,r=50+bodies.length*17;
      add(center[0]+Math.cos(angle)*r,center[1]+Math.sin(angle)*r);draw();
    },"","add");
    btn(controls,"Clear",()=>{bodies.length=0;addButton.disabled=false;status.textContent="Bodies 0 / 10";draw();},"","clear");
    canvas.onpointerdown=e=>{add(...point(e)); draw();};
    setup=()=>{bodies.length=0;add(496,250);add(320,338);add(555,115);};
    let trailClock=0;
    update=dt=>{
      trailClock+=dt;
      for(const a of bodies){
        const gal=530000/(a.x*a.x+a.y*a.y+64)**1.5;
        let ax=-a.x*gal,ay=-a.y*gal;
        for(const b of bodies){
          if(b===a)continue;
          const dx=b.x-a.x,dy=b.y-a.y;
          const force=340/(dx*dx+dy*dy+81)**1.5;
          ax+=dx*force;ay+=dy*force;
        }
        a.vx+=dt*ax;a.vy+=dt*ay;
      }
      for(const a of bodies){
        a.x+=a.vx*dt;a.y+=a.vy*dt;
        if(trailClock>=.055){
          a.trail.push(a.x,a.y);if(a.trail.length>340)a.trail.splice(0,2);
        }
      }
      if(trailClock>=.055)trailClock=0;
    };
    draw=()=>{
      backdrop();
      ctx.save();ctx.translate(...center);
      for (const r of [75,135,190]){
        ctx.beginPath();ctx.arc(0,0,r,0,tau);ctx.strokeStyle="#c3dfff26";ctx.lineWidth=1;ctx.stroke();
      }
      bloom(0,0,142,"#c597ff40");bloom(0,0,84,"#ffc094aa");circle(0,0,20,"#ffbf78");circle(-2,-2,17,"#fff1b8");
      for(const a of bodies){
        if(a.trail.length>=4)line(a.trail,a.color+"75",2);
        bloom(a.x,a.y,23,a.color+"66");circle(a.x,a.y,7,a.color);circle(a.x-2,a.y-2,2,"#ffffffab");
      }
      ctx.restore();
    };
  }
  if (bike) {
    let dusk=false;
    setup=()=>{status.textContent="Distance 0 m";};
    update=()=>{status.textContent="Distance "+Math.floor(elapsed*4.6).toLocaleString()+" m";};
    const daylight=btn(controls,"Twilight",()=>{
      dusk=!dusk; daylight.textContent=dusk?"Sunrise":"Twilight"; draw();
    },"","light");
    const curve=(path,color,stroke,width=1)=>{
      const p=new Path2D(path);
      if(color){ctx.fillStyle=color;ctx.fill(p);}
      if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.stroke(p);}
    };
    const oval=(x,y,w,h,fill)=>{
      ctx.beginPath();ctx.ellipse(x,y,w,h,0,0,tau);ctx.fillStyle=fill;ctx.fill();
    };
    draw=()=>{
      const phase=elapsed*4.72, travel=elapsed*195;
      ctx.fillStyle=gradient(0,291,dusk?["#192142","#75549a","#fb9791"]:["#84d5ec","#ffdcc1","#ffaf82"]);
      ctx.fillRect(0,0,W,291);
      bloom(655,142,165,dusk?"#efcbfc99":"#ffda83cc");
      circle(655,142,56,dusk?"#f0defe":"#fff5cb");
      for(let i=0;i<7;i++){
        const x=((i*169-travel*.064)%1100+1100)%1100-160;
        const y=60+i%3*35;
        oval(x,y,70,7,"#fffbf15e");oval(x+43,y-4,41,10,"#fffbf138");
      }
      for (let row=0;row<2;row++){
        ctx.beginPath();ctx.moveTo(0,300);
        for(let x=0;x<=W+8;x+=8){
          const d=x+travel*(row ? .14 : .07)+row*340;
          ctx.lineTo(x,220+row*32+20*Math.sin(d*.013)+14*Math.sin(d*.029)+4*Math.sin(d*.096));
        }
        ctx.lineTo(W,300);ctx.fillStyle=dusk?(row?"#393667":"#6b598d"):(row?"#538b9a":"#91b8bb");ctx.fill();
      }
      ctx.fillStyle=gradient(288,133,dusk?["#805786","#282d59"]:["#85d9dc","#277e94"]);
      ctx.fillRect(0,288,W,135);
      for(let i=0;i<42;i++){
        const y=294+i*2.7;
        rect(644+Math.sin(i*2.9+elapsed)*42,y,25+(i%5)*7,2,1,"#fff0d08c");
        rect((i*137-travel*.35)%960,y,64,2,1,"#e2f7fb61");
      }
      for(let i=0;i<7;i++)rect(i*172-travel%172,348,12,80,3,"#345066");
      rect(0,350,W,9,1,"#f8c497");
      rect(0,359,W,6,1,"#364d6a");
      rect(0,421,W,80,0,dusk?"#644267":"#d48667");
      rect(0,421,W,7,0,"#ffc194");
      for(let i=0;i<12;i++){
        const x=i*100-travel%100;
        line([x,421,x-48,500],"#6a405454",3);
      }
      oval(419,431,220,12,"#37244159");
      for(const wx of [297,536]){
        ctx.save();ctx.translate(wx,349);
        ctx.rotate(travel/82);
        for(let i=0;i<12;i++){ctx.rotate(Math.PI/12);line([-76,0,76,0],"#edf3eda4",1.7);}
        for(const [r,stroke,width] of [[78,"#1b2638",11],[75,"#fff0c7",4]]) {
          ctx.beginPath();ctx.arc(0,0,r,0,tau);ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.stroke();
        }
        rect(62,0,9,16,2,"#ffd286");ctx.restore();
        circle(wx,349,8,"#183248");
      }
      const foot=(sign)=>[416+30*Math.cos(phase)*sign,350+30*Math.sin(phase)*sign];
      const leg=(sign,shade)=>{
        const [x,y]=foot(sign),hx=382,hy=201;
        const dx=x-hx,dy=y-hy,d=Math.hypot(dx,dy);
        const bend=Math.sqrt(Math.max(0,104**2-d*d/4));
        const kx=hx+dx/2+bend*dy/d,ky=hy+dy/2-bend*dx/d;
        line([hx,hy,kx,ky,x,y],shade,11);
        line([x-15,y+5,x+20,y+5],"#1c2b45",8);
        oval(x+7,y,18,5,shade);
      };
      leg(-1,"#d87843");
      const frameInk="#146377",trim="#fff2ca";
      line([297,349,365,235,416,350,297,349],frameInk,10);
      line([416,350,493,249,536,349],frameInk,11);
      line([365,235,493,249],frameInk,11);
      line([365,235,493,249],trim,3);
      line([493,249,479,204,519,192],"#263852",7);
      line([507,196,534,189],"#7a4645",10);
      line([344,226,395,228],"#1b2737",17);
      line([297,349,416,350],"#536575",16);
      circle(416,350,20,"#183045");circle(416,350,13,"#b6e5d8");
      line([...foot(-1),...foot(1)],"#264359",7);leg(1,"#ffa74e");
      ctx.save();ctx.translate(0,Math.sin(phase*2)*2);
      curve("M219 154 Q300 165 362 126 Q402 105 424 134 Q438 146 440 103 C446 61 509 58 520 99 L497 119 Q470 130 474 164 C478 199 436 229 365 223 Q288 223 219 154Z","#fff7df","#26415a",4);
      curve("M288 193 Q387 217 447 184 L462 168 Q462 210 391 217 Q335 224 288 193Z","#f0c5aa");
      curve("M489 103 L637 114 Q646 120 633 125 Q540 187 488 120Z","#ffa34a","#31415a",3);
      curve("M489 104 L638 115 L635 123 L486 117Z","#ffd789");
      line([487,117,635,123],"#a65042",2);
      circle(481,95,10,"#ffc969");circle(481,95,6,"#182940");circle(483,93,2,"#fff");
      curve("M450 82 Q435 71 431 63 Q447 62 465 77Z","#fffbdf");
      curve("M383 143 Q349 123 317 165 Q378 197 453 203 L515 198 Q461 185 427 157Z","#d2e2eb","#32495d",3);
      curve("M419 162 Q450 176 471 185 L506 196 Q454 192 415 182Z","#5e7489");
      curve("M331 157 Q358 133 390 154 Q361 151 346 170Z","#fff8e6");
      ctx.restore();
    };
  }
  reset();
  if(demo && !reduced) play();
})();
});
