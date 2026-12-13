// Run in the AWS desktop browser check after /os opens and before any other modal.
module.exports = async function checkVaultMedia(page, shot) {
  const assert = require("node:assert/strict");
  const src = "/api/fwsp_os/vault/media/vault_s3_movies_videos_helm_nebula_8k_proof_mp4_1155c7f2";
  const movie = "/static/guide/nebula.webm";
  const mp4 = "/static/guide/nebula-8k.mp4";
  const name = "helm_nebula_8k_proof.mp4";
  const originalSize = page.viewportSize();
  const stage = page.locator("#mediaStage");
  const video = stage.locator("video");
  const requests = [];
  const onRequest = request => {
    const path = new URL(request.url()).pathname;
    if ([src,movie,mp4].includes(path)) requests.push({path,range:request.headers().range || ""});
  };
  const preview = async () => {
    await page.locator("#osVaultPill").click();
    await page.getByRole("button",{name:"Preview " + name,exact:true}).click({timeout:30000});
  };
  const back = async () => {
    await page.locator("#hudDissolve").click();
    await stage.waitFor({state:"hidden"});
  };
  page.on("request", onRequest);
  try {
    await page.setViewportSize({width:1280,height:800});
    await preview();
    await stage.locator(".media-demo").waitFor({timeout:22000});
    assert.equal(await video.count(),0,"No broken 0:00 player on test data");
    assert.deepEqual(requests,[{path:src,range:"bytes=0-127"}],"No demo or whole file prefetched");
    assert.equal(await stage.locator(".vault-download").getAttribute("href"),src);
    assert.match(await stage.locator(".vault-download").innerText(),/test data/i);
    assert.equal(await stage.locator(".media-8k").getAttribute("href"),mp4);
    await shot(page,"vault-proof");
    await page.setViewportSize({width:390,height:844});
    const overflow = await stage.evaluate(n => n.scrollWidth > n.clientWidth + 1);
    assert.ok(!overflow,"Narrow preview fits");
    await shot(page,"vault-proof-phone");
    await page.setViewportSize({width:1280,height:800});
    await stage.locator(".media-demo").click();
    await page.waitForFunction(() => {
      const v = document.querySelector("#mediaStage video");
      return v && v.videoWidth > 0 && v.videoHeight > 0 && v.currentTime > 0 && !v.error;
    },null,{timeout:25000});
    const info = await video.evaluate(v => [new URL(v.currentSrc).pathname,v.videoWidth,v.videoHeight,v.duration]);
    assert.equal(info[0],movie);
    assert.ok(info[3]>0 && Number.isFinite(info[3]));
    assert.equal(await stage.locator(".vault-download").getAttribute("href"),src);
    await shot(page,"vault-nebula");
    console.log("OK live proof bytes identified, original retained and separate demo plays",info);
    await back();

    // Same identifier and filename, now backed by a playable video via browser
    // interception. A filename-only test would incorrectly reject it.
    const match = "**" + src;
    const sample = require('node:fs').readFileSync('guide/nebula.webm');
    const redirect = route => {
      const [,from,to] = /^bytes=(\d+)-(\d*)$/.exec(route.request().headers().range || '') || [];
      const end = Math.min(Number(to || sample.length - 1),sample.length - 1);
      return route.fulfill({
        status:from ? 206 : 200,contentType:'video/webm',
        headers:{'accept-ranges':'bytes',...(from ? {'content-range':`bytes ${from}-${end}/${sample.length}`} : {})},
        body:sample.subarray(Number(from || 0),end + 1)
      });
    };
    await page.route(match,redirect);
    try {
      await preview();
      await video.waitFor({state:"visible",timeout:22000});
      assert.equal(await stage.locator(".media-demo").count(),0);
      assert.ok(await video.evaluate(v=>v.videoWidth>0 && !v.error));
      console.log("OK simulated same-name Vault media with real video bytes reaches native player");
      await back();
    } finally {
      await page.unroute(match,redirect);
    }
  } finally {
    page.off("request",onRequest);
    if (originalSize) await page.setViewportSize(originalSize);
  }
};
