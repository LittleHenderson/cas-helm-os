// Release browser check. Uses recorded UI images and the real browser media decoder.
module.exports = async (page,shot,wait,base,assert) => {
  await page.setViewportSize({width:1440,height:900});
  await page.goto(base+'/guide',{waitUntil:'domcontentloaded'});
  const el = sel => page.locator(sel);
  const click = sel => el(sel).click();
  const image = async name => {
    await page.waitForFunction(name => {
      const img = document.querySelector('#scene');
      return img.src.endsWith('/'+name+'.jpg') && img.complete && img.naturalWidth > 300;
    },name);
  };
  const fits = async () => assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth && document.querySelector('.player').getBoundingClientRect().right<=innerWidth));
  await image('home');
  await page.evaluate(()=>document.fonts.ready);
  await fits();
  assert.equal(await el('.open').getAttribute('href'),'/os');
  assert.equal(await el('#timeline button').count(),8);
  assert.equal(await el('.topics details').count(),18);
  await shot(page,'guide');
  await click('#run');
  await el('#pointer').waitFor();
  await image('chat');
  await click('#run');
  assert.equal(await el('#run span').innerText(),'Resume');
  await click('#zoom');
  await el('dialog[open] #large').waitFor();
  assert.match(await el('#large').getAttribute('src'),/chat\.jpg/);
  await page.keyboard.press('Escape');
  await el('.player').focus();
  await page.keyboard.press('ArrowRight');
  await image('voices');
  for(const name of ['shelf','stage','vault','plan','menu']){
    await click('#advance'); await image(name);
  }
  await click('#run');
  await page.getByText('Replay tour',{exact:true}).waitFor();
  await click('#run');
  await image('home');
  await click('#run');
  await page.keyboard.press('/');
  assert.ok(await el('#find').evaluate(t=>t===document.activeElement));
  await el('#find').fill('Open Live App');
  await click('#files details:visible summary');
  await click('[data-go="5"]');
  await image('vault');
  await el('#find').fill('abcdefzz');
  await el('#empty').waitFor();
  await click('#reset');
  assert.equal(await el('.topics details:visible').count(),18);
  await el('#topics').scrollIntoViewIfNeeded();
  await page.evaluate(()=>document.querySelector('#topics').scrollIntoView());
  await shot(page,'topics');
  await page.evaluate(()=>document.querySelector('#movie').scrollIntoView());
  await el('#movie video').evaluate(v=>v.play());
  await page.waitForFunction(()=>document.querySelector('#movie video').currentTime>.3);
  await shot(page,'support');
  await el('#movie video').evaluate(v=>v.pause());
  await page.emulateMedia({reducedMotion:'reduce'});
  for (const width of [320,768,1024,390]){
    await page.setViewportSize({width,height:844});
    await page.evaluate(()=>window.scrollTo(0,0));await fits();
  }
  await click('#timeline button:first-child');await image('home');
  await wait(580);await shot(page,'phone');
  await click('#back');await image('menu');
  await click('#zoom');
  await el('dialog[open] #large').waitFor();
  await fits();
  await click('#dismiss');
  await page.emulateMedia({reducedMotion:'no-preference'});
  await page.setViewportSize({width:1400,height:880});
  console.log('OK Guide eight steps, playback, enlarged images, keyboard, topic filters, video, phone and desktop widths');
};
