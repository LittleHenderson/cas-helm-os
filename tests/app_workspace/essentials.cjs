// Exercise the controls inside the actual isolated stage. All state stays in this frame.
module.exports = async ({frame,id,index,assert,wait}) => {
  const el = selector => frame.locator(selector);
  const click = selector => el(selector).click();
  const fill = (key, value) => el("#"+key).fill(String(value));
  const read = selector => el(selector).innerText();
  const text = (selector, value) => frame.waitForFunction(([s,v]) => document.querySelector(s)?.textContent === v,[selector,value]);
  const is = (selector, value) => frame.waitForFunction(([s,v]) => document.querySelector(s)?.dataset.state === v,[selector,value]);
  assert.equal(await frame.locator('html').getAttribute('data-helm-app'), id);
  assert.ok(await el('.desk h1').isVisible());

  if ([19,23,27,32].includes(index)) {
    const [input, face, initial, edited] = {
      19:['minutes','#timer','25:00','02:00'],
      23:['minutes','#timer','10:00','02:00'],
      27:['seconds','#display','01:00','00:10'],
      32:['mins','#disp','25:00','02:00'],
    }[index];
    const suffix = index===32 ? "Btn" : "";
    assert.equal(await read(face),initial);
    await fill(input,0);
    assert.ok(await el('#start'+suffix).isDisabled());
    await fill(input,index===27?10:2);
    assert.equal(await read(face),edited);
    await click('#start'+suffix);
    assert.ok(await el('#start'+suffix).isDisabled());
    await frame.waitForFunction(([s,v])=>document.querySelector(s).textContent!==v,[face,edited]);
    await click('#pause'+suffix);
    assert.equal(await read('#start'+suffix),'Resume');
    const stopped=await read(face);
    await wait(170);
    assert.equal(await read(face),stopped);
    await click('#start'+suffix);
    await click('#reset'+suffix);
    assert.equal(await read(face),edited);
    assert.ok(await el('#pause'+suffix).isDisabled());
    await click('.controls .buttons button:first-child >> nth=0');
    assert.equal(await read(face),initial);
    return 'Checked invalid duration, edited interval, elapsed time, pause, resume and reset';
  }
  if (index===20) {
    await fill("bill-amount",120); await fill("num-ppl",3);
    await click("#calculate");
    assert.equal(await read("#result"),"$46.00");
    assert.match(await read(".visual"),/\$6\.00/);
    await fill("num-ppl",0); assert.equal(await read("#result"),"—");
    await click("#reset"); assert.equal(await read("#result"),"$0.00");
    return 'Confirmed a three-person bill with 15% tip and rejected zero people';
  }
  if (index===21) {
    await fill("goal",2); await click("#add"); await click("#add");
    assert.equal(await read("#glasses"),"2 glasses");
    assert.equal(await read(".status"),"Goal reached");
    await click("#undo"); assert.equal(await read("#glasses"),"1 glass");
    await click("#reset"); assert.ok(await el("#undo").isDisabled());
    return 'Reached the water goal, undid a glass and reset';
  }
  if (index===22) {
    const entry=async(name,amount,key)=>{
      await fill("description",name); await fill("amount",amount); await click(key);
    };
    await entry("First payment",100,"#addIncome");
    await entry("Coffee beans",8.53,"#addExpense");
    assert.equal(await read("#total"),"$91.47");
    await el("#ledger .remove").first().click();
    assert.equal(await read("#total"),"$100.00");
    await click("#ledger .remove"); assert.equal(await read("#total"),"$0.00");
    return 'Subtracted a multiword expense from income, then removed both entries';
  }
  if (index===24 || index===26) {
    const base=index===24?5:3;
    const first=index===24?'#passport':'#water';
    await el(first).check();
    assert.equal(await read('#count'),'1 / '+base);
    await fill("newTask","Pack lunch");
    await el("#newTask").press("Enter");
    await el("#custom-1").check();
    assert.equal(await read('#count'),'2 / '+(base+1));
    await click("#copy");
    assert.match(await el("textarea").inputValue(),/\[x\] Pack lunch/);
    await el("button[aria-label='Remove Pack lunch']").click();
    await click("#reset"); assert.equal(await read("#count"),"0 / "+base);
    return 'Checked original and custom tasks, verified text export, removed task and reset';
  }
  if (index===25) {
    await fill('totalPrice',16); await fill('packageWeight',0);
    assert.equal(await read('#result'),'—');
    await fill('packageWeight',2); await click('#calculate');
    assert.equal(await read('#result'),'$8.00');
    assert.match(await read('.visual'),/\$0\.50/);
    await click('#reset');
    return 'Rejected zero weight and verified price per pound and ounce';
  }
  if (index===28) {
    assert.equal(await read('#result'),'33.33%');
    await fill('income',5000); await fill('goal',1250); await click('#calculate');
    assert.equal(await read('#result'),'25.00%');
    assert.match(await read('.visual'),/\$3,750\.00/);
    await fill('goal',5100); assert.match(await read('.visual'),/exceeds/);
    await click('#reset');
    return 'Checked initial savings share, changed monthly income and flagged an over-budget goal';
  }
  if (index===56) {
    const tiles=el(".tile");
    assert.equal(await tiles.count(),16);
    await tiles.nth(0).press("Enter");
    const symbol=await tiles.nth(0).innerText();
    assert.notEqual(symbol,"?");
    await tiles.nth(1).click();
    const same=(await tiles.nth(1).innerText())===symbol;
    await frame.waitForFunction(()=>!document.querySelector('[data-face="up"]'));
    assert.equal(await read('#sc'),'Pairs '+(same?1:0)+' / 8 · Moves 1');
    await click('#st');
    assert.equal(await el('[data-face="down"]').count(),16);
    assert.equal(await read('#sc'),'Pairs 0 / 8 · Moves 0');
    return 'Flipped two cards, validated the pair result, then shuffled a fresh board';
  }
  const ensure = async state => {
    if(await el('canvas').getAttribute('data-state')!==state)await click('#st');
    await is('canvas',state);
  };
  const sample=()=>el('canvas').evaluate(canvas=>{
    const ctx=canvas.getContext('2d');
    const pixels=ctx.getImageData(0,0,canvas.width,canvas.height).data;
    let code=0;
    for(let offset=0;offset<pixels.length;offset+=92)code=(Math.imul(code,31)+pixels[offset])|0;
    return code;
  });
  if(index===30) {
    await click("#reset");
    await el("canvas").click();
    assert.equal(await read("#sc"),"Bodies 4 / 10");
    await click("#add"); assert.equal(await read("#sc"),"Bodies 5 / 10");
    const before=await sample();
    await ensure("running"); await wait(430); await ensure("paused");
    assert.notEqual(await sample(),before);
    await click("#clear"); assert.equal(await read("#sc"),"Bodies 0 / 10");
    await click("#reset"); assert.equal(await read("#sc"),"Bodies 3 / 10");
    return 'Added bodies at the center and by button, observed orbital motion, then cleared and reset';
  }
  if (index===31) {
    await click('#reset');
    const sunrise=await sample();
    await click('#light');
    assert.notEqual(await sample(),sunrise);
    await el('#speed').press('ArrowRight');
    assert.equal(await el('#speed').inputValue(),'1.25');
    await ensure('running');
    await frame.waitForFunction(()=>document.querySelector('#sc').textContent!=='Distance 0 m');
    await ensure('paused');
    await click('#light'); await click('#reset');
    assert.equal(await read('#sc'),'Distance 0 m');
    return 'Switched the landscape, changed cycling pace and confirmed distance and pause';
  }
  if ([29,54,55].includes(index)) {
    const before=await sample();
    await ensure('running');
    await frame.waitForFunction(()=>/^Score [1-9]/.test(document.querySelector('#sc').textContent));
    await ensure('paused');
    assert.notEqual(await sample(),before);
    if(index===54) {
      await click('#u'); await is('canvas','running');
      await wait(170);
    }
    await click('#reset'); await is('canvas','ready');
    assert.match(await read("#sc"),/^Score 0 /);
    return ({29:"Collected a falling light",54:"Ate fruit and turned with the directional pad",55:"Broke a brick"})[index]+", verified points, paused and reset";
  }
  throw new Error('Missing essentials test '+id);
};
