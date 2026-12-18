// Behavioral probes for the original teacher references and the additional Vault calculator.
// Never edit app source. Use visible controls in the isolated stage.
module.exports=async({page,frame,id,assert,wait})=>{
  const at=s=>frame.locator(s).first(),read=async s=>(await at(s).innerText()).trim();
  const click=s=>at(s).click({timeout:6000});
  const changed=async(selector,start)=>frame.waitForFunction(([s,b])=>document.querySelector(s)?.textContent.trim()!==b,[selector,start],{timeout:12000});
  const input=async s=>{const before=await at(s).inputValue();await at(s).press('Home');if(before===await at(s).inputValue())await at(s).press('End');assert.notEqual(await at(s).inputValue(),before)};
  const pixels=s=>at(s).evaluate(c=>c.toDataURL().slice(-1800));
  if(id==='fwsp_opt1_beatforge_studio'){
    await input('#bpm');
    const start=await read('#stepReadout');
    await click('#playButton');await changed('#stepReadout',start);
    await click('#playButton');await wait(240);
    const stopped=await read('#stepReadout');await wait(440);assert.equal(await read('#stepReadout'),stopped);
    const beat=frame.getByRole('button',{name:'Kick step 1',exact:true});
    const initial=await beat.getAttribute('aria-pressed');
    await beat.click();assert.notEqual(await beat.getAttribute('aria-pressed'),initial);
    await beat.click();assert.equal(await beat.getAttribute('aria-pressed'),initial);
    return 'Tempo changed. Playback advanced and stopped. Kick step toggled twice. Sound quality ungraded.';
  }
  if(id==='fwsp_opt1_fractal_odyssey'){
    await frame.waitForFunction(()=>!document.querySelector('#engineStatus').textContent.includes('%'),null,{timeout:16000}).catch(()=>{});
    const factor=await read('#magReadout');
    await click('#zoomIn');await changed('#magReadout',factor);
    await frame.getByRole('button',{name:/Julia Set/i}).first().click();
    await frame.waitForFunction(()=>/julia/i.test(document.querySelector('#modeLabel').textContent));
    const html=await pixels('#fractal');await input('#iterations');await wait(1150);
    assert.notEqual(await pixels('#fractal'),html);
    return 'Magnification changed. Julia mode activated and the fractal image changed after adjusting detail.';
  }
  if(id==='fwsp_opt1_gravity_lab'){
    const t=await read('#elapsed');await changed('#elapsed',t);
    await click('#pauseBtn');await wait(150);
    const paused=await read('#elapsed');await wait(400);assert.equal(await read('#elapsed'),paused);
    const initial=await read('#census');
    await click('#addBody');
    if(await read('#census')===initial)await at('#universe').click({position:{x:185,y:215}});
    await changed('#census',initial);await click('#resetBtn');
    await frame.waitForFunction(v=>document.querySelector('#census').textContent.trim()===v,initial);
    return 'Clock advanced, pause held time, adding a body changed the count and reset restored it.';
  }
  if(id==='fwsp_opt1_creative_sketchpad'){
    const start=await read('#historyDepth');
    const rect=await at('#art').boundingBox();
    const x=rect.x+rect.width*.4,y=rect.y+rect.height*.4;
    await page.mouse.move(x,y);await page.mouse.down();await page.mouse.move(x+125,y+65,{steps:13});await page.mouse.up();
    await changed('#historyDepth',start);const drawn=await pixels('#art');
    await click('#undo');await wait(160);
    assert.notEqual(await pixels('#art'),drawn);
    await click('#redo');await wait(260);
    assert.equal(await pixels('#art'),drawn);
    return 'Drew a line and checked canvas image changes on undo and exact recovery on redo.';
  }
  if(id==='fwsp_opt1_celestial_orrery'){
    const jd=await read('#julian');await changed('#julian',jd);
    await click('#play');await wait(180);const stopped=await read('#julian');await wait(420);
    assert.equal(await read('#julian'),stopped);
    await frame.getByRole('button',{name:'Mars',exact:true}).first().click();
    assert.equal(await read('#focusName'),'Mars');
    const labels=await read('#labelsState');await click('#labels');await changed('#labelsState',labels);
    return 'Orbital time advanced then paused, focus moved to Mars and the labels switched.';
  }
  if(id==='vault_apps_3d_games_fixed_mortgage_rate_explorer_8e577be3'){
    const amount=await read('#loanVal');
    await input('#loanSlider');await changed('#loanVal',amount);await click('#calculateBtn');await wait(700);
    const number=async s=>Number((await read(s)).replace(/[^0-9.]/g,''));
    const p=await number('#loanVal'),r=await number('#rateVal')/1200,n=await number('#termVal')*12;
    const payment=await number('#monthlyPmt'),expected=r>0?p*r/(1-(1+r)**(-n)):p/n;
    assert.ok(p>0&&n>0&&payment>0&&Math.abs(payment-expected)<=0.5,'Displayed payment differs from independent calculation');
    await click('#resetBtn');assert.equal(await read('#loanVal'),amount);
    return 'Changed amount, compared payment with the fixed-rate formula at displayed precision and restored defaults.';
  }
  throw Error('No control for '+id);
};
