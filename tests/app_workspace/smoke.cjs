// In an AWS Chromium job with playwright-core and @sparticuz/chromium, run
// node tests/app_workspace/smoke.cjs https://<HELM-host> [shelf|vault]
// No calls, submissions of code, system changes, or saved Vault writes.
const pw=require('playwright-core');
const chromium=require('@sparticuz/chromium');
const assert=require('node:assert/strict');
const catalog=require('./catalog.json');
const references=[
  'fwsp:fwsp_opt1_beatforge_studio', 'fwsp:fwsp_opt1_fractal_odyssey',
  'fwsp:fwsp_opt1_gravity_lab', 'fwsp:fwsp_opt1_creative_sketchpad', 'fwsp:fwsp_opt1_celestial_orrery',
  'vault_app:vault_apps_3d_games_fixed_mortgage_rate_explorer_8e577be3',
];
const wait=ms=>new Promise(r=>setTimeout(r,ms));

async function exercise({page,frame,index,id}){
  if(index<0)return require('./references.cjs')({page,frame,index,id,assert,wait});
  const test = index>=3 && index<=17 ? 'studios' : index>=33 && index<=53 ? 'utilities'
    : (index>=19 && index<=32)||(index>=54 && index<=56) ? 'essentials' : 'flagship';
  return require('./'+test+'.cjs')({page,frame,index,id,assert,wait});
}
module.exports=exercise;

async function audit(browser,base){
  const page=await browser.newPage({viewport:{width:1400,height:880}});
  const get=async path=>{
    const r=await page.request.get(base+'/api/fwsp_os/'+path);
    assert.equal(r.status(),200);return r.json();
  };
  const {categories}=await get('neural_shelf');
  const {items:vault}=await get('vault/inventory?limit=200');
  const shelf=categories.flatMap(c=>c.items);
  const rows=catalog.map(k=>shelf.find(x=>x.id===k));
  assert.ok(rows.every(Boolean),'A catalog entry disappeared');
  for (const x of categories.find(c=>c.id==='apps_games').items) assert.ok(catalog.includes(x.id)||references.includes(x.id),'Add a control check for '+x.id);
  rows.push(...['github_explorer','orb_gallery','moe_108_browser','vault_explorer'].map(type=>shelf.find(x=>x.launch_type===type)));
  rows.push(...shelf.filter(x=>x.launch_type==='capsule_inspector'));
  rows.push(...shelf.filter(x=>references.includes(x.id)));
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  const el=selector=>page.locator(selector).first();
  const click=selector=>el(selector).click();
  const key=(r,i)=>i===18?'helm4b_scifi_station_fps_playable':r.launch_type==='lantern_studio'?'os_lantern':r.asset_id||r.item_id||r.id;
  const apps=vault.filter(v=>['html_app','studio_app','app','game','3d_game'].includes(v.kind));
  for(const v of apps)assert.ok(rows.some((r,i)=>key(r,i)===(v.fwsp_catalog_asset_id||v.item_id)),'Uncovered Vault build '+v.item_id);
  await page.goto(base+'/os',{waitUntil:'domcontentloaded'});
  for(const route of process.argv[3]?[process.argv[3]]:['shelf','vault']){
    assert.ok(['shelf','vault'].includes(route));
    for(const [position,row] of rows.entries()){
      const index=references.includes(row.id)?-1:position;
      const id=key(row,index),entry=apps.find(v=>(v.fwsp_catalog_asset_id||v.item_id)===id);
      if(route==='vault'&&(!entry||index>=58))continue;
      if(route==='shelf'){
        await click('#osShelfPill');
        const selector=await page.evaluate(id=>'.shelf-card[data-item-id="'+CSS.escape(id)+'"] [data-shelf-action="open"]',row.id);
        await click(selector);
      }else{
        await click('#osVaultPill');
        await page.getByRole('button',{name:'Full vault',exact:true}).click();
        const vaultFrame=page.frameLocator('#appFrame');
        await vaultFrame.locator('.fbtn').filter({hasText:'Apps & 3D Games'}).first().click();
        assert.match(entry.item_id,/^[\w-]+$/);
        await vaultFrame.locator('[data-item-id="'+entry.item_id+'"]').click();
        await vaultFrame.getByRole('button',{name:'Open Live App ↗'}).click();
      }
      let frame=null;
      if(index>=3&&index<=57||index===60||index<0){
        await page.waitForFunction(id=>window.__helmLastFwspBypassProof?.app_id===id &&
          document.getElementById('stageShell')?.dataset.sandboxState==='ready',id);
        frame=await (await el('#appFrame').elementHandle()).contentFrame();
        if(index>=0)await frame.waitForFunction(id=>document.readyState==='complete'&&document.documentElement.dataset.helmApp===id,id);
        else if(row.render_raw_fwsp_verified)await page.waitForFunction(()=>window.__helmLastFwspBypassProof.sha256_match===true);
        assert.equal(await el('#appFrame').getAttribute('sandbox'),'allow-scripts');
      }else await el(index===65?'#btnCloseGal':'#v5eModal.open').waitFor();
      for(const [width,height] of [[390,844],[1400,880]]){
        await page.setViewportSize({width,height});await wait(280);
        assert.ok(await (frame||page).evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),'overflowing '+id);
      }
      console.log(route,id,await exercise({page,frame,index,id}));
      assert.deepEqual(errors,[]);
      await click(frame?'#hudDissolve':index===65?'#btnCloseGal':'#v5eClose');
    }
  }
}
if(require.main===module){
  (async()=>{
    const base=new URL(process.argv[2]).origin;
    const b=await pw.chromium.launch({args:chromium.args.filter(s=>s!=='--single-process'),executablePath:await chromium.executablePath(),headless:true});
    try{await audit(b,base)}finally{await b.close()}
  })().catch(err=>{console.error(err);process.exitCode=1});
}
