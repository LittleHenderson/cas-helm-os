// Playwright integration checks. Use a fresh /os tab after the workspace has loaded.
// Network fixtures exercise interrupted builds without creating or saving an app.
module.exports = async function checkChat(page) {
  const assert = require("node:assert/strict");
  const input = page.locator("#cmdInput");
  let starts = 0, polls = 0, talks = 0;
  const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
  const handler = async route => {
    const request = route.request();
    const body = request.postDataJSON();
    const reply = json => route.fulfill({json});
    if (request.url().endsWith("/live_talk")) {
      talks++;
      return reply({ok:true, reply_text:"A short response."});
    }
    if (body.action === "start_chat_job") {
      starts++;
      if (starts === 1) return reply({ok:false,error:"Start could not be confirmed."});
      return reply({ok:true,job_id:"job_example"});
    }
    if (body.action === "poll_chat_job") {
      assert.equal(body.job_id,"job_example");
      polls++;
      if (polls === 1) return reply({ok:false,status:"not_found",reason:"Job expired."});
      if (polls === 2) return reply({ok:true,status:"running",stage:"Building…"});
      return reply({ok:true,status:"done",result:{ok:true,reply_text:"Ready.",os_action:{
        type:"render_live_app",title:"Sample",html:'<button id="sample">Sample</button>'
      }}});
    }
    return route.continue();
  };
  const pattern = "**/api/fwsp_os/{vault/action,live_talk}";
  const toggle = page.locator("#osSpeechToggle");
  const mute = await toggle.getAttribute("data-enabled")==="true";
  const request = async (text,selector) => {
    await input.fill(text);
    await input.press("Enter");
    await page.locator(selector).last().waitFor({timeout:20000});
  };
  await page.route(pattern,handler);
  try {
    if (mute) await toggle.click();
    await request("Build an app that tracks storage", ".failed:has-text('Start could not')");
    await request("Build a timer app", ".failed:has-text('Job expired')");
    assert.deepEqual([starts,polls,talks],[2,1,0]);
    await request("Create a calculator app", ".helm-launch-btn");
    assert.deepEqual([starts,polls,talks],[3,3,0]);
    await page.locator(".helm-launch-btn").last().click();
    await page.frameLocator("#appFrame").locator("#sample").waitFor();
    await page.locator("#hudDissolve").click();
    await request("Hi HELM", ".helm-turn:has-text('A short response.')");
    await sleep(3400);
    assert.ok(await page.locator("#txUnifiedGrid").isVisible());
    await page.locator("#newChat").click();
    assert.ok(await page.locator("#welcome").isVisible());
    await page.locator("#chatHistory button").first().click();
    assert.ok(await page.locator(".helm-turn:has-text('A short response.')").isVisible());
    assert.equal(await page.locator(".failed").count(),0);
    assert.equal(talks,1);
    console.log("OK single submission, expired job, async completion, sandbox execution, tab history");
  } finally {
    await page.unroute(pattern,handler);
    if (mute) await toggle.click();
  }
};
