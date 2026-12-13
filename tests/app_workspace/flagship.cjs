module.exports=async({page,frame,index,assert,wait})=>{
 const el=sel=>page.locator(sel).first(), field=el('#v5eBody textarea');
 const put=async (target,text)=>{await target.fill(text);assert.equal(await target.inputValue(),text)};
 const text='Plan a five minute reading break.';
 if(index<2){
   await el('.roster section').waitFor({timeout:13000});
   assert.equal(await page.locator('.roster p').count(),10);
   await put(field,'<p>Welcome to HELM</p>');
   await page.getByRole('button',{name:'Use sample',exact:true}).click();
   assert.ok((await field.inputValue()).includes('Hello, HELM'));
   return 'Loaded both specialist rosters, edited the HTML draft and restored the example. No scan or repair submitted.';
 }
 if(index===2){
   await put(field,text);
   await el('#v5eBody .primary').click();
   await el('#v5eBody details:not([hidden])').waitFor({state:'attached',timeout:35000});
   assert.ok((await el('#v5eBody details pre').textContent()).length>10);
   return 'Requested a reading-break plan and checked the returned planning details. No actions executed.';
 }
 if(index===18){
   const canvas=frame.locator('#helmFpsRoot > canvas');
   await canvas.waitFor();
   const pixels=()=>canvas.evaluate(c=>{ const ctx=c.getContext("webgl2")||c.getContext("webgl");if(!ctx||ctx.isContextLost())return 0;
     const a=new Uint8Array(128*128*4);ctx.readPixels(Math.floor(c.width/2)-64,Math.floor(c.height/2)-64,128,128,ctx.RGBA,ctx.UNSIGNED_BYTE,a);
     return new Set(a).size
   });
   await frame.locator('.enter').click();
   await page.keyboard.down('ArrowRight');await wait(540);await page.keyboard.up('ArrowRight');
   assert.ok((await pixels())>6,'3D scene did not render');
   await frame.locator('.flight-toggle').click();
   await frame.locator('.enter').waitFor();
   await frame.locator('.enter').click();
   assert.ok(await frame.locator('.flight-toggle').isVisible());
   return 'Checked rendered 3D pixels, entered the station, turned the view, paused and resumed.';
 }
 if(index===57||index===60){
   await frame.locator('#tabCodeBtn').click();
   await put(frame.locator('#codePasteArea'),'<p>Hello</p>');
   await frame.locator('#tabRepoBtn').click();await frame.locator('#repoInput').waitFor();
   await frame.locator('#tabVaultBtn').click();await frame.locator('#paneVault').waitFor();
   await frame.locator('.titem').first().waitFor({timeout:16000});
   await frame.locator('#tabCodeBtn').click();assert.equal(await frame.locator('#codePasteArea').inputValue(),'<p>Hello</p>');
   return 'Loaded the Vault target list and changed tabs. Confirmed draft retention without scanning or changing an app.';
 }
 if(index===58){await put(field,text);await page.getByRole('button',{name:'Desktop simulator'}).click();await el('#v5eBody canvas').waitFor();return 'Edited a task and switched to the desktop simulator. No remote commands executed.'}
 if(index===59){await put(el('#helmBrowserInput'),'https://example.org');return 'Opened the browser and checked address entry. No external navigation.'}
 if(index===64){await put(el('#ghRepoInput'),'example/sample');return 'Opened repository tools and verified the repository field. No import or analysis submitted.'}
 if(index===65){
   await page.locator('#galGrid canvas').nth(1).waitFor({timeout:24000});
   await el('#galModeSel').selectOption('listening');
   assert.equal(await el('#galModeSel').inputValue(),'listening');
   return 'Opened the orb previews and switched preview moods. The active orb was preserved.';
 }
 if(index===66){
   await put(el('#v5eBody input[type=search]'),'math');await el('#v5eBody input[type=search]').clear();
   const core=page.getByRole('button',{name:/^Core \(/});
   await core.click();assert.equal(await core.getAttribute('aria-pressed'),'true');
   return 'Filtered the specialist list by text and tier.';
 }
 if(index===67){await put(el('.vault-search'),'Focus Audio');await el('.vault-item').waitFor({timeout:35000});return 'Opened the shared Vault drawer and searched for Focus Audio.'}
 if(index>67){assert.ok((await el('#v5eBody').innerText()).length>5);await el('#v5eBody button').focus();return 'Opened the capsule information and checked keyboard focus. No routing changes.'}
 const canvas=el('#v5eBody canvas');
 await canvas.waitFor();
 if (index===63) assert.equal(await page.getByRole('button',{name:'Mac desktop',exact:true}).getAttribute('aria-pressed'),'true');
 if (index===61) assert.equal(await page.getByRole('button',{name:/Android Play/}).getAttribute('aria-pressed'),'true');
 const before=await canvas.evaluate(c=>c.toDataURL().length);
 await page.getByRole('button',{name:/Windows Server Desktop/}).click();
 await page.getByRole('button',{name:/Android Play/}).click();
 assert.ok(await canvas.evaluate(c=>c.toDataURL().length>1000));
 assert.ok(before>1000);return 'Opened the desktop simulation and switched the preview between operating systems. No remote connection.';
};
