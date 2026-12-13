// Playwright integration checks. Mock every chat, health, activity and voice
// request used below so the checks cannot wake a worker or consume a live turn.
module.exports = async (page, shot, wait, base, assert) => {
  const ready = {ok:true, worker_ready:true, chat_ready:true, gpu_state:"ready", chat_verified:true};
  let status = ready, turn, talks = 0, hold, release;
  const health = "/api/fwsp_os/opt1_status";
  const pattern = /\/api\/(?:fwsp_os\/(?:opt1_status|live_talk|prewarm|speak|sleep_high_grade\/status)|studio\/cognitive_organs)(?:\?.*)?$/;
  const fixture = async route => {
    const path = new URL(route.request().url()).pathname;
    if (path === health) {
      const json = status;
      if (hold) await hold;
      return route.fulfill({json});
    }
    if (path.endsWith("/live_talk")) {
      talks++;
      return route.fulfill(turn);
    }
    if (path.endsWith("/cognitive_organs")) {
      return route.fulfill({json:{ok:true, source:"live_gpu", cjt_ctt:{}, valve_guards:{}}});
    }
    return route.fulfill({json:{ok:true}});
  };
  const indicator = page.locator("#connection");
  const expectStatus = async (state, label) => {
    await page.locator('#connection[data-state="' + state + '"] #connectionState')
      .filter({hasText:label}).waitFor({state:"attached", timeout:4000});
    assert.equal(await indicator.getAttribute("data-state"), state);
    assert.equal(await page.locator("#connectionState").textContent(), label);
  };
  const probe = async (result, state, label) => {
    status = result;
    await indicator.click();
    await expectStatus(state, label);
  };
  const send = async (message, json, http = 200) => {
    turn = {status:http, json};
    const input = page.locator("#cmdInput");
    await input.fill(message);
    await input.press("Enter");
    await page.locator(json.ok ? ".helm-turn" : ".failed").filter({hasText:json.reply_text || json.error}).last().waitFor();
  };
  await page.route(pattern, fixture);
  let muted = false;
  try {
    await page.setViewportSize({width:1400, height:880});
    await page.goto(base + "/os");
    // A different session's verified reply is only evidence of GPU readiness here.
    await expectStatus("ready", "GPU ready");
    const voice = page.locator("#osSpeechToggle");
    muted = await voice.getAttribute("data-enabled") === "true";
    if (muted) await voice.click();
    await probe({...ready, worker_ready:false}, "limited", "Check GPU");
    await probe({...ready, chat_ready:false}, "limited", "Check GPU");
    await probe({ok:true, gpu_state:"warming"}, "warming", "Loading");
    await probe({ok:true, gpu_state:"spend_cap_reached"}, "down", "Usage limit");
    await probe({ok:true, gpu_state:"offline"}, "down", "GPU offline");
    await page.locator("#osOrgansPill").click();
    await page.locator("#osOrgSource").filter({hasText:"LIVE GPU"}).waitFor();
    await page.locator("#closeOrgans").click();
    await expectStatus("down", "GPU offline");
    await probe(ready, "ready", "GPU ready");

    await send("Hello there", {ok:true, chat_ready:false, chat_verified:false, gpu_state:"disabled", reply_text:"Local fallback only."});
    await expectStatus("limited", "Chat off");
    await probe(ready, "limited", "Try chat");
    await send("Tell me a fact", {...ready, reply_text:"First verified response."});
    await expectStatus("live", "Chat live");

    // An older in-flight healthy probe must not overwrite a newer failed turn.
    hold = new Promise(resolve => { release = resolve; });
    const request = page.waitForRequest(base + health);
    await indicator.click();
    const pending = await request;
    await send("Another fact please", {ok:false, gpu_state:"chat_failed", error:"Chat did not finish."}, 502);
    await expectStatus("limited", "Chat failed");
    hold = null;
    release();
    await (await pending.response()).finished();
    await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
    await expectStatus("limited", "Chat failed");
    await probe(ready, "limited", "Try chat");
    await send("Try once more", {...ready, reply_text:"Recovered verified response."});
    await expectStatus("live", "Chat live");
    await probe(ready, "live", "Chat live");
    await page.evaluate(() => {
      window.originalNow = Date.now;
      Date.now = () => window.originalNow() + 91000;
    });
    await probe(ready, "ready", "GPU ready");
    assert.equal(talks, 4);
    console.log("OK GPU status and activity, fallback, failed chat, out-of-order probe, verified recovery, expiration");
  } finally {
    release?.();
    await page.evaluate(() => {
      if (window.originalNow) { Date.now = window.originalNow; delete window.originalNow; }
    });
    if (muted) await page.locator("#osSpeechToggle").click();
    await page.unroute(pattern, fixture);
  }
};
