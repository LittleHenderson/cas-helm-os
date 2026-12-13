const assert = require('node:assert/strict');

module.exports = async (page, shot) => {
  const app = page.frameLocator('#appFrame');
  const command = page.locator('#cmdInput');
  const vaultCard = page.locator('.helm-launch-card').filter({hasText:'FWSP LIVING VAULT'}).last();
  await command.fill('Open my FWSP vault');
  await command.press('Enter');
  await vaultCard.waitFor({state:'visible',timeout:140000});
  const open = async (asset, appSelector) => {
    await vaultCard.locator('.helm-launch-btn').first().click();
    const search = app.locator('#q');
    await search.waitFor({state:'visible',timeout:38000});
    await app.locator('.fbtn').filter({hasText:'Apps & 3D Games'}).first().click();
    const row = app.locator('[data-item-id="fwsp_builtin_app_'+asset+'"]');
    await row.click({timeout:12000});
    assert.equal(await row.getAttribute('aria-pressed'), 'true');
    const get = page.waitForResponse(r => new URL(r.url()).pathname === '/api/fwsp_os/spinup/'+asset, {timeout:35000});
    await app.getByRole('button',{name:'Open Live App ↗'}).click();
    const reply = await get;
    assert.equal(reply.status(),200);
    const payload = await reply.json();
    assert.equal(payload.receipt.asset_id,asset);
    assert.equal(payload.receipt.kind,'app');
    await app.locator(appSelector).waitFor({state:'visible',timeout:15000});
    assert.equal(await page.locator('#appFrame').getAttribute('sandbox'), 'allow-scripts');
    console.log('CHECK opened',asset,Buffer.byteLength(payload.html));
  };
  await open('os_music','#toneBtn');
  const tone = app.locator('#toneBtn');
  const initial = await tone.innerText();
  assert.match(initial,/Play Calm Focus Hum/i);
  await tone.click();
  await app.locator('#toneBtn').filter({hasNotText:initial}).waitFor({timeout:5000});
  console.log('CHECK music control',initial,'=>',await tone.innerText());
  assert.ok(await app.locator('audio').count());
  await shot(page,'music');
  await tone.click();
  assert.equal(await tone.innerText(),initial);
  await page.locator('#hudDissolve').click();

  await open('os_calculator','#go');
  const values = app.locator('input[type="number"],input[type="text"],input:not([type])');
  const before = await app.locator('body').innerText();
  if (await values.count() >= 2) {
    await values.nth(0).fill('317');
    await values.nth(1).fill('9');
  } else if (await values.count()) await values.first().fill('317');
  await app.locator('#go').click();
  const after = await app.locator('body').innerText();
  assert.ok(before !== after,'Calculator did not update its displayed result');
  console.log('CHECK calculator result updated');
  await shot(page,'calculator');
  await page.locator('#hudDissolve').click();
};
