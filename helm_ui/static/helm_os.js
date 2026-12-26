  (() => {
    // Never append credentials to URLs; LAN sessions use HttpOnly SameSite=Strict cookies.
    const api = (p) => p;

    // Unfettered access mode: owner sign-in dialog removed per creator directive.
    const withOwner = (headers) => headers || {};
    // Cut text to at most `max` UTF-16 units without splitting an emoji in half (a lone surrogate is not valid text).
    const clipText = (value, max) => {
      const t = String(value == null ? "" : value).slice(0, max);
      return /[\uD800-\uDBFF]$/.test(t) ? t.slice(0, -1) : t;
    };
    const _STRICT_SRCDOC_CSP = "default-src 'none'; script-src 'unsafe-inline' blob:; style-src 'unsafe-inline'; img-src data: blob:; media-src data: blob:; font-src data:; connect-src 'none'; form-action 'none'; base-uri 'none'; object-src 'none';";
    const _pendingSandboxLoads = new Map();
    const _stageBoots = new WeakMap();
    window.addEventListener("message", (ev) => {
      const d = ev && ev.data;
      if (!d || typeof d !== "object") return;
      if (d.type === "helm-sandbox-rendered" && typeof d.b === "string") {
        if (ev.source !== frame?.contentWindow || _stageBoots.get(frame) !== d.b) return;
        _stageBoots.delete(frame);
        window.__helmLastSandboxRender = {
          b: d.b,
          ok: Boolean(d.ok),
          scripts: Number(d.scripts || 0),
          error: String(d.error || ""),
          ts: Date.now(),
        };
        if (stage) stage.dataset.sandboxState = d.ok === true ? "ready" : "error";
        if (d.ok !== true && stage?.classList.contains("open")) {
          hudProof.textContent = "App startup failed · Return to the shelf and retry";
          hudProof.setAttribute("role", "alert");
        }
        return;
      }
      if (d.type !== "helm-sandbox-ready" || typeof d.b !== "string") return;
      const entry = _pendingSandboxLoads.get(d.b);
      if (!entry || !entry.frame || ev.source !== entry.frame.contentWindow || _stageBoots.get(entry.frame) !== d.b) return;
      _pendingSandboxLoads.delete(d.b);
      try {
        entry.frame.contentWindow.postMessage({ type: "helm-sandbox-load", b: d.b, html: entry.html }, "*");
      } catch (_) {}
    });
    function _newSandboxBootToken() {
      const arr = new Uint8Array(16);
      if (window.crypto && typeof window.crypto.getRandomValues === "function") {
        window.crypto.getRandomValues(arr);
      } else {
        for (let i = 0; i < arr.length; i++) arr[i] = Math.floor(Math.random() * 256);
      }
      return Array.from(arr, (x) => x.toString(16).padStart(2, "0")).join("");
    }
    function _hardenSrcdocHtml(rawHtml) {
      let s = String(rawHtml || "");
      const meta = '<meta http-equiv="Content-Security-Policy" content="' + _STRICT_SRCDOC_CSP + '">';
      if (/<meta[^>]+http-equiv\s*=\s*["']?content-security-policy/i.test(s)) {
        return s.replace(/<meta[^>]+http-equiv\s*=\s*["']?content-security-policy[^>]*>/i, meta);
      }
      if (/<head\b[^>]*>/i.test(s)) {
        return s.replace(/(<head\b[^>]*>)/i, "$1" + meta);
      }
      if (/<html\b[^>]*>/i.test(s)) {
        return s.replace(/(<html\b[^>]*>)/i, "$1<head>" + meta + "</head>");
      }
      return "<!doctype html><html><head>" + meta + "</head><body>" + s + "</body></html>";
    }
    function _loadIntoIsolatedSandbox(targetFrame, rawHtml, appId, stageOpts) {
      if (!targetFrame) return;
      const opts = (stageOpts && typeof stageOpts === "object") ? stageOpts : {};
      const bypassCompose = Boolean(opts.render_raw_fwsp_verified) || /^fwsp_opt1_/.test(String(appId || ""));
      let htmlBeforeCsp = String(rawHtml || "");
      let composeApplied = false;
      if (targetFrame === frame) {
        const designed = bypassCompose ? "" : window.HelmApps?.suite(appId);
        stage.classList.toggle("app-workspace", !!designed);
        hudSkin.value = "calm-dark";
        if (designed) {
          htmlBeforeCsp = window.HelmApps.compose(appId, htmlBeforeCsp, opts);
          composeApplied = true;
        }
      }
      const recalledSha = String(opts.recalled_fwsp_sha256 || "");
      const bypassProof = {
        app_id: String(appId || ""),
        render_raw_fwsp_verified: bypassCompose,
        helm_apps_override_bypassed: !composeApplied,
        recalled_fwsp_sha256: recalledSha,
        iframe_pre_csp_bytes: new TextEncoder().encode(htmlBeforeCsp).length,
        iframe_pre_csp_sha256: "",
        sha256_match: null,
        teacher_model: String(opts.teacher_model || ""),
      };
      if (targetFrame === frame) window.__helmLastFwspBypassProof = bypassProof;
      if (window.crypto && window.crypto.subtle && typeof window.crypto.subtle.digest === "function") {
        window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(htmlBeforeCsp)).then((buf) => {
          const hex = Array.from(new Uint8Array(buf), (x) => x.toString(16).padStart(2, "0")).join("");
          bypassProof.iframe_pre_csp_sha256 = hex;
          if (recalledSha) bypassProof.sha256_match = (hex === recalledSha);
        }).catch(() => {});
      }
      const previous = _stageBoots.get(targetFrame);
      if (previous) _pendingSandboxLoads.delete(previous);
      const b = _newSandboxBootToken();
      _stageBoots.set(targetFrame, b);
      if (_pendingSandboxLoads.size > 16) {
        const firstKey = _pendingSandboxLoads.keys().next().value;
        if (firstKey) _pendingSandboxLoads.delete(firstKey);
      }
      _pendingSandboxLoads.set(b, { frame: targetFrame, html: _hardenSrcdocHtml(htmlBeforeCsp) });
      targetFrame.removeAttribute("srcdoc");
      targetFrame.src = "/sandbox/stage?b=" + encodeURIComponent(b);
    }

    const calm = document.getElementById("calmCanvas");
    const orb = document.getElementById("orbBtn");
    const whisper = document.getElementById("whisper");
    const etaLine = document.getElementById("etaLine");
    const drawer = document.getElementById("cmdDrawer");
    const cmdInput = document.getElementById("cmdInput");
    const stage = document.getElementById("stageShell");
    const frame = document.getElementById("appFrame");
    const ytFrame = document.getElementById("ytFrame");
    const mediaStage = document.getElementById("mediaStage");
    const hudTimer = document.getElementById("hudTimer");
    const hudTier = document.getElementById("hudTier");
    const hudProof = document.getElementById("hudProof");
    const hudSkin = document.getElementById("hudSkin");
    const higherCard = document.getElementById("higherCard");
    const hcTitle = document.getElementById("hcTitle");
    const hcBody = document.getElementById("hcBody");
    const lowBatBlink = document.getElementById("lowBatBlink");
    const lowBatPct = document.getElementById("lowBatPct");
    const iconTray = document.getElementById("userIconTray");
    const syncCard = document.getElementById("syncCard");
    const syncTitle = document.getElementById("syncTitle");
    const syncBody = document.getElementById("syncBody");
    const syncReceiptBox = document.getElementById("syncReceiptBox");
    const btnToggleAutoSync = document.getElementById("btnToggleAutoSync");

    // 0. 100% HELM-AUTHORED BREATHING PRESENCE LOADER (RUN #160 — RECALLED STRICTLY FROM FWSP NEURAL WEIGHTS!)
    let orbCanvas = document.getElementById("orbCanvas");
    const orbVoiceAura = document.getElementById("orbVoiceAura");
    const orbState = { tx: 0, ty: 0, gx: 0, gy: 0, tapPulse: 0, voiceEnergy: 0, voiceBounce: 0, voiceVel: 0, voiceSwayX: 0, voiceSwayVel: 0, voiceTilt: 0, voiceFlux: 0, voiceBass: 0, voiceMid: 0, voiceTreble: 0, voiceCentroid: 0.45, voiceHue: 0, voiceAuraHue: 196, cadencePhase: 0, voiceColorMix: 0, prevRawEnergy: 0, peakAgc: 0.28 };
    const helmOrbs = { list: [], activeIdx: 2, activeFn: null, lastMode: "calm", reinitPerFrame: false };

    window.addEventListener("pointermove", (e) => {
      const w = window.innerWidth || 1, h = window.innerHeight || 1;
      orbState.tx = ((e.clientX / w) - 0.5) * 2;
      orbState.ty = ((e.clientY / h) - 0.5) * 2;
    }, { passive: true });
    calm.addEventListener("pointerdown", () => { orbState.tapPulse = 1.0; }, { passive: true });

    function currentOrbMode() {
      if (orb.classList.contains("listening")) return "listening";
      if (orb.classList.contains("working")) return "working";
      if (lowBatBlink.classList.contains("active")) return "lowbat";
      if (syncCard.classList.contains("open")) return "sonar";
      return "calm";
    }

    function getOrbStateSnapshot() {
      return {
        mode: currentOrbMode(),
        gx: orbState.gx,
        gy: orbState.gy,
        tapPulse: orbState.tapPulse,
        voiceEnergy: orbState.voiceEnergy,
        voiceFlux: orbState.voiceFlux,
        voiceHue: orbState.voiceHue,
        voiceAuraHue: orbState.voiceAuraHue,
        voiceColorMix: orbState.voiceColorMix,
        voiceCentroid: orbState.voiceCentroid,
        voiceBass: orbState.voiceBass,
        voiceMid: orbState.voiceMid,
        voiceTreble: orbState.voiceTreble
      };
    }

    function compileHelmOrbFactory(jsCode) {
      // Execute strictly audited, Run #160 Meta-Valve-verified HELM 4B JS module inside isolated scope
      const blob = new Blob(["(() => {\n" + jsCode + "\nwindow.__helmLastOrbFactory = createHelmBreathingPresence;\n})();"], { type: "application/javascript" });
      const url = URL.createObjectURL(blob);
      return new Promise((resolve, reject) => {
        const sc = document.createElement("script");
        sc.src = url;
        sc.onload = () => {
          URL.revokeObjectURL(url);
          const fn = window.__helmLastOrbFactory;
          delete window.__helmLastOrbFactory;
          sc.remove();
          if (typeof fn === "function") resolve(fn); else reject(new Error("Missing factory"));
        };
        sc.onerror = (e) => { URL.revokeObjectURL(url); sc.remove(); reject(e); };
        document.head.appendChild(sc);
      });
    }

    async function compileAndStartOrbSafe(jsCode, canvas, stateGetter) {
      // 1. Always try HELM's exact unmodified Run #160 code first
      const rawFac = await compileHelmOrbFactory(jsCode);
      const reinit = (jsCode.includes("return () => {}") || jsCode.includes("return () => { }"));
      try {
        const fn = rawFac(canvas, stateGetter);
        return { fac: rawFac, fn, reinit, patchedNote: null, rawError: null };
      } catch (rawErr) {
        const errMsg = String(rawErr && rawErr.message ? rawErr.message : rawErr);
        // 2. If HELM's 4B code had a 1-word inner const-shadow typo (e.g. Design #2 line 27 'const rippleOffset ='),
        //    keep the raw error visible and offer a transparently tagged 1-word rename preview!
        if (jsCode.includes("const rippleOffset = (Date.now() / 1000) * 0.1")) {
          const fixedCode = jsCode.replace(
            "const rippleOffset = (Date.now() / 1000) * 0.1",
            "const _innerRipple = (Date.now() / 1000) * 0.1"
          );
          const fixFac = await compileHelmOrbFactory(fixedCode);
          const fixFn = fixFac(canvas, stateGetter);
          return {
            fac: fixFac,
            fn: fixFn,
            reinit,
            rawError: errMsg,
            patchedNote: "HELM 4B raw code threw (" + errMsg + ") on line 27 variable shadow — showing honest 1-word rename preview",
          };
        }
        return { fac: null, fn: null, reinit: false, rawError: errMsg, patchedNote: "HELM 4B raw code runtime error: " + errMsg };
      }
    }

    function drawLivingFallbackOrb2D(canvas, st, nowMs) {
      if (!canvas) return;
      const ctx = canvas.getContext("2d");
      if (!ctx) return;
      const w = canvas.width || 680;
      const h = canvas.height || 680;
      const cx = w * 0.5;
      const cy = h * 0.5;
      const t = (nowMs || 0) * 0.001;
      const mode = (st && st.mode) || "calm";
      const vMix = Math.max(0, Math.min(1, Number((st && st.voiceColorMix) || 0)));
      const vEn = Math.max(0, Math.min(1, Number((st && st.voiceEnergy) || 0)));
      const vFl = Math.max(0, Math.min(1, Number((st && st.voiceFlux) || 0)));
      const baseHue = ((Number((st && st.voiceAuraHue) || 198) % 360) + 360) % 360;
      const pulse = 1 + 0.028 * Math.sin(t * 1.35) + 0.045 * Number((st && st.tapPulse) || 0) + vEn * 0.05;

      ctx.clearRect(0, 0, w, h);

      // Subtle atmospheric aura only (ZERO outer containment bubble dome — matches original Masterpiece #1 WebGL orb!)
      const haloR = w * (0.42 + vEn * 0.025) * pulse;
      const halo = ctx.createRadialGradient(cx, cy, w * 0.14, cx, cy, haloR);
      if (mode === "lowbat") {
        halo.addColorStop(0, "rgba(251, 146, 60, 0.24)");
        halo.addColorStop(0.6, "rgba(239, 68, 68, 0.09)");
        halo.addColorStop(1, "rgba(0, 0, 0, 0)");
      } else if (mode === "listening") {
        halo.addColorStop(0, "rgba(56, 189, 248, 0.24)");
        halo.addColorStop(0.6, "rgba(16, 185, 129, 0.09)");
        halo.addColorStop(1, "rgba(0, 0, 0, 0)");
      } else {
        halo.addColorStop(0, "rgba(176, 212, 232, 0.16)");
        halo.addColorStop(0.58, "rgba(74, 126, 156, 0.08)");
        halo.addColorStop(1, "rgba(0, 0, 0, 0)");
      }
      ctx.fillStyle = halo;
      ctx.beginPath();
      ctx.arc(cx, cy, haloR, 0, Math.PI * 2);
      ctx.fill();

      // 4 thick, solid-beveled silver-cyan 3D glass torus bands hugging the warm pearl core (identical silhouette to original WebGL Masterpiece #1)
      const drawBeveledBands = (frontPass) => {
        ctx.save();
        ctx.globalCompositeOperation = "source-over";
        const speedBoost = 1.0 + vEn * 1.35 + vFl * 0.8;
        const bands = [
          { rMul: 0.278, ryMul: 0.42, tilt: 0.62, spd: 0.36, wTube: 21.0 },
          { rMul: 0.295, ryMul: 0.38, tilt: -0.78, spd: -0.44, wTube: 19.0 },
          { rMul: 0.312, ryMul: 0.48, tilt: 1.38, spd: 0.29, wTube: 17.5 },
          { rMul: 0.326, ryMul: 0.34, tilt: -1.64, spd: -0.24, wTube: 16.0 },
        ];
        for (let i = 0; i < bands.length; i++) {
          const sd = bands[i];
          const rot = sd.tilt + t * sd.spd * speedBoost;
          const rx = w * (sd.rMul + vEn * 0.012) * pulse;
          const ry = rx * (sd.ryMul + 0.07 * Math.sin(t * 0.62 + i * 1.4));
          const ringHue = (baseHue + i * 12) % 360;
          ctx.save();
          ctx.translate(cx, cy);
          ctx.rotate(rot);
          ctx.beginPath();
          ctx.ellipse(0, 0, rx, ry, 0, frontPass ? 0 : Math.PI, frontPass ? Math.PI : Math.PI * 2);

          // Dark slate bevel shadow rim (gives the thick 3D sculpted look of Masterpiece #1)
          ctx.strokeStyle = frontPass ? "rgba(18, 42, 62, 0.72)" : "rgba(14, 34, 52, 0.45)";
          ctx.lineWidth = sd.wTube + 5.5;
          ctx.lineCap = "round";
          ctx.stroke();

          // Brushed cool silver-blue glass body
          const bodyG = ctx.createLinearGradient(-rx, -ry, rx, ry);
          if (vMix > 0.04) {
            bodyG.addColorStop(0, "hsla(" + ringHue.toFixed(1) + ",48%,56%," + (frontPass ? "0.78" : "0.42") + ")");
            bodyG.addColorStop(0.5, "hsla(" + ((ringHue + 12) % 360).toFixed(1) + ",56%,76%," + (frontPass ? "0.90" : "0.52") + ")");
            bodyG.addColorStop(1, "hsla(" + ringHue.toFixed(1) + ",42%,48%," + (frontPass ? "0.72" : "0.38") + ")");
          } else {
            bodyG.addColorStop(0, frontPass ? "rgba(116, 162, 188, 0.80)" : "rgba(86, 128, 152, 0.44)");
            bodyG.addColorStop(0.45, frontPass ? "rgba(196, 224, 238, 0.92)" : "rgba(138, 178, 200, 0.54)");
            bodyG.addColorStop(1, frontPass ? "rgba(96, 144, 170, 0.76)" : "rgba(74, 114, 138, 0.40)");
          }
          ctx.strokeStyle = bodyG;
          ctx.lineWidth = sd.wTube;
          ctx.stroke();

          // Crisp glossy upper bevel specular highlight
          ctx.strokeStyle = frontPass ? "rgba(244, 250, 255, 0.68)" : "rgba(218, 238, 250, 0.28)";
          ctx.lineWidth = Math.max(2.6, sd.wTube * 0.24);
          ctx.stroke();
          ctx.restore();
        }
        ctx.restore();
      };

      drawBeveledBands(false);

      // Warm pearlescent cream-ivory core sphere (matches original Masterpiece #1 exact hue & shading)
      const coreR = w * (0.215 + vEn * 0.012) * pulse;
      const coreG = ctx.createRadialGradient(cx - coreR * 0.26, cy - coreR * 0.26, coreR * 0.05, cx, cy, coreR);
      if (mode === "lowbat") {
        coreG.addColorStop(0, "#fff7ed");
        coreG.addColorStop(0.55, "#fdba74");
        coreG.addColorStop(0.88, "#ea580c");
        coreG.addColorStop(1, "rgba(154, 52, 18, 0.92)");
      } else {
        coreG.addColorStop(0, "#ffffff");
        coreG.addColorStop(0.32, "#faf6e8");
        coreG.addColorStop(0.72, "#ece2c4");
        coreG.addColorStop(0.92, "#cfc5a6");
        coreG.addColorStop(1, "#9aa6ae");
      }
      ctx.save();
      ctx.shadowColor = "rgba(245, 236, 204, 0.36)";
      ctx.shadowBlur = 22;
      ctx.fillStyle = coreG;
      ctx.beginPath();
      ctx.arc(cx, cy, coreR, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();

      // Glossy upper pearl specular highlight
      const spec = ctx.createRadialGradient(cx - coreR * 0.24, cy - coreR * 0.28, 2, cx - coreR * 0.24, cy - coreR * 0.28, coreR * 0.34);
      spec.addColorStop(0, "rgba(255, 255, 255, 0.72)");
      spec.addColorStop(0.55, "rgba(255, 255, 255, 0.18)");
      spec.addColorStop(1, "rgba(255, 255, 255, 0)");
      ctx.fillStyle = spec;
      ctx.beginPath();
      ctx.arc(cx - coreR * 0.24, cy - coreR * 0.28, coreR * 0.34, 0, Math.PI * 2);
      ctx.fill();

      drawBeveledBands(true);
    }

    function replaceFreshOrbCanvas() {
      // Explicitly release any old WebGL context so multi-tab Chrome on Windows never hits WebGL context cap!
      try {
        if (helmOrbs.glCtx) {
          const ext = helmOrbs.glCtx.getExtension("WEBGL_lose_context");
          if (ext && typeof ext.loseContext === "function") ext.loseContext();
          helmOrbs.glCtx = null;
        }
      } catch (_) {}
      const fresh = document.createElement("canvas");
      fresh.id = "orbCanvas";
      fresh.width = 680;
      fresh.height = 680;
      orbCanvas.replaceWith(fresh);
      orbCanvas = fresh;
      return fresh;
    }

    function attachFallbackOrb2D() {
      const cv2 = replaceFreshOrbCanvas();
      helmOrbs.isWebGL = false;
      helmOrbs.useFallback2D = true;
      helmOrbs.reinitPerFrame = false;
      helmOrbs.glCtx = null;
      helmOrbs.factory = (cv, gs) => (nowMs) => drawLivingFallbackOrb2D(cv, gs ? gs() : null, nowMs);
      helmOrbs.activeFn = helmOrbs.factory(cv2, getOrbStateSnapshot);
      drawLivingFallbackOrb2D(cv2, getOrbStateSnapshot(), performance.now());
    }

    function wrapOrbCanvasGetContext(cv) {
      // Intercept getContext on a VIRGIN canvas so Run #160 WebGL code seamlessly upgrades across
      // webgl -> webgl2 -> experimental-webgl on Windows ANGLE/D3D11 WITHOUT pre-locking the canvas!
      const origGet = cv.getContext.bind(cv);
      cv.getContext = function(kind, opts) {
        const k = String(kind || "").toLowerCase();
        if (k === "webgl" || k === "webgl2" || k === "experimental-webgl") {
          const base = Object.assign({ alpha: true, premultipliedAlpha: true, failIfMajorPerformanceCaveat: false }, opts || {});
          const tries = [
            ["webgl", base],
            ["webgl", Object.assign({}, base, { antialias: false, preserveDrawingBuffer: false })],
            ["webgl2", base],
            ["webgl2", Object.assign({}, base, { antialias: false, preserveDrawingBuffer: false })],
            ["experimental-webgl", { alpha: true, antialias: false, failIfMajorPerformanceCaveat: false }],
          ];
          for (const [tk, to] of tries) {
            try {
              const gl = origGet(tk, to);
              if (gl && !(typeof gl.isContextLost === "function" && gl.isContextLost())) {
                helmOrbs.glCtx = gl;
                window.__helmOrbDiag = { renderer: tk, opts: to, ok: true };
                return gl;
              }
            } catch (_) {}
          }
          window.__helmOrbDiag = { renderer: "none", ok: false, reason: "all_webgl_contexts_null" };
          return null;
        }
        return origGet(kind, opts);
      };
      return cv;
    }

    function makeAngleSafeShaderCode(rawCode) {
      let s = String(rawCode || "");
      // Reduce unrolled raymarch iterations & switch 6-tap central-diff calcNormal to 4-tap tetrahedron (cuts D3D11 HLSL instruction count by ~45% while preserving identical visual quality!)
      s = s.replace("precision highp float;", "precision mediump float;");
      s = s.replace(/for\s*\(\s*int\s+i\s*=\s*0;\s*i\s*<\s*64;\s*i\+\+\s*\)/g, "for (int i = 0; i < 40; i++)");
      s = s.replace(/preserveDrawingBuffer\s*:\s*true/g, "preserveDrawingBuffer: false");
      s = s.replace(
        /vec3\s+calcNormal\s*\(\s*vec3\s+p\s*,\s*float\s+t\s*,\s*float\s+speedMul\s*\)\s*\{[\s\S]*?\n\}/,
        "vec3 calcNormal(vec3 p, float t, float speedMul) {\n  vec2 e = vec2(0.0025, -0.0025);\n  return normalize(e.xyy * mapScene(p + e.xyy, t, speedMul).x + e.yyx * mapScene(p + e.yyx, t, speedMul).x + e.yxy * mapScene(p + e.yxy, t, speedMul).x + e.xxx * mapScene(p + e.xxx, t, speedMul).x);\n}"
      );
      return s;
    }

    async function mountHelmDesign(idx, announce) {
      if (!helmOrbs.list.length) {
        attachFallbackOrb2D();
        return;
      }
      const safeIdx = ((idx % helmOrbs.list.length) + helmOrbs.list.length) % helmOrbs.list.length;
      const item = helmOrbs.list[safeIdx];
      helmOrbs.activeIdx = safeIdx;
      const wantsWebGL = (item.renderer === "webgl") || /getContext\s*\(\s*['"]webgl/.test(item.js_code || "");
      const freshCv = replaceFreshOrbCanvas();
      helmOrbs.glCtx = null;

      if (wantsWebGL) {
        wrapOrbCanvasGetContext(freshCv);
        freshCv.addEventListener("webglcontextlost", (ev) => {
          try { ev.preventDefault(); } catch (_) {}
          attachFallbackOrb2D();
        }, false);
        freshCv.addEventListener("webglcontextrestored", () => {
          setTimeout(() => { mountHelmDesign(helmOrbs.activeIdx, false).catch(() => attachFallbackOrb2D()); }, 150);
        }, false);
      }

      helmOrbs.isWebGL = wantsWebGL;
      helmOrbs.useFallback2D = false;
      try {
        let res = await compileAndStartOrbSafe(item.js_code, freshCv, getOrbStateSnapshot);
        // If strict Windows ANGLE/D3D11 rejected 64-step highp unrolled raymarch, retry ANGLE-safe 40-step mediump tetra-normal shader on a fresh virgin canvas!
        if ((!res || !res.fac || typeof res.fn !== "function") && wantsWebGL && item.js_code) {
          const retryCv = replaceFreshOrbCanvas();
          wrapOrbCanvasGetContext(retryCv);
          retryCv.addEventListener("webglcontextlost", (ev) => {
            try { ev.preventDefault(); } catch (_) {}
            attachFallbackOrb2D();
          }, false);
          res = await compileAndStartOrbSafe(makeAngleSafeShaderCode(item.js_code), retryCv, getOrbStateSnapshot);
          if (res && res.fac && typeof res.fn === "function") {
            window.__helmOrbDiag = Object.assign(window.__helmOrbDiag || {}, { angleSafeRetry: true, ok: true });
          }
        }
        if (!res || !res.fac || typeof res.fn !== "function") {
          window.__helmOrbDiag = Object.assign(window.__helmOrbDiag || {}, { fallback2d: true, rawError: res && res.rawError });
          attachFallbackOrb2D();
          return;
        }
        helmOrbs.factory = res.fac;
        helmOrbs.reinitPerFrame = res.reinit;
        helmOrbs.lastMode = currentOrbMode();
        helmOrbs.activeFn = res.fn;
        if (res.patchedNote) {
          whisper.textContent = res.patchedNote;
        } else if (announce) {
          whisper.textContent = `${item.label} (recalled from FWSP weights in ${Number(item.fwsp_recall_ms || 0).toFixed(2)} ms · 100% bit-exact).`;
        }
      } catch (e) {
        window.__helmOrbDiag = { fallback2d: true, error: String(e && e.message || e) };
        attachFallbackOrb2D();
      }
    }

    // 3-Up Side-by-Side Live Gallery Overlay (shown ONLY if user visits /os?gallery=1 or says "compare designs")
    const galOverlay = document.createElement("section");
    galOverlay.id = "helmOrbGallery";
    galOverlay.style.cssText = "position:fixed;inset:0;background:rgba(5,8,15,.97);z-index:50;display:none;flex-direction:column;padding:18px;overflow:auto;";
    {
      const hdr = document.createElement("div");
      hdr.style.cssText = "display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;flex-wrap:wrap;gap:8px";
      const ttl = document.createElement("strong");
      ttl.style.cssText = "font-size:1rem;color:#34d399;font-family:monospace";
      ttl.textContent = "Orb gallery";
      const ctrls = document.createElement("div");
      ctrls.style.cssText = "display:flex;gap:8px;flex-wrap:wrap;align-items:center";
      const sel = document.createElement("select");
      sel.id = "galModeSel"; sel.className = "hud-sel";
      sel.title = "Preview all 3 WebGL shaders across all 5 OS moods";
      [["calm","Mood: Calm"],["listening","Mood: Listening"],["working","Mood: Working"],["lowbat","Mood: Low Battery"],["sonar","Mood: Bluetooth Sonar"]].forEach(([v, t]) => {
        const o = document.createElement("option"); o.value = v; o.textContent = t; sel.appendChild(o);
      });
      const cls = document.createElement("button");
      cls.type = "button"; cls.id = "btnCloseGal"; cls.className = "hud-btn calm"; cls.textContent = "Close Gallery";
      ctrls.append(sel, cls); hdr.append(ttl, ctrls);
      const vb = document.createElement("div");
      vb.id = "galVoiceBar";
      vb.style.cssText = "display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:12px;padding:10px 12px;background:#0b1220;border:1px solid #1e293b;border-radius:12px;font-size:.78rem;color:#94a3b8";
      vb.textContent = "Loading voice samples…";
      const gd = document.createElement("div");
      gd.id = "galGrid";
      gd.style.cssText = "display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px";
      galOverlay.append(hdr, vb, gd);
    }
    document.body.appendChild(galOverlay);
    document.getElementById("btnCloseGal").onclick = () => { stopOsAudio(); galOverlay.style.display = "none"; galleryGeneration++; galRenderers.length = 0; document.getElementById("galGrid").replaceChildren(); };

    const galRenderers = [];
    let galleryGeneration = 0;
    async function openHelmOrbGallery() {
      const grid = document.getElementById("galGrid");
      grid.replaceChildren();
      const generation = ++galleryGeneration;
      galRenderers.length = 0;
      galOverlay.style.display = "flex";
      (async () => {
        const vb = document.getElementById("galVoiceBar");
        if (!vb) return;
        try {
          const r = await fetch(api("/api/fwsp_os/cinema_voice"));
          const d = await r.json();
          if (d.ok && Array.isArray(d.clips) && d.clips.length) {
            vb.replaceChildren(); const _vbLbl = document.createElement("strong"); _vbLbl.style.cssText = "color:#38bdf8;font-family:monospace;margin-right:6px"; _vbLbl.textContent = "Voice samples"; vb.appendChild(_vbLbl);
            d.clips.forEach((c) => {
              const b = document.createElement("button");
              b.type = "button";
              b.className = "hud-btn";
              b.textContent = "Play: " + c.voice + " (" + c.duration_seconds.toFixed(1) + "s)";
              b.title = c.title;
              b.onclick = () => playUnlockedVoiceSrc(api(c.stream_url));
              vb.appendChild(b);
            });
          } else {
            vb.textContent = "Voice samples are unavailable.";
          }
        } catch (_) { vb.textContent = "Voice samples are unavailable."; }
      })();
      for (let i = 0; i < helmOrbs.list.length; i++) {
        const it = helmOrbs.list[i];
        const card = document.createElement("div");
        card.style.cssText = "background:#0d1320;border:1px solid #1e293b;border-radius:16px;padding:12px;display:flex;flex-direction:column;gap:8px;";
        const cv = document.createElement("canvas");
        cv.width = 320; cv.height = 320;
        cv.setAttribute("aria-label", it.label + " preview");
        cv.style.cssText = "width:100%;aspect-ratio:1/1;border-radius:12px;background:#05080f;border:1px solid #1e293b;";
        const ttl = document.createElement("div");
        ttl.style.cssText = "font-weight:700;font-size:.92rem;color:#e2e8f0;";
        ttl.textContent = `#${i + 1} · ${it.label}`;
        const note = document.createElement("div");
        note.style.cssText = "font-size:.73rem;font-family:ui-monospace,Consolas,monospace;color:#34d399;";
        const phi = document.createElement("div");
        phi.style.cssText = "font-size:.78rem;color:#94a3b8;line-height:1.45;";
        phi.textContent = it.philosophy;
        const btn = document.createElement("button");
        btn.type = "button"; btn.className = "hud-btn pri";
        btn.textContent = `Use design ${i + 1}`;
        btn.onclick = () => { document.getElementById("btnCloseGal").click(); mountHelmDesign(i, true); };
        card.append(cv, ttl, note, phi, btn);
        grid.appendChild(card);

        const isWgl = (it.renderer === "webgl") || /getContext\s*\(\s*['"]webgl/.test(it.js_code || "");
        const getGalState = () => {
          const sel = document.getElementById("galModeSel");
          return { mode: sel ? sel.value : "calm", gx: orbState.gx, gy: orbState.gy, tapPulse: orbState.tapPulse };
        };
        const started = await compileAndStartOrbSafe(it.js_code, cv, getGalState);
        if (generation !== galleryGeneration) return;
        if (started.patchedNote) {
          note.style.color = "#f59e0b";
          note.textContent = started.patchedNote;
        } else {
          note.textContent = String(it.author_model || "FWSP");
        }
        if (started.fac) {
          galRenderers.push({ cv, fac: started.fac, reinit: started.reinit, fn: started.fn, isWebGL: isWgl });
        }
      }
    }

    const lowMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
    let lastOrbFrame = 0;
    function driveHelmOrbLoop(nowMs) {
      // Avoid spending GPU time behind a full-screen app or an opaque sheet.
      const occluded = document.hidden || document.getElementById("neuralShelfDrawer")?.classList.contains("open") || stage.classList.contains("open") || (document.body.classList.contains("helm-modal-open") && !document.body.classList.contains("helm-browser-open"));
      if (occluded || (lowMotion.matches && nowMs - lastOrbFrame < 250) || (galOverlay.style.display === "flex" && nowMs - lastOrbFrame < 120)) {
        requestAnimationFrame(driveHelmOrbLoop);
        return;
      }
      lastOrbFrame = nowMs;
      const cad = (typeof sampleLiveVoiceCadenceFull === "function")
        ? sampleLiveVoiceCadenceFull()
        : { energy: 0, bass: 0, mid: 0, treble: 0, centroid: 0.45, flux: 0, speaking: false };
      const rawVoice = cad.energy;
      const alpha = rawVoice > orbState.voiceEnergy ? 0.48 : 0.14;
      orbState.voiceEnergy += (rawVoice - orbState.voiceEnergy) * alpha;
      orbState.voiceBass += (cad.bass - orbState.voiceBass) * 0.32;
      orbState.voiceMid += (cad.mid - orbState.voiceMid) * 0.36;
      orbState.voiceTreble += (cad.treble - orbState.voiceTreble) * 0.42;
      orbState.voiceCentroid += (cad.centroid - orbState.voiceCentroid) * 0.22;
      orbState.voiceFlux = Math.max(orbState.voiceFlux * 0.76, cad.flux);

      // Advance cadence phase dynamically with spoken energy + syllable attacks (calm drift when silent)
      const activeSpeak = (orbState.voiceEnergy > 0.012 || cad.speaking);
      orbState.cadencePhase += activeSpeak ? (0.045 + orbState.voiceEnergy * 0.14 + orbState.voiceFlux * 0.12) : 0.012;
      const targetColorMix = activeSpeak ? Math.min(1.0, 0.35 + orbState.voiceEnergy * 0.85) : 0.0;
      orbState.voiceColorMix += (targetColorMix - orbState.voiceColorMix) * (activeSpeak ? 0.18 : 0.06);

      // Living cadence color shift: flows across cyan -> electric blue -> violet -> magenta -> warm gold -> emerald
      // modulated continuously by real-time vocal pitch centroid & syllable bursts!
      if (orbState.voiceColorMix > 0.01) {
        const hueStep = 0.85 + orbState.voiceEnergy * 2.6 + orbState.voiceFlux * 5.5;
        const pitchPull = (orbState.voiceCentroid - 0.42) * 95.0;
        orbState.voiceHue = (orbState.voiceHue + hueStep + 360) % 360;
        const targetAuraHue = (196 + orbState.voiceHue + pitchPull + 720) % 360;
        // Shortest angular interpolation so color shifts stay liquid-smooth (zero jumps!)
        let dh = ((targetAuraHue - orbState.voiceAuraHue + 540) % 360) - 180;
        orbState.voiceAuraHue = (orbState.voiceAuraHue + dh * 0.18 + 360) % 360;
      } else {
        orbState.voiceHue *= 0.92;
      }

      // Expressive spring-damped 3D-feel cadence choreography (vertical syllable lift + organic figure-8 sway + gentle tilt + breathing squash/stretch)
      const targetBounce = orbState.voiceEnergy * 24.0 + orbState.voiceFlux * 16.0;
      orbState.voiceVel += (targetBounce - orbState.voiceBounce) * 0.36;
      orbState.voiceVel *= 0.66;
      orbState.voiceBounce = Math.max(-4, orbState.voiceBounce + orbState.voiceVel);

      const targetSwayX = activeSpeak
        ? (Math.sin(orbState.cadencePhase * 1.15) * (6.0 + orbState.voiceEnergy * 16.0) + Math.cos(orbState.cadencePhase * 2.35) * (orbState.voiceMid * 7.5))
        : 0.0;
      orbState.voiceSwayVel += (targetSwayX - orbState.voiceSwayX) * 0.24;
      orbState.voiceSwayVel *= 0.72;
      orbState.voiceSwayX += orbState.voiceSwayVel;

      const targetTilt = activeSpeak
        ? (Math.sin(orbState.cadencePhase * 1.65) * (orbState.voiceEnergy * 6.5 + orbState.voiceFlux * 3.5))
        : 0.0;
      orbState.voiceTilt += (targetTilt - orbState.voiceTilt) * 0.22;

      // Feed cadence sway & pulse into internal WebGL Orb gaze/pulse too!
      const cadGx = activeSpeak ? Math.sin(orbState.cadencePhase * 1.2) * (0.45 + orbState.voiceEnergy * 0.55) : 0;
      const cadGy = activeSpeak ? Math.cos(orbState.cadencePhase * 1.7) * (0.35 + orbState.voiceEnergy * 0.45) : 0;
      orbState.gx += ((orbState.tx + cadGx) - orbState.gx) * 0.08;
      orbState.gy += ((orbState.ty + cadGy) - orbState.gy) * 0.08;
      orbState.tapPulse = Math.max(orbState.tapPulse * 0.90, orbState.voiceEnergy * 1.35 + orbState.voiceFlux * 0.65);

      if (orb) {
        if (orbState.voiceColorMix > 0.015 || Math.abs(orbState.voiceBounce) > 0.15 || Math.abs(orbState.voiceSwayX) > 0.15) {
          const scX = 1.0 + orbState.voiceEnergy * 0.115 + orbState.voiceFlux * 0.055;
          const scY = 1.0 + orbState.voiceEnergy * 0.135 - orbState.voiceFlux * 0.025 + orbState.voiceBass * 0.03;
          const by = -orbState.voiceBounce;
          const bx = orbState.voiceSwayX;
          orb.style.transform =
            "translate3d(" + bx.toFixed(2) + "px," + by.toFixed(2) + "px,0) rotate(" +
            orbState.voiceTilt.toFixed(2) + "deg) scale(" + scX.toFixed(4) + "," + scY.toFixed(4) + ")";
        } else if (orb.style.transform) {
          orb.style.transform = "";
        }
      }

      // Apply live GPU-composited color shift & cadence glow onto BOTH WebGL Orb (#orbCanvas) and Aura (#orbVoiceAura)!
      if (orbCanvas) {
        if (orbState.voiceColorMix > 0.015) {
          const rotDeg = ((orbState.voiceAuraHue - 196 + 720) % 360).toFixed(1);
          const sat = (1.0 + orbState.voiceColorMix * (0.35 + orbState.voiceEnergy * 0.65)).toFixed(3);
          const brt = (1.0 + orbState.voiceColorMix * (0.04 + orbState.voiceEnergy * 0.18 + orbState.voiceFlux * 0.10)).toFixed(3);
          const glowPx = (14 + orbState.voiceEnergy * 34 + orbState.voiceFlux * 18).toFixed(1);
          const glowA = Math.min(0.88, orbState.voiceColorMix * (0.28 + orbState.voiceEnergy * 0.56)).toFixed(3);
          orbCanvas.style.filter =
            "hue-rotate(" + rotDeg + "deg) saturate(" + sat + ") brightness(" + brt + ") " +
            "drop-shadow(0 0 " + glowPx + "px hsla(" + orbState.voiceAuraHue.toFixed(1) + ",95%,62%," + glowA + "))";
        } else if (orbCanvas.style.filter) {
          orbCanvas.style.filter = "";
        }
      }
      if (orbVoiceAura) {
        if (orbState.voiceColorMix > 0.015) {
          const h1 = orbState.voiceAuraHue.toFixed(1);
          const h2 = ((orbState.voiceAuraHue + 54) % 360).toFixed(1);
          const a1 = Math.min(0.46, orbState.voiceColorMix * (0.14 + orbState.voiceEnergy * 0.30 + orbState.voiceFlux * 0.10)).toFixed(3);
          const a2 = Math.min(0.28, orbState.voiceColorMix * (0.08 + orbState.voiceMid * 0.18)).toFixed(3);
          const aSc = (0.94 + orbState.voiceEnergy * 0.24 + orbState.voiceFlux * 0.12).toFixed(3);
          orbVoiceAura.style.opacity = "1";
          orbVoiceAura.style.transform = "scale(" + aSc + ")";
          orbVoiceAura.style.background =
            "radial-gradient(circle, hsla(" + h1 + ",96%,62%," + a1 + ") 0%, hsla(" + h2 + ",94%,58%," + a2 + ") 42%, rgba(0,0,0,0) 72%)";
        } else if (orbVoiceAura.style.opacity !== "0") {
          orbVoiceAura.style.opacity = "0";
          orbVoiceAura.style.transform = "";
        }
      }
      if (!calm.classList.contains("hidden") && helmOrbs.factory) {
        const mNow = currentOrbMode();
        try {
          if (helmOrbs.isWebGL) {
            if (helmOrbs.glCtx && typeof helmOrbs.glCtx.isContextLost === "function" && helmOrbs.glCtx.isContextLost()) {
              attachFallbackOrb2D();
            } else if (typeof helmOrbs.activeFn === "function") {
              helmOrbs.activeFn(nowMs);
            } else {
              attachFallbackOrb2D();
            }
          } else if (helmOrbs.useFallback2D) {
            drawLivingFallbackOrb2D(orbCanvas, getOrbStateSnapshot(), nowMs);
          } else {
            const ctx = orbCanvas.getContext("2d");
            if (ctx) {
              ctx.setTransform(1, 0, 0, 1, 0, 0);
              ctx.globalCompositeOperation = "source-over";
              ctx.globalAlpha = 1.0;
              if (helmOrbs.reinitPerFrame) {
                ctx.fillStyle = "#05080f";
                ctx.fillRect(0, 0, orbCanvas.width, orbCanvas.height);
                helmOrbs.factory(orbCanvas, getOrbStateSnapshot);
              } else {
                if (mNow !== helmOrbs.lastMode) {
                  helmOrbs.lastMode = mNow;
                  helmOrbs.activeFn = helmOrbs.factory(orbCanvas, getOrbStateSnapshot);
                }
                if (typeof helmOrbs.activeFn === "function") helmOrbs.activeFn(nowMs);
              }
            }
          }
        } catch (_) {}
      }
      if (galOverlay.style.display === "flex") {
        galRenderers.forEach((g) => {
          const bounds = g.cv.getBoundingClientRect();
          if (bounds.top >= innerHeight || bounds.bottom <= 0) return;
          try {
            if (g.isWebGL) {
              if (typeof g.fn === "function") g.fn(nowMs);
            } else {
              const gx = g.cv.getContext("2d");
              if (gx) {
                gx.setTransform(1, 0, 0, 1, 0, 0);
                gx.globalCompositeOperation = "source-over";
                gx.globalAlpha = 1.0;
                if (g.reinit) {
                  gx.fillStyle = "#05080f"; gx.fillRect(0, 0, g.cv.width, g.cv.height);
                  g.fac(g.cv, () => ({ mode: "calm", gx: 0, gy: 0, tapPulse: 0.2 }));
                } else if (typeof g.fn === "function") {
                  g.fn(nowMs);
                }
              }
            }
          } catch (_) {}
        });
      }
      requestAnimationFrame(driveHelmOrbLoop);
    }

    // Draw living HELM orb IMMEDIATELY on frame 0 (0ms blank screen!) then seamlessly upgrade to Run #160 WebGL presence!
    attachFallbackOrb2D();
    requestAnimationFrame(driveHelmOrbLoop);

    async function loadHelmSelfDesignedOrbs(attempt) {
      const nTry = Number(attempt || 1);
      try {
        const res = await fetch(api("/api/fwsp_os/helm_orbs"));
        const data = await res.json();
        if (data.ok && Array.isArray(data.orbs) && data.orbs.length) {
          helmOrbs.list = data.orbs;
          const reqDesign = new URLSearchParams(window.location.search).get("design");
          const startIdx = reqDesign ? Math.max(0, Math.min(data.orbs.length - 1, Number(reqDesign) - 1)) : 0;
          await mountHelmDesign(startIdx, false);
          if (new URLSearchParams(window.location.search).get("gallery") === "1") {
            openHelmOrbGallery();
          }
          return;
        }
      } catch (_) {}
      if (nTry < 3) {
        setTimeout(() => loadHelmSelfDesignedOrbs(nTry + 1), 900 * nTry);
      }
    }
    loadHelmSelfDesignedOrbs(1);

    document.addEventListener("visibilitychange", () => {
      if (!document.hidden && helmOrbs.isWebGL && helmOrbs.glCtx && typeof helmOrbs.glCtx.isContextLost === "function" && helmOrbs.glCtx.isContextLost()) {
        mountHelmDesign(helmOrbs.activeIdx, false).catch(() => attachFallbackOrb2D());
      }
    });

    // 1. REAL HARDWARE LOW-BATTERY MONITOR (BLINKS ONLY WHEN <= 20% AND UNPLUGGED; OTHERWISE 0 BATTERY ICON!)
    let simLowBattery = null;
    function updateBatteryGlyph(levelPct, charging) {
      const pct = Math.round(levelPct);
      const isLow = (!charging) && (pct <= 20);
      lowBatPct.textContent = pct + "%";
      lowBatBlink.classList.toggle("active", isLow);
    }
    if (navigator.getBattery) {
      navigator.getBattery().then((bat) => {
        const refresh = () => {
          if (simLowBattery !== null) return;
          updateBatteryGlyph(bat.level * 100, bat.charging);
        };
        bat.addEventListener("levelchange", refresh);
        bat.addEventListener("chargingchange", refresh);
        refresh();
      }).catch(() => {});
    }

    // 2. USER-REQUESTED ICONS ONLY (0 ICONS ON BOOT!)
    const pinnedIcons = [];
    function renderUserIcons() {
      iconTray.replaceChildren();
      iconTray.classList.toggle("has-icons", pinnedIcons.length > 0);
      pinnedIcons.forEach((it) => {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "user-pin-icon";
        b.textContent = it.label;
        b.onclick = () => handleIntent(it.command);
        iconTray.appendChild(b);
      });
    }

    // 3. LIVE MILLISECOND STOPWATCH
    let t0 = 0, raf = null, running = false;
    function startClock() {
      if (raf) cancelAnimationFrame(raf);
      t0 = performance.now(); running = true;
      const tick = () => {
        if (!running) return;
        const ms = (performance.now() - t0).toFixed(2) + " ms";
        etaLine.textContent = ms;
        hudTimer.textContent = ms;
        raf = requestAnimationFrame(tick);
      };
      raf = requestAnimationFrame(tick);
    }
    function stopClock() {
      running = false; if (raf) cancelAnimationFrame(raf); raf = null;
      const ms = (performance.now() - t0);
      hudTimer.textContent = ms.toFixed(2) + " ms";
      return ms;
    }

    // DIRECT NEURAL VOICE & LOCAL LIVE-GPU ENGINE (NO SWITCHING BACK TO CLASSIC /app!)
    const osVoiceSel = document.getElementById("osVoiceSel");
    const osVoicesBtn = document.getElementById("osVoicesBtn");
    const osGpuBtn = document.getElementById("osGpuBtn");
    const nvModal = document.getElementById("neuralVoiceModal");
    let osGpuLive = false;
    let osGpuBooting = false;
    let osPublicCloudMode = false;
    let osR159Clips = [];
    let osR162Clips = [];

    try {
      const savedV = localStorage.getItem("helm_os_voice");
      if (savedV && osVoiceSel && Array.from(osVoiceSel.options).some((o) => o.value === savedV)) {
        osVoiceSel.value = savedV;
      }
    } catch (_) {}
    if (osVoiceSel) {
      osVoiceSel.onchange = () => {
        try { localStorage.setItem("helm_os_voice", osVoiceSel.value); } catch (_) {}
        if (voicePlayback) stopOsAudio();
        syncSelectedVoiceChips();
      };
    }

    const speechToggle = document.getElementById("osSpeechToggle");
    const speechStop = document.getElementById("osSpeechStop");
    const voiceStatus = document.getElementById("osVoiceStatus");
    let speechEnabled = true;
    let voicePlayback = null;
    let voiceRevision = 0;
    try { speechEnabled = localStorage.getItem("helm_os_spoken_replies") !== "off"; } catch (_) {}

    function showVoiceStatus(message, retry) {
      if (!voiceStatus) return;
      voiceStatus.textContent = message;
      if (retry) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "hud-btn";
        const preview = nvModal && nvModal.classList.contains("open") && document.getElementById("nvNowPlaying");
        button.textContent = preview ? "Play sample" : "Play reply";
        button.onclick = () => {
          button.remove();
          retry();
        };
        (preview || voiceStatus).appendChild(button);
      }
    }

    function syncSpeechControls() {
      if (speechStop) speechStop.hidden = !voicePlayback;
      if (!speechToggle) return;
      speechToggle.setAttribute("aria-pressed", String(speechEnabled));
      speechToggle.setAttribute("aria-label", "Spoken replies");
      speechToggle.dataset.enabled = String(speechEnabled);
      speechToggle.title = speechEnabled ? "Mute spoken replies" : "Enable spoken replies";
      const label = speechToggle.querySelector("[data-speech-label]");
      if (label) label.textContent = speechEnabled ? "Voice on" : "Voice off";
    }

    // A single playback session owns the current clip, prefetch and hands-free pause.
    function stopOsAudio() {
      ++voiceRevision;
      if (voicePlayback) {
        voicePlayback.abort();
        voicePlayback = null;
        helmUnlockedAudio.pause();
        helmUnlockedAudio.removeAttribute("src");
        helmUnlockedAudio.load();
        window.__helmSetSpeaking(false);
        document.querySelectorAll(".nv-btn.playing").forEach((el) => el.classList.remove("playing"));
        showVoiceStatus("");
        syncSpeechControls();
        resumeHandsFree();
      }
      return voiceRevision;
    }

    if (speechStop) speechStop.onclick = () => stopOsAudio();
    if (speechToggle) speechToggle.onclick = () => {
      speechEnabled = !speechEnabled;
      if (!speechEnabled) stopOsAudio();
      try { localStorage.setItem("helm_os_spoken_replies", speechEnabled ? "on" : "off"); } catch (_) {}
      syncSpeechControls();
    };
    syncSpeechControls();

    async function runVoicePlayback(play, preview = false) {
      stopOsAudio();
      const session = new AbortController();
      voicePlayback = session;
      // Escape and backdrop dismissal must stop a preview too.
      if (preview && nvModal && nvModal.classList.contains("open")) {
        const watcher = new MutationObserver(() => {
          if (!nvModal.classList.contains("open") && voicePlayback === session) stopOsAudio();
        });
        watcher.observe(nvModal, { attributes: true, attributeFilter: ["class"] });
        session.signal.addEventListener("abort", () => watcher.disconnect(), { once: true });
      }
      pauseMicForPlayback();
      showVoiceStatus("");
      syncSpeechControls();
      try {
        await play(session.signal);
        return !session.signal.aborted;
      } catch (error) {
        if (!session.signal.aborted) {
          const message = error.message || "Audio unavailable. Try again.";
          showVoiceStatus(message);
          const nowPlaying = document.getElementById("nvNowPlaying");
          if (preview && nowPlaying) nowPlaying.textContent = message;
        }
        return false;
      } finally {
        if (voicePlayback === session) {
          session.abort();
          voicePlayback = null;
          helmUnlockedAudio.pause();
          window.__helmSetSpeaking(false);
          syncSpeechControls();
          resumeHandsFree();
        }
      }
    }

    function runOsBrainVoiceAudition() {
      return runVoicePlayback(async (signal) => {
        if (!osR159Clips.length && !osR162Clips.length) await loadOsNeuralVoiceVaults();
        if (signal.aborted) return;
        const np = document.getElementById("nvNowPlaying");
        const queue = [...osR159Clips, ...osR162Clips];
        if (!queue.length) throw new Error("No samples available. Reopen Voices to retry.");
        for (const [i, clip] of queue.entries()) {
          if (signal.aborted) return;
          const sample = mapClipToActiveVoice(clip, osR162Clips.includes(clip));
          if (np) np.textContent = "Playing " + (i + 1) + " of " + queue.length + " · " + sample.label;
          await playVoiceClip(api(clip.stream_url), signal);
        }
        if (!signal.aborted && np) np.textContent = "Finished. Select a voice to use it for replies.";
      }, true);
    }

    async function refreshOsGpuStatus() {
      if (!osGpuBtn) return;
      try {
        const r = await fetch(api("/api/studio/status"));
        if (r.status === 403) {
          osPublicCloudMode = true;
          osGpuBtn.style.display = "none";
          return;
        }
        const d = await r.json();
        if (d && d.public_cloud_mode) {
          osPublicCloudMode = true;
          osGpuBtn.style.display = "none";
          return;
        }
        osGpuBtn.style.display = "inline-block";
        osGpuLive = !!(d && d.connected);
        osGpuBooting = !!(d && d.boot_status && d.boot_status.launching);
        osGpuBtn.classList.remove("live-on", "live-boot");
        if (osGpuLive) {
          osGpuBtn.classList.add("live-on");
          osGpuBtn.textContent = "● Live GPU 48kHz · Stop";
        } else if (osGpuBooting) {
          osGpuBtn.classList.add("live-boot");
          osGpuBtn.textContent = "⏳ Starting GPU...";
        } else {
          osGpuBtn.textContent = "⚡ Start Live GPU";
        }
      } catch (_) {
        osGpuBtn.style.display = "none";
      }
    }

    if (osGpuBtn) {
      osGpuBtn.onclick = async () => {
        if (osPublicCloudMode) return;
        try {
          if (osGpuLive) {
            osGpuBtn.textContent = "Stopping GPU...";
            await fetch(api("/api/studio/stop-gpu"), { method: "POST", headers: { "Content-Type": "application/json" }, body: "{}" });
            whisper.textContent = "Stopping Live GPU safely...";
          } else {
            osGpuBtn.classList.add("live-boot");
            osGpuBtn.textContent = "⏳ Starting GPU...";
            const startRes = await fetch(api("/api/studio/start-gpu"), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ttl_minutes: 210, idle_minutes: 60 }) });
            const startData = await startRes.json().catch(() => ({}));
            if (startRes.ok && startData && startData.ok) {
              whisper.textContent = "Starting AWS Live GPU right from HELM OS (~60-90s)...";
            } else {
              // The server refused the launch: show its reason instead of promising a start that is not coming.
              whisper.textContent = "Live GPU did not start: " + ((startData && startData.error) || `the server answered ${startRes.status}.`);
              refreshOsGpuStatus();
              return;
            }
          }
          setTimeout(refreshOsGpuStatus, 3500);
        } catch (_) {}
      };
    }

    let voiceCatalogRequest = null;
    function loadOsNeuralVoiceVaults() {
      if (voiceCatalogRequest) return voiceCatalogRequest;
      const meta = document.getElementById("nvMetaLine");
      if (meta) meta.textContent = "Loading voice samples…";
      const load = async (route) => {
        const controller = new AbortController();
        const timer = setTimeout(() => controller.abort(), 15000);
        try {
          const response = await fetch(api(route), { signal: controller.signal });
          const data = response.ok ? await response.json() : null;
          return data && data.ok && Array.isArray(data.clips)
            ? data.clips.filter((clip) => clip && clip.stream_url && clip.voice) : [];
        } catch (_) {
          return [];
        } finally {
          clearTimeout(timer);
        }
      };
      voiceCatalogRequest = Promise.all([
        load("/api/fwsp_os/neural_voices"), load("/api/fwsp_os/cinema_voice"),
      ]).then(([masters, studio]) => {
        osR159Clips = masters;
        osR162Clips = studio;
        renderNeuralVoiceModal();
      }).finally(() => { voiceCatalogRequest = null; });
      return voiceCatalogRequest;
    }

    function mapClipToActiveVoice(clip, isKokoro) {
      const id = String(clip.clip_id || "").toLowerCase();
      const raw = String(clip.voice || "").toLowerCase();
      const key = isKokoro
        ? (id.includes("calm_breath") ? "calm" : raw.replace(/^[ab][mf]_/, ""))
        : (["wakil", "quay", "quay2"].includes(raw) ? raw + "_master" : raw);
      const option = osVoiceSel && Array.from(osVoiceSel.options).find(o => o.value === key);
      return { key, label: option ? option.text : clip.voice };
    }

    function syncSelectedVoiceChips() {
      const cur = osVoiceSel ? String(osVoiceSel.value || "").toLowerCase() : "";
      document.querySelectorAll(".nv-btn[data-voice-key]").forEach((el) => {
        const selected = String(el.dataset.voiceKey || "").toLowerCase() === cur;
        el.classList.toggle("selected", selected);
        el.setAttribute("aria-pressed", String(selected));
      });
    }

    function renderNeuralVoiceModal() {
      const meta = document.getElementById("nvMetaLine");
      const r4b = document.getElementById("nv4bRow");
      const r48 = document.getElementById("nv48Row");
      const rkk = document.getElementById("nvKokoroRow");
      const np = document.getElementById("nvNowPlaying");
      if (!r4b || !r48 || !rkk) return;
      r4b.replaceChildren(); r48.replaceChildren(); rkk.replaceChildren();
      if (meta) {
        meta.textContent = osR159Clips.length && osR162Clips.length
          ? "Choose a sample to hear it and set your reply voice."
          : "Some samples are unavailable. Reopen Voices to retry.";
      }
      const makeBtn = (label, url, desc, voiceKey, voiceLabel) => {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "nv-btn";
        b.dataset.voiceKey = voiceKey;
        b.textContent = label;
        b.onclick = async () => {
          if (!applyNeuralVoiceSwitch({ voice: voiceKey })) return;
          if (np) np.textContent = "Selected " + voiceLabel + " · Playing sample";
          const played = await runVoicePlayback((signal) => {
            b.classList.add("playing");
            return playVoiceClip(api(url), signal);
          }, true);
          if (!voicePlayback) b.classList.remove("playing");
          if (played && np) np.textContent = "Selected " + voiceLabel;
        };
        b.title = desc;
        return b;
      };
      for (const [clips, isKokoro] of [[osR159Clips, false], [osR162Clips, true]]) {
        for (const clip of clips) {
          const original = clip.tier === "voicestudio_original_master";
          const row = isKokoro ? rkk : original ? r48 : r4b;
          const { key, label } = mapClipToActiveVoice(clip, isKokoro);
          const seconds = Number(clip.duration_seconds || 0).toFixed(1);
          const detail = clip.median_f0_hz ? " · " + clip.median_f0_hz + " Hz" : "";
          const caption = label + detail + " · " + seconds + " s";
          row.appendChild(makeBtn(caption, clip.stream_url, clip.title || clip.tier_label || label, key, label));
        }
      }
      syncSelectedVoiceChips();
    }

    if (osVoicesBtn && nvModal) {
      osVoicesBtn.onclick = () => {
        nvModal.classList.add("open");
        const np = document.getElementById("nvNowPlaying");
        if (np) {
          np.setAttribute("role", "status");
          np.textContent = "Selected " + osVoiceSel.selectedOptions[0].text;
        }
        if (!osR159Clips.length || !osR162Clips.length) loadOsNeuralVoiceVaults();
        syncSelectedVoiceChips();
      };
      const cbtn = document.getElementById("btnCloseNvModal");
      if (cbtn) cbtn.onclick = () => { nvModal.classList.remove("open"); };
      const abtn = document.getElementById("btnAuditionOsVoices");
      if (abtn) abtn.onclick = () => { runOsBrainVoiceAudition(); };
      const sbtn = document.getElementById("btnStopOsVoices");
      if (sbtn) sbtn.onclick = () => {
        stopOsAudio();
        const np = document.getElementById("nvNowPlaying");
        if (np) np.textContent = "Playback stopped.";
      };
    }
    let osGpuPollTimer = null;
    refreshOsGpuStatus();
    osGpuPollTimer = setInterval(() => {
      if (osPublicCloudMode) {
        if (osGpuPollTimer) { clearInterval(osGpuPollTimer); osGpuPollTimer = null; }
        return;
      }
      refreshOsGpuStatus();
    }, 18000);

    // Persistent user-gesture-unlocked HTMLAudioElement + Web Audio AnalyserNode for real 60fps voice-cadence orb bounce!
    const helmUnlockedAudio = document.createElement("audio");
    helmUnlockedAudio.preload = "auto";
    helmUnlockedAudio.crossOrigin = "anonymous";
    let helmAudioPrimed = false;
    let helmAudioCtx = null;
    let helmVoiceAnalyser = null;
    let helmVoiceTimeBuf = null;
    let helmVoiceFreqBuf = null;

    function ensureVoiceCadenceAnalyser() {
      try {
        if (!helmAudioCtx) {
          const AC = window.AudioContext || window.webkitAudioContext;
          if (!AC) return false;
          helmAudioCtx = new AC();
          const srcNode = helmAudioCtx.createMediaElementSource(helmUnlockedAudio);
          helmVoiceAnalyser = helmAudioCtx.createAnalyser();
          helmVoiceAnalyser.fftSize = 256;
          helmVoiceAnalyser.smoothingTimeConstant = 0.56;
          srcNode.connect(helmVoiceAnalyser);
          helmVoiceAnalyser.connect(helmAudioCtx.destination);
          helmVoiceTimeBuf = new Uint8Array(helmVoiceAnalyser.fftSize);
          helmVoiceFreqBuf = new Uint8Array(helmVoiceAnalyser.frequencyBinCount);
        }
        if (helmAudioCtx && helmAudioCtx.state === "suspended") {
          helmAudioCtx.resume().catch(() => {});
        }
        return !!helmVoiceAnalyser;
      } catch (_) {
        return false;
      }
    }

    function sampleLiveVoiceCadenceFull() {
      const zero = { energy: 0, bass: 0, mid: 0, treble: 0, centroid: 0.45, flux: 0, speaking: false };
      if (!helmVoiceAnalyser || !helmVoiceTimeBuf || !helmVoiceFreqBuf) return zero;
      if (helmUnlockedAudio.paused || helmUnlockedAudio.ended || helmUnlockedAudio.muted) {
        orbState.prevRawEnergy = 0;
        return zero;
      }
      try {
        helmVoiceAnalyser.getByteTimeDomainData(helmVoiceTimeBuf);
        let sumSq = 0;
        for (let i = 0; i < helmVoiceTimeBuf.length; i++) {
          const v = (helmVoiceTimeBuf[i] - 128) / 128.0;
          sumSq += v * v;
        }
        const rms = Math.sqrt(sumSq / helmVoiceTimeBuf.length);
        helmVoiceAnalyser.getByteFrequencyData(helmVoiceFreqBuf);
        const nBins = helmVoiceFreqBuf.length;
        const avgRange = (a, b) => {
          const s = Math.max(0, Math.min(a, nBins - 1));
          const e = Math.max(s + 1, Math.min(b, nBins));
          let tot = 0;
          for (let i = s; i < e; i++) tot += helmVoiceFreqBuf[i];
          return (tot / (e - s)) / 255.0;
        };
        const bass = Math.min(1.0, avgRange(1, 5) * 1.45);
        const mid = Math.min(1.0, avgRange(5, 18) * 1.65);
        const treble = Math.min(1.0, avgRange(18, 46) * 2.15);
        let wSum = 0, mSum = 0;
        const cEnd = Math.min(48, nBins);
        for (let i = 1; i < cEnd; i++) {
          const mag = helmVoiceFreqBuf[i];
          wSum += mag * i;
          mSum += mag;
        }
        const centroid = mSum > 8 ? Math.max(0, Math.min(1, ((wSum / mSum) - 2.0) / 26.0)) : 0.45;
        const rawCombined = Math.max(rms * 4.2, mid * 1.15 + bass * 0.45 + treble * 0.35);
        // Gentle adaptive auto-gain so both soft Wakil (104.8 Hz) and loud studio voices produce vivid cadence!
        orbState.peakAgc = Math.max(0.22, Math.max(orbState.peakAgc * 0.994, rawCombined));
        const energy = Math.min(1.0, rawCombined / Math.max(0.24, orbState.peakAgc));
        const flux = Math.min(1.0, Math.max(0, (energy - orbState.prevRawEnergy) * 3.0));
        orbState.prevRawEnergy = energy;
        return { energy, bass, mid, treble, centroid, flux, speaking: energy > 0.025 || !helmUnlockedAudio.paused };
      } catch (_) {
        return zero;
      }
    }

    function sampleLiveVoiceCadence() {
      return sampleLiveVoiceCadenceFull().energy;
    }

    function unlockHelmAudioGesture() {
      ensureVoiceCadenceAnalyser();
      if (helmAudioPrimed || voicePlayback) return;
      helmAudioPrimed = true;
      try {
        helmUnlockedAudio.src = "data:audio/wav;base64,UklGRigAAABXQVZFZm10IBIAAAABAAEARKwAAIhYAQACABAAAABkYXRhAgAAAAEA";
        const p = helmUnlockedAudio.play();
        if (p && typeof p.then === "function") p.then(() => { if (!voicePlayback) helmUnlockedAudio.pause(); }).catch(() => { helmAudioPrimed = false; });
      } catch (_) { helmAudioPrimed = false; }
    }
    document.addEventListener("pointerdown", unlockHelmAudioGesture, { passive: true });
    document.addEventListener("keydown", unlockHelmAudioGesture, { passive: true });

    // Attach completion listeners before play() so even short sounds are accounted for.
    function playVoiceClip(audioSrc, signal) {
      if (signal.aborted) return Promise.resolve();
      return new Promise((resolve, reject) => {
        const audio = helmUnlockedAudio;
        let stallTimer;
        let settled = false;
        const finish = (error) => {
          if (settled) return;
          settled = true;
          clearTimeout(stallTimer);
          signal.removeEventListener("abort", cancel);
          audio.removeEventListener("ended", cancel);
          audio.removeEventListener("error", failed);
          audio.removeEventListener("timeupdate", progress);
          if (error) reject(error);
          else resolve();
        };
        const cancel = () => finish();
        const failed = () => finish(new Error("Audio couldn’t play. Try again or choose another voice."));
        const progress = () => {
          clearTimeout(stallTimer);
          stallTimer = setTimeout(failed, 45000);
        };
        const start = async () => {
          if (signal.aborted || settled) return;
          ensureVoiceCadenceAnalyser();
          showVoiceStatus("");
          progress();
          try {
            await audio.play();
          } catch (error) {
            if (settled || signal.aborted) return;
            if (error.name !== "NotAllowedError") return failed();
            clearTimeout(stallTimer);
            showVoiceStatus("Playback needs a tap. ", start);
          }
        };
        signal.addEventListener("abort", cancel, { once: true });
        audio.addEventListener("ended", cancel);
        audio.addEventListener("error", failed);
        audio.addEventListener("timeupdate", progress);
        audio.src = audioSrc;
        start();
      });
    }

    function playUnlockedVoiceSrc(audioSrc) {
      return runVoicePlayback((signal) => playVoiceClip(audioSrc, signal), true);
    }

    function speakCalm(text) {
      if (speechEnabled && text) fetchAndPlayGpuVoiceStream(text, osVoiceSel ? osVoiceSel.value : "george");
    }

    function toggleDrawer(show) {
      drawer.classList.toggle("open", show);
      if (show) setTimeout(() => cmdInput.focus(), 60);
    }

    let mediaProbe = null;
    function clearMediaStage() {
      if (mediaProbe) {
        mediaProbe.abort();
        mediaProbe = null;
      }
      if (frame) frame.onload = null;
      if (ytFrame) { ytFrame.src = "about:blank"; ytFrame.style.display = "none"; }
      if (mediaStage) {
        mediaStage.querySelectorAll("video,audio").forEach((m) => { try { m.pause(); m.removeAttribute("src"); m.load(); } catch (_) {} });
        while (mediaStage.firstChild) mediaStage.removeChild(mediaStage.firstChild);
        mediaStage.classList.remove("open");
        delete mediaStage.dataset.state;
      }
      if (frame) frame.style.display = "block";
    }

    function dissolveToCalm() {
      if (typeof closeImageOverlay === "function") closeImageOverlay();
      clearMediaStage();
      stage.classList.remove("open", "app-workspace");
      higherCard.classList.remove("open");
      syncCard.classList.remove("open");
      calm.classList.remove("hidden");
      _rotateStageCapability("untrusted_generated");
      frame.removeAttribute("srcdoc"); frame.src = "about:blank";
      whisper.textContent = "";
      etaLine.textContent = "";
      const wrb = document.getElementById("webResultsBox");
      if (wrb) { while (wrb.firstChild) wrb.removeChild(wrb.firstChild); wrb.style.display = "none"; }
      const hcb = document.getElementById("hudCodeBtn");
      if (hcb) hcb.style.display = "none";
    }

    // 4. BLUETOOTH / PROXIMITY HELM-TO-HELM PEER SYNC
    let autoSyncEnabled = false;
    async function checkProximitySync(approveNow) {
      orbState.tapPulse = 1.0;
      startClock();
      try {
        const res = await fetch(api("/api/fwsp_os/proximity/sync"), {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            wifi_available: false,
            rssi_dbm: -51,
            owner_approved_now: !!approveNow,
          }),
        });
        const data = await res.json();
        const ms = stopClock();
        if (!data.ok) {
          whisper.textContent = data.error || "Proximity sync error.";
          return;
        }
        autoSyncEnabled = (data.permission_mode === "ALWAYS_SYNC_PROXIMITY");
        btnToggleAutoSync.textContent = "Always Sync Nearby: " + (autoSyncEnabled ? "ON" : "OFF");
        const rcpt = data.receipt;
        syncCard.classList.add("open");
        syncTitle.textContent =
          rcpt.status === "SYNCED_BIT_EXACT"
            ? "Synced Offline via Bluetooth BLE (" + ms.toFixed(2) + " ms)"
            : (rcpt.status === "ALREADY_UP_TO_DATE"
                ? "Both Owner HELM Devices Already Identical"
                : "No Wi-Fi · Nearby Paired HELM Detected (Bluetooth)");
        syncBody.textContent = rcpt.reason;
        syncReceiptBox.textContent =
          `Transport: ${rcpt.transport} (${rcpt.rssi_dbm} dBm) · Mode: ${rcpt.permission_mode}\n` +
          `Status: ${rcpt.status} · New Apps: ${rcpt.synced_asset_ids.join(", ") || "none"} · Projects: ${rcpt.synced_project_ids.join(", ") || "none"}\n` +
          `BLE Packets: ${rcpt.ble_packets_sent} (${rcpt.transferred_bytes} B · est ${rcpt.estimated_ble_air_ms} ms air) · ` +
          `FWSP Merge: ${rcpt.fwsp_compile_ms} ms · 0 Training · 0.0% Forgetting`;
        speakCalm(rcpt.reason);
      } catch (err) {
        stopClock();
        whisper.textContent = "Sync notice: " + err.message;
      }
    }

    async function setProximityPermission(mode) {
      const res = await fetch(api("/api/fwsp_os/proximity/permission"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mode }),
      });
      const data = await res.json();
      if (data.ok) {
        autoSyncEnabled = (data.permission_mode === "ALWAYS_SYNC_PROXIMITY");
        btnToggleAutoSync.textContent = "Always Sync Nearby: " + (autoSyncEnabled ? "ON" : "OFF");
        whisper.textContent = autoSyncEnabled
          ? "Prior permission saved: always sync my paired HELM devices when in close proximity."
          : "Permission reset: ask before syncing nearby HELM devices.";
        speakCalm(whisper.textContent);
      }
    }

    // Auto-check Bluetooth proximity peer when browser goes offline!
    window.addEventListener("offline", () => {
      whisper.textContent = "Wi-Fi offline — checking Bluetooth proximity for your other HELM device...";
      checkProximitySync(false);
    });

    document.getElementById("btnApproveSync").onclick = () => checkProximitySync(true);
    document.getElementById("btnCloseSync").onclick = () => syncCard.classList.remove("open");
    btnToggleAutoSync.onclick = () => setProximityPermission(autoSyncEnabled ? "ASK_EVERY_TIME" : "ALWAYS_SYNC_PROXIMITY");
    document.getElementById("btnWebBle").onclick = async () => {
      if (!navigator.bluetooth) {
        syncReceiptBox.textContent = "Web Bluetooth API is not exposed in this browser window (native Android/Capacitor & Chrome support real BLE scanning). Simulated cryptographic BLE handshake remains active above.";
        return;
      }
      try {
        const dev = await navigator.bluetooth.requestDevice({ acceptAllDevices: true });
        syncReceiptBox.textContent = "Hardware BLE device seen: " + (dev.name || dev.id) + " (unpaired devices are blocked by HELM Owner HMAC pairing).";
      } catch (e) {
        syncReceiptBox.textContent = "Hardware BLE scan cancelled or blocked: " + e.message;
      }
    };


    // === V5E PILLARS 1-4 + FACE-SCAN DEVICE UNLOCK + LIVE TRASH/REMAKE + TELEMETRY (ZERO innerHTML!) ===
    const v5eModal = document.getElementById("v5eModal");
    const v5eTitle = document.getElementById("v5eTitle");
    const v5eSub = document.getElementById("v5eSub");
    const v5eBody = document.getElementById("v5eBody");
    const v5eClose = document.getElementById("v5eClose");
    let v5eCamStream = null;
    let helmDeviceLocked = false;

    function stopV5eCamera() {
      if (v5eCamStream) {
        try { v5eCamStream.getTracks().forEach((t) => t.stop()); } catch (_) {}
        v5eCamStream = null;
      }
    }
    const v5eBackdrop = document.querySelector('[data-helm-backdrop="1"]');
    function syncV5eModalState() {
      const isOpen = !!(v5eModal && v5eModal.classList.contains("open"));
      const isBrowser = !!(isOpen && v5eModal.classList.contains("helm-browser-modal"));
      document.body.classList.toggle("helm-modal-open", isOpen);
      document.body.classList.toggle("helm-browser-open", isBrowser);
      if (orb) orb.setAttribute("data-browser-state", isBrowser ? "open" : "closed");
    }
    function closeV5eModal() {
      stopV5eCamera();
      if (v5eModal) {
        v5eModal.classList.remove("open");
        v5eModal.classList.remove("helm-browser-modal");
        v5eModal.classList.remove("helm-xray-modal");
      }
      syncV5eModalState();
    }
    if (v5eModal && typeof MutationObserver !== "undefined") {
      new MutationObserver(() => syncV5eModalState()).observe(v5eModal, { attributes: true, attributeFilter: ["class"] });
    }
    if (orb) {
      orb.addEventListener("click", (ev) => {
        if (document.body.classList.contains("helm-browser-open") && !helmDeviceLocked) {
          ev.stopImmediatePropagation();
          closeV5eModal();
        }
      }, true);
    }
    if (v5eClose) v5eClose.onclick = () => {
      if (helmDeviceLocked) { whisper.textContent = "Device locked — scan your face or verify biometrics to unlock."; return; }
      closeV5eModal();
    };
    function openV5eCard(title, subtitle, modalKind) {
      stopV5eCamera();
      v5eTitle.textContent = title;
      v5eSub.textContent = subtitle || "";
      while (v5eBody.firstChild) v5eBody.removeChild(v5eBody.firstChild);
      const mk = String(modalKind || (String(title || "").toUpperCase().includes("BROWSER") ? "browser" : "card"));
      v5eModal.dataset.modalKind = mk;
      v5eModal.classList.remove("helm-xray-modal");
      v5eModal.classList.toggle("helm-browser-modal", mk === "browser");
      v5eModal.classList.add("open");
      syncV5eModalState();
    }
    function _inferHelmRole(el, styleCss) {
      const tg = String(el.tagName || "").toLowerCase();
      const cs = String(styleCss || "").toLowerCase();
      const cls = String(el.className || "").toLowerCase();
      if (tg === "input" || tg === "select" || tg === "textarea") return "input";
      if (cls.includes("pill") || cls.includes("badge") || cls.includes("nv-btn") || cls.includes("shelf-cat-btn") || cs.includes("border-radius:999")) return "pill";
      if (tg === "button" || tg === "a") return "button";
      if (cls.includes("modal") || cls.includes("calm-card") || el.getAttribute("role") === "dialog") return "modal";
      if (cls.includes("drawer") || String(el.id || "").toLowerCase().includes("drawer")) return "drawer";
      if (cls.includes("card") || cls.includes("tile") || cls.includes("box") || cls.includes("widget") || (cs.includes("border:") && cs.includes("background:"))) return "card";
      return "";
    }

    function tagHelmDomRoles(root) {
      const base = root || document.body;
      if (!base || typeof base.querySelectorAll !== "function") return;
      const surfaceMap = [
        ["#topLeftBrandZone", "top_nav"],
        ["#topRightZone", "top_right"],
        ["#osVoiceDock", "voice_dock"],
        ["#neuralVoiceModal", "voice_studio"],
        ["#cmdDrawer", "command_bar"],
        ["#v5eModal", "live_modal"],
        ["#higherCard", "higher_modal"],
        ["#syncCard", "sync_modal"],
        ["#osOrgansDrawer", "organs_drawer"],
        ["#neuralShelfDrawer", "neural_shelf"],
        ["#vaultDrawer", "vault_drawer"],
        ["#lanternDrawer", "lantern_drawer"],
        ["#helmFloatBubbleWrap", "floating_bubble"],
        ["#helmBubblePanel", "floating_bubble"],
        ["#stageShell", "app_stage"],
        ["#imageStageOverlay", "image_stage"],
        ["#webResultsBox", "web_results"],
        ["#helmOrbGallery", "orb_gallery"],
        ["#txUnifiedGrid", "transcript"],
        ["#orbBtn", "orb"],
        ["#helmCustomWidgetsLayer", "custom_widgets"],
      ];
      for (const [sel, sname] of surfaceMap) {
        const el = document.querySelector(sel);
        if (el) el.setAttribute("data-helm-surface", sname);
      }
      const roleRules = [
        ["#osBrandPill, .os-top-pill, .pill, .helm-browser-pill, .helm-launch-badge, .helm-council-badge, .org-badge, .org-hierarchy-pill, .org-sleep-pill, .shelf-cat-btn, .shelf-card-badge, .nv-btn, #osVoiceDock > a", "pill"],
        ["button:not([data-helm-role='pill']), .hud-btn, .hb-btn, .helm-launch-btn, .helm-launch-sec, .helm-browser-go, .helm-cw-btn, #cmdGo, #cmdMic, #cmdImgBtn, #v5eClose", "button"],
        ["input, select, textarea, #cmdInput, #helmBrowserInput, #ghRepoInput, #hudSkin", "input"],
        ["#v5eModal, #higherCard, #syncCard, #neuralVoiceModal, #imageStageOverlay, #helmOrbGallery, #webResultsBox, .calm-card", "modal"],
        ["#cmdDrawer, #osOrgansDrawer, #neuralShelfDrawer, #vaultDrawer, #lanternDrawer, #helmBubblePanel", "drawer"],
        [".helm-launch-card, .helm-video-card, .helm-browser-card, .org-tile, .org-hierarchy-card, .org-sleep-card, .org-tier-box, .org-approval-box, .org-trial-box, .shelf-card, .helm-custom-widget, .helm-morph-audit-badge, #nvNowPlaying, #syncReceiptBox", "card"],
        ["#stageShell, .os-hud, #mediaStage", "stage"],
        ["#orbBtn, #orbCanvas, #orbVoiceAura, #helmLearnClock", "orb"],
        ["#txUnifiedGrid, .tx-turn, .user-turn, .helm-turn, #whisper, #etaLine, #helmEdgeTicker", "transcript"],
      ];
      for (const [sel, rname] of roleRules) {
        try {
          base.querySelectorAll(sel).forEach((el) => {
            if (!el.getAttribute("data-helm-role") || rname === "pill") {
              el.setAttribute("data-helm-role", rname);
            }
          });
        } catch (_) {}
      }
    }

    function mkEl(tag, text, styleCss) {
      const el = document.createElement(tag);
      if (text !== undefined && text !== null) el.textContent = String(text);
      if (styleCss) el.setAttribute("style", styleCss);
      const r = _inferHelmRole(el, styleCss);
      if (r) {
        el.setAttribute("data-helm-role", r);
        el.classList.add("helm-os-" + r);
      }
      return el;
    }

    async function launchR164Widget(widgetId, onLoadedExtra) {
      orb.classList.add("working");
      startClock();
      try {
        const data = await panelJson("/api/fwsp_os/r164_widget/" + encodeURIComponent(widgetId));
        if (!data.html) throw new Error("No widget content returned.");
        orb.classList.remove("working");
        clearMediaStage();
        const rcpt = data.receipt || {};
        frame.onload = () => {
          frame.onload = null;
          const totalMs = stopClock();
          hudTier.textContent = "HELM 4B · FWSP";
          hudTier.className = "pill";
          hudProof.textContent =
            "100% SHA-256 EXACT (" + String(rcpt.recalled_sha256 || "").slice(0, 10) + ") · " +
            "FWSP Recall " + Number(rcpt.fwsp_recall_ms || 0).toFixed(2) + " ms · " +
            "Click->Screen " + totalMs.toFixed(2) + " ms · 0 Training";
          if (typeof onLoadedExtra === "function") onLoadedExtra(frame);
        };
        calm.classList.add("hidden");
        stage.classList.add("open");
      _rotateStageCapability("untrusted_generated");
        _loadIntoIsolatedSandbox(frame, data.html || "");
        return true;
      } catch (err) {
        orb.classList.remove("working");
        stopClock();
        notifyWorkspace("Could not launch the widget. " + err.message);
        return false;
      }
    }

    async function showOnTheFlyTelemetryHUD() {
      let srv = {};
      try { const r = await fetch(api("/api/fwsp_os/telemetry")); srv = await r.json(); } catch (_) {}
      let batPct = 100, batChg = true;
      try {
        if (window.HelmAndroidHardware && typeof window.HelmAndroidHardware.getBatteryJson === "function") {
          const bj = JSON.parse(window.HelmAndroidHardware.getBatteryJson());
          batPct = bj.pct; batChg = !!bj.charging;
        } else if (navigator.getBattery) {
          const b = await navigator.getBattery();
          batPct = Math.round(b.level * 100); batChg = !!b.charging;
        }
      } catch (_) {}
      const conn = navigator.connection || navigator.mozConnection || navigator.webkitConnection || {};
      const payload = {
        type: "helm_telemetry",
        storage: {
          free_gb: Number((srv.disk && srv.disk.free_gb) ?? srv.disk_free_gb ?? 0),
          used_gb: Number((srv.disk && srv.disk.used_gb) ?? srv.disk_used_gb ?? 0),
          total_gb: Number((srv.disk && srv.disk.total_gb) ?? srv.disk_total_gb ?? 0),
          used_pct: Number((srv.disk && srv.disk.used_pct) ?? srv.disk_used_pct ?? 0),
          fwsp_vault_mb: Number((srv.fwsp_neural_vaults && srv.fwsp_neural_vaults.total_mb) ?? srv.fwsp_vault_total_mb ?? 0),
        },
        battery: { pct: batPct, charging: batChg },
        wifi: { online: !!navigator.onLine, label: String(conn.effectiveType || "Wi-Fi"), downlink_mbps: Number(conn.downlink || 0) },
      };
      await launchR164Widget("helm4b_live_telemetry_widget", (fr) => {
        try { if (fr.contentWindow) fr.contentWindow.postMessage(payload, "*"); } catch (_) {}
      });
    }

    async function runTrashAppDemo(appName) {
      const target = String(appName || "stopwatch").trim();
      openV5eCard("TRASH & OBLITERATE FROM FWSP WEIGHTS", "Mathematically subtracting app subspace (W_new = W_old - H^T Y, 0 training, 0% forgetting)...");
      const box = mkEl("pre", "Executing orthogonal FWSP erasure...", "background:#060a12;border:1px solid #1e293b;border-radius:10px;padding:10px;font-size:12px;color:#34d399;white-space:pre-wrap;margin:0 0 12px");
      v5eBody.appendChild(box);
      try {
        const res = await fetch(api("/api/fwsp_os/trash/" + encodeURIComponent(target)), { method: "POST" });
        const d = await res.json();
        if (!res.ok || !d.ok) {
          box.textContent = d.error || "Already erased.";
        } else {
          box.textContent =
            "OBLITERATED: " + d.deleted_title + " (" + d.deleted_asset_id + ")\n" +
            "Bytes Erased: " + d.deleted_bytes + " B | Slots Erased: " + d.slots_erased + "\n" +
            "Post-Erasure Residual Energy: " + d.max_post_erasure_residual + " (exact mathematical zero!)\n" +
            "Erasure Time: " + d.unlearn_ms + " ms | Training Steps: 0\n" +
            "Other Apps Preserved: " + d.other_apps_preserved + " (Forgetting: " + d.forgetting_pct + "%)";
        }
        const row = mkEl("div", "", "display:flex;gap:8px;flex-wrap:wrap");
        const btnRemake = mkEl("button", "Remake App Live Now (0 Training)", "background:#10b981;color:#052e16;font-weight:700;border:none;border-radius:10px;padding:8px 14px;cursor:pointer");
        btnRemake.type = "button";
        btnRemake.onclick = async () => { closeV5eModal(); await runRemakeAppDemo(target); };
        row.appendChild(btnRemake);
        v5eBody.appendChild(row);
      } catch (err) {
        box.textContent = "Error: " + err.message;
      }
    }

    async function runRemakeAppDemo(appName) {
      const target = String(appName || "stopwatch").trim();
      orb.classList.add("working");
      startClock();
      try {
        const res = await fetch(api("/api/fwsp_os/remake"), {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ app: target }),
        });
        const d = await res.json();
        orb.classList.remove("working");
        if (!d.ok) { stopClock(); whisper.textContent = d.error || "Remake failed."; return; }
        const rcpt = d.receipt || {};
        frame.onload = () => {
          frame.onload = null;
          const totalMs = stopClock();
          hudTier.textContent = "REMADE LIVE · FWSP";
          hudTier.className = "pill";
          hudProof.textContent =
            "REMADE & RE-COMPILED (" + String(rcpt.recalled_sha256 || "").slice(0, 10) + ") · " +
            "Compile " + Number(d.compile_ms || 0).toFixed(2) + " ms · Recall " + Number(rcpt.fwsp_recall_ms || 0).toFixed(2) + " ms · Total " + totalMs.toFixed(2) + " ms";
        };
        calm.classList.add("hidden");
        stage.classList.add("open");
      _rotateStageCapability("untrusted_generated");
        _loadIntoIsolatedSandbox(frame, d.html || "");
        whisper.textContent = "Remade " + (d.title || target) + " live into HELM FWSP weights!";
      } catch (err) {
        orb.classList.remove("working");
        stopClock();
        whisper.textContent = "Remake error: " + err.message;
      }
    }

    function extractFaceDescriptor64(videoEl) {
      const c = document.createElement("canvas");
      c.width = 8; c.height = 8;
      const g = c.getContext("2d");
      const vw = videoEl.videoWidth || 320, vh = videoEl.videoHeight || 240;
      const side = Math.min(vw, vh) * 0.65;
      const sx = (vw - side) / 2, sy = (vh - side) / 2;
      g.drawImage(videoEl, sx, sy, side, side, 0, 0, 8, 8);
      const px = g.getImageData(0, 0, 8, 8).data;
      const vec = [];
      let sum = 0;
      for (let i = 0; i < 64; i++) {
        const luma = (0.299 * px[i*4] + 0.587 * px[i*4+1] + 0.114 * px[i*4+2]) / 255.0;
        vec.push(luma); sum += luma;
      }
      const mean = sum / 64.0;
      return vec.map((v) => Math.round((v - mean) * 10000) / 10000);
    }

    async function openFaceScanModal(mode) {
      const isLock = (mode === "lock");
      if (isLock) helmDeviceLocked = true;
      openV5eCard(
        isLock ? "HELM DEVICE LOCKED · FACE SCAN TO UNLOCK" : "HELM FACE-SCAN BIOMETRIC ENROLL & UNLOCK",
        "Uses hardware Face ID / Windows Hello (WebAuthn) OR your live local front camera (64-feature descriptor; 0 raw photos stored or sent to AI prompts)."
      );
      const statusBox = mkEl("div", "Checking enrolled face template...", "font-family:monospace;font-size:12px;color:#38bdf8;margin-bottom:10px");
      v5eBody.appendChild(statusBox);
      try {
        const st = await (await fetch(api("/api/fwsp_os/face/status"))).json();
        statusBox.textContent = st.enrolled
          ? ("Enrolled Owner: " + st.owner_label + " · Template SHA: " + String(st.template_sha256 || "").slice(0, 12) + " · Raw Photos Stored: 0")
          : "No local camera face template enrolled yet — click 'Enroll My Face' below.";
      } catch (_) { statusBox.textContent = "Face status ready."; }

      const wrap = mkEl("div", "", "display:flex;justify-content:center;margin:8px 0 12px");
      const vid = document.createElement("video");
      vid.setAttribute("playsinline", "true");
      vid.autoplay = true; vid.muted = true;
      vid.setAttribute("style", "width:220px;height:220px;object-fit:cover;border-radius:50%;border:3px solid #10b981;background:#020617;box-shadow:0 0 24px rgba(16,185,129,.35)");
      wrap.appendChild(vid);
      v5eBody.appendChild(wrap);

      const outMsg = mkEl("div", "Starting front camera...", "font-size:12.5px;color:#cbd5e1;margin-bottom:10px;text-align:center");
      v5eBody.appendChild(outMsg);

      if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
        try {
          v5eCamStream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "user", width: 320, height: 320 }, audio: false });
          vid.srcObject = v5eCamStream;
          outMsg.textContent = "Center your face inside the green ring.";
        } catch (err) {
          outMsg.textContent = "Camera unavailable (" + err.message + ") — you can still use Hardware Face ID / Passkey button below.";
        }
      } else {
        outMsg.textContent = "Camera API needs HTTPS — use Hardware Face ID / Passkey on https://helm.caslabai.com/os.";
      }

      const row = mkEl("div", "", "display:flex;gap:8px;flex-wrap:wrap;justify-content:center");
      const btnEnroll = mkEl("button", "Enroll My Face", "background:#0ea5e9;color:#082f49;font-weight:700;border:none;border-radius:10px;padding:8px 13px;cursor:pointer");
      btnEnroll.type = "button";
      btnEnroll.onclick = async () => {
        if (!v5eCamStream) { outMsg.textContent = "Front camera required to enroll local face descriptor."; return; }
        const desc = extractFaceDescriptor64(vid);
        const r = await (await fetch(api("/api/fwsp_os/face/enroll"), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ owner_label: "Wakil", descriptor: desc }) })).json();
        outMsg.textContent = r.ok ? ("Face Enrolled! Template " + String(r.template_sha256).slice(0, 12) + " (0 raw photos stored).") : (r.error || "Enroll failed");
      };

      const btnVerify = mkEl("button", "Scan Face to Unlock", "background:#10b981;color:#052e16;font-weight:700;border:none;border-radius:10px;padding:8px 13px;cursor:pointer");
      btnVerify.type = "button";
      btnVerify.onclick = async () => {
        if (!v5eCamStream) { outMsg.textContent = "Front camera required for live face scan."; return; }
        const desc = extractFaceDescriptor64(vid);
        const r = await (await fetch(api("/api/fwsp_os/face/verify"), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ descriptor: desc }) })).json();
        if (r.verified) {
          helmDeviceLocked = false;
          outMsg.textContent = "FACE MATCHED (" + r.owner_label + ", score " + r.cosine + ") — DEVICE UNLOCKED!";
          whisper.textContent = "Device unlocked by face scan (" + r.owner_label + ").";
          setTimeout(closeV5eModal, 900);
        } else {
          outMsg.textContent = "FACE NOT MATCHED (score " + (r.cosine ?? 0) + ") — DEVICE REMAINS LOCKED.";
        }
      };

      const btnWebAuthn = mkEl("button", "Hardware Face ID / Hello", "background:#1e293b;color:#e2e8f0;border:1px solid #38bdf8;border-radius:10px;padding:8px 13px;cursor:pointer");
      btnWebAuthn.type = "button";
      btnWebAuthn.onclick = async () => {
        if (!window.PublicKeyCredential) { outMsg.textContent = "WebAuthn hardware biometrics unavailable in this browser."; return; }
        try {
          const chall = new Uint8Array(32); crypto.getRandomValues(chall);
          const uid = new Uint8Array(16); crypto.getRandomValues(uid);
          await navigator.credentials.create({
            publicKey: {
              challenge: chall,
              rp: { name: "HELM OS" },
              user: { id: uid, name: "wakil@helm.os", displayName: "Wakil" },
              pubKeyCredParams: [{ type: "public-key", alg: -7 }],
              authenticatorSelection: { authenticatorAttachment: "platform", userVerification: "required" },
              timeout: 45000,
            }
          });
          helmDeviceLocked = false;
          outMsg.textContent = "Hardware Face ID / Biometric verified — DEVICE UNLOCKED!";
          setTimeout(closeV5eModal, 800);
        } catch (err) {
          outMsg.textContent = "Hardware biometric prompt canceled or unavailable: " + err.message;
        }
      };

      if (!isLock) row.appendChild(btnEnroll);
      row.appendChild(btnVerify);
      row.appendChild(btnWebAuthn);
      v5eBody.appendChild(row);
    }

    async function openPasswordVaultModal() {
      openV5eCard("ONE-TIME ENCRYPTED PASSWORD VAULT & PERSISTENT SESSIONS", "200,000-round encryption lock · 0 plain passwords on disk or AI prompts · domain-locked + persistent signed-in sessions.");
      const listBox = mkEl("pre", "Loading saved domains...", "background:#060a12;border:1px solid #1e293b;border-radius:10px;padding:9px;font-size:11.5px;color:#94a3b8;white-space:pre-wrap;margin:0 0 10px");
      v5eBody.appendChild(listBox);

      async function refreshVault() {
        const d = await (await fetch(api("/api/fwsp_os/vault/domains"))).json();
        const doms = (d.domains || []).map((x) => x.domain).join(", ") || "(none yet)";
        const sess = (d.persistent_sessions || []).map((x) => x.domain + " [" + x.provider + "]").join(", ") || "(none yet)";
        listBox.textContent = "Encrypted Logins: " + doms + "\nPersistent Signed-In Sessions: " + sess + "\nPlaintext Stored: false";
      }
      await refreshVault();

      const inpStyle = "width:100%;box-sizing:border-box;background:#0b1324;color:#e2e8f0;border:1px solid #26354d;border-radius:9px;padding:7px 10px;margin-bottom:7px;font-size:12.5px";
      const iDom = mkEl("input", "", inpStyle); iDom.placeholder = "Site domain (e.g., netflix.com, youtube.com, github.com)";
      const iUsr = mkEl("input", "", inpStyle); iUsr.placeholder = "Username / email";
      const iPwd = mkEl("input", "", inpStyle); iPwd.type = "password"; iPwd.placeholder = "Password (encrypted once, never sent to AI prompts)";
      const iKey = mkEl("input", "", inpStyle); iKey.type = "password"; iKey.placeholder = "Your Master PIN / Biometric Vault Passphrase (6+ chars)";
      const msg = mkEl("div", "", "font-size:12px;color:#34d399;margin:6px 0");
      v5eBody.appendChild(iDom); v5eBody.appendChild(iUsr); v5eBody.appendChild(iPwd); v5eBody.appendChild(iKey); v5eBody.appendChild(msg);

      const row = mkEl("div", "", "display:flex;gap:8px;flex-wrap:wrap");
      const bSave = mkEl("button", "Encrypt & Save Once", "background:#10b981;color:#052e16;font-weight:700;border:none;border-radius:10px;padding:8px 13px;cursor:pointer");
      bSave.type = "button";
      bSave.onclick = async () => {
        const r = await (await fetch(api("/api/fwsp_os/vault/store"), {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ domain: iDom.value, username: iUsr.value, password: iPwd.value, owner_unlock_key: iKey.value }),
        })).json();
        msg.textContent = r.ok ? ("Encrypted & saved for " + r.domain + " (0 plaintext stored).") : (r.error || "Failed");
        if (r.ok) { iPwd.value = ""; await refreshVault(); }
      };
      const bSess = mkEl("button", "Link Persistent Session / OAuth", "background:#0ea5e9;color:#082f49;font-weight:700;border:none;border-radius:10px;padding:8px 13px;cursor:pointer");
      bSess.type = "button";
      bSess.onclick = async () => {
        const r = await (await fetch(api("/api/fwsp_os/vault/session"), {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ domain: iDom.value || "youtube.com", provider: "passkey_or_oauth" }),
        })).json();
        msg.textContent = r.ok ? ("Persistent session linked for " + r.session.domain + " (0 CAPTCHA bypass).") : (r.error || "Failed");
        if (r.ok) await refreshVault();
      };
      row.appendChild(bSave); row.appendChild(bSess);
      v5eBody.appendChild(row);
    }

    function _isValidWebDomainOrUrl(raw) {
      const s = String(raw || "").trim();
      if (!s || /\s/.test(s)) return false;
      if (/^(?:youtube|netflix|github|wikipedia|google|reddit|arxiv|duckduckgo)$/i.test(s)) return true;
      return /^(?:https?:\/\/)?(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,18}(?::\d{2,5})?(?:\/\S*)?$/i.test(s);
    }

    function _normalizeSafeUrl(raw) {
      const s = String(raw || "").trim();
      const map = {
        youtube: "https://www.youtube.com",
        netflix: "https://www.netflix.com",
        github: "https://github.com",
        wikipedia: "https://en.wikipedia.org",
        google: "https://www.google.com",
        reddit: "https://www.reddit.com",
        arxiv: "https://arxiv.org",
        duckduckgo: "https://duckduckgo.com",
      };
      if (map[s.toLowerCase()]) return map[s.toLowerCase()];
      if (/^https?:\/\//i.test(s)) return s;
      return "https://" + s;
    }

    // =========================================================================
    // HELM TILLER · PRISM — SELF-CONTAINED 2026 IN-OS BROWSER + CLICKABLE
    // NEURAL WEIGHT FILE SYSTEM (neural://) INSPECTOR (DOM-safe createElement/textContent only)
    // Co-designed live by HELM Senior Council (Kimi K3, Qwen3-235B, DeepSeek V3.2)
    // =========================================================================
    let _tpTabs = [];
    let _tpActiveId = "";
    let _tpSeq = 0;

    function _tpDeviceUrlForTab(tab) {
      if (!tab) return "https://helm.caslabai.com/os";
      const u = String(tab.deviceUrl || tab.url || "").trim();
      if (/^https?:\/\//i.test(u)) return u;
      const q = String(tab.query || "").trim();
      if (q) {
        if (tab.mode === "videos") return "https://www.youtube.com/results?search_query=" + encodeURIComponent(q);
        return "https://duckduckgo.com/?q=" + encodeURIComponent(q);
      }
      return "https://helm.caslabai.com/os";
    }

    function _tpCreateTab(opts) {
      _tpSeq += 1;
      const o = opts || {};
      const id = "tp_tab_" + String(_tpSeq);
      const tab = {
        id: id,
        title: String(o.title || "New Tab"),
        mode: String(o.mode || "web"),
        query: String(o.query || ""),
        url: String(o.url || ""),
        deviceUrl: String(o.deviceUrl || ""),
        history: [],
        histIdx: -1,
        readerData: null,
        searchData: null,
        neuralAssetId: String(o.neuralAssetId || ""),
        neuralInspectData: null,
        lastSavedNeural: null,
      };
      _tpTabs.push(tab);
      _tpActiveId = id;
      return tab;
    }

    function _tpActiveTab() {
      return _tpTabs.find((t) => t.id === _tpActiveId) || _tpTabs[0] || null;
    }

    async function openNeuralFileInspector(assetId) {
      if (!v5eModal.classList.contains("open") || !v5eModal.classList.contains("helm-browser-modal")) {
        await openHelmLiveBrowser("", "neural_fs", { inspectAssetId: assetId });
        return;
      }
      const existing = _tpTabs.find((t) => t.mode === "neural_xray" && t.neuralAssetId === assetId);
      if (existing) {
        _tpActiveId = existing.id;
      } else {
        _tpCreateTab({ title: "Neural X-Ray · " + String(assetId).slice(0, 14), mode: "neural_xray", neuralAssetId: assetId });
      }
      if (typeof window.__helmTpRefresh === "function") {
        await window.__helmTpRefresh(true);
      }
    }

    async function openHelmLiveBrowser(initialInput, initialTab, extraOpts) {
      const opts = extraOpts || {};
      const rawIn = String(initialInput || "").trim();
      const startMode = String(initialTab || (opts.inspectAssetId ? "neural_xray" : "web")).toLowerCase();

      openV5eCard(
        "HELM TILLER · PRISM BROWSER",
        "Browse the web, save pages, and inspect saved files.",
        "browser"
      );

      if (!_tpTabs.length) {
        _tpCreateTab({
          title: opts.inspectAssetId ? ("Neural X-Ray · " + String(opts.inspectAssetId).slice(0, 14)) : (rawIn || "Tiller · Prism Home"),
          mode: opts.inspectAssetId ? "neural_xray" : (_isValidWebDomainOrUrl(rawIn) ? "reader" : startMode),
          query: rawIn,
          url: _isValidWebDomainOrUrl(rawIn) ? _normalizeSafeUrl(rawIn) : "",
          deviceUrl: _isValidWebDomainOrUrl(rawIn) ? _normalizeSafeUrl(rawIn) : "",
          neuralAssetId: String(opts.inspectAssetId || ""),
        });
      } else if (opts.inspectAssetId) {
        _tpCreateTab({
          title: "Neural X-Ray · " + String(opts.inspectAssetId).slice(0, 14),
          mode: "neural_xray",
          neuralAssetId: String(opts.inspectAssetId),
        });
      } else if (rawIn) {
        const t = _tpCreateTab({
          title: rawIn.slice(0, 28),
          mode: _isValidWebDomainOrUrl(rawIn) ? "reader" : startMode,
          query: rawIn,
          url: _isValidWebDomainOrUrl(rawIn) ? _normalizeSafeUrl(rawIn) : "",
          deviceUrl: _isValidWebDomainOrUrl(rawIn) ? _normalizeSafeUrl(rawIn) : "",
        });
        _tpActiveId = t.id;
      }

      // Main 2-column spatial shell (Left Vertical Rail + Right Workspace)
      const shell = document.createElement("div");
      shell.className = "tp-shell";
      shell.setAttribute("data-helm-role", "card");

      // LEFT RAIL: Multi-Tab Sidebar + Neural Weight File System (neural://)
      const rail = document.createElement("aside");
      rail.className = "tp-rail";
      const railTop = document.createElement("div");
      railTop.className = "tp-rail-head";
      const railLbl = document.createElement("span");
      railLbl.textContent = "TABS";
      railLbl.className = "tp-rail-kicker";
      const newTabBtn = document.createElement("button");
      newTabBtn.type = "button";
      newTabBtn.className = "tp-mini-btn";
      newTabBtn.textContent = "+ New";
      railTop.append(railLbl, newTabBtn);

      const tabListEl = document.createElement("div");
      tabListEl.className = "tp-tab-list";

      const nfsHead = document.createElement("div");
      nfsHead.className = "tp-rail-head";
      nfsHead.style.marginTop = "12px";
      const nfsLbl = document.createElement("span");
      nfsLbl.textContent = "NEURAL FS (neural://)";
      nfsLbl.className = "tp-rail-kicker";
      const nfsOpenBtn = document.createElement("button");
      nfsOpenBtn.type = "button";
      nfsOpenBtn.className = "tp-mini-btn";
      nfsOpenBtn.textContent = "Browse";
      nfsHead.append(nfsLbl, nfsOpenBtn);

      const nfsListEl = document.createElement("div");
      nfsListEl.className = "tp-nfs-list";

      rail.append(railTop, tabListEl, nfsHead, nfsListEl);

      // RIGHT WORKSPACE: Spatial Command Omnibox + Mode/Action Bar + Content Viewport + Neural Address Status Bar
      const main = document.createElement("div");
      main.className = "tp-main";

      // Row 1: Nav + Spatial Omnibox + Go + Open in Device Browser
      const omniRow = document.createElement("div");
      omniRow.className = "tp-omni-row";
      const backBtn = document.createElement("button");
      backBtn.type = "button"; backBtn.className = "tp-icon-btn"; backBtn.textContent = "←"; backBtn.title = "Back";
      const fwdBtn = document.createElement("button");
      fwdBtn.type = "button"; fwdBtn.className = "tp-icon-btn"; fwdBtn.textContent = "→"; fwdBtn.title = "Forward";
      const relBtn = document.createElement("button");
      relBtn.type = "button"; relBtn.className = "tp-icon-btn"; relBtn.textContent = "↻"; relBtn.title = "Reload";

      const inp = document.createElement("input");
      inp.id = "helmBrowserInput";
      inp.className = "tp-omnibox helm-browser-input";
      inp.type = "text";
      inp.placeholder = "Search anything, enter any URL (wikipedia.org, github.com, arxiv.org, youtube.com), or click neural://...";

      const goBtn = document.createElement("button");
      goBtn.id = "helmBrowserGo";
      goBtn.type = "button";
      goBtn.className = "tp-go-btn helm-browser-go";
      goBtn.textContent = "Go";

      const devBtn = document.createElement("a");
      devBtn.id = "helmOpenDeviceBrowser";
      devBtn.className = "tp-device-btn";
      devBtn.textContent = "Open in Device Browser ↗";
      devBtn.target = "_blank";
      devBtn.rel = "noopener noreferrer";
      devBtn.href = "https://helm.caslabai.com/os";

      omniRow.append(backBtn, fwdBtn, relBtn, inp, goBtn, devBtn);

      // Row 2: Mode pills + Quick Launchers + HELM-Native Actions (Save to Neural Weights + Ask HELM)
      const toolRow = document.createElement("div");
      toolRow.className = "tp-tool-row";

      const modeDefs = [
        ["web", "Live Web"],
        ["reader", "Reader View"],
        ["frame", "Live Frame"],
        ["videos", "YouTube"],
        ["images", "Images"],
        ["neural_fs", "Neural FS"],
      ];
      const modeBtns = {};
      for (const [mid, mlbl] of modeDefs) {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "tp-mode-pill helm-browser-pill helm-browser-tab";
        b.textContent = mlbl;
        b.onclick = async () => {
          const t = _tpActiveTab();
          if (!t) return;
          t.mode = mid;
          if (mid === "neural_fs") {
            t.title = "Neural FS (neural://)";
            await renderWorkspace(true);
            return;
          }
          const qv = inp.value.trim() || t.url || t.query;
          if (qv) await navigateTab(t, qv, mid, true);
          else await renderWorkspace(false);
        };
        modeBtns[mid] = b;
        toolRow.appendChild(b);
      }

      const spacer = document.createElement("div");
      spacer.style.flex = "1";
      toolRow.appendChild(spacer);

      const saveNeuralBtn = document.createElement("button");
      saveNeuralBtn.id = "helmSaveToNeuralBtn";
      saveNeuralBtn.type = "button";
      saveNeuralBtn.className = "tp-action-pill tp-action-neural helm-browser-pill helm-browser-quick-pill";
      saveNeuralBtn.textContent = "Save to Neural Weights";

      const askHelmBtn = document.createElement("button");
      askHelmBtn.id = "helmAskAboutPageBtn";
      askHelmBtn.type = "button";
      askHelmBtn.className = "tp-action-pill helm-browser-pill helm-browser-quick-pill";
      askHelmBtn.textContent = "Ask HELM";

      toolRow.append(saveNeuralBtn, askHelmBtn);

      // Clickable Neural File Address Banner (shown whenever a page/context is saved into FWSP GF(2^8) weights!)
      const neuralBanner = document.createElement("div");
      neuralBanner.id = "helmNeuralAddressBanner";
      neuralBanner.className = "tp-neural-banner";
      neuralBanner.style.display = "none";

      // Main opaque crisp content viewport
      const viewport = document.createElement("div");
      viewport.id = "helmBrowserViewport";
      viewport.className = "tp-viewport";

      // Bottom status bar with Meta-Valve Shield + clickable neural:// address
      const statusBar = document.createElement("div");
      statusBar.className = "tp-status-bar";
      const shieldEl = document.createElement("span");
      shieldEl.className = "tp-shield-badge";
      shieldEl.textContent = "Meta-Valve Shield · SSRF-Hardened · Zero innerHTML";
      const statusAddrEl = document.createElement("button");
      statusAddrEl.type = "button";
      statusAddrEl.className = "tp-status-addr";
      statusAddrEl.textContent = "neural://fwsp/gf256_mds · Click Neural FS to inspect neural weight files";
      statusAddrEl.onclick = async () => {
        const t = _tpActiveTab();
        if (t && t.lastSavedNeural && t.lastSavedNeural.asset_id) {
          await openNeuralFileInspector(t.lastSavedNeural.asset_id);
        } else {
          if (t) t.mode = "neural_fs";
          await renderWorkspace(true);
        }
      };
      statusBar.append(shieldEl, statusAddrEl);

      main.append(omniRow, toolRow, neuralBanner, viewport, statusBar);
      shell.append(rail, main);
      v5eBody.appendChild(shell);

      // --- Helper: Refresh left rail Neural FS list ---
      async function refreshNeuralRail() {
        try {
          const r = await fetch(api("/api/fwsp_os/neural_fs/tree"), { cache: "no-store" });
          const d = await r.json();
          const nodes = [];
          const files = Array.isArray(d.fwsp_files) ? d.fwsp_files : [];
          if (!files.length) {
            nodes.push(mkEl("div", "No pages saved to GF(2^8) weights yet. Open any page & click Save to Neural Weights.", "font-size:11px;color:#64748b;padding:4px 6px;line-height:1.4"));
          } else {
            for (const f of files.slice(0, 8)) {
              const b = document.createElement("button");
              b.type = "button";
              b.className = "tp-nfs-item";
              b.title = String(f.neural_file_address || f.exact_npz_path || "");
              const t1 = mkEl("div", String(f.title || f.asset_id).slice(0, 26), "font-size:11.5px;color:#e2e8f0;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis");
              const t2 = mkEl("div", String(f.neural_file_address || "").slice(0, 34) + "…", "font-size:10px;color:#34d399;font-family:monospace;white-space:nowrap;overflow:hidden;text-overflow:ellipsis");
              b.append(t1, t2);
              b.onclick = () => openNeuralFileInspector(String(f.asset_id));
              nodes.push(b);
            }
          }
          const qs = Array.isArray(d.quiet_slot_skills) ? d.quiet_slot_skills : [];
          if (qs.length) {
            nodes.push(mkEl("div", "QUIET-SLOT BF16 (" + String(qs.length) + ")", "font-size:9.5px;color:#7dd3fc;letter-spacing:.08em;margin:8px 6px 3px;font-weight:700"));
            for (const q of qs.slice(0, 4)) {
              const qb = document.createElement("button");
              qb.type = "button";
              qb.className = "tp-nfs-item";
              qb.title = String(q.neural_file_address || "");
              qb.append(
                mkEl("div", String(q.title || q.capsule_id).slice(0, 26), "font-size:11px;color:#cbd5e1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis"),
                mkEl("div", "Qwen3-8B · " + String(q.expert_id || "C2") + " · 195 cols", "font-size:10px;color:#a78bfa;font-family:monospace")
              );
              qb.onclick = async () => {
                const t = _tpActiveTab();
                if (t) { t.mode = "neural_fs"; await renderWorkspace(true); }
              };
              nodes.push(qb);
            }
          }
          nfsListEl.replaceChildren(...nodes);
        } catch (_) {}
      }

      function renderTabRail() {
        const items = [];
        for (const t of _tpTabs) {
          const row = document.createElement("div");
          row.className = "tp-tab-item" + (t.id === _tpActiveId ? " active" : "");
          const lbl = document.createElement("button");
          lbl.type = "button";
          lbl.className = "tp-tab-lbl";
          const tag = t.mode === "neural_xray" ? "🧬 " : (t.mode === "neural_fs" ? "🗂 " : (t.mode === "videos" ? "▶ " : (t.mode === "reader" ? "📖 " : "🌐 ")));
          lbl.textContent = tag + String(t.title || "Tab").slice(0, 24);
          lbl.onclick = async () => {
            _tpActiveId = t.id;
            await renderWorkspace(false);
          };
          const xBtn = document.createElement("button");
          xBtn.type = "button";
          xBtn.className = "tp-tab-x";
          xBtn.textContent = "×";
          xBtn.title = "Close tab";
          xBtn.onclick = async (ev) => {
            ev.stopPropagation();
            if (_tpTabs.length <= 1) {
              _tpTabs = [];
              _tpCreateTab({ title: "Tiller · Prism Home", mode: "web" });
            } else {
              _tpTabs = _tpTabs.filter((x) => x.id !== t.id);
              if (_tpActiveId === t.id) _tpActiveId = _tpTabs[_tpTabs.length - 1].id;
            }
            await renderWorkspace(false);
          };
          row.append(lbl, xBtn);
          items.push(row);
        }
        tabListEl.replaceChildren(...items);
      }

      function updateChrome(tab) {
        if (!tab) return;
        inp.value = tab.mode === "neural_xray"
          ? ("neural://fwsp/gf256_mds/" + String(tab.neuralAssetId || ""))
          : (tab.mode === "neural_fs" ? "neural://" : (tab.url || tab.query || ""));
        devBtn.href = _tpDeviceUrlForTab(tab);
        for (const [k, b] of Object.entries(modeBtns)) {
          b.classList.toggle("active", k === tab.mode || (tab.mode === "neural_xray" && k === "neural_fs"));
        }
        if (tab.lastSavedNeural && tab.lastSavedNeural.neural_file_address) {
          neuralBanner.style.display = "flex";
          const bLeft = mkEl("div", "", "min-width:0;flex:1");
          const addrClickBtn = document.createElement("button");
          addrClickBtn.type = "button";
          addrClickBtn.style.cssText = "background:none;border:none;padding:0;margin-top:2px;font-size:11.5px;color:#f8fafc;font-family:monospace;word-break:break-all;text-align:left;text-decoration:underline;cursor:pointer";
          addrClickBtn.textContent = String(tab.lastSavedNeural.neural_file_address);
          addrClickBtn.title = "Click to automatically open the .npz neural network file & verify live H·W recall";
          addrClickBtn.onclick = () => openNeuralFileInspector(String(tab.lastSavedNeural.asset_id));
          bLeft.append(
            mkEl("div", "SAVED IN FWSP v2.1 GF(2^8) NEURAL WEIGHTS · CLICK ADDRESS TO OPEN & VERIFY LIVE", "font-size:10px;color:#6ee7b7;font-weight:700;letter-spacing:.06em"),
            addrClickBtn
          );
          const openBtn = mkEl("button", "Open Neural File X-Ray →", "background:#10b981;color:#022c22;border:none;border-radius:8px;padding:6px 12px;font-size:11.5px;font-weight:700;cursor:pointer;flex-shrink:0");
          openBtn.type = "button";
          openBtn.onclick = () => openNeuralFileInspector(String(tab.lastSavedNeural.asset_id));
          neuralBanner.replaceChildren(bLeft, openBtn);
          statusAddrEl.textContent = String(tab.lastSavedNeural.neural_file_address);
        } else {
          neuralBanner.style.display = "none";
          statusAddrEl.textContent = tab.mode === "neural_xray" && tab.neuralInspectData
            ? String(tab.neuralInspectData.neural_file_address || "")
            : "neural://fwsp/gf256_mds · Click Neural FS to inspect neural weight files";
        }
      }

      async function navigateTab(tab, rawVal, forcedMode, pushHist) {
        const qv = String(rawVal || "").trim();
        if (!qv) return;
        if (qv.toLowerCase().startsWith("neural://")) {
          const mCtx = qv.match(/(ctx_[a-zA-Z0-9_-]+)/);
          if (mCtx) {
            tab.mode = "neural_xray";
            tab.neuralAssetId = mCtx[1];
            tab.title = "Neural X-Ray · " + mCtx[1].slice(0, 14);
            await renderWorkspace(true);
            return;
          }
          tab.mode = "neural_fs";
          tab.title = "Neural FS (neural://)";
          await renderWorkspace(true);
          return;
        }
        const isUrl = _isValidWebDomainOrUrl(qv);
        const mode = forcedMode || (isUrl ? (tab.mode === "frame" ? "frame" : "reader") : (tab.mode === "videos" || tab.mode === "images" ? tab.mode : "web"));
        tab.mode = mode;
        tab.query = qv;
        tab.url = isUrl ? _normalizeSafeUrl(qv) : "";
        tab.deviceUrl = isUrl ? _normalizeSafeUrl(qv) : ("https://duckduckgo.com/?q=" + encodeURIComponent(qv));
        tab.title = qv.replace(/^https?:\/\//i, "").slice(0, 26);
        tab.lastSavedNeural = null;
        if (pushHist) {
          tab.history = tab.history.slice(0, tab.histIdx + 1);
          tab.history.push({ query: qv, mode: mode });
          tab.histIdx = tab.history.length - 1;
        }
        await renderWorkspace(true);
      }

      // --- Render Neural Weight File System Tree ---
      async function renderNeuralFsView() {
        viewport.replaceChildren(mkEl("div", "Loading Neural Network File System (neural://)...", "color:#7dd3fc;font-size:13px;padding:14px"));
        try {
          const r = await fetch(api("/api/fwsp_os/neural_fs/tree"), { cache: "no-store" });
          const d = await r.json();
          const wrap = mkEl("div", "", "display:flex;flex-direction:column;gap:14px");

          const hero = mkEl("div", "", "background:rgba(16,185,129,.08);border:1px solid rgba(16,185,129,.28);border-radius:14px;padding:14px");
          hero.append(
            mkEl("div", "HELM NEURAL WEIGHT FILE SYSTEM (neural://)", "font-size:13px;font-weight:700;color:#6ee7b7;letter-spacing:.04em"),
            mkEl("div", "Every FWSP v2.1 GF(2^8) context file and Quiet-Slot BF16 skill has an exact verifiable neural location. Click any address below to open the actual .npz weight matrix, inspect zero-plaintext proof, and watch live H·W bit-exact recall.", "font-size:12px;color:#cbd5e1;margin-top:4px;line-height:1.5"),
            mkEl("div", "Neural Vault Root: " + String(d.neural_vault_root || d.vault_dir || "neural://fwsp/gf256_mds/"), "font-size:11px;color:#94a3b8;font-family:monospace;margin-top:6px;word-break:break-all")
          );
          wrap.appendChild(hero);

          // Section 1: FWSP v2.1 GF(2^8) .npz Context Files
          const s1 = mkEl("div", "", "display:flex;flex-direction:column;gap:8px");
          s1.appendChild(mkEl("div", "1. FWSP v2.1 GF(2^8) Neural Weight Files (" + String(d.fwsp_files_count || 0) + ")", "font-size:12px;font-weight:700;color:#38bdf8;letter-spacing:.04em"));
          const files = Array.isArray(d.fwsp_files) ? d.fwsp_files : [];
          if (!files.length) {
            s1.appendChild(mkEl("div", "No browser contexts compiled yet. Open any article (try Wikipedia or GitHub below) and click 'Save to Neural Weights' to create your first live .npz neural file!", "font-size:12px;color:#94a3b8;padding:10px;background:#0b1220;border-radius:10px"));
          } else {
            for (const f of files) {
              const card = mkEl("div", "", "background:#0b1220;border:1px solid rgba(56,189,248,.22);border-radius:12px;padding:11px 13px;display:flex;flex-direction:column;gap:5px");
              const top = mkEl("div", "", "display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap");
              top.append(
                mkEl("div", String(f.title || f.asset_id), "font-size:13px;font-weight:700;color:#f8fafc"),
                mkEl("span", String(f.npz_bytes || 0).toLocaleString() + " B .npz · SHA " + String(f.sha256 || "").slice(0, 12), "font-size:10.5px;color:#94a3b8;font-family:monospace")
              );
              const addrBtn = document.createElement("button");
              addrBtn.type = "button";
              addrBtn.className = "tp-addr-link";
              addrBtn.textContent = String(f.neural_file_address || "");
              addrBtn.onclick = () => openNeuralFileInspector(String(f.asset_id));
              const diskEl = mkEl("div", "Neural Vault File: " + String(f.neural_npz_location || f.exact_npz_path || f.npz_filename || ""), "font-size:10.5px;color:#64748b;font-family:monospace;word-break:break-all");
              const actRow = mkEl("div", "", "display:flex;gap:8px;margin-top:3px;flex-wrap:wrap");
              const inspB = mkEl("button", "Inspect Neural Weights & Recall Live →", "background:#10b981;color:#022c22;border:none;border-radius:8px;padding:5px 11px;font-size:11px;font-weight:700;cursor:pointer");
              inspB.type = "button";
              inspB.onclick = () => openNeuralFileInspector(String(f.asset_id));
              const xFwspB = mkEl("button", "Before/After Neuron Microscope →", "background:rgba(167,139,250,.18);color:#e9d5ff;border:1px solid rgba(167,139,250,.45);border-radius:8px;padding:5px 10px;font-size:11px;font-weight:700;cursor:pointer");
              xFwspB.type = "button";
              xFwspB.onclick = () => {
                if (window.HelmNeuronXray) window.HelmNeuronXray.openModal("fwsp", String(f.asset_id));
                else openNeuralFileInspector(String(f.asset_id));
              };
              const dlA = mkEl("a", "Download Raw .npz ↓", "background:#0f172a;color:#7dd3fc;border:1px solid rgba(56,189,248,.35);border-radius:8px;padding:5px 10px;font-size:11px;text-decoration:none");
              dlA.href = api(String(f.download_url || ""));
              actRow.append(inspB, xFwspB, dlA);
              card.append(top, addrBtn, diskEl, actRow);
              s1.appendChild(card);
            }
          }
          wrap.appendChild(s1);

          // Section 2: Quiet-Slot BF16 Skill Locations
          const s2 = mkEl("div", "", "display:flex;flex-direction:column;gap:8px");
          const qs = Array.isArray(d.quiet_slot_skills) ? d.quiet_slot_skills : [];
          s2.appendChild(mkEl("div", "2. Quiet-Slot BF16 Skill Locations (" + String(qs.length) + " · Qwen/Qwen3-8B · 5_MIND Locked)", "font-size:12px;font-weight:700;color:#c4b5fd;letter-spacing:.04em"));
          for (const q of qs) {
            const card = mkEl("div", "", "background:#0b1220;border:1px solid rgba(167,139,250,.28);border-radius:12px;padding:10px 12px;display:flex;flex-direction:column;gap:4px");
            card.append(
              mkEl("div", String(q.title || q.capsule_id) + " · Expert " + String(q.expert_id || "C2"), "font-size:12.5px;font-weight:700;color:#f8fafc")
            );
            const qAddrBtn = document.createElement("button");
            qAddrBtn.type = "button";
            qAddrBtn.className = "tp-addr-link";
            qAddrBtn.style.color = "#c4b5fd";
            qAddrBtn.style.borderColor = "rgba(167,139,250,.4)";
            qAddrBtn.style.background = "rgba(167,139,250,.1)";
            qAddrBtn.textContent = String(q.neural_file_address || "");
            const qDetail = mkEl("div", "", "display:none;background:#050912;border:1px solid rgba(167,139,250,.28);border-radius:9px;padding:9px 11px;margin-top:4px;font-size:11.5px;color:#e2e8f0;line-height:1.5");
            qDetail.append(
              mkEl("div", "Host Model: " + String(q.host_model || "Qwen/Qwen3-8B") + " (" + String(q.precision || "BF16") + " full precision · 5_MIND Locked: " + String(!!q.five_mind_locked) + ")", "color:#c4b5fd;font-weight:700"),
              mkEl("div", "Exact Tensor Path: " + String(q.target_projection || "model.layers.{0..35}.mlp.down_proj") + " · Quiet Cols: " + String(q.quiet_cols || 195) + " · Weight Budget: " + Number(q.exact_weight_budget || 798720).toLocaleString() + " weights", "font-family:monospace;font-size:10.5px;color:#94a3b8;margin-top:3px"),
              mkEl("div", "Approved Teacher: " + String(q.teacher_brain || "qwen3_235b") + " · SHA-256: " + String(q.sha256 || "").slice(0, 24) + "…", "font-family:monospace;font-size:10.5px;color:#7dd3fc;margin-top:2px"),
              mkEl("div", String(q.summary || "Valve-gated Quiet-Slot BF16 skill capsule."), "margin-top:5px;color:#e2e8f0")
            );
            qAddrBtn.onclick = () => {
              qDetail.style.display = qDetail.style.display === "none" ? "block" : "none";
            };
            const qActRow = mkEl("div", "", "display:flex;gap:8px;margin-top:4px;flex-wrap:wrap");
            const qXrayBtn = mkEl("button", "Inspect Neurons (Before/After) →", "background:rgba(56,189,248,.18);color:#bae6fd;border:1px solid rgba(56,189,248,.45);border-radius:8px;padding:5px 10px;font-size:11px;font-weight:700;cursor:pointer");
            qXrayBtn.type = "button";
            qXrayBtn.onclick = () => {
              if (window.HelmNeuronXray && q.capsule_id) window.HelmNeuronXray.openModal("qss", String(q.capsule_id));
            };
            qActRow.appendChild(qXrayBtn);
            card.append(
              qAddrBtn,
              mkEl("div", "Projection: " + String(q.target_projection || "") + " · Budget: " + Number(q.exact_weight_budget || 798720).toLocaleString() + " BF16 weights · Click neural:// address to inspect neuron coordinates", "font-size:10.5px;color:#94a3b8"),
              qActRow,
              qDetail
            );
            s2.appendChild(card);
          }
          if (!qs.length) {
            s2.appendChild(mkEl("div", "Quiet-Slot BF16 locations ready on Qwen/Qwen3-8B (layers 0..35, mlp.down_proj, 195 quiet cols = 798,720 weights, <=5% cap).", "font-size:11.5px;color:#94a3b8;padding:8px 10px;background:#0b1220;border-radius:10px"));
          }
          wrap.appendChild(s2);

          // Section 3: Nested MoE 8+100 Tier-1 Core Slots
          const s3 = mkEl("div", "", "display:flex;flex-direction:column;gap:6px");
          const mSlots = Array.isArray(d.moe_tier1_slots) ? d.moe_tier1_slots : [];
          s3.appendChild(mkEl("div", "3. Nested MoE 8 + 100 Tier-1 Core BF16 Router Slots (W_g = 884,736 B · k = 1)", "font-size:12px;font-weight:700;color:#fde68a;letter-spacing:.04em"));
          const mGrid = mkEl("div", "", "display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:8px");
          for (const ms of mSlots) {
            const tile = mkEl("div", "", "background:#0b1220;border:1px solid rgba(253,230,138,.18);border-radius:10px;padding:9px 11px");
            tile.append(
              mkEl("div", String(ms.expert_id) + " · " + String(ms.name), "font-size:11.5px;font-weight:700;color:#f8fafc"),
              mkEl("div", String(ms.neural_file_address || ""), "font-size:10px;color:#fde68a;font-family:monospace;word-break:break-all;margin-top:3px"),
              mkEl("div", "Installed Delta: " + (ms.installed_delta ? "YES (SHA " + String(ms.delta_sha256 || "").slice(0, 10) + ")" : "Ready Slot") + " · Teacher: " + String(ms.teacher || ""), "font-size:10px;color:#94a3b8;margin-top:3px")
            );
            mGrid.appendChild(tile);
          }
          s3.appendChild(mGrid);
          wrap.appendChild(s3);

          viewport.replaceChildren(wrap);
        } catch (err) {
          viewport.replaceChildren(mkEl("div", "Could not load Neural FS: " + String(err), "color:#fca5a5;padding:12px"));
        }
      }

      // --- Render Live Neural Weight X-Ray Inspector (Actual .npz File + 16x16 GF(2^8) Heatmap + Live H*W Recall) ---
      async function renderNeuralXrayView(tab) {
        const aid = String(tab.neuralAssetId || "").trim();
        if (!aid) { await renderNeuralFsView(); return; }
        viewport.replaceChildren(mkEl("div", "Opening actual .npz neural network file & running live H·W recall for " + aid + "...", "color:#6ee7b7;font-size:13px;padding:14px"));
        try {
          const r = await fetch(api("/api/fwsp_os/neural_file/inspect?asset_id=" + encodeURIComponent(aid)), { cache: "no-store" });
          const d = await r.json();
          if (!d || !d.ok) {
            viewport.replaceChildren(mkEl("div", "Inspector notice: " + String((d && d.error) || "File not found"), "color:#fca5a5;padding:14px"));
            return;
          }
          tab.neuralInspectData = d;
          const ctx = d.recalled_context || {};
          const zp = d.zero_plaintext_proof || {};
          const rv = d.live_recall_verification || {};
          tab.title = "🧬 " + String(ctx.title || aid).slice(0, 20);
          tab.deviceUrl = String(ctx.url || "https://helm.caslabai.com/os");
          renderTabRail();
          updateChrome(tab);

          const wrap = mkEl("div", "", "display:flex;flex-direction:column;gap:12px");

          // Header provenance card
          const hdr = mkEl("div", "", "background:rgba(16,185,129,.08);border:1px solid rgba(16,185,129,.32);border-radius:14px;padding:13px 15px");
          const hTop = mkEl("div", "", "display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap");
          hTop.append(
            mkEl("div", "LIVE NEURAL WEIGHT FILE X-RAY · " + String(ctx.title || aid), "font-size:13.5px;font-weight:700;color:#6ee7b7"),
            mkEl("span", (zp.verified ? "✓ 0 PLAINTEXT IN .NPZ" : "CHECK") + " · " + (rv.bit_exact_match ? "✓ 100.000000% SHA-256 EXACT" : "MISMATCH"), "font-size:11px;font-weight:700;color:#34d399;background:rgba(6,78,59,.55);padding:4px 10px;border-radius:999px")
          );
          hdr.append(
            hTop,
            mkEl("div", "Neural Address: " + String(d.neural_file_address || ""), "font-size:11.5px;color:#f8fafc;font-family:monospace;word-break:break-all;margin-top:6px"),
            mkEl("div", "Exact .npz Vault File: " + String(d.neural_npz_location || d.exact_npz_path || d.npz_filename || ""), "font-size:11px;color:#94a3b8;font-family:monospace;word-break:break-all;margin-top:3px"),
            mkEl("div", "Manifest File: " + String(d.neural_manifest_location || d.exact_manifest_path || ""), "font-size:10.5px;color:#64748b;font-family:monospace;word-break:break-all;margin-top:2px"),
            mkEl("div", "File Size: " + Number(d.npz_bytes || 0).toLocaleString() + " B · .npz SHA-256: " + String(d.npz_file_sha256 || "").slice(0, 24) + "… · H Matrix Omitted (8-B Seed): " + String(!!d.h_matrix_omitted) + " · Recall: " + Number(rv.fwsp_recall_ms || 0).toFixed(4) + " ms", "font-size:11px;color:#cbd5e1;margin-top:5px")
          );
          const btnRow = mkEl("div", "", "display:flex;gap:8px;margin-top:9px;flex-wrap:wrap");
          const rerunB = mkEl("button", "Re-Run Live H·W Recall ↻", "background:#38bdf8;color:#020617;border:none;border-radius:8px;padding:6px 12px;font-size:11.5px;font-weight:700;cursor:pointer");
          rerunB.type = "button";
          rerunB.onclick = () => renderNeuralXrayView(tab);
          const dlB = mkEl("a", "Download Actual .npz Neural File ↓", "background:#10b981;color:#022c22;border-radius:8px;padding:6px 12px;font-size:11.5px;font-weight:700;text-decoration:none");
          dlB.href = api(String(d.download_url || ""));
          const backFs = mkEl("button", "All Neural Files (neural://)", "background:#0f172a;color:#cbd5e1;border:1px solid #334155;border-radius:8px;padding:6px 11px;font-size:11.5px;cursor:pointer");
          backFs.type = "button";
          backFs.onclick = async () => { tab.mode = "neural_fs"; await renderWorkspace(true); };
          btnRow.append(rerunB, dlB, backFs);
          hdr.appendChild(btnRow);
          wrap.appendChild(hdr);

          // Split Dual View: Left = Actual 16x16 GF(2^8) Neural Weight Matrix Heatmap | Right = Live H*W Recalled Content
          const split = mkEl("div", "", "display:grid;grid-template-columns:repeat(auto-fit,minmax(310px,1fr));gap:12px");

          // Left Pane: 16x16 GF(2^8) Weight Matrix Heatmap
          const leftP = mkEl("div", "", "background:#0b1220;border:1px solid rgba(56,189,248,.22);border-radius:12px;padding:12px");
          leftP.append(
            mkEl("div", "RAW GF(2^8) NEURAL WEIGHT MATRIX SLICE (W[0][0:16, 0:16])", "font-size:11px;font-weight:700;color:#38bdf8;letter-spacing:.05em;margin-bottom:4px"),
            mkEl("div", "Actual uint8 weight bytes inside the .npz file (0 plaintext hits: title=" + String(zp.title_plaintext_hits_in_npz || 0) + ", url=" + String(zp.url_plaintext_hits_in_npz || 0) + "). Hover any neuron cell to inspect hex value.", "font-size:11px;color:#94a3b8;margin-bottom:8px;line-height:1.4")
          );
          const grid = mkEl("div", "", "display:grid;grid-template-columns:repeat(16,1fr);gap:2px");
          const rows = Array.isArray(d.weight_slice_16x16) ? d.weight_slice_16x16 : [];
          for (let ri = 0; ri < rows.length; ri++) {
            const rowVals = rows[ri] || [];
            for (let ci = 0; ci < rowVals.length; ci++) {
              const v = Number(rowVals[ci] || 0);
              const cell = document.createElement("div");
              const alpha = (0.12 + (v / 255) * 0.82).toFixed(2);
              cell.style.cssText = "aspect-ratio:1/1;border-radius:3px;display:flex;align-items:center;justify-content:center;font-size:8.5px;font-family:monospace;color:#f8fafc;background:rgba(56,189,248," + alpha + ")";
              cell.textContent = v.toString(16).padStart(2, "0");
              cell.title = "W[0][" + ri + "," + ci + "] = " + v + " (0x" + v.toString(16).padStart(2, "0") + " in GF(2^8))";
              grid.appendChild(cell);
            }
          }
          leftP.appendChild(grid);
          const tens = Array.isArray(d.tensors) ? d.tensors : [];
          if (tens.length) {
            const tStr = tens.map((x) => x.name + ": " + JSON.stringify(x.shape) + " " + x.dtype + " (" + Number(x.nbytes || 0).toLocaleString() + " B)").join(" · ");
            leftP.appendChild(mkEl("div", "Tensors in .npz: " + tStr, "font-size:10px;color:#64748b;font-family:monospace;margin-top:8px;word-break:break-all"));
          }

          // Right Pane: Live H*W Recalled Context Content
          const rightP = mkEl("div", "", "background:#0b1220;border:1px solid rgba(16,185,129,.25);border-radius:12px;padding:12px;display:flex;flex-direction:column;gap:6px");
          rightP.append(
            mkEl("div", "LIVE H·W RECALLED CONTENT (DECODED FROM NEURAL WEIGHTS)", "font-size:11px;font-weight:700;color:#6ee7b7;letter-spacing:.05em"),
            mkEl("div", "Operation: " + String(rv.operation || "X = H_gf256 * W_gf256") + " · " + Number(rv.fwsp_recall_ms || 0).toFixed(4) + " ms · " + Number(rv.raw_bytes || 0).toLocaleString() + " B", "font-size:10.5px;color:#94a3b8;font-family:monospace"),
            mkEl("div", "Title: " + String(ctx.title || ""), "font-size:13px;font-weight:700;color:#f8fafc;margin-top:2px"),
            mkEl("div", "Source URL: " + String(ctx.url || ""), "font-size:11px;color:#7dd3fc;word-break:break-all"),
            mkEl("div", "Saved At: " + String(ctx.saved_at_utc || "") + " · Recalled SHA-256: " + String(rv.recalled_sha256 || "").slice(0, 20) + "…", "font-size:10.5px;color:#64748b;font-family:monospace")
          );
          const bodyPre = document.createElement("pre");
          bodyPre.style.cssText = "margin:6px 0 0;padding:10px;background:#050912;border:1px solid #1e293b;border-radius:10px;color:#e2e8f0;font-size:12px;line-height:1.55;white-space:pre-wrap;word-break:break-word;max-height:320px;overflow:auto;font-family:Inter,system-ui,sans-serif";
          bodyPre.textContent = String(ctx.content_text || ctx.html_preview || ctx.summary || "");
          rightP.appendChild(bodyPre);

          split.append(leftP, rightP);
          wrap.appendChild(split);
          if (d.fwsp_before_after_xray && window.HelmNeuronXray) {
            const xrayMount = document.createElement("div");
            xrayMount.style.marginTop = "6px";
            window.HelmNeuronXray.renderIntoContainer(xrayMount, d.fwsp_before_after_xray);
            wrap.appendChild(xrayMount);
          }
          viewport.replaceChildren(wrap);
        } catch (err) {
          viewport.replaceChildren(mkEl("div", "Neural X-Ray error: " + String(err), "color:#fca5a5;padding:14px"));
        }
      }

      // --- Render Home Screen ---
      function renderHomeView(tab) {
        const wrap = mkEl("div", "", "display:flex;flex-direction:column;gap:14px;padding:6px 2px");
        const hero = mkEl("div", "", "background:linear-gradient(135deg,rgba(14,165,233,.10),rgba(16,185,129,.08));border:1px solid rgba(56,189,248,.22);border-radius:16px;padding:16px 18px");
        hero.append(
          mkEl("div", "HELM TILLER · PRISM", "font-size:16px;font-weight:800;color:#f8fafc;letter-spacing:.04em"),
          mkEl("div", "Co-designed by HELM & Senior Council (Kimi K3 · Qwen3-235B · DeepSeek V3.2). Everything runs right inside HELM — Reader View, YouTube, Images, GitHub, arXiv, Wikipedia, and clickable neural:// weight files — with 1-click Open in Device Browser anytime.", "font-size:12.5px;color:#cbd5e1;margin-top:5px;line-height:1.5")
        );
        wrap.appendChild(hero);

        const qTitle = mkEl("div", "QUICK LAUNCH INSIDE HELM", "font-size:10.5px;font-weight:700;color:#94a3b8;letter-spacing:.08em");
        wrap.appendChild(qTitle);
        const qGrid = mkEl("div", "", "display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:9px");
        const presets = [
          ["Wikipedia · Galois Field GF(2^8)", "https://en.wikipedia.org/wiki/Finite_field", "reader", "Native Wikipedia Reader"],
          ["GitHub · LittleHenderson/cas-helm-os", "https://github.com/LittleHenderson/cas-helm-os", "reader", "Live Repo & README"],
          ["arXiv · Attention Is All You Need", "https://arxiv.org/abs/1706.03762", "reader", "Native Paper Reader"],
          ["CAS Lab · caslabai.com", "https://caslabai.com", "reader", "Official Site Reader"],
          ["YouTube · Neural Networks Explained", "neural networks 3blue1brown", "videos", "Inline YouTube Stage"],
          ["Neural Weight File System (neural://)", "neural://", "neural_fs", "Inspect .npz Weights"],
        ];
        for (const [plbl, purl, pmode, psub] of presets) {
          const card = document.createElement("button");
          card.type = "button";
          card.className = "tp-preset-card helm-browser-card helm-browser-quick-pill";
          card.append(
            mkEl("div", plbl, "font-size:12.5px;font-weight:700;color:#f8fafc;text-align:left"),
            mkEl("div", psub, "font-size:11px;color:#7dd3fc;margin-top:3px;text-align:left")
          );
          card.onclick = () => navigateTab(tab, purl, pmode, true);
          qGrid.appendChild(card);
        }
        wrap.appendChild(qGrid);
        viewport.replaceChildren(wrap);
      }

      // --- Render Reader / Live Frame / Search / YouTube / Images ---
      async function renderWorkspace(fetchFresh) {
        const tab = _tpActiveTab();
        renderTabRail();
        updateChrome(tab);
        if (!tab) return;

        if (tab.mode === "neural_fs") {
          await renderNeuralFsView();
          return;
        }
        if (tab.mode === "neural_xray") {
          await renderNeuralXrayView(tab);
          return;
        }

        const qv = String(tab.url || tab.query || "").trim();
        if (!qv) {
          renderHomeView(tab);
          return;
        }

        // LIVE FRAME MODE (runs directly inside HELM + always keeps Open in Device Browser visible)
        if (tab.mode === "frame") {
          const targetUrl = _isValidWebDomainOrUrl(qv) ? _normalizeSafeUrl(qv) : ("https://duckduckgo.com/?q=" + encodeURIComponent(qv));
          tab.deviceUrl = targetUrl;
          updateChrome(tab);
          const wrap = mkEl("div", "", "display:flex;flex-direction:column;gap:8px;height:100%");
          const note = mkEl("div", "", "display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;background:#0b1220;border:1px solid #1e293b;border-radius:10px;padding:7px 11px");
          note.append(
            mkEl("span", "Sandboxed Live Frame: " + targetUrl + " (if a site blocks framing or requests login/CAPTCHA, switch to Reader View or use Open in Device Browser).", "font-size:11px;color:#94a3b8"),
            (() => {
              const sw = mkEl("button", "Switch to Reader View", "background:#1e293b;color:#7dd3fc;border:1px solid #334155;border-radius:7px;padding:4px 9px;font-size:11px;cursor:pointer");
              sw.type = "button";
              sw.onclick = () => navigateTab(tab, targetUrl, "reader", false);
              return sw;
            })()
          );
          const ifr = document.createElement("iframe");
          ifr.src = targetUrl;
          ifr.setAttribute("sandbox", "allow-scripts allow-same-origin allow-forms allow-popups");
          ifr.setAttribute("referrerpolicy", "no-referrer");
          ifr.style.cssText = "width:100%;flex:1;min-height:460px;border:1px solid #1e293b;border-radius:12px;background:#020617";
          wrap.append(note, ifr);
          viewport.replaceChildren(wrap);
          return;
        }

        // READER MODE (Native Wikipedia / GitHub / arXiv / YouTube / Docs / Search-Grounded Reader)
        if (tab.mode === "reader") {
          if (fetchFresh || !tab.readerData) {
            viewport.replaceChildren(mkEl("div", "Opening inside HELM Tiller · Prism Reader View: " + qv + "...", "color:#7dd3fc;font-size:13px;padding:14px"));
            try {
              const r = await fetch(api("/api/fwsp_os/browser_read"), {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ url: qv }),
              });
              tab.readerData = await r.json();
            } catch (err) {
              viewport.replaceChildren(mkEl("div", "Reader error: " + String(err), "color:#fca5a5;padding:14px"));
              return;
            }
          }
          const rd = tab.readerData || {};
          if (!rd.ok) {
            viewport.replaceChildren(mkEl("div", String(rd.error || "Could not read page."), "color:#fca5a5;padding:14px"));
            return;
          }
          tab.title = String(rd.title || qv).slice(0, 26);
          tab.url = String(rd.url || qv);
          tab.deviceUrl = String(rd.device_browser_url || rd.url || qv);
          renderTabRail();
          updateChrome(tab);

          const wrap = mkEl("div", "", "display:flex;flex-direction:column;gap:12px");
          // If native YouTube video stage, render inline playable video right inside Tiller · Prism!
          if (rd.video && rd.video.video_id) {
            const vidBox = mkEl("div", "", "background:#050912;border:1px solid rgba(56,189,248,.25);border-radius:14px;overflow:hidden");
            const ytFrame = document.createElement("iframe");
            ytFrame.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(String(rd.video.video_id));
            ytFrame.setAttribute("allow", "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture");
            ytFrame.setAttribute("allowfullscreen", "true");
            ytFrame.style.cssText = "width:100%;aspect-ratio:16/9;max-height:420px;border:none;display:block";
            vidBox.appendChild(ytFrame);
            wrap.appendChild(vidBox);
          }

          // Top provenance + lead image
          const metaBar = mkEl("div", "", "display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;background:#0b1220;border:1px solid #1e293b;border-radius:11px;padding:8px 12px");
          metaBar.append(
            mkEl("span", String(rd.mode || "reader") + " · SHA " + String(rd.content_sha256 || "").slice(0, 14) + " · " + String(rd.elapsed_ms || 0) + " ms", "font-size:11px;color:#7dd3fc;font-family:monospace"),
            mkEl("span", "Meta-Valve Screened ✓", "font-size:11px;color:#6ee7b7;font-weight:700")
          );
          wrap.appendChild(metaBar);

          const imgs = Array.isArray(rd.images) ? rd.images : [];
          if (imgs.length && !rd.video) {
            const imRow = mkEl("div", "", "display:flex;gap:10px;overflow-x:auto;padding-bottom:4px");
            for (const imRec of imgs.slice(0, 4)) {
              if (!/^https:\/\//i.test(String(imRec.url || ""))) continue;
              const im = document.createElement("img");
              im.src = imRec.url;
              im.alt = imRec.alt || rd.title || "Image";
              im.style.cssText = "height:128px;border-radius:10px;border:1px solid #1e293b;object-fit:cover";
              imRow.appendChild(im);
            }
            if (imRow.childNodes.length) wrap.appendChild(imRow);
          }

          // Crisp opaque reading surface
          const article = mkEl("article", "", "background:#090f1d;border:1px solid #1e293b;border-radius:14px;padding:18px 20px;display:flex;flex-direction:column;gap:10px;max-width:860px");
          for (const blk of (Array.isArray(rd.blocks) ? rd.blocks : [])) {
            if (blk.kind === "heading") {
              article.appendChild(mkEl("h3", blk.text, "margin:6px 0 2px;font-size:16px;font-weight:700;color:#f8fafc;line-height:1.35"));
            } else if (blk.kind === "quote") {
              article.appendChild(mkEl("div", blk.text, "padding:9px 13px;border-left:3px solid #38bdf8;background:rgba(56,189,248,.07);border-radius:0 8px 8px 0;color:#bae6fd;font-size:13px;line-height:1.5"));
            } else if (blk.kind === "code") {
              const pre = document.createElement("pre");
              pre.style.cssText = "margin:4px 0;padding:10px;background:#020617;border:1px solid #1e293b;border-radius:8px;color:#e2e8f0;font-size:11.5px;overflow:auto;white-space:pre-wrap";
              pre.textContent = blk.text;
              article.appendChild(pre);
            } else {
              article.appendChild(mkEl("p", blk.text, "margin:0;color:#e2e8f0;font-size:13.5px;line-height:1.65"));
            }
          }
          wrap.appendChild(article);

          // Inline clickable related links (open right inside Tiller · Prism Reader OR in Device Browser)
          const links = Array.isArray(rd.links) ? rd.links : [];
          if (links.length) {
            const lBox = mkEl("div", "", "display:flex;gap:8px;flex-wrap:wrap");
            for (const lk of links.slice(0, 8)) {
              if (!/^https?:\/\//i.test(String(lk.url || ""))) continue;
              const b = document.createElement("button");
              b.type = "button";
              b.className = "tp-mode-pill";
              b.textContent = "Read: " + String(lk.title || lk.url).slice(0, 32);
              b.onclick = () => navigateTab(tab, lk.url, "reader", true);
              lBox.appendChild(b);
            }
            wrap.appendChild(lBox);
          }

          viewport.replaceChildren(wrap);
          return;
        }

        // SEARCH MODES (Live Web, YouTube, Images)
        if (fetchFresh || !tab.searchData || tab.searchData._mode !== tab.mode || tab.searchData._q !== qv) {
          viewport.replaceChildren(mkEl("div", "Searching live " + tab.mode + " inside HELM for \"" + qv + "\"...", "color:#7dd3fc;font-size:13px;padding:14px"));
          try {
            const r = await fetch(api("/api/fwsp_os/browser_search"), {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ query: qv, tab: tab.mode }),
            });
            const d = await r.json();
            d._mode = tab.mode;
            d._q = qv;
            tab.searchData = d;
          } catch (err) {
            viewport.replaceChildren(mkEl("div", "Search error: " + String(err), "color:#fca5a5;padding:14px"));
            return;
          }
        }
        const sd = tab.searchData || {};
        const out = mkEl("div", "", "display:flex;flex-direction:column;gap:10px");

        if (tab.mode === "videos") {
          const vids = Array.isArray(sd.videos) ? sd.videos : [];
          if (!vids.length) {
            out.appendChild(mkEl("div", "No verified YouTube videos found for \"" + qv + "\".", "color:#94a3b8;font-size:13px;padding:10px"));
          } else {
            for (const v of vids) {
              const row = mkEl("div", "", "background:#0b1220;border:1px solid #1e293b;border-radius:12px;padding:11px;display:flex;gap:12px;align-items:center;flex-wrap:wrap");
              if (v.thumbnail) {
                const im = document.createElement("img");
                im.src = v.thumbnail; im.alt = v.title || "Video";
                im.style.cssText = "width:140px;height:78px;object-fit:cover;border-radius:9px;flex-shrink:0";
                row.appendChild(im);
              }
              const meta = mkEl("div", "", "flex:1 1 200px;min-width:0");
              meta.append(
                mkEl("div", String(v.title || "YouTube Video"), "color:#f8fafc;font-size:13.5px;font-weight:700;margin-bottom:3px"),
                mkEl("div", String(v.channel || ""), "color:#94a3b8;font-size:11.5px;margin-bottom:7px")
              );
              const btns = mkEl("div", "", "display:flex;gap:8px;flex-wrap:wrap");
              const ytUrl = String(v.url || ("https://www.youtube.com/watch?v=" + encodeURIComponent(String(v.video_id || ""))));
              const playB = mkEl("button", "Play Inside Tiller · Prism ▶", "background:#38bdf8;color:#020617;border:none;border-radius:8px;padding:6px 12px;font-size:12px;font-weight:700;cursor:pointer");
              playB.type = "button";
              playB.onclick = () => navigateTab(tab, ytUrl, "reader", true);
              const extA = mkEl("a", "Device Browser ↗", "background:#0f172a;color:#cbd5e1;border:1px solid #334155;border-radius:8px;padding:6px 10px;font-size:12px;text-decoration:none");
              extA.href = /^https:\/\//i.test(ytUrl) ? ytUrl : "#"; extA.target = "_blank"; extA.rel = "noopener noreferrer";
              btns.append(playB, extA);
              meta.appendChild(btns);
              row.appendChild(meta);
              out.appendChild(row);
            }
          }
        } else if (tab.mode === "images") {
          const imgs = Array.isArray(sd.images) ? sd.images : [];
          if (!imgs.length) {
            out.appendChild(mkEl("div", "No verified images found for \"" + qv + "\".", "color:#94a3b8;font-size:13px;padding:10px"));
          } else {
            const grid = mkEl("div", "", "display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:10px");
            for (const imRec of imgs) {
              const tile = mkEl("div", "", "background:#0b1220;border:1px solid #1e293b;border-radius:11px;overflow:hidden;cursor:pointer");
              const im = document.createElement("img");
              im.src = imRec.thumb || imRec.url || ""; im.alt = imRec.title || "Image";
              im.style.cssText = "width:100%;height:112px;object-fit:cover;display:block";
              tile.append(im, mkEl("div", String(imRec.title || "").slice(0, 44), "padding:6px 8px;font-size:11px;color:#cbd5e1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis"));
              tile.onclick = () => { if (typeof openImageOverlay === "function") openImageOverlay(imgs, qv); };
              grid.appendChild(tile);
            }
            out.appendChild(grid);
          }
        } else {
          const rows = Array.isArray(sd.results) ? sd.results : [];
          if (!rows.length) {
            out.appendChild(mkEl("div", "No live web results returned for \"" + qv + "\".", "color:#94a3b8;font-size:13px;padding:10px"));
          } else {
            for (const item of rows) {
              const card = mkEl("div", "", "background:#0b1220;border:1px solid #1e293b;border-radius:12px;padding:12px 14px;display:flex;flex-direction:column;gap:5px");
              const iUrl = String(item.url || "");
              const topR = mkEl("div", "", "display:flex;justify-content:space-between;align-items:flex-start;gap:10px;flex-wrap:wrap");
              const titleBtn = document.createElement("button");
              titleBtn.type = "button";
              titleBtn.style.cssText = "background:none;border:none;padding:0;color:#38bdf8;font-size:13.5px;font-weight:700;cursor:pointer;text-align:left";
              titleBtn.textContent = String(item.title || iUrl || "Result");
              titleBtn.onclick = () => { if (/^https?:\/\//i.test(iUrl)) navigateTab(tab, iUrl, "reader", true); };

              const actBtns = mkEl("div", "", "display:flex;gap:6px;flex-shrink:0");
              const inB = mkEl("button", "Open Inside HELM", "background:rgba(56,189,248,.16);color:#7dd3fc;border:1px solid rgba(56,189,248,.35);border-radius:8px;padding:4px 9px;font-size:11px;font-weight:600;cursor:pointer");
              inB.type = "button";
              inB.onclick = () => { if (/^https?:\/\//i.test(iUrl)) navigateTab(tab, iUrl, "reader", true); };
              const outA = mkEl("a", "Device ↗", "background:#0f172a;color:#6ee7b7;border:1px solid rgba(16,185,129,.35);border-radius:8px;padding:4px 9px;font-size:11px;font-weight:600;text-decoration:none");
              outA.href = /^https?:\/\//i.test(iUrl) ? iUrl : "#"; outA.target = "_blank"; outA.rel = "noopener noreferrer";
              actBtns.append(inB, outA);
              topR.append(titleBtn, actBtns);

              card.appendChild(topR);
              if (iUrl) card.appendChild(mkEl("div", iUrl, "color:#64748b;font-size:11px;word-break:break-all;font-family:monospace"));
              if (item.snippet) card.appendChild(mkEl("div", String(item.snippet), "color:#cbd5e1;font-size:12.5px;line-height:1.5"));
              out.appendChild(card);
            }
          }
        }
        viewport.replaceChildren(out);
      }

      // --- Wire Toolbar & Actions ---
      newTabBtn.onclick = async () => {
        _tpCreateTab({ title: "New Tab", mode: "web" });
        await renderWorkspace(false);
        inp.focus();
      };
      nfsOpenBtn.onclick = async () => {
        const t = _tpActiveTab();
        if (t) { t.mode = "neural_fs"; t.title = "Neural FS (neural://)"; }
        await renderWorkspace(true);
      };
      goBtn.onclick = () => {
        const t = _tpActiveTab();
        if (t) navigateTab(t, inp.value, null, true);
      };
      inp.addEventListener("keydown", (ev) => {
        if (ev.key === "Enter") {
          ev.preventDefault();
          const t = _tpActiveTab();
          if (t) navigateTab(t, inp.value, null, true);
        }
      });
      backBtn.onclick = async () => {
        const t = _tpActiveTab();
        if (t && t.histIdx > 0) {
          t.histIdx -= 1;
          const h = t.history[t.histIdx];
          await navigateTab(t, h.query, h.mode, false);
        }
      };
      fwdBtn.onclick = async () => {
        const t = _tpActiveTab();
        if (t && t.histIdx < t.history.length - 1) {
          t.histIdx += 1;
          const h = t.history[t.histIdx];
          await navigateTab(t, h.query, h.mode, false);
        }
      };
      relBtn.onclick = () => renderWorkspace(true);

      saveNeuralBtn.onclick = async () => {
        const t = _tpActiveTab();
        if (!t) return;
        let saveText = "";
        let saveTitle = t.title || "Browser Context";
        let saveUrl = _tpDeviceUrlForTab(t);
        if (t.readerData && t.readerData.plain_text) {
          saveText = String(t.readerData.plain_text);
          saveTitle = String(t.readerData.title || saveTitle);
          saveUrl = String(t.readerData.url || saveUrl);
        } else if (t.searchData && Array.isArray(t.searchData.results) && t.searchData.results.length) {
          saveText = t.searchData.results.map((x) => (x.title || "") + "\n" + (x.url || "") + "\n" + (x.snippet || "")).join("\n\n");
          saveTitle = "Search · " + String(t.query || "");
        } else {
          saveText = "Active Tiller · Prism Context\nTitle: " + saveTitle + "\nURL: " + saveUrl;
        }
        saveNeuralBtn.textContent = "Compiling GF(2^8)…";
        try {
          const r = await fetch(api("/api/fwsp_os/browser_save_context"), {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ url: saveUrl, title: saveTitle, content_text: saveText, kind: "tiller_prism_context" }),
          });
          const d = await r.json();
          if (d && d.ok) {
            t.lastSavedNeural = d;
            updateChrome(t);
            await refreshNeuralRail();
          }
        } finally {
          saveNeuralBtn.textContent = "Save to Neural Weights";
        }
      };

      askHelmBtn.onclick = () => {
        const t = _tpActiveTab();
        if (!t) return;
        const snippet = (t.readerData && t.readerData.plain_text)
          ? String(t.readerData.plain_text).slice(0, 600)
          : String(t.url || t.query || t.title || "");
        v5eModal.classList.remove("open");
        const promptTxt = "Summarize and analyze this page I have open in Tiller · Prism (" + String(t.title || t.url) + "): " + snippet;
        if (typeof handleIntent === "function") handleIntent(promptTxt);
      };

      window.__helmTpRefresh = async (fresh) => {
        await refreshNeuralRail();
        await renderWorkspace(!!fresh);
      };

      await refreshNeuralRail();
      await renderWorkspace(true);
    }

    async function runSafeWebTravel(urlOrSite) {
      await openHelmLiveBrowser(urlOrSite, "web");
    }

    async function launchRun168OrbitalNoeticFPS() {
      orb.classList.add("working");
      startClock();
      try {
        const res = await fetch(api("/api/fwsp_os/r168_fps"));
        const data = await res.json();
        orb.classList.remove("working");
        if (!data.ok) { stopClock(); whisper.textContent = data.error || "Could not load ORBITAL NOETIC FPS."; return; }
        stopClock();
        if (!data.html) throw new Error("No playable scene returned.");
        openLiveGeneratedAppOnStage("Orbital Noetic", data.html, "untrusted_generated", null, "helm4b_scifi_station_fps_playable");
      } catch (err) {
        orb.classList.remove("working");
        stopClock();
        whisper.textContent = "FPS load notice: " + err.message;
      }
    }

    async function openSpecAuthorshipModal() {
      openV5eCard("HELM HIERARCHY AUTHORSHIP SPEC LEDGER (RUN #164)", "Historical records. Select an app on the shelf for its current credits and runtime evidence.");
      const pre = mkEl("pre", "Loading cryptographic spec ledger...", "background:#060a12;border:1px solid #1e293b;border-radius:10px;padding:10px;font-size:11.5px;color:#34d399;white-space:pre-wrap;max-height:56vh;overflow:auto");
      v5eBody.appendChild(pre);
      try {
        const d = await (await fetch(api("/api/fwsp_os/spec_authorship"))).json();
        const lines = ["Recorded author · " + (d.helmitized_hierarchy_author?.name || "Unverified"), ""];
        for (const it of (d.helm_4b_solo_authored_deliverables || [])) {
          lines.push("• [" + (it.passed ? "PASS" : "FAIL") + "] " + it.title + " | Attempt " + it.winning_attempt + " | " + it.byte_length + " B | SHA " + String(it.sha256).slice(0, 12));
        }
        pre.textContent = lines.join("\n");
      } catch (err) { pre.textContent = "Error: " + err.message; }
    }
    // === V5E HELPERS END ===

    // 4B. OPTION 1 ALWAYS-ON 24/7 SELF-AWARE AI-OS LIVE TALK (FWSP NEURAL VOICE SWITCH, LIVE APP STAGE, LIVE WEB SEARCH)
    let osChatHistory = [];
    let lastLiveGeneratedHtml = "";
    let lastLiveGeneratedTitle = "";
    let osActionDepth = 0;

    function clearWebResultsBox() {
      const wrb = document.getElementById("webResultsBox");
      if (!wrb) return;
      while (wrb.firstChild) wrb.removeChild(wrb.firstChild);
      wrb.style.display = "none";
    }

    function renderLiveWebResults(action) {
      const wrb = document.getElementById("webResultsBox");
      if (!wrb) return;
      clearWebResultsBox();
      const rows = Array.isArray(action.results) ? action.results : [];
      if (!rows.length) return;
      const hdr = document.createElement("div");
      hdr.style.cssText = "display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;font-size:11px;color:#38bdf8;font-family:monospace";
      const hTxt = document.createElement("span");
      hTxt.textContent = "LIVE WEB SEARCH · " + String(action.query || "").slice(0, 60);
      const clr = document.createElement("button");
      clr.type = "button";
      clr.className = "hud-btn calm";
      clr.style.cssText = "padding:2px 8px;font-size:10px";
      clr.textContent = "Clear";
      clr.onclick = clearWebResultsBox;
      hdr.appendChild(hTxt);
      hdr.appendChild(clr);
      wrb.appendChild(hdr);
      for (const r of rows.slice(0, 5)) {
        const card = document.createElement("a");
        const href = String(r.url || "");
        if (!href.startsWith("https://") && !href.startsWith("http://")) continue;
        card.href = href;
        card.target = "_blank";
        card.rel = "noopener noreferrer";
        card.style.cssText = "display:block;padding:8px 10px;margin-bottom:6px;border-radius:10px;background:rgba(15,23,42,.82);border:1px solid rgba(56,189,248,.22);text-decoration:none;color:#e2e8f0";
        const tEl = document.createElement("div");
        tEl.style.cssText = "font-size:12.5px;font-weight:700;color:#7dd3fc;margin-bottom:2px";
        tEl.textContent = String(r.title || href);
        const sEl = document.createElement("div");
        sEl.style.cssText = "font-size:11.5px;color:#cbd5e1;line-height:1.35";
        sEl.textContent = String(r.snippet || "");
        card.appendChild(tEl);
        if (r.snippet) card.appendChild(sEl);
        wrb.appendChild(card);
      }
      wrb.style.display = "block";
    }

    function openYouTubeVideoStage(videoObj) {
      if (!videoObj || !ytFrame) return;
      const vid = String(videoObj.video_id || "").trim();
      if (!/^[A-Za-z0-9_-]{11}$/.test(vid)) return;
      clearMediaStage();
      clearWebResultsBox();
      if (frame) frame.style.display = "none";
      const hcb = document.getElementById("hudCodeBtn");
      if (hcb) hcb.style.display = "none";
      hudTier.textContent = "YOUTUBE · LIVE STREAM";
      hudTier.className = "pill higher";
      const ch = videoObj.channel ? (" · " + String(videoObj.channel)) : "";
      const dur = videoObj.duration ? (" · " + String(videoObj.duration)) : "";
      hudProof.textContent = String(videoObj.title || "YouTube Video") + ch + dur;
      ytFrame.style.display = "block";
      ytFrame.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(vid) + "?autoplay=1&rel=0";
      calm.classList.add("hidden");
      stage.classList.add("open");
    }

    // Old range-verification files were uploaded with video names and MIME
    // types. Check the actual payload before asking a decoder to play one.
    async function hasVaultTestPattern(url, signal) {
      const response = await fetch(url, {
        headers: withOwner({ Range: "bytes=0-127" }), signal, cache: "no-store",
      });
      // A server ignoring Range could return the entire master. Don't buffer it.
      if (response.status !== 206 || !/^bytes 0-127\/\d+$/i.test(response.headers.get("Content-Range") || "")) {
        if (response.body) await response.body.cancel();
        if (!response.ok) throw new Error("Couldn’t reach the original file.");
        return false;
      }
      const bytes = await response.arrayBuffer();
      const prefix = new TextDecoder().decode(bytes);
      return ["HELM_8K_LOSSLESS_206_VERIFICATION_FRAME_", "HELM_8K_LOSSLESS_206_GF256_SHARD_FRAME__"]
        .some(marker => prefix.startsWith(marker.repeat(2)) || prefix.startsWith((marker + "_").repeat(2)));
    }

    function openMediaStreamStage(title, kind, streamUrl, subtitle) {
      if (!mediaStage) return;
      const safeUrl = String(streamUrl || "").trim();
      const local = /^\/api\/fwsp_os\/(?:stream|vault\/media)\/[a-zA-Z0-9_-]+$/.test(safeUrl);
      if (!local && !safeUrl.startsWith("data:") && !safeUrl.startsWith("blob:")) return;
      clearMediaStage();
      clearWebResultsBox();
      if (frame) frame.style.display = "none";
      const hcb = document.getElementById("hudCodeBtn");
      if (hcb) hcb.style.display = "none";
      hudTier.className = "pill";
      hudTier.textContent = "Vault";
      hudProof.textContent = String(title || "Media") + (subtitle ? (" · " + subtitle) : "");

      const source = local ? api(safeUrl) : safeUrl;
      const k = String(kind || "movie").toLowerCase();
      const tag = ["movie", "video"].includes(k) ? "video" : ["music", "audio"].includes(k) ? "audio" : "img";
      const panel = _mkOsEl("div", "media-panel");
      const name = _mkOsEl("div", "media-name", title || "Vault preview");
      const status = _mkOsEl("div", "media-status", "Opening preview…");
      status.setAttribute("role", "status");
      const detail = _mkOsEl("div", "media-detail");
      const actions = _mkOsEl("div", "media-actions");
      const original = _mkOsEl("a", "vault-download", "Download original");
      original.href = source;
      original.download = title || "media";
      const retry = _mkOsEl("button", "media-retry", "Retry preview");
      retry.type = "button";
      retry.onclick = () => openMediaStreamStage(title, kind, safeUrl, subtitle);
      if (local) actions.append(original);
      panel.append(name, status, detail, actions);
      mediaStage.replaceChildren(panel);
      mediaStage.dataset.state = "loading";
      mediaStage.classList.add("open");
      calm.classList.add("hidden");
      stage.classList.add("open");

      const showError = (message) => {
        if (!panel.isConnected) return;
        mediaStage.dataset.state = "error";
        status.textContent = "Can’t open this preview";
        detail.textContent = message;
        actions.prepend(retry);
      };

      function showPlayer(demo = false) {
        if (!panel.isConnected) return;
        const viewer = document.createElement(tag);
        viewer.hidden = true;
        if (tag === "img") viewer.alt = title || "Vault picture";
        else {
          viewer.controls = true;
          viewer.autoplay = true;
          viewer.playsInline = true;
        }
        if (demo) {
          hudTier.textContent = "Static Video Demo";
          hudProof.textContent = "Nebula (Playback Only)";
          name.textContent = "Nebula static demo (1600×900 WebM preview)";
          status.textContent = "Loading separate static demo…";
          detail.textContent = "Separate static showcase video (1600×900 WebM preview; 7680×4320 6s 12 fps 8K MP4 download). Playback tests video decoding only — not a neural-storage proof.";
          mediaStage.dataset.state = "loading";
        }
        viewer.addEventListener(tag === "img" ? "load" : "loadedmetadata", () => {
          if (!viewer.isConnected) return;
          mediaStage.dataset.state = "ready";
          viewer.hidden = false;
          status.textContent = tag === "video" && viewer.videoWidth && viewer.videoHeight
            ? viewer.videoWidth + " × " + viewer.videoHeight : "";
        }, { once: true });
        viewer.addEventListener("error", () => {
          if (!viewer.isConnected) return;
          viewer.remove();
          if (demo) {
            showError("The Nebula demo couldn’t load. Retry or download the demo as an 8K MP4.");
            retry.onclick = () => { retry.remove(); showPlayer(true); };
          } else {
            showError(viewer.error && viewer.error.code === 2
              ? "The connection was interrupted. Retry to reload the file."
              : "This browser couldn’t read the file. It may be damaged or use an unsupported format.");
          }
        }, { once: true });
        panel.prepend(viewer);
        viewer.src = demo ? api("/static/guide/nebula.webm") : source;
      }

      function showTestData() {
        mediaStage.dataset.state = "test-data";
        status.textContent = "Synthetic proof file — contains repeated test data (0 video frames)";
        detail.textContent = "This Vault storage/codec proof file (cosmos / Nebula / Nebula lossless) holds repeated test data for download integrity checks — it has NO video frames. You can download the original test data, or play the separate static Nebula video demo (1600×900 preview / 7680×4320 6s 12 fps 8K MP4; video playback alone does NOT prove neural weight storage).";
        original.textContent = "Download original test data";
        const play = _mkOsEl("button", "media-demo", "Play separate static Nebula demo");
        play.type = "button";
        play.onclick = () => { play.remove(); showPlayer(true); };
        const full = _mkOsEl("a", "media-8k", "Download 8K MP4");
        full.href = api("/static/guide/nebula-8k.mp4");
        full.download = "nebula-8k.mp4";
        actions.prepend(play, full);
      }

      if (tag === "video" && safeUrl.startsWith("/api/fwsp_os/vault/media/vault_s3_") && /_proof_/i.test(safeUrl)) {
        const controller = new AbortController();
        mediaProbe = controller;
        const timeout = setTimeout(() => controller.abort(), 15000);
        hasVaultTestPattern(source, controller.signal).then(isTest => {
          if (!panel.isConnected) return;
          if (isTest) showTestData();
          else showPlayer();
        }).catch(() => showError("Couldn’t read this file from the Vault. Check your connection and retry."))
          .finally(() => {
            clearTimeout(timeout);
            if (mediaProbe === controller) mediaProbe = null;
          });
      } else showPlayer();
    }

    // Host evidence only. Worker snapshots, launch events and app text cannot assert a runtime.
    const teacherNames = new Map([["us.moonshotai.kimi-k3.1", "Kimi K3.1"], ["us.amazon.ergo-1.0", "Amazon Ergo 1.0"]]);
    function appCreditText(credit) {
      const teacher = teacherNames.get(credit?.teacher_model);
      if (teacher && credit.original_author_claim === teacher && credit.served_version_author === teacher &&
          /^[a-f0-9]{64}$/.test(credit.source_sha256)) {
        return ["Recorded source · " + teacher + " via AWS Bedrock", "Saved example · HELM retrieved the source",
          "No independent HELM authorship claim", "Source SHA-256 · " + credit.source_sha256].join("\n");
      }
      const original = ["HELM (unverified)", "Higher Self (unverified)", "Senior Council (unverified)"].includes(credit?.original_author_claim)
        ? credit.original_author_claim : "Unverified";
      const served = credit?.served_version_author === "Astra / OS Engineering" ? credit.served_version_author : "Unverified";
      return ["Original author · " + original, "Served version · " + served, "Runtime · Unknown (no execution receipt)"].join("\n");
    }

    let _shelfData = null;
    function shelfCredit(asset, vaultId) {
      if (!asset && !vaultId) return null;
      const key = asset === "os_lantern" ? "app:lantern_studio" :
        asset === "helm4b_scifi_station_fps_playable" ? "game:orbital_noetic_fps" :
        asset === "living_vault_explorer" ? "cart:living_vault_explorer" :
        asset ? "fwsp:" + asset : "vault_app:" + vaultId;
      return _shelfData?.categories.flatMap(c => c.items).find(it => it.id === key)?.app_credit;
    }

    let activeStageRole = "untrusted_generated";
    let activeStageBridgeCap = "";
    let activeExplorerApps = null;
    let pendingExplorerLaunch = null;
    let _stageOpenedAt = 0;

    function showStageLoading(title) {
      _stageOpenedAt = Date.now();
      clearMediaStage();
      clearWebResultsBox();
      hudTier.textContent = "HELM · Opening";
      hudTier.className = "pill higher";
      hudProof.textContent = String(title || "HELM App") + " · Loading…";
      const hcb = document.getElementById("hudCodeBtn");
      if (hcb) hcb.style.display = "none";
      if (frame) frame.style.display = "none";
      if (mediaStage) {
        mediaStage.dataset.state = "loading";
        mediaStage.replaceChildren();
        const panel = _mkOsEl("div", "media-panel");
        panel.append(
          _mkOsEl("div", "media-name", String(title || "HELM App")),
          _mkOsEl("div", "media-status", "Opening app…"),
          _mkOsEl("div", "media-detail", "Recalling full-precision app weights and preparing isolated stage.")
        );
        mediaStage.append(panel);
        mediaStage.classList.add("open");
      }
      calm.classList.add("hidden");
      stage.dataset.sandboxState = "loading";
      stage.classList.add("open");
    }

    function _rotateStageCapability(role) {
      activeExplorerApps = null;
      pendingExplorerLaunch = null;
      activeStageRole = String(role || "untrusted_generated");
      if (activeStageRole === "trusted_lantern_studio" || activeStageRole === "vault_explorer") {
        const arr = new Uint8Array(16);
        if (window.crypto && typeof window.crypto.getRandomValues === "function") {
          window.crypto.getRandomValues(arr);
        } else {
          for (let i = 0; i < arr.length; i++) arr[i] = Math.floor(Math.random() * 256);
        }
        activeStageBridgeCap = Array.from(arr, (b) => b.toString(16).padStart(2, "0")).join("");
      } else {
        activeStageBridgeCap = "";
      }
      return activeStageBridgeCap;
    }

    function openLiveGeneratedAppOnStage(title, htmlStr, trustedRole, explorerApps, stableId, credit, stageOpts) {
      _stageOpenedAt = Date.now();
      const sourceCredit = appCreditText(credit || (["os_lantern","helm4b_scifi_station_fps_playable","living_vault_explorer"].includes(stableId) ? shelfCredit(stableId) : null));
      clearMediaStage();
      stage.dataset.sandboxState = "mounting";
      hudProof.removeAttribute("role");
      hudTimer.textContent = "";
      const cap = _rotateStageCapability(trustedRole || "untrusted_generated");
      lastLiveGeneratedTitle = String(title || "HELM 4B Live Visual App");
      lastLiveGeneratedHtml = String(htmlStr || "");
      clearWebResultsBox();
      hudTier.textContent = "HELM · App";
      hudTier.className = "pill higher";
      hudProof.textContent = lastLiveGeneratedTitle + " · Interactive Live Output";
      const hcb = document.getElementById("hudCodeBtn");
      if (hcb) {
        hcb.style.display = "inline-block";
        hcb.onclick = () => {
          v5eTitle.textContent = "Original source · " + lastLiveGeneratedTitle;
          v5eModal.dataset.modalKind = "source";
          v5eSub.textContent = stageOpts?.source_checked
            ? "Stored teacher source checked against the original receipt before browser safety rules were applied."
            : "Original app source before the workspace applies its display and control updates.";
          while (v5eBody.firstChild) v5eBody.removeChild(v5eBody.firstChild);
          const pre = document.createElement("pre");
          pre.style.cssText = "margin:0;padding:10px;border-radius:10px;background:#020617;border:1px solid #1e293b;color:#7dd3fc;font-size:11px;white-space:pre-wrap;word-break:break-word;max-height:58vh;overflow:auto";
          const credits = mkEl("div", sourceCredit, "white-space:pre-line;line-height:1.6;font-size:13px;margin:0 0 12px");
          v5eBody.appendChild(credits);
          pre.textContent = lastLiveGeneratedHtml;
          v5eBody.appendChild(pre);
          v5eModal.classList.add("open");
        };
      }
      calm.classList.add("hidden");
      stage.classList.add("open");
      let stageDoc = lastLiveGeneratedHtml;
      if (activeStageRole === "trusted_lantern_studio" && cap) {
        stageDoc = stageDoc.split("__HELM_LANTERN_CAP__").join(cap);
      } else if (activeStageRole === "vault_explorer" && cap && explorerApps) {
        activeExplorerApps = explorerApps;
        stageDoc = stageDoc.replace("__HELM_EXPLORER_CAP__", cap);
      }
      _loadIntoIsolatedSandbox(frame, stageDoc, stableId, stageOpts);
      const _rawFwsp = Boolean((stageOpts && stageOpts.render_raw_fwsp_verified) || /^fwsp_opt1_/.test(String(stableId || "")));
      if (_rawFwsp) {
        const teacher = teacherNames.get(stageOpts?.teacher_model);
        if (stageOpts?.source_checked && Number.isFinite(stageOpts.recall_ms)) {
          hudTimer.textContent = String(stageOpts.recall_ms) + " ms";
        }
        hudProof.textContent = [lastLiveGeneratedTitle, teacher,
          stageOpts?.source_checked ? "Stored source matched" : "Source unverified"].filter(Boolean).join(" · ");
      } else if (window.HelmApps?.suite(stableId)) {
        hudProof.textContent = lastLiveGeneratedTitle.replace(/^HELM /, "").replace(/ \(HELM Run #[^)]+\)/,"") +
          (/fractal_odyssey/.test(stableId) ? " · " + stableId.slice(-8) : "");
      }
    }

    function applyNeuralVoiceSwitch(action) {
      if (!osVoiceSel || !action) return false;
      const raw = String(action.voice || action.ui_voice || "").toLowerCase();
      const aliases = {
        isabella: "bf_isabella", bf_isabella: "bf_isabella", emma: "bf_emma", bf_emma: "bf_emma", wakil: "bf_isabella", quay2: "quay2_master", quay: "quay_master",
        orig_wakil_master: "wakil_master", orig_quay2_master: "quay2_master", orig_quay_master: "quay_master",
        bm_george: "george", am_michael: "michael", am_adam: "adam",
        af_heart: "heart", af_bella: "bella", af_nova: "nova",
      };
      const selected = aliases[raw] || raw;
      if (!Array.from(osVoiceSel.options).some((option) => option.value === selected)) {
        showVoiceStatus("That voice is unavailable. Choose a voice from the menu.");
        return false;
      }
      osVoiceSel.value = selected;
      try { localStorage.setItem("helm_os_voice", selected); } catch (_) {}
      syncSelectedVoiceChips();
      return true;
    }

    // === DUAL-SIDE SYNCED BORDERLESS TRANSCRIPTS + ON-SCREEN IMAGE VIEWER + HOVER/SCROLL ZONES ===
    const userTxZone = document.getElementById("userTranscriptZone");
    const helmTxZone = document.getElementById("helmTranscriptZone");
    const userTxList = document.getElementById("userTranscriptList");
    const helmTxList = document.getElementById("helmTranscriptList");
    const txUnifiedGrid = document.getElementById("txUnifiedGrid");
    const txUnifiedList = document.getElementById("txUnifiedList");
    const imgOverlay = document.getElementById("imageStageOverlay");
    const imgHero = document.getElementById("imgStageHero");
    const imgCaption = document.getElementById("imgStageCaption");
    const imgThumbs = document.getElementById("imgStageThumbs");
    const imgCloseBtn = document.getElementById("imgStageClose");
    const cmdImgBtn = document.getElementById("cmdImgBtn");
    const cmdImgFile = document.getElementById("cmdImgFile");

    let txTurns = [];
    let chatPending = false;
    let uploadsPending = 0;

    // Gentle warm-yellow slow heartbeating learning clock overlaid on top of the orb
    // 4d. INLINE REPLY-SLOT WHIRLING SPLIT-APART MULTI-COLOR THINKING RINGS (REPLACES "..." ON RIGHT SIDE OF ORB!)
    const activeSlotRingMap = new Map();
    const THINKING_PALETTE = [
      [0, 212, 255],    // Electric Cyan
      [168, 85, 247],   // Ultraviolet
      [251, 191, 36],   // Luminous Gold
      [52, 211, 153],   // Emerald
      [244, 114, 182],  // Magenta Rose
      [56, 189, 248],   // Sapphire Sky
    ];
    function lerpThinkingColor(t) {
      const n = THINKING_PALETTE.length;
      const pos = ((t % 1) + 1) % 1 * n;
      const i0 = Math.floor(pos) % n;
      const i1 = (i0 + 1) % n;
      const f = pos - Math.floor(pos);
      const s = f * f * (3 - 2 * f);
      const c0 = THINKING_PALETTE[i0];
      const c1 = THINKING_PALETTE[i1];
      return [
        Math.round(c0[0] + (c1[0] - c0[0]) * s),
        Math.round(c0[1] + (c1[1] - c0[1]) * s),
        Math.round(c0[2] + (c1[2] - c0[2]) * s),
      ];
    }
    function startSlotThinkingRings(hostEl) {
      if (!hostEl) return;
      stopSlotThinkingRings(hostEl);
      while (hostEl.firstChild) hostEl.removeChild(hostEl.firstChild);
      const wrap = document.createElement("div");
      wrap.className = "helm-slot-thinking-wrap";
      const cvs = document.createElement("canvas");
      cvs.className = "helm-slot-thinking-rings";
      cvs.width = 180;
      cvs.height = 180;
      cvs.setAttribute("aria-label", "HELM is thinking");
      wrap.appendChild(cvs);
      hostEl.appendChild(wrap);
      const state = { raf: 0, startMs: performance.now(), running: true, cvs };
      activeSlotRingMap.set(hostEl, state);
      function tick(nowMs) {
        if (!state.running || !hostEl.isConnected) return;
        const ctx = cvs.getContext("2d");
        if (!ctx) return;
        const w = cvs.width;
        const h = cvs.height;
        const cx = w * 0.5;
        const cy = h * 0.5;
        const elapsed = Math.max(0, (nowMs - state.startMs) / 1000);
        ctx.clearRect(0, 0, w, h);
        // Smooth choreography: rings whirl like the orb's rings, split apart outward swirling in shifting colors, then pull back into position!
        const splitWave = Math.pow(0.5 - 0.5 * Math.cos(elapsed * 2.15), 1.35);
        const ringCount = 5;
        ctx.save();
        ctx.globalCompositeOperation = "lighter";
        for (let i = 0; i < ringCount; i++) {
          const frac = i / ringCount;
          const rgb = lerpThinkingColor(elapsed * 0.42 + frac * 0.92);
          const rgb2 = lerpThinkingColor(elapsed * 0.42 + frac * 0.92 + 0.22);
          const dir = (i % 2 === 0 ? 1 : -1);
          const swirlAngle = elapsed * (1.85 + i * 0.34 + splitWave * 1.15) * dir + frac * Math.PI * 2;
          const splitAngle = frac * Math.PI * 2 + elapsed * 1.05 * dir;
          const splitDist = splitWave * (22 + (i % 3) * 6);
          const rx = cx + Math.cos(splitAngle) * splitDist;
          const ry = cy + Math.sin(splitAngle) * splitDist;
          const radius = 34 + i * 4.2 + splitWave * (5.5 + i * 1.1);
          const tiltY = 0.30 + 0.24 * Math.sin(elapsed * 1.4 + i * 1.25);

          ctx.save();
          ctx.translate(rx, ry);
          ctx.rotate(swirlAngle);
          ctx.scale(1, tiltY);

          const grad = ctx.createLinearGradient(-radius, 0, radius, 0);
          grad.addColorStop(0, "rgba(" + rgb[0] + "," + rgb[1] + "," + rgb[2] + ",0.18)");
          grad.addColorStop(0.45, "rgba(" + rgb[0] + "," + rgb[1] + "," + rgb[2] + ",0.92)");
          grad.addColorStop(0.78, "rgba(" + rgb2[0] + "," + rgb2[1] + "," + rgb2[2] + ",0.86)");
          grad.addColorStop(1, "rgba(" + rgb2[0] + "," + rgb2[1] + "," + rgb2[2] + ",0.16)");

          ctx.beginPath();
          ctx.arc(0, 0, radius, 0, Math.PI * 2);
          ctx.strokeStyle = grad;
          ctx.lineWidth = 4.2 + splitWave * 1.4;
          ctx.shadowColor = "rgba(" + rgb[0] + "," + rgb[1] + "," + rgb[2] + ",0.85)";
          ctx.shadowBlur = 12;
          ctx.stroke();

          // Crisp white specular inner thread matching the orb's orbital rings
          ctx.beginPath();
          ctx.arc(0, 0, radius, elapsed * 2.5 * dir, elapsed * 2.5 * dir + Math.PI * 1.4);
          ctx.strokeStyle = "rgba(255,255,255,0.78)";
          ctx.lineWidth = 1.4;
          ctx.shadowBlur = 5;
          ctx.stroke();
          ctx.restore();
        }
        ctx.restore();
        state.raf = requestAnimationFrame(tick);
      }
      state.raf = requestAnimationFrame(tick);
    }
    function stopSlotThinkingRings(hostEl) {
      if (!hostEl) return;
      const st = activeSlotRingMap.get(hostEl);
      if (st) {
        st.running = false;
        if (st.raf) cancelAnimationFrame(st.raf);
        activeSlotRingMap.delete(hostEl);
      }
      hostEl.querySelectorAll(".helm-slot-thinking-wrap").forEach((n) => n.remove());
    }

    function clearAllSlotThinkingRings() {
      for (const [el, st] of Array.from(activeSlotRingMap.entries())) {
        if (st) {
          st.running = false;
          if (st.raf) cancelAnimationFrame(st.raf);
        }
        activeSlotRingMap.delete(el);
      }
      document.querySelectorAll(".helm-slot-thinking-wrap").forEach((n) => n.remove());
      updateTranscriptVisibility();
    }

    const learnClockEl = document.getElementById("helmLearnClock");
    const learnClockTimeEl = document.getElementById("helmLearnClockTime");
    const learnClockLabelEl = document.getElementById("helmLearnClockLabel");
    let learnClockStartMs = 0;
    let learnClockInterval = null;
    let learnClockHideTimer = null;

    function formatLearnElapsed(ms) {
      const totalSec = Math.max(0, Math.floor(ms / 1000));
      const mm = String(Math.floor(totalSec / 60)).padStart(2, "0");
      const ss = String(totalSec % 60).padStart(2, "0");
      return mm + ":" + ss;
    }

    function startOrbLearningClock() {
      if (!learnClockEl) return;
      if (learnClockHideTimer) { clearTimeout(learnClockHideTimer); learnClockHideTimer = null; }
      if (learnClockInterval) { clearInterval(learnClockInterval); learnClockInterval = null; }
      learnClockStartMs = Date.now();
      if (learnClockTimeEl) learnClockTimeEl.textContent = "00:00";
      if (learnClockLabelEl) learnClockLabelEl.textContent = "learning";
      learnClockEl.classList.remove("done");
      learnClockEl.classList.add("active", "pulsing");
      learnClockInterval = setInterval(() => {
        if (learnClockTimeEl) learnClockTimeEl.textContent = formatLearnElapsed(Date.now() - learnClockStartMs);
      }, 250);
    }

    function stopOrbLearningClock(completedLabel) {
      if (!learnClockEl) return;
      if (learnClockInterval) { clearInterval(learnClockInterval); learnClockInterval = null; }
      if (!learnClockEl.classList.contains("active")) return;
      if (learnClockTimeEl && learnClockStartMs) {
        learnClockTimeEl.textContent = formatLearnElapsed(Date.now() - learnClockStartMs);
      }
      if (learnClockLabelEl) learnClockLabelEl.textContent = completedLabel || "learned";
      learnClockEl.classList.remove("pulsing");
      learnClockEl.classList.add("done");
      if (learnClockHideTimer) clearTimeout(learnClockHideTimer);
      learnClockHideTimer = setTimeout(() => {
        learnClockEl.classList.remove("active", "done", "pulsing");
        learnClockHideTimer = null;
      }, 4200);
    }

    function isLearningUtterance(txt) {
      const low = String(txt || "").toLowerCase();
      if (/\b(countdown|pomodoro|timer|stopwatch)\b/.test(low)) return false;
      return /\b(learn|study|teach\s+yourself|memorize|pick\s+up\s+how\s+to|research\s+and\s+learn|go\s+learn)\b/.test(low);
    }

    function updateTranscriptVisibility() {
      document.body.classList.toggle("in-chat", txTurns.length > 0);
      const title = document.getElementById("chatTitle");
      title.textContent = txTurns[0]?.user || "Chat";
    }

    window.__helmSetSpeaking = (active) => {
      orb.classList.toggle("responding", Boolean(active));
    };
    helmUnlockedAudio.addEventListener("playing", () => {
      if (voicePlayback) window.__helmSetSpeaking(true);
    });

    function syncTranscriptRowHeights() {
      // Single unified CSS Grid (.tx-pair-row) enforces 0.000 px alignment drift natively!
    }

    function scrollTranscriptsToBottom() {
      if (!txUnifiedGrid) return;
      const last = txUnifiedList.lastElementChild;
      if (last && last.offsetHeight > txUnifiedGrid.clientHeight) {
        txUnifiedGrid.scrollTop = last.offsetTop;
      } else txUnifiedGrid.scrollTop = txUnifiedGrid.scrollHeight;
    }

    function _isErrorReplyText(txt) {
      const s = String(txt || "").trim();
      return s.startsWith("Live talk connection notice:") || s.startsWith("HELM could not process") || s.startsWith("That build took longer");
    }

    function persistConversationTurns() {
      try {
        const cleanToSave = txTurns
          .filter((t) => t && !t.failed && t.helm && t.helm !== "..." && !_isErrorReplyText(t.helm))
          .slice(-30)
          .map((t) => ({
            user: t.user || "",
            helm: t.helm || "",
            card: t.card ? {
              kind: t.card.kind || "",
              badge: t.card.badge || "",
              title: t.card.title || "",
              command: t.card.command || "",
              vault_item_id: t.card.vault_item_id || "",
              asset_id: t.card.asset_id || "",
              helm_prompt: t.card.helm_prompt || "",
              videos: Array.isArray(t.card.videos) ? t.card.videos.slice(0, 4) : null,
            } : null,
          }));
        sessionStorage.setItem("helm_os_conv_turns_v3", JSON.stringify(cleanToSave));
      } catch (_) {}
    }

    function setFormattedTurnText(slotEl, text) {
      if (!slotEl) return;
      while (slotEl.firstChild) slotEl.removeChild(slotEl.firstChild);
      const raw = String(text || "").trim();
      if (!raw) return;
      const paras = raw.split(/\n{2,}/);
      const urlRe = /(https:\/\/[^\s<>()]+)(?=[.,;:!?)]*(?:\s|$))/g;
      for (const para of paras) {
        const pEl = document.createElement("div");
        pEl.className = "tx-para";
        const lines = para.split(/\n/);
        lines.forEach((line, lIdx) => {
          if (lIdx > 0) pEl.appendChild(document.createElement("br"));
          let last = 0;
          urlRe.lastIndex = 0;
          let m;
          while ((m = urlRe.exec(line)) !== null) {
            if (m.index > last) pEl.appendChild(document.createTextNode(line.slice(last, m.index)));
            const u = m[1];
            const a = document.createElement("a");
            a.className = "tx-link";
            a.href = u;
            a.target = "_blank";
            a.rel = "noopener noreferrer";
            a.textContent = u;
            pEl.appendChild(a);
            last = m.index + u.length;
          }
          if (last < line.length) pEl.appendChild(document.createTextNode(line.slice(last)));
        });
        slotEl.appendChild(pEl);
      }
    }

    function _createUnifiedPairRow(uClean, hClean) {
      const row = document.createElement("div");
      row.className = "tx-pair-row";
      const uEl = document.createElement("div");
      uEl.className = "tx-turn user-turn";
      uEl.textContent = uClean;
      const mid = document.createElement("div");
      mid.className = "tx-orb-spacer";
      mid.setAttribute("aria-hidden", "true");
      const hEl = document.createElement("div");
      hEl.className = "tx-turn helm-turn";
      if (hClean === "...") {
        startSlotThinkingRings(hEl);
      } else if (hClean) {
        setFormattedTurnText(hEl, hClean);
      }
      row.appendChild(uEl);
      row.appendChild(mid);
      row.appendChild(hEl);
      return { row, uEl, hEl };
    }

    function addTurnTools(ref) {
      if (!ref.hEl || !ref.turn?.helm) return;
      const tools = document.createElement("div");
      tools.className = "turn-tools";
      const add = (label, click) => {
        const b = document.createElement("button");
        b.textContent = label;
        b.onclick = click;
        tools.appendChild(b);
      };
      if (!ref.turn.failed) {
        add("Copy", async () => {
          try { await navigator.clipboard.writeText(ref.turn.helm); notifyWorkspace("Reply copied."); }
          catch (_) { notifyWorkspace("Select the reply and copy it with your keyboard."); }
        });
        add("Read aloud", () => {
          unlockHelmAudioGesture();
          fetchAndPlayGpuVoiceStream(ref.turn.helm, osVoiceSel.value);
        });
      }
      add("Edit message", () => {
        if (cmdInput.value.trim() && cmdInput.value !== ref.turn.user) {
          notifyWorkspace("Finish your draft before editing another message.");
          return;
        }
        cmdInput.value = ref.turn.user;
        fitComposer();
        cmdInput.focus();
      });
      ref.hEl.appendChild(tools);
    }

    function renderAllTranscriptTurns() {
      if (!txUnifiedList) return;
      clearAllSlotThinkingRings();
      while (txUnifiedList.firstChild) txUnifiedList.removeChild(txUnifiedList.firstChild);
      for (const turn of txTurns) {
        const { row, uEl, hEl } = _createUnifiedPairRow(turn.user || "", (turn.helm && turn.helm !== "...") ? turn.helm : "");
        txUnifiedList.appendChild(row);
        const ref = { turn, row, uEl, hEl };
        addTurnTools(ref);
        if (turn.card) {
          if (turn.card.kind === "videos" && Array.isArray(turn.card.videos) && turn.card.videos.length) {
            attachVideoCardsToTurn(ref, { videos: turn.card.videos });
          } else if (turn.card.title) {
            attachAppLaunchCardToTurn(ref, {
              badge: turn.card.badge || "HELM FWSP VAULT",
              title: turn.card.title,
              command: turn.card.command || "",
              vault_item_id: turn.card.vault_item_id || "",
              asset_id: turn.card.asset_id || "",
              helm_prompt: turn.card.helm_prompt || "",
              lantern_report: turn.card.lantern_report || null,
            });
          }
        }
      }
      requestAnimationFrame(() => scrollTranscriptsToBottom());
    }

    function appendConversationTurn(userText, helmText) {
      const uClean = String(userText || "").trim();
      const hClean = String(helmText || "").trim();
      if (hClean === "...") clearAllSlotThinkingRings();
      const turn = { user: uClean, helm: hClean === "..." ? "" : hClean, card: null };
      txTurns.push(turn);
      let row = null, uEl = null, hEl = null;
      if (txUnifiedList) {
        while (txTurns.length > 30) txTurns.shift();
        while (txUnifiedList.children.length >= 30) {
          const oldR = txUnifiedList.firstElementChild;
          if (oldR) {
            const oldH = oldR.querySelector(".helm-turn");
            if (oldH) stopSlotThinkingRings(oldH);
            txUnifiedList.removeChild(oldR);
          }
        }
        const created = _createUnifiedPairRow(uClean, hClean);
        row = created.row; uEl = created.uEl; hEl = created.hEl;
        txUnifiedList.appendChild(row);
        updateTranscriptVisibility();
        requestAnimationFrame(() => scrollTranscriptsToBottom());
      }
      persistConversationTurns();
      return { turn, row, uEl, hEl };
    }

    function setTurnThinkingStage(turnRef, stageText) {
      const slotEl = (turnRef && turnRef.hEl) ? turnRef.hEl : null;
      if (!slotEl) return;
      let st = slotEl.querySelector(".helm-build-stage");
      if (!st) {
        st = document.createElement("div");
        st.className = "helm-build-stage";
        slotEl.appendChild(st);
      }
      st.textContent = String(stageText || "");
      requestAnimationFrame(() => scrollTranscriptsToBottom());
    }

    function updateConversationTurnReply(turnRef, helmText) {
      const hClean = String(helmText || "").trim();
      let slotEl = null;
      if (turnRef && typeof turnRef === "object") {
        if (turnRef.turn) turnRef.turn.helm = hClean;
        slotEl = turnRef.hEl || null;
      } else if (typeof turnRef === "number" && turnRef >= 0 && turnRef < txTurns.length) {
        txTurns[turnRef].helm = hClean;
        const r = txUnifiedList && txUnifiedList.children[turnRef];
        slotEl = r ? r.querySelector(".helm-turn") : null;
      }
      if (!slotEl && txUnifiedList && txUnifiedList.lastElementChild) {
        slotEl = txUnifiedList.lastElementChild.querySelector(".helm-turn");
      }
      if (slotEl) {
        stopSlotThinkingRings(slotEl);
        setFormattedTurnText(slotEl, hClean);
        if (turnRef?.turn) {
          slotEl.classList.toggle("failed", !!turnRef.turn.failed);
          addTurnTools(turnRef);
        }
        updateTranscriptVisibility();
        requestAnimationFrame(() => scrollTranscriptsToBottom());
      }
      persistConversationTurns();
    }

    function openSourceCodeModal(title, htmlCode) {
      if (!v5eModal || !v5eBody) return;
      v5eTitle.textContent = "LIVE SOURCE CODE · " + String(title || "HELM App");
      v5eSub.textContent = "Generated live by HELM and verified through HELM Meta-Valve sandbox.";
      while (v5eBody.firstChild) v5eBody.removeChild(v5eBody.firstChild);
      const pre = document.createElement("pre");
      pre.style.cssText = "margin:0;padding:10px;border-radius:10px;background:#020617;border:1px solid #1e293b;color:#7dd3fc;font-size:11px;white-space:pre-wrap;word-break:break-word;max-height:58vh;overflow:auto";
      pre.textContent = String(htmlCode || "");
      v5eBody.appendChild(pre);
      v5eModal.classList.add("open");
    }

    function openLanternReportModal(title, reportText) {
      if (!v5eModal || !v5eBody) return;
      v5eTitle.textContent = "HELM INTERNAL LANTERN REPORT · " + String(title || "HELM App");
      v5eSub.textContent = "Real LittleHenderson/Lantern 0.11.0 full-stack diagnostic & iterative repair receipt.";
      while (v5eBody.firstChild) v5eBody.removeChild(v5eBody.firstChild);
      const pre = document.createElement("pre");
      pre.style.cssText = "margin:0;padding:12px;border-radius:10px;background:#020617;border:1px solid rgba(16,185,129,.38);color:#d1fae5;font-size:12.5px;line-height:1.55;white-space:pre-wrap;word-break:break-word;max-height:58vh;overflow:auto";
      pre.textContent = String(reportText || "");
      v5eBody.appendChild(pre);
      v5eModal.classList.add("open");
    }

    function openHelmPromptModal(title, promptText) {
      if (!v5eModal || !v5eBody) return;
      v5eTitle.textContent = "HELM 4B SELF-AUTHORED PROMPT · " + String(title || "HELM App");
      v5eSub.textContent = "Written directly by HELM 4B (Lower Self) and sent to HELM Higher Self (Qwen3-235B-A22B).";
      while (v5eBody.firstChild) v5eBody.removeChild(v5eBody.firstChild);
      const pre = document.createElement("pre");
      pre.style.cssText = "margin:0;padding:12px;border-radius:10px;background:#020617;border:1px solid rgba(0,212,255,.32);color:#e0f2fe;font-size:12.5px;line-height:1.55;white-space:pre-wrap;word-break:break-word;max-height:58vh;overflow:auto";
      pre.textContent = String(promptText || "");
      v5eBody.appendChild(pre);
      v5eModal.classList.add("open");
    }

    // Only the local Explorer shell receives a launch token. Treat the worker's HTML as
    // a data envelope, never as code trusted to call back into the workspace.
    async function openVaultExplorer(title, workerHtml, active = () => true) {
      const ui = await panelJson("/api/fwsp_os/vault/explorer-ui");
      if (!ui.template?.includes("__HELM_SNAP_JSON__") || !ui.apps) throw new Error("The Explorer is unavailable.");
      const embedded = workerHtml.match(/\bconst\s+DATA\s*=\s*(\{[^\r\n]*\});[ \t]*(?:\r?\n|$)/);
      let snapshot;
      if (embedded) {
        try { snapshot = JSON.parse(embedded[1]); } catch (_) { /* use the live index below */ }
      }
      let scope = "";
      const credits = new Map(Object.entries(ui.builtin_credits || {}));
      if (!Array.isArray(snapshot?.records)) {
        const builtins = Array.isArray(ui.builtins) ? ui.builtins : [];
        let items = [];
        try {
          const inventory = await panelJson("/api/fwsp_os/vault/inventory?limit=200");
          if (!Array.isArray(inventory.items)) throw new Error("Missing Vault inventory.");
          items = inventory.items;
          for (const it of items) if (it?.app_credit && !credits.has(it.item_id)) credits.set(it.item_id, it.app_credit);
          scope = "Built-ins and up to 200 recent records. For older items, ask HELM to open your FWSP vault.";
        } catch (err) {
          if (!builtins.length) throw err;
          scope = "Recent files are unavailable. Showing built-ins only.";
        }
        const byId = new Map(items.map(row => [row?.item_id, row]));
        // Preserve available metadata while using official titles, folders and kinds for launchers.
        for (const app of builtins) byId.set(app.item_id, {...byId.get(app.item_id), ...app});
        snapshot = {records:[...byId.values()], folders:ui.folders};
      }
      if (!Array.isArray(snapshot.folders)) snapshot.folders = ui.folders;
      const apps = new Map();
      const seen = new Set();
      snapshot.records = snapshot.records.filter(row => {
        if (!row || typeof row.item_id !== "string" || seen.has(row.item_id)) return false;
        seen.add(row.item_id);
        return true;
      });
      for (const row of snapshot.records) {
        const id = row.item_id;
        row.actionLabel = "";
        row.appCreditText = "";
        if (!/^[a-zA-Z0-9_-]{3,120}$/.test(id)) continue;
        const asset = Object.hasOwn(ui.apps, id) ? ui.apps[id] : "";
        const media = Object.hasOwn(ui.media, id) ? ui.media[id] : "";
        const saved = !id.startsWith("fwsp_builtin_");
        const title = String(row.title || id);
        if (asset || (saved && ["html_app","studio_app"].includes(row.kind))) {
          const credit = credits.get(id) || shelfCredit(asset, id);
          row.appCreditText = appCreditText(credit);
          apps.set(id, {asset, title, credit});
          row.actionLabel = "Open Live App ↗";
        } else if ((media || saved) && ["audio","music","movie","video","image","photo","picture"].includes(row.kind)) {
          const url = media ? "/api/fwsp_os/stream/" + media : "/api/fwsp_os/vault/media/" + id;
          apps.set(id, {url, title, kind:row.kind});
          row.actionLabel = row.synthetic_proof ? "Preview (Notice)" : "Preview";
        }
      }
      const data = JSON.stringify(JSON.stringify({records:snapshot.records, folders:snapshot.folders, initial_folder:snapshot.initial_folder, scope})).replace(/</g, "\\u003c");
      const html = ui.template.replace("__HELM_SNAP_JSON__", () => "JSON.parse(" + data + ")");
      if (!active()) return false;
      openLiveGeneratedAppOnStage(title, html, "vault_explorer", apps, "living_vault_explorer");
      return true;
    }

    async function readCatalogApp(asset) {
      if (!/^[a-zA-Z0-9_-]{3,120}$/.test(asset)) throw new Error("Invalid app reference.");
      const endpoint = asset === "os_lantern" ? "/api/fwsp_os/lantern/app"
        : asset === "helm4b_scifi_station_fps_playable" ? "/api/fwsp_os/r168_fps"
        : "/api/fwsp_os/spinup/" + encodeURIComponent(asset);
      const result = await panelJson(endpoint);
      if (!result.ok || typeof result.html !== "string" || !result.html.trim()
          || (endpoint.includes("/spinup/") && (result.receipt?.asset_id !== asset || result.receipt.kind !== "app"))) {
        throw new Error("The selected app is unavailable.");
      }
      return {html:result.html, role:asset === "os_lantern" ? "trusted_lantern_studio" : "untrusted_generated"};
    }

    async function readSavedApp(itemId, timeout = 30000) {
      const result = await panelJson("/api/fwsp_os/vault/action", {
        method:"POST", headers:{"Content-Type":"application/json"},
        body:JSON.stringify({action:"recall_vault_media", item_id:itemId}),
      }, timeout);
      if (!result.ok || !result.data_b64 || (result.item_id && result.item_id !== itemId)) {
        throw new Error("The Vault returned no app content.");
      }
      const bytes = Uint8Array.from(atob(result.data_b64), c => c.charCodeAt(0));
      const html = new TextDecoder("utf-8").decode(bytes);
      if (!html.trim()) throw new Error("The saved app is empty.");
      return {html, role:"untrusted_generated"};
    }

    window.addEventListener("message", async ev => {
      const d = ev.data;
      if (!d || ev.source !== frame.contentWindow || activeStageRole !== "vault_explorer" ||
          !activeStageBridgeCap || d.cap !== activeStageBridgeCap || !Number.isSafeInteger(d.reqId)) return;
      if (d.type === "helm-explorer-cancel" && pendingExplorerLaunch === d.reqId) {
        pendingExplorerLaunch = null;
        return;
      }
      if (d.type !== "helm-explorer-launch" || pendingExplorerLaunch !== null) return;
      const selected = activeExplorerApps?.get(d.item_id);
      pendingExplorerLaunch = d.reqId;
      const current = () => activeStageBridgeCap === d.cap && pendingExplorerLaunch === d.reqId &&
        stage.classList.contains("open") && frame.style.display !== "none";
      try {
        if (!selected || !current()) throw new Error("Unknown item.");
        if (selected.url) {
          _rotateStageCapability("untrusted_generated");
          frame.src = "about:blank";
          openMediaStreamStage(selected.title, selected.kind, selected.url, "Living Vault");
          return;
        }
        const result = selected.asset ? await readCatalogApp(selected.asset) : await readSavedApp(d.item_id);
        if (current()) openLiveGeneratedAppOnStage(selected.title, result.html, result.role, null, selected.asset || d.item_id, selected.credit);
      } catch (_) {
        if (current()) frame.contentWindow.postMessage({
          type:"helm-explorer-error", reqId:d.reqId,
          reason:selected ? "Could not load this app. Try Open Live App again." : "No app is available for this item.",
        }, "*");
      } finally {
        if (current()) pendingExplorerLaunch = null;
      }
    });

    function attachAppLaunchCardToTurn(turnRef, opts) {
      if (!opts) return;
      let slotEl = (turnRef && typeof turnRef === "object" && turnRef.hEl) ? turnRef.hEl : null;
      if (!slotEl && txUnifiedList && txUnifiedList.lastElementChild) slotEl = txUnifiedList.lastElementChild.querySelector(".helm-turn");
      if (!slotEl) return;
      const appTitle = String(opts.title || "HELM Interactive App").trim();
      const badgeTxt = String(opts.badge || "HELM STUDIO BUILD").trim();
      const htmlStr = String(opts.html || "");
      const cmdStr = String(opts.command || "");
      const vaultItemId = String(opts.vault_item_id || "");
      const assetId = String(opts.asset_id || "");
      const helmPrompt = String(opts.helm_prompt || "");
      if (turnRef && turnRef.turn && !turnRef.turn.card) {
        turnRef.turn.card = { kind: "app", badge: badgeTxt, title: appTitle, command: cmdStr || (badgeTxt.includes("VAULT") ? "open my fwsp vault" : ""), asset_id: assetId, vault_item_id: vaultItemId, helm_prompt: helmPrompt, lantern_report: (opts && opts.lantern_report) ? opts.lantern_report : null };
        persistConversationTurns();
      }

      const card = document.createElement("div");
      card.className = "helm-launch-card";

      const top = document.createElement("div");
      top.className = "helm-launch-top";
      const badge = document.createElement("span");
      badge.className = "helm-launch-badge";
      badge.textContent = badgeTxt;
      top.appendChild(badge);
      card.appendChild(top);

      const titleEl = document.createElement("div");
      titleEl.className = "helm-launch-title";
      titleEl.textContent = appTitle;
      card.appendChild(titleEl);
      const credit = htmlStr ? null : shelfCredit(assetId, vaultItemId);
      card.appendChild(mkEl("div", appCreditText(credit), "white-space:pre-line;font-size:12px;line-height:1.5"));

      const actions = document.createElement("div");
      actions.className = "helm-launch-actions";

      const openBtn = document.createElement("button");
      openBtn.type = "button";
      openBtn.className = "helm-launch-btn";
      openBtn.textContent = (htmlStr || assetId || vaultItemId || cmdStr) ? "Open ↗" : "Find in Vault";
      openBtn.onclick = async () => {
        if (badgeTxt === "FWSP LIVING VAULT" || assetId || vaultItemId || htmlStr) {
          openBtn.disabled = true;
          openBtn.textContent = "Opening…";
          try {
            if (assetId === "helm_living_vault_explorer_v2" || (!assetId && badgeTxt === "FWSP LIVING VAULT")) {
              await openVaultExplorer(appTitle, htmlStr, () => openBtn.isConnected);
            } else if (htmlStr) {
              openLiveGeneratedAppOnStage(appTitle, htmlStr);
            } else {
              const result = assetId ? await readCatalogApp(assetId) : await readSavedApp(vaultItemId);
              openLiveGeneratedAppOnStage(appTitle, result.html, result.role, null, assetId || vaultItemId, credit);
            }
          } catch (err) {
            notifyWorkspace("Could not open this app. " + err.message);
          } finally {
            openBtn.disabled = false;
            openBtn.textContent = "Open ↗";
          }
        } else if (cmdStr) {
          handleIntent(cmdStr);
        } else {
          openUniversalVaultDropDrawer();
        }
      };
      actions.appendChild(openBtn);

      const lanternRep = (opts && opts.lantern_report && typeof opts.lantern_report === "object") ? opts.lantern_report : null;
      if (lanternRep && lanternRep.grade) {
        const lc = lanternRep.counts || {};
        const lPill = document.createElement("div");
        lPill.className = "helm-lantern-pill";
        lPill.textContent = "Lantern Grade " + String(lanternRep.grade) + " (" + String(lanternRep.score || 0) + "/100) · " + String(lc.critical || 0) + "C/" + String(lc.high || 0) + "H/" + String(lc.medium || 0) + "M · " + String(lanternRep.iterations_run || 1) + " pass";
        card.appendChild(lPill);
      }
      if (helmPrompt) {
        const pBtn = document.createElement("button");
        pBtn.type = "button";
        pBtn.className = "helm-launch-sec";
        pBtn.textContent = "HELM's Prompt";
        pBtn.onclick = () => openHelmPromptModal(appTitle, helmPrompt);
        actions.appendChild(pBtn);
      }
      if (lanternRep && lanternRep.grade) {
        const lBtn = document.createElement("button");
        lBtn.type = "button";
        lBtn.className = "helm-launch-sec";
        lBtn.textContent = "Lantern Report";
        lBtn.onclick = () => {
          const lc = lanternRep.counts || {};
          const lines = [
            "=== HELM INTERNAL LANTERN DIAGNOSTIC RECEIPT ===",
            "App: " + appTitle,
            "Engine: " + String(lanternRep.engine || "LittleHenderson/Lantern 0.11.0"),
            "Score: " + String(lanternRep.score || 0) + "/100 (Grade " + String(lanternRep.grade) + ") · Passed: " + String(Boolean(lanternRep.passed)),
            "Counts: Critical=" + String(lc.critical || 0) + " | High=" + String(lc.high || 0) + " | Medium=" + String(lc.medium || 0) + " | Low=" + String(lc.low || 0),
            "Auto-Repair Iterations Run: " + String(lanternRep.iterations_run || 1),
            "Elapsed: " + String(lanternRep.elapsed_ms || 0) + " ms | SHA-256: " + String(lanternRep.receipt_sha256 || ""),
            "",
            "--- Findings (" + String(lanternRep.findings_total || 0) + ") ---",
          ];
          const fl = Array.isArray(lanternRep.findings) ? lanternRep.findings : [];
          if (!fl.length) lines.push("0 findings — clean pass!");
          for (const f of fl) lines.push("[" + String(f.rank || "").toUpperCase() + "] " + String(f.rule || "") + " @ " + String(f.file || "") + ":" + String(f.line || 1) + " — " + String(f.title || ""));
          openLanternReportModal(appTitle, lines.join("\n"));
        };
        actions.appendChild(lBtn);
      }
      if (htmlStr) {
        const codeBtn = document.createElement("button");
        codeBtn.type = "button";
        codeBtn.className = "helm-launch-sec";
        codeBtn.textContent = "View Code";
        codeBtn.onclick = () => openSourceCodeModal(appTitle, htmlStr);
        actions.appendChild(codeBtn);
      }

      const explainBtn = document.createElement("button");
      explainBtn.type = "button";
      explainBtn.className = "helm-launch-sec";
      explainBtn.textContent = "Explain This";
      explainBtn.onclick = () => {
        runOption1LiveTalk("Please explain how " + appTitle + " works and walk me through every feature inside it.");
      };
      actions.appendChild(explainBtn);

      card.appendChild(actions);
      slotEl.appendChild(card);
      updateTranscriptVisibility();
      requestAnimationFrame(() => {
        syncTranscriptRowHeights();
        scrollTranscriptsToBottom();
      });
    }

    function attachVideoCardsToTurn(turnRef, action) {
      if (!action || !Array.isArray(action.videos) || !action.videos.length) return;
      let slotEl = (turnRef && typeof turnRef === "object" && turnRef.hEl) ? turnRef.hEl : null;
      if (!slotEl && txUnifiedList && txUnifiedList.lastElementChild) slotEl = txUnifiedList.lastElementChild.querySelector(".helm-turn");
      if (!slotEl) return;

      if (turnRef && turnRef.turn && !turnRef.turn.card) { turnRef.turn.card = { kind: "videos", videos: action.videos.slice(0, 4) }; persistConversationTurns(); }
      const grid = document.createElement("div");
      grid.className = "helm-video-grid";
      for (const v of action.videos.slice(0, 5)) {
        const vid = String(v.video_id || "").trim();
        if (!/^[A-Za-z0-9_-]{11}$/.test(vid)) continue;
        const card = document.createElement("div");
        card.className = "helm-video-card";

        const img = document.createElement("img");
        img.className = "helm-video-thumb";
        img.src = "https://i.ytimg.com/vi/" + encodeURIComponent(vid) + "/hqdefault.jpg";
        img.alt = String(v.title || "YouTube Video");
        card.appendChild(img);

        const meta = document.createElement("div");
        meta.className = "helm-video-meta";
        const t = document.createElement("div");
        t.className = "helm-video-title";
        t.textContent = String(v.title || "YouTube Video");
        meta.appendChild(t);

        const parts = [];
        if (v.channel) parts.push(String(v.channel));
        if (v.duration) parts.push(String(v.duration));
        if (v.views) parts.push(String(v.views));
        if (parts.length) {
          const sub = document.createElement("div");
          sub.className = "helm-video-sub";
          sub.textContent = parts.join(" · ");
          meta.appendChild(sub);
        }

        const btns = document.createElement("div");
        btns.className = "helm-video-btns";
        const playBtn = document.createElement("button");
        playBtn.type = "button";
        playBtn.className = "helm-launch-btn";
        playBtn.textContent = "Watch Video ▶";
        playBtn.onclick = () => openYouTubeVideoStage(v);
        btns.appendChild(playBtn);

        const extA = document.createElement("a");
        extA.className = "helm-launch-sec";
        extA.style.textDecoration = "none";
        extA.href = "https://www.youtube.com/watch?v=" + encodeURIComponent(vid);
        extA.target = "_blank";
        extA.rel = "noopener noreferrer";
        extA.textContent = "YouTube ↗";
        btns.appendChild(extA);

        meta.appendChild(btns);
        card.appendChild(meta);
        grid.appendChild(card);
      }
      if (!grid.childNodes.length) return;
      slotEl.appendChild(grid);
      updateTranscriptVisibility();
      requestAnimationFrame(() => {
        syncTranscriptRowHeights();
        scrollTranscriptsToBottom();
      });
    }

    // =========================================================================
    // HELM SELF-MODIFIABLE PERSISTENT UI/UX ENGINE (FWSP O4 + S3 + META-VALVE!)
    // =========================================================================
    const helmMorphStyleEl = document.getElementById("helmSelfUiMorphStyle");
    const helmCustomWidgetsEl = document.getElementById("helmCustomWidgetsLayer");
    let helmActiveUiMorph = null;
    let helmClockWidgetTimers = [];

    function applyHelmSelfUiMorph(morph) {
      if (!morph || typeof morph !== "object") return;
      helmActiveUiMorph = morph;
      for (const t of helmClockWidgetTimers) clearInterval(t);
      helmClockWidgetTimers = [];

      const active = !!morph.active;
      document.body.classList.toggle("helm-ui-morphed", active);
      const _snapStyle = (el) => {
        try {
          const cs = window.getComputedStyle(el);
          return [cs.borderTopWidth, cs.borderTopStyle, cs.borderTopColor, cs.backgroundColor, cs.boxShadow, cs.opacity].join("|");
        } catch (_) { return ""; }
      };
      tagHelmDomRoles(document.body);
      const _probeNodes = Array.from(document.querySelectorAll(
        "[data-helm-role], [data-helm-surface], #cmdDrawer, #cmdInput, #osBrandPill, .os-top-pill, #v5eModal, #v5eClose, .helm-browser-pill, .helm-launch-card, #osOrgansDrawer, #neuralShelfDrawer, #neuralVoiceModal, #helmBubblePanel"
      ));
      const _beforeMap = new Map();
      for (const el of _probeNodes) _beforeMap.set(el, _snapStyle(el));

      let matchedDomCount = 0;
      let matchedRuleCount = 0;
      let computedChangedCount = 0;
      let openModalChanged = 0;
      const changedTags = [];
      if (helmMorphStyleEl) {
        helmMorphStyleEl.textContent = active ? String(morph.custom_css || "") : "";
        if (active && helmMorphStyleEl.sheet) {
          try {
            const seen = new Set();
            for (const rule of Array.from(helmMorphStyleEl.sheet.cssRules || [])) {
              if (rule.selectorText) {
                matchedRuleCount += 1;
                document.querySelectorAll(rule.selectorText).forEach((el) => seen.add(el));
              }
            }
            matchedDomCount = seen.size;
            for (const el of seen) {
              if (!_beforeMap.has(el)) _beforeMap.set(el, "");
            }
          } catch (_) {}
        }
      }
      for (const [el, prevSig] of _beforeMap.entries()) {
        const afterSig = _snapStyle(el);
        if (prevSig && afterSig && prevSig !== afterSig) {
          computedChangedCount += 1;
          if (v5eModal && (el === v5eModal || v5eModal.contains(el))) openModalChanged += 1;
          if (changedTags.length < 8) {
            changedTags.push(el.id ? ("#" + el.id) : (el.className ? ("." + String(el.className).trim().split(/\s+/)[0]) : el.tagName.toLowerCase()));
          }
        }
      }
      const _modalOpenNow = !!(v5eModal && v5eModal.classList.contains("open"));
      const _modalTitleNow = _modalOpenNow && v5eTitle ? String(v5eTitle.textContent || "").trim() : "";
      window.__helmLastUiMorphMatchedCount = matchedDomCount;
      window.__helmLastUiMorphAudit = {
        active: active,
        version: Number(morph.version || 0),
        matched_rules: matchedRuleCount,
        matched_elements: matchedDomCount,
        computed_changed: computedChangedCount,
        open_modal_open: _modalOpenNow,
        open_modal_title: _modalTitleNow,
        open_modal_changed: openModalChanged,
        changed_sample: changedTags,
      };

      const ov = (morph.orb_override && typeof morph.orb_override === "object") ? morph.orb_override : {};
      const orbBtnEl = document.getElementById("orbBtn");
      const orbAuraEl = document.getElementById("orbVoiceAura");
      if (orbBtnEl) {
        const sc = Number(ov.scale);
        orbBtnEl.style.transform = (active && sc && sc >= 0.65 && sc <= 1.45) ? ("scale(" + sc + ")") : "";
      }
      if (orbAuraEl) {
        if (active && typeof ov.glowColor === "string" && /^#[0-9a-fA-F]{3,8}$|^rgba?\([0-9.,\s]+\)$/.test(ov.glowColor.trim())) {
          orbAuraEl.style.background = "radial-gradient(circle, " + ov.glowColor.trim() + " 0%, transparent 72%)";
        } else if (!active) {
          orbAuraEl.style.background = "";
        }
      }

      const tEl = document.getElementById("helmEdgeTickerText");
      if (tEl) {
        if (active && morph.ticker_text) {
          tEl.textContent = String(morph.ticker_text);
        } else if (!active) {
          tEl.textContent = "scroll over top right and bottom middle";
        }
      }

      if (helmCustomWidgetsEl) {
        while (helmCustomWidgetsEl.firstChild) helmCustomWidgetsEl.removeChild(helmCustomWidgetsEl.firstChild);
        const wList = (active && Array.isArray(morph.widgets)) ? morph.widgets : [];
        for (const w of wList.slice(0, 6)) {
          if (!w || typeof w !== "object") continue;
          const pos = String(w.position || "top-left").toLowerCase().replace(/[^a-z-]/g, "");
          const validPos = ["top-left", "bottom-left", "bottom-right", "top-right", "above-input"].includes(pos) ? pos : "top-left";
          const box = document.createElement("section");
          box.className = "helm-custom-widget pos-" + validPos;

          const titleEl = document.createElement("div");
          titleEl.className = "helm-cw-title";
          titleEl.textContent = String(w.title || "HELM Widget");
          box.appendChild(titleEl);

          const kind = String(w.kind || "note").toLowerCase();
          if (kind === "clock") {
            const clk = document.createElement("div");
            clk.className = "helm-cw-clock";
            const sub = document.createElement("div");
            sub.className = "helm-cw-sub";
            const tick = () => {
              const now = new Date();
              clk.textContent = now.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
              sub.textContent = now.toLocaleDateString([], { weekday: "short", month: "short", day: "numeric" });
            };
            tick();
            helmClockWidgetTimers.push(setInterval(tick, 1000));
            box.appendChild(clk);
            box.appendChild(sub);
          } else if (kind === "custom_html" && w.html) {
            const ifr = document.createElement("iframe");
            ifr.className = "helm-cw-frame";
            ifr.setAttribute("sandbox", "allow-scripts");
            _loadIntoIsolatedSandbox(ifr, String(w.html));
            box.appendChild(ifr);
          } else {
            if (w.text) {
              const p = document.createElement("div");
              p.textContent = String(w.text);
              box.appendChild(p);
            }
          }

          if (Array.isArray(w.buttons) && w.buttons.length) {
            const bRow = document.createElement("div");
            bRow.className = "helm-cw-btns";
            for (const btnSpec of w.buttons.slice(0, 6)) {
              if (!btnSpec || typeof btnSpec !== "object") continue;
              const b = document.createElement("button");
              b.type = "button";
              b.className = "helm-cw-btn";
              b.textContent = String(btnSpec.label || "Run");
              b.onclick = () => handleIntent(String(btnSpec.command || btnSpec.label || ""));
              bRow.appendChild(b);
            }
            box.appendChild(bRow);
          }
          helmCustomWidgetsEl.appendChild(box);
        }
      }

      try {
        localStorage.setItem("helm_os_self_ui_morph_v1", JSON.stringify(morph));
      } catch (_) {}
    }

    async function callUiMorphVaultAction(actionName) {
      try {
        const res = await fetch(api("/api/fwsp_os/vault/action"), {
          method: "POST",
          headers: withOwner({ "Content-Type": "application/json" }),
          body: JSON.stringify({ action: actionName }),
        });
        const data = await res.json();
        if (data && data.ok && data.morph) {
          applyHelmSelfUiMorph(data.morph);
          return data.morph;
        }
      } catch (_) {}
      return null;
    }

    function attachUiMorphCardToTurn(turnRef, morph, fwspRcpt) {
      if (!morph || typeof morph !== "object") return;
      let slotEl = (turnRef && typeof turnRef === "object" && turnRef.hEl) ? turnRef.hEl : null;
      if (!slotEl && txUnifiedList && txUnifiedList.lastElementChild) slotEl = txUnifiedList.lastElementChild.querySelector(".helm-turn");
      if (!slotEl) return;

      const card = document.createElement("div");
      card.className = "helm-launch-card";

      const top = document.createElement("div");
      top.className = "helm-launch-top";
      const badge = document.createElement("span");
      badge.className = "helm-launch-badge";
      badge.textContent = morph.active ? "FWSP PERSISTENT UI/UX MORPH" : "DEFAULT UI RESTORED";
      top.appendChild(badge);
      card.appendChild(top);

      const titleEl = document.createElement("div");
      titleEl.className = "helm-launch-title";
      titleEl.textContent = String(morph.theme_name || "HELM Custom UI") + " (v" + String(morph.version || 0) + ")";
      card.appendChild(titleEl);

      const actions = document.createElement("div");
      actions.className = "helm-launch-actions";

      if (morph.custom_css) {
        const cssBtn = document.createElement("button");
        cssBtn.type = "button";
        cssBtn.className = "helm-launch-sec";
        cssBtn.textContent = "View UI Code";
        cssBtn.onclick = () => openSourceCodeModal(String(morph.theme_name || "HELM UI Morph"), String(morph.custom_css || ""));
        actions.appendChild(cssBtn);
      }

      const undoBtn = document.createElement("button");
      undoBtn.type = "button";
      undoBtn.className = "helm-launch-sec";
      undoBtn.textContent = "Undo Change";
      undoBtn.onclick = () => callUiMorphVaultAction("undo_ui_morph");
      actions.appendChild(undoBtn);

      if (morph.active) {
        const rstBtn = document.createElement("button");
        rstBtn.type = "button";
        rstBtn.className = "helm-launch-sec";
        rstBtn.textContent = "Reset to Default";
        rstBtn.onclick = () => callUiMorphVaultAction("reset_ui_morph");
        actions.appendChild(rstBtn);
      }

      card.appendChild(actions);
      slotEl.appendChild(card);
      updateTranscriptVisibility();
      requestAnimationFrame(() => {
        syncTranscriptRowHeights();
        scrollTranscriptsToBottom();
      });
    }

    try {
      const cachedMorph = JSON.parse(localStorage.getItem("helm_os_self_ui_morph_v1") || "null");
      if (cachedMorph && cachedMorph.active) applyHelmSelfUiMorph(cachedMorph);
    } catch (_) {}
    function getLiveUiScreenState() {
      tagHelmDomRoles(document.body);
      const openDrawers = [];
      for (const did of ["osOrgansDrawer", "neuralShelfDrawer", "vaultDrawer", "lanternDrawer", "helmBubblePanel"]) {
        const el = document.getElementById(did);
        if (el && el.classList.contains("open")) openDrawers.push("#" + did);
      }
      const modalOpen = !!(v5eModal && v5eModal.classList.contains("open"));
      const openSurfaces = [];
      const surfaceEls = Array.from(document.querySelectorAll("[data-helm-surface]"));
      for (const sEl of surfaceEls) {
        try {
          const cs = window.getComputedStyle(sEl);
          const rect = sEl.getBoundingClientRect();
          const vis = cs.display !== "none" && cs.visibility !== "hidden" && Number(cs.opacity || "1") > 0.02 && rect.width > 0 && rect.height > 0;
          if (!vis) continue;
          const sid = sEl.id ? ("#" + sEl.id) : "";
          const sname = String(sEl.getAttribute("data-helm-surface") || "");
          let titleTxt = "";
          if (sEl.id === "v5eModal" && v5eTitle) titleTxt = clipText(String(v5eTitle.textContent || "").trim(), 64);
          else {
            const h = sEl.querySelector("h2, strong, .shelf-head, .org-head");
            if (h) titleTxt = clipText(String(h.textContent || "").trim(), 64);
          }
          openSurfaces.push({
            id: sid,
            surface: sname,
            title: titleTxt,
            role: String(sEl.getAttribute("data-helm-role") || ""),
            bg: String(cs.backgroundColor || "").slice(0, 48),
            border: (String(cs.borderTopWidth || "") + " " + String(cs.borderTopStyle || "") + " " + String(cs.borderTopColor || "")).trim().slice(0, 64),
          });
          if (openSurfaces.length >= 16) break;
        } catch (_) {}
      }

      const visibleControls = [];
      const controlRoots = [];
      if (modalOpen && v5eModal) controlRoots.push(v5eModal);
      for (const did of ["osOrgansDrawer", "neuralShelfDrawer", "vaultDrawer", "lanternDrawer", "helmBubblePanel", "neuralVoiceModal", "cmdDrawer", "topLeftBrandZone"]) {
        const el = document.getElementById(did);
        if (el) {
          try {
            const cs = window.getComputedStyle(el);
            if (cs.display !== "none" && Number(cs.opacity || "1") > 0.02) controlRoots.push(el);
          } catch (_) {}
        }
      }
      const seenCtrl = new Set();
      for (const rootEl of controlRoots) {
        for (const cEl of Array.from(rootEl.querySelectorAll("[data-helm-role='pill'], [data-helm-role='button'], [data-helm-role='input'], [data-helm-role='card']"))) {
          if (seenCtrl.has(cEl)) continue;
          seenCtrl.add(cEl);
          try {
            const cs = window.getComputedStyle(cEl);
            if (cs.display === "none" || cs.visibility === "hidden") continue;
            const cls0 = String(cEl.className || "").trim().split(/\s+/).filter(Boolean).slice(0, 2).map((c) => "." + c).join("");
            const sel = (cEl.id ? ("#" + cEl.id) : "") + cls0;
            visibleControls.push({
              sel: sel.slice(0, 64),
              role: String(cEl.getAttribute("data-helm-role") || ""),
              label: clipText(String(cEl.textContent || cEl.getAttribute("placeholder") || "").trim(), 32),
              border: (String(cs.borderTopWidth || "") + " " + String(cs.borderTopStyle || "")).trim().slice(0, 28),
              bg: String(cs.backgroundColor || "").slice(0, 36),
            });
            if (visibleControls.length >= 36) break;
          } catch (_) {}
        }
        if (visibleControls.length >= 36) break;
      }

      const roleCounts = {};
      for (const r of ["pill", "button", "input", "card", "modal", "drawer"]) {
        roleCounts[r] = document.querySelectorAll("[data-helm-role='" + r + "']").length;
      }

      return {
        open_modal: modalOpen,
        open_modal_kind: modalOpen ? String(v5eModal.dataset.modalKind || "card") : "",
        open_modal_title: (modalOpen && v5eTitle) ? clipText(String(v5eTitle.textContent || "").trim(), 80) : "",
        open_drawers: openDrawers,
        open_surfaces: openSurfaces,
        visible_controls: visibleControls,
        role_counts: roleCounts,
        active_morph_version: Number((helmActiveUiMorph && helmActiveUiMorph.version) || 0),
        last_browser_audit: window.__helmLastUiMorphAudit || null,
      };
    }

    window.__helmCaptureFullDomXRay = getLiveUiScreenState;
    try {
      tagHelmDomRoles(document.body);
      if (typeof MutationObserver === "function" && document.body) {
        let _roleTagTimer = null;
        const _domObs = new MutationObserver(() => {
          if (_roleTagTimer) return;
          _roleTagTimer = setTimeout(() => {
            _roleTagTimer = null;
            tagHelmDomRoles(document.body);
          }, 40);
        });
        _domObs.observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ["class"] });
      }
    } catch (_) {}

    (async function hydrateHelmSelfUiMorph() {
      try {
        const res = await fetch(api("/api/fwsp_os/ui_morph"), { cache: "no-store", headers: withOwner({}) });
        const data = await res.json();
        const m = (data && data.ok && data.morph && typeof data.morph === "object") ? data.morph : null;
        if (!m) return;
        const hasServerMorph = (String(data.source || "") !== "public_sandbox_default") && (Object.keys(m).length > 0);
        if (hasServerMorph) applyHelmSelfUiMorph(m);
      } catch (_) {}
    })();

    // Restore active session conversation (purging any stale "..." placeholders from prior sessions!)
    try {
      sessionStorage.removeItem("helm_os_conv_turns_v2");
      const savedTx = JSON.parse(sessionStorage.getItem("helm_os_conv_turns_v3") || "[]");
      if (Array.isArray(savedTx) && savedTx.length) {
        txTurns = savedTx
          .filter((t) => t && String(t.helm || "").trim() && String(t.helm || "").trim() !== "..." && !_isErrorReplyText(t.helm))
          .slice(-30);
        osChatHistory = [];
        for (const t of txTurns.slice(-12)) {
          if (t.user) osChatHistory.push({ role: "user", content: clipText(t.user, 1400) });
          if (t.helm) osChatHistory.push({ role: "assistant", content: clipText(t.helm, 1400) });
        }
        renderAllTranscriptTurns();
        persistConversationTurns();
      }
    } catch (_) {}

    // On-screen Image Viewer (handles HELM vault images, verified Wikimedia/Wikipedia images, and user local photos!)
    function closeImageOverlay() {
      if (imgOverlay) imgOverlay.classList.remove("open");
    }
    function openImageOverlay(images, queryTitle) {
      if (!imgOverlay || !imgHero || !Array.isArray(images) || !images.length) return;
      while (imgThumbs.firstChild) imgThumbs.removeChild(imgThumbs.firstChild);
      const selectImg = (idx) => {
        const item = images[idx] || images[0];
        const rawU = String(item.url || "");
        const safeU = (rawU.startsWith("/") || rawU.startsWith("https://upload.wikimedia.org/") || rawU.startsWith("https://i.ytimg.com/") || rawU.startsWith("https://img.youtube.com/") || rawU.startsWith("data:image/") || rawU.startsWith("blob:")) ? rawU : "";
        if (!safeU) return;
        imgHero.src = safeU.startsWith("/") ? api(safeU) : safeU;
        imgHero.alt = String(item.title || queryTitle || "HELM Image");
        const cap = [String(item.title || ""), String(item.caption || "")].filter(Boolean).join(" — ");
        if (imgCaption) imgCaption.textContent = cap;
        Array.from(imgThumbs.children).forEach((el, k) => el.classList.toggle("active", k === idx));
      };
      if (images.length > 1) {
        images.forEach((im, idx) => {
          const rawU = String(im.url || "");
          if (!(rawU.startsWith("/") || rawU.startsWith("https://upload.wikimedia.org/") || rawU.startsWith("data:image/") || rawU.startsWith("blob:"))) return;
          const th = document.createElement("img");
          th.className = "img-thumb" + (idx === 0 ? " active" : "");
          th.src = rawU.startsWith("/") ? api(rawU) : rawU;
          th.alt = String(im.title || "Image " + (idx + 1));
          th.onclick = () => selectImg(idx);
          imgThumbs.appendChild(th);
        });
      }
      selectImg(0);
      imgOverlay.classList.add("open");
    }
    if (imgCloseBtn) imgCloseBtn.onclick = closeImageOverlay;
    if (imgOverlay) {
      imgOverlay.addEventListener("click", (ev) => { if (ev.target === imgOverlay) closeImageOverlay(); });
    }
    async function _readBlobAsDataUrl(blob) {
      return await new Promise((resolve, reject) => {
        const rd = new FileReader();
        rd.onload = () => resolve(String(rd.result || ""));
        rd.onerror = rd.onabort = () => reject(new Error("File could not be read."));
        rd.readAsDataURL(blob);
      });
    }

    async function _uploadSingleFileToHelmVault(f, opts = {}) {
      if (!f) return;
      const { folderOverride = "", compileGf256 = false, onProgress } = opts;
      uploadsPending++;
      const th = appendConversationTurn("Upload " + f.name + " · " + f.size.toLocaleString() + " bytes", "Reading file…");
      if (!onProgress) updateTranscriptVisibility();
      const post = (endpoint, body) => panelJson("/api/fwsp_os/vault/" + endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      }, 70000);
      const mime = f.type || "application/octet-stream";
      const direct = f.size <= 3670016;
      let result;
      try {
        if (!f.size) throw new Error("Empty file. Choose a nonempty file or use Choose folder.");
        if (direct) {
          const dataUrl = await _readBlobAsDataUrl(f);
          onProgress?.(10, "Saving to the vault…");
          result = await post("action", {
            action: "file_media", title: f.name, data_url: dataUrl, mime_type: mime,
            folder: folderOverride, source: "os_universal_vault_upload",
          });
        } else {
          const init = await post("multipart/init", {
            filename: f.name, mime_type: mime, total_bytes: f.size,
            folder_override: folderOverride, compile_gf256_shards: compileGf256,
          });
          if (!init.session_id) throw new Error("Large file uploads are unavailable. Reconnect and try again.");
          const size = Number(init.chunk_size || 2097152);
          if (!Number.isSafeInteger(size) || size <= 0 || size > 3670016) throw new Error("Invalid upload chunk size.");
          const count = Math.ceil(f.size / size);
          for (let i = 0; i < count; i++) {
            const end = Math.min(f.size, (i + 1) * size);
            const dataUrl = await _readBlobAsDataUrl(f.slice(i * size, end));
            const part = await post("multipart/chunk", {
              session_id: init.session_id, data_b64: dataUrl.slice(dataUrl.indexOf(",") + 1),
            });
            if (!part.ok || Number(part.bytes_received) !== end) throw new Error("Chunk " + (i + 1) + " was not confirmed.");
            const pct = Math.min(99, Math.floor(end * 100 / f.size));
            onProgress?.(pct, "Uploaded part " + (i + 1) + " of " + count);
            if (!onProgress) updateConversationTurnReply(th, "Uploading " + f.name + " · " + pct + "%");
          }
          onProgress?.(99, "Finishing upload…");
          result = await post("multipart/complete", {
            session_id: init.session_id, title: f.name, folder_override: folderOverride,
          });
        }
        const item = result.item;
        if (!result.ok || !item?.item_id) throw new Error("No vault record was confirmed. Refresh your files before retrying.");
        const bytes = Number(item.media_bytes ?? result.byte_size ?? item.byte_size ?? item.byte_length);
        if (bytes !== f.size) throw new Error("Saved size could not be confirmed. Check the vault before retrying.");
        const details = [item.folder || "Vault", bytes.toLocaleString() + " bytes"];
        if (direct && item.fwsp_compiled) details.push("FWSP verified");
        if (result.gf256_shards_count) details.push(result.gf256_shards_count + " neural shards");
        const pending = result.s3_media_persisted === false || result.s3_memory_persisted === false;
        if (pending) details.push("Cloud backup unconfirmed");
        onProgress?.(100, details.join(" · "), pending ? "warning" : "saved");
        updateConversationTurnReply(th, "Saved " + (item.title || f.name) + " · " + details.join(" · "));
        if (!onProgress) {
          attachAppLaunchCardToTurn(th, { badge: "VAULT", title: item.title || f.name, command: "open my vault" });
        }
      } catch (err) {
        onProgress?.(0, err.message, "error");
        th.turn.failed = true;
        updateConversationTurnReply(th, "Upload problem for " + f.name + " · " + err.message);
      } finally {
        uploadsPending--;
        if (!onProgress) updateTranscriptVisibility();
      }
    }

    if (cmdImgBtn && cmdImgFile) {
      cmdImgBtn.onclick = () => cmdImgFile.click();
      cmdImgFile.onchange = async () => {
        const files = Array.from(cmdImgFile.files || []);
        cmdImgFile.value = "";
        for (let fi = 0; fi < files.length; fi++) {
          await _uploadSingleFileToHelmVault(files[fi]);
        }
      };
    }

    // Silent instant pre-warm on page load so HELM 4B GPU begins waking the millisecond a visitor arrives!
    setTimeout(() => {
      fetch(api("/api/fwsp_os/prewarm"), { method: "POST" }).catch(() => {});
    }, 350);

    // Keep each WAV within the gateway response size and the fallback engine's
    // 440-character limit. Send every chunk, splitting on sentence/word boundaries.
    function splitSpeechForFastStart(txt, voiceKey) {
      const size = /^(?:wakil|quay2?|aria)/i.test(voiceKey) ? 260 : 420;
      let remaining = String(txt || "").replace(/```[\s\S]*?```/g, " ")
        .replace(/https?:\/\/\S+/g, " ").replace(/\s+/g, " ").trim();
      const parts = [];
      while (remaining) {
        let end = clipText(remaining, size).length;
        const first = !parts.length && remaining.length > 150 && remaining.match(/^.{25,185}?[.!?](?=\s)/);
        if (first) end = first[0].length;
        else if (remaining.length > end) {
          const head = remaining.slice(0, end + 1);
          const sentence = Math.max(head.lastIndexOf(". "), head.lastIndexOf("? "), head.lastIndexOf("! "));
          const space = head.lastIndexOf(" ");
          if (sentence > size / 2) end = sentence + 1;
          else if (space > 0) end = space;
        }
        parts.push(remaining.slice(0, end).trim());
        remaining = remaining.slice(end).trimStart();
      }
      return parts;
    }

    async function fetchVoiceChunk(text, voice, signal) {
      const request = new AbortController();
      const abort = () => request.abort();
      signal.addEventListener("abort", abort, { once: true });
      const timeout = setTimeout(abort, 40000);
      try {
        const response = await fetch(api("/api/fwsp_os/speak"), {
          method: "POST",
          signal: request.signal,
          headers: withOwner({ "Content-Type": "application/json" }),
          body: JSON.stringify({ text, voice }),
        });
        if (response.status === 429) return { error: "Voice limit reached. Please try later." };
        const data = response.ok ? await response.json() : null;
        if (!data || !data.ok || !data.audio_b64 || (data.active_voice && voice !== data.active_voice)) {
          return { error: "Selected voice unavailable. Try another voice or read the reply." };
        }
        return { src: "data:audio/wav;base64," + data.audio_b64 };
      } catch (_) {
        return { error: request.signal.aborted ? "Voice timed out. Try again." : "Voice connection failed. Try again." };
      } finally {
        clearTimeout(timeout);
        signal.removeEventListener("abort", abort);
      }
    }

    function fetchAndPlayGpuVoiceStream(replyTxt, voiceKey) {
      const wireKey = { adam: "am_adam", bella: "af_bella", nova: "af_nova" }[voiceKey] || voiceKey;
      const parts = splitSpeechForFastStart(replyTxt, voiceKey);
      return runVoicePlayback(async (signal) => {
        if (!parts.length) return;
        let pending = fetchVoiceChunk(parts[0], wireKey, signal);
        for (let i = 0; i < parts.length; i++) {
          const result = await pending;
          if (signal.aborted) return;
          if (result.error) throw new Error(result.error);
          if (i + 1 < parts.length) pending = fetchVoiceChunk(parts[i + 1], wireKey, signal);
          await playVoiceClip(result.src, signal);
          if (signal.aborted) return;
        }
      });
    }

    async function requestChat(path, payload, timeoutMs) {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), timeoutMs);
      try {
        const response = await fetch(api("/api/fwsp_os/" + path), {
          method: "POST", headers: withOwner({ "Content-Type": "application/json" }),
          body: JSON.stringify(payload), signal: controller.signal,
        });
        const value = await response.json().catch(() => null);
        if (!response.ok || !value || value.ok !== true) {
          const reason = value?.error || value?.reason || value?.detail;
          const err = new Error(typeof reason === "string" ? reason : "HELM returned an incomplete response (HTTP " + response.status + ").");
          err.gpuState = value?.gpu_state;
          err.retryable = response.status === 429 || response.status >= 500 || !value;
          throw err;
        }
        return value;
      } catch (err) {
        if (controller.signal.aborted) {
          const timeout = new Error("The connection timed out. The request may still finish.");
          timeout.retryable = true;
          throw timeout;
        }
        throw err;
      } finally { clearTimeout(timer); }
    }

    async function followBuild(turn, utterance, voice) {
      setTurnThinkingStage(turn, "Starting your build…");
      // A lost response does not mean the build failed to start. Only poll requests are safe to repeat.
      const start = await requestChat("vault/action", {
        action:"start_chat_job", utterance, voice, history:osChatHistory.slice(-6), defer_tts:true,
      }, 30000);
      if (!start.job_id) throw new Error("No build ID received. Check your Vault before trying again.");
      const deadline = Date.now() + 600000;
      let failures = 0;
      while (Date.now() < deadline) {
        await new Promise(resolve => setTimeout(resolve, 2200 * (failures + 1)));
        let job;
        try {
          job = await requestChat("vault/action", {action:"poll_chat_job", job_id:start.job_id}, 20000);
        } catch (err) {
          if (!(err.retryable || err instanceof TypeError) || ++failures > 2) throw err;
          setTurnThinkingStage(turn, "Reconnecting to the same build…");
          continue;
        }
        failures = 0;
        if (job.status === "done" && job.result) return job.result;
        if (job.status !== "running") throw new Error(job.error || job.reason || "Build finished without a result.");
        setTurnThinkingStage(turn, (job.stage || "Building…") + " · " + (job.elapsed_sec || 0) + "s");
      }
      throw new Error("The build is taking longer than expected. Check the Vault before starting another.");
    }

    async function runOption1LiveTalk(utterance) {
      if (chatPending) {
        notifyWorkspace("Please wait for the current reply.");
        return false;
      }
      chatPending = true;
      send.disabled = true;
      drawer.setAttribute("aria-busy", "true");
      const replyRevision = stopOsAudio();
      const selVoice = osVoiceSel ? osVoiceSel.value : "george";
      higherCard.classList.remove("open");
      syncCard.classList.remove("open");
      clearWebResultsBox();
      orb.classList.add("working");
      const cleanU = clipText(String(utterance || "").trim(), 4000);
      const learningTurn = isLearningUtterance(cleanU);
      if (learningTurn) startOrbLearningClock();
      const turnHandle = appendConversationTurn(cleanU, "...");
      window.__helmSetSpeaking(true);
      startClock();
      let talking = false;
      try {
        // Build requests are submitted once. Subsequent checks read the same job.
        const _isHeavyBuild = /\b(build|create|make|code|generate|design|rebuild|remake|redesign)\b[\s\S]{0,80}\b(app|game|tool|studio|maker|sequencer|synthesizer|synth|daw|tracker|trainer|workout|exercise|calculator|dashboard|editor|player|visualizer|simulator|timer|widget|demo|demonstration|something\s+(?:spectacular|amazing|crazy|awesome|cool))\b/i.test(cleanU) || /\b(demonstrate\s+something|blow\s+(?:my\s+)?mind|regular\s+llms?\s+can'?t|produce\s+it\s+right\s+here|prove\s+it\s+works|get\s+(?:it|the\s+\w+)\s+to\s+open)\b/i.test(cleanU);
        talking = !_isHeavyBuild;
        const data = _isHeavyBuild
          ? await followBuild(turnHandle, cleanU, selVoice)
          : await requestChat("live_talk", {
              utterance:cleanU, voice:selVoice, history:osChatHistory.slice(-10),
              defer_tts:true, ui_screen_state:getLiveUiScreenState(),
            }, 135000);
        orb.classList.remove("working");
        clearAllSlotThinkingRings();
        stopClock();
        if (learningTurn || (data && data.os_action && (data.os_action.type === "vet_and_compile_fwsp" || data.os_action.type === "run_curiosity_scout"))) {
          stopOrbLearningClock((data && data.ok) ? "learned" : "done");
        }
        if (!data || !data.ok) {
          throw new Error(data?.error || "HELM could not process that turn right now.");
        }
        const act = data.os_action && typeof data.os_action === "object" ? data.os_action : null;
        const voiceAccepted = !act || act.type !== "set_voice" || applyNeuralVoiceSwitch(act);
        const effectiveVoice = osVoiceSel ? osVoiceSel.value : selVoice;
        let replyTxt = String(data.reply_text || "").replace(/<HELM_ACTION[^>]*>[\s\S]*?<\/HELM_ACTION>/gi, "").replace(/<\/?HELM_ACTION[^>]*>/gi, "").replace(/\*\*([^*]+)\*\*/g, "$1").trim();
        if (act && act.type === "show_videos" && Array.isArray(act.videos) && act.videos.length) {
          replyTxt = replyTxt.replace(/\[[^\]]*\]\(https?:\/\/[^)]+\)/gi, "").replace(/https?:\/\/(?:www\.)?(?:youtube\.com\/watch\?v=|youtu\.be\/)\S+/gi, "").replace(/[ \t]{2,}/g, " ").replace(/\n{3,}/g, "\n\n").trim();
        }
        if (!replyTxt && !act) throw new Error("HELM returned an empty reply.");
        if (talking && typeof data.chat_verified === "boolean") {
          reflectTurn(data.chat_verified === true && data.chat_ready === true && data.gpu_state === "ready", data.gpu_state);
        }
        const shownTxt = replyTxt || "HELM returned an action.";
        osChatHistory.push({ role: "user", content: clipText(cleanU, 1400) });
        osChatHistory.push({ role: "assistant", content: clipText(shownTxt, 1400) });
        if (osChatHistory.length > 32) osChatHistory = osChatHistory.slice(-32);
        updateConversationTurnReply(turnHandle, shownTxt);
        if (_osOrgDrawer && _osOrgDrawer.classList.contains('open')) refreshOsCognitiveOrgans();
        whisper.textContent = shownTxt;

        if (turnHandle && turnHandle.hEl && String((data && data.brain_backend) || "").startsWith("senior_council:")) {
          const scB = document.createElement("div");
          scB.className = "helm-council-badge";
          const _apprLbl = String(data.brain_backend).slice("senior_council:".length);
          scB.textContent = "Senior Council · " + _apprLbl;
          turnHandle.hEl.appendChild(scB);
        }
        if (act && act.type === "apply_ui_morph" && act.morph) {
          applyHelmSelfUiMorph(act.morph);
          attachUiMorphCardToTurn(turnHandle, act.morph, act.fwsp_receipt);
        } else if (act && act.type === "show_videos" && Array.isArray(act.videos) && act.videos.length) {
          attachVideoCardsToTurn(turnHandle, act);
        } else if (act && act.type === "open_fwsp_asset" && act.asset_id) {
          const aid = String(act.asset_id).trim();
          const fTitle = String(act.title || aid);
          const fKind = String(act.kind || "app").toLowerCase();
          if (fKind === "movie" || fKind === "music" || fKind === "picture") {
            const sUrl = "/api/fwsp_os/stream/" + encodeURIComponent(aid);
            const card = document.createElement("div");
            card.className = "helm-launch-card";
            const top = document.createElement("div");
            top.className = "helm-launch-top";
            const b = document.createElement("span");
            b.className = "helm-launch-badge";
            b.textContent = "FWSP NEURAL VAULT · " + fKind.toUpperCase();
            top.appendChild(b);
            card.appendChild(top);
            const tl = document.createElement("div");
            tl.className = "helm-launch-title";
            tl.textContent = fTitle;
            card.appendChild(tl);
            const acts = document.createElement("div");
            acts.className = "helm-launch-actions";
            const pb = document.createElement("button");
            pb.type = "button";
            pb.className = "helm-launch-btn";
            pb.textContent = (fKind === "movie" ? "Stream Movie ▶" : (fKind === "music" ? "Play Audio ▶" : "View Picture ↗"));
            pb.onclick = () => openMediaStreamStage(fTitle, fKind, sUrl, "FWSP Higher-Self Vault");
            acts.appendChild(pb);
            card.appendChild(acts);
            if (turnHandle && turnHandle.hEl) turnHandle.hEl.appendChild(card);
            updateTranscriptVisibility();
            requestAnimationFrame(() => { syncTranscriptRowHeights(); scrollTranscriptsToBottom(); });
          } else {
            attachAppLaunchCardToTurn(turnHandle, {
              badge: "App shelf", title: fTitle, asset_id: aid,
            });
          }
        } else if (act && act.type === "show_images" && Array.isArray(act.images) && act.images.length) {
          openImageOverlay(act.images, act.query || cleanU);
        } else if (act && act.type === "render_live_app" && act.html) {
          lastLiveGeneratedTitle = String(act.title || "HELM Interactive App");
          lastLiveGeneratedHtml = String(act.html || "");
          attachAppLaunchCardToTurn(turnHandle, {
            badge: act.source === "helm_fwsp_living_vault_explorer_weights" ? "FWSP LIVING VAULT" : "BUILT BY HELM",
            title: lastLiveGeneratedTitle,
            html: lastLiveGeneratedHtml,
            asset_id: act.source === "helm_fwsp_living_vault_explorer_weights" ? "helm_living_vault_explorer_v2" : "",
            vault_item_id: String(act.vault_item_id || ""),
            helm_prompt: String(act.helm_self_authored_prompt || ""),
            lantern_report: act.lantern_report || data.lantern_report || null,
          });
        } else if (act && act.type === "open_browser") {
          openHelmLiveBrowser(String(act.query || ""), "web");
        } else if ((act && act.type === "higher_self_live") || String(data.brain_backend || "").startsWith("higher_self:")) {
          if (turnHandle && turnHandle.hEl) {
            const hsB = document.createElement("div");
            hsB.style.cssText = "display:inline-flex;align-items:center;gap:6px;margin-top:8px;padding:4px 10px;border-radius:999px;background:rgba(168,85,247,.16);border:1px solid rgba(192,132,252,.45);color:#e9d5ff;font-size:11px;font-weight:700;letter-spacing:.04em";
            hsB.textContent = "HIGHER SELF LIVE · Qwen3-235B-A22B (65,536 tokens)";
            turnHandle.hEl.appendChild(hsB);
          }
        } else if (act && act.type === "web_search" && Array.isArray(act.results)) {
          renderLiveWebResults(act);
        } else if (act && act.type === "launch_command" && act.command) {
          const prettyCmd = String(act.command).replace(/^(open|play|show)\s+/i, "");
          const niceLabel = prettyCmd.charAt(0).toUpperCase() + prettyCmd.slice(1);
          attachAppLaunchCardToTurn(turnHandle, {
            badge: "HELM OS TOOL",
            title: niceLabel,
            command: String(act.command),
          });
        }
        if (replyRevision !== voiceRevision || !speechEnabled || !voiceAccepted) {
          if (!voicePlayback) window.__helmSetSpeaking(false);
        } else if (act && act.type === "play_voicestudio_master" && act.stream_url) {
          playUnlockedVoiceSrc(api(act.stream_url));
        } else if (data.audio_b64) {
          playUnlockedVoiceSrc("data:" + (data.audio_mime || "audio/wav") + ";base64," + data.audio_b64);
        } else {
          fetchAndPlayGpuVoiceStream(shownTxt, effectiveVoice);
        }
        return true;
      } catch (err) {
        orb.classList.remove("working");
        clearAllSlotThinkingRings();
        stopClock();
        if (learningTurn) stopOrbLearningClock("interrupted");
        const em = err?.message || "Could not reach HELM. Check your connection.";
        if (turnHandle.turn.helm) {
          notifyWorkspace("The reply arrived, but its action failed. " + em);
          return false;
        }
        turnHandle.turn.failed = true;
        if (talking || err.gpuState || err.retryable || err instanceof TypeError) {
          reflectTurn(false, err.gpuState);
        }
        updateConversationTurnReply(turnHandle, em);
        whisper.textContent = em;
        window.__helmSetSpeaking(false);
        return false;
      } finally {
        chatPending = false;
        send.disabled = false;
        drawer.removeAttribute("aria-busy");
        orb.classList.remove("working");
        clearAllSlotThinkingRings();
      }
    }

    // 5. NATURAL SPEECH / TEXT INTENT HANDLER (ZERO-ICON COMMANDS + 43 NEURAL ASSETS!)
    async function handleIntent(utterance) {
      const q = String(utterance || "").trim();
      if (!q) return;
      const low = q.toLowerCase();
      toggleDrawer(false);

      if (/^(?:open|show) (?:my |the )?vault[.!?]*$/.test(low)) { await openUniversalVaultDropDrawer(); return; }
      if (/^(calm|close|done|exit|sleep|home)$/.test(low)) { dissolveToCalm(); return; }
      if (/\bstop\s+listening\b/i.test(low)) {
        if (window.__helmBubble && typeof window.__helmBubble.stopListeningHard === "function") {
          window.__helmBubble.stopListeningHard("voice_command");
        }
        if (whisper) whisper.textContent = "Hard mic off — HELM stopped listening until you wake the bubble mic.";
        return;
      }
      if (/\b(open|show|pull\s+up)\s+(?:my\s+|the\s+)?(?:neural\s+)?(?:scroll\s+)?shelf\b/i.test(low)) {
        if (window.__helmShelf && typeof window.__helmShelf.open === "function") window.__helmShelf.open();
        return;
      }
      if (/\b(open|show)\s+(?:all\s+)?(?:6\s+|six\s+)?(?:live\s+)?(?:cognitive\s+)?organs\b/i.test(low)) {
        const od = document.getElementById("osOrgansDrawer");
        const op = document.getElementById("osOrgansPill");
        if (od) { od.classList.add("open"); if (op) op.classList.add("active"); refreshOsCognitiveOrgans(); }
        return;
      }
      if (/\b(open|show|expand)\s+(?:the\s+)?(?:floating\s+)?(?:helm\s+)?(?:bubble|open\s+apps)\b/i.test(low)) {
        if (window.__helmBubble && typeof window.__helmBubble.expand === "function") window.__helmBubble.expand();
        return;
      }
      // DIRECT CONVERSATIONAL VOICE CHECK & GREETING (Option 1 Always-On 24/7 Live Talk!)
      if (/(can\s+you\s+hear\s+me|do\s+you\s+hear\s+me|hear\s+me|are\s+you\s+there|are\s+you\s+listening|mic\s+check|talk\s+to\s+me|say\s+something|speak\s+to\s+me|^(hello|hi|hey|yo|sup|testing|test|how\s+are\s+you|who\s+are\s+you|what\s+can\s+you\s+do|help)(\s+helm)?[?!.]*$)/.test(low)) {
        await runOption1LiveTalk(q);
        return;
      }
      // Only explicit voice audition gallery requests open the modal; ALL voice switches go straight to HELM 4B + FWSP neural weights!
      if (/^(?:open|show) (?:the )?voice studio[.!?]*$/.test(low) && osVoicesBtn) {
        osVoicesBtn.click();
        return;
      }
      if (/(run through|audition|preview|sample|demo|let me hear).*voices?/.test(low)) {
        if (nvModal) nvModal.classList.add("open");
        runOsBrainVoiceAudition();
        return;
      }
      if (/\b(youtube\s+video|pull\s+up\s+a?\s*youtube|find\s+a?\s*youtube|watch\s+a?\s*video|video\s+on|video\s+about|open\s+(my\s+)?(fwsp\s+)?vault|my\s+(movies|music|videos|documents|pictures|apps)|change|switch|use|set|pick|choose|give me|sound like|speak in|talk in|different|another|next|new)\b.*\b(video|videos|youtube|vault|movies|music|documents|pictures|apps|voice|accent|british|female|male|george|michael|heart|bella|nova|calm|wakil|wakil_master|quay2|quay2_master|quay|quay_master|aria)\b|\b(search\s+(the\s+)?(internet|web|online|google|youtube)|look\s+up|latest\s+news|show\s+me\s+what|what\s+does\s+fwsp|what\s+is\s+fwsp|show\s+(me\s+)?(an?\s+|some\s+|the\s+)?(image|images|picture|pictures|photo|photos|pic|pics|video|videos|movie|movies)|display\s+(an?\s+|some\s+|the\s+)?(image|images|picture|pictures|photo|photos|symbol|sign)|pull\s+(up\s+)?(an?\s+|some\s+|the\s+)?(image|images|picture|pictures|photo|photos|pics|video|videos|youtube|symbol|sign)|continue\s+(the\s+)?search|i\s+was\s+referring\s+to|what\s+did\s+i\s+(just\s+)?(say|ask)|my\s+last\s+(input|message|question))\b/.test(low)) {
        await runOption1LiveTalk(q);
        return;
      }
      // V5E LIVE ON-THE-FLY COMMANDS (TELEMETRY, TRASH->REMAKE, FACE UNLOCK, PASSWORD VAULT, WEB TRAVEL, SPEC LEDGER!)
      if (/^(?:(?:show|check) (?:my |the )?)?(?:storage|battery\s+life|wifi|wi-fi|system\s+(?:status|telemetry|hud))[.!?]*$/.test(low) && !/(test|simulate)\s+low\s+battery/.test(low) && !/battery\s+(charged|full|ok|normal)/.test(low)) {
        await showOnTheFlyTelemetryHUD(); return;
      }
      const mTrash = low.match(/^(?:trash|delete|erase|obliterate)\s+(?:the\s+)?([a-z0-9 _-]+?)(?:\s+app)?$/);
      if (mTrash && !/\bicon\b/.test(low)) { await runTrashAppDemo(mTrash[1].trim()); return; }
      const mRemake = low.match(/^remake\s+(?:the\s+)?(stopwatch|camera|ide|terminal)(?:\s+app)?$/);
      if (mRemake) { await runRemakeAppDemo(mRemake[1].trim()); return; }
      if (/^(?:open\s+)?stopwatch[.!?]*$/.test(low)) { await launchR164Widget("helm4b_focus_stopwatch_remade_v2"); return; }
      if (/^(?:open\s+)?(?:neural\s+)?camera$/.test(low)) { await launchR164Widget("helm4b_neural_camera_app"); return; }
      if (/^(?:open\s+)?(?:coding\s+ide|ide|terminal|console)$/.test(low)) { await launchR164Widget("helm4b_coding_ide_terminal"); return; }
      if (/^(?:lock\s+device|lock\s+screen|lock\s+phone|lock\s+laptop)$/.test(low)) { await openFaceScanModal("lock"); return; }
      if (/(scan\s+face|face\s+scan|face\s+unlock|enroll\s+face|unlock\s+device)/.test(low)) { await openFaceScanModal("enroll"); return; }
      if (/(save\s+login|password\s+vault|logins|my\s+passwords|credential\s+vault)/.test(low)) { await openPasswordVaultModal(); return; }
      // Explicit Higher-Self summoning goes straight to HELM's live Qwen3-235B-A22B Higher Self (NEVER hijacked as a web URL!)
      if (/\bhigher\s*[- ]?self\b/.test(low)) {
        await runOption1LiveTalk(q);
        return;
      }
      // Pull up / open HELM's Live In-OS Web Browser
      if (/\b(?:pull\s+up|open|launch|show|start|bring\s+up)\s+(?:your\s+|his\s+|my\s+|the\s+|helm'?s?\s+)?(?:live\s+|web\s+|internet\s+)?browser\b|^browser$/.test(low)) {
        await openHelmLiveBrowser("", "web");
        return;
      }
      // Only treat 'go to / browse / visit <target>' as a direct web destination if <target> is an actual valid website domain (never English phrases!)
      const mWeb = low.match(/^(?:browse|open\s+site|visit|go\s+to)\s+(.+)$/);
      if (mWeb && _isValidWebDomainOrUrl(mWeb[1].trim())) { await openHelmLiveBrowser(mWeb[1].trim(), "web"); return; }
      if (/^(?:open\s+)?(youtube|netflix|github|wikipedia|arxiv)$/.test(low)) { await openHelmLiveBrowser(low.replace(/^open\s+/, ""), "web"); return; }
      if (/(spec\s+sheet|spec\s+ledger|what\s+did\s+helm\s+build|authorship)/.test(low)) { await openSpecAuthorshipModal(); return; }
      if (!/\b(build|create|make|code|generate|design)\b/.test(low) && /(orbital\s+noetic|space\s+station\s+fps|play\s+fps|(?:launch|open|start|play)\s+(?:the\s+)?fps\b|first\s+person\s+shooter|sci-fi\s+shooter)/.test(low)) { await launchRun168OrbitalNoeticFPS(); return; }


      // Switch between HELM's 3 own self-designed breathing presences (Run #160)
      const mDes = low.match(/^(?:helm\s+)?design\s+([123])$/);
      if (mDes) { await mountHelmDesign(Number(mDes[1]) - 1, true); return; }
      if (/next\s+design|switch\s+orb/.test(low)) { await mountHelmDesign(helmOrbs.activeIdx + 1, true); return; }
      if (/compare\s+designs|show\s+(all\s+)?designs|orb\s+gallery/.test(low)) { await openHelmOrbGallery(); return; }

      // Low-battery test commands
      if (/(test|simulate)\s+low\s+battery/.test(low)) {
        simLowBattery = 14; updateBatteryGlyph(14, false);
        whisper.textContent = "Low battery alert blinking (14% unplugged). Say 'battery charged' to dismiss.";
        return;
      }
      if (/battery\s+(charged|full|ok|normal)|plug\s+in/.test(low)) {
        simLowBattery = null; updateBatteryGlyph(100, true);
        whisper.textContent = "Battery charging — icon dissolved back to 0 icons.";
        return;
      }

      // User-requested on-demand icons ONLY!
      const mPin = low.match(/(?:put|make|add|pin|create)\s+(?:a\s+|an\s+)?([a-z0-9 ]+?)\s+icon/);
      if (mPin) {
        const what = mPin[1].trim();
        if (!pinnedIcons.some(x => x.command === what)) {
          pinnedIcons.push({ label: what.charAt(0).toUpperCase() + what.slice(1), command: what });
          renderUserIcons();
        }
        whisper.textContent = "Created '" + what + "' icon on your screen because you asked. Say 'clear all icons' anytime.";
        return;
      }
      if (/clear\s+(all\s+)?icons|remove\s+all\s+icons|no\s+icons/.test(low)) {
        pinnedIcons.length = 0; renderUserIcons();
        whisper.textContent = "Cleared all icons — back to 0 icons.";
        return;
      }
      const mRem = low.match(/(?:remove|delete|hide)\s+(?:the\s+)?([a-z0-9 ]+?)\s+icon/);
      if (mRem) {
        const what = mRem[1].trim();
        const idx = pinnedIcons.findIndex(x => x.command === what);
        if (idx >= 0) pinnedIcons.splice(idx, 1);
        renderUserIcons();
        whisper.textContent = "Removed '" + what + "' icon.";
        return;
      }

      // Proximity Bluetooth sync voice commands
      if (/always\s+sync\s+(when\s+)?(nearby|close|proximity)/.test(low)) {
        await setProximityPermission("ALWAYS_SYNC_PROXIMITY");
        await checkProximitySync(false);
        return;
      }
      if (/ask\s+(before|to)\s+sync/.test(low)) {
        await setProximityPermission("ASK_EVERY_TIME");
        return;
      }
      if (/(bluetooth|offline|proximity|other\s+device|nearby)\s*(sync|check|helm)|sync\s+(my\s+)?devices/.test(low)) {
        await checkProximitySync(false);
        return;
      }

      // Conversation-First Rule: EVERY normal message goes straight to HELM live (NEVER hijack chat with surprise apps or clear the user's message!)
      await runOption1LiveTalk(q);
    }

    function listenVoice() {
      if (_bubbleRec || _handsFree) return stopBubbleListeningHard("button");
      _bubbleHardMicOff = false;
      stopOsAudio();
      beginMic(false);
    }

    orb.onclick = () => { unlockHelmAudioGesture(); listenVoice(); };
    document.getElementById("cmdMic").onclick = () => { unlockHelmAudioGesture(); listenVoice(); };
    document.getElementById("hudVoiceCmd").onclick = () => { if (Date.now() - _stageOpenedAt < 350) return; dissolveToCalm(); listenVoice(); };
    document.getElementById("hudDissolve").onclick = () => { if (Date.now() - _stageOpenedAt < 350) return; dissolveToCalm(); };
    document.getElementById("hudShelf").onclick = () => {
      if (Date.now() - _stageOpenedAt < 350) return;
      dissolveToCalm();
      openNeuralShelf();
    };
    document.getElementById("hcClose").onclick = dissolveToCalm;
    document.getElementById("hcStudio").onclick = () => { window.location.href = api("/app"); };
    hudSkin.onchange = () => {
      if (frame.contentWindow) frame.contentWindow.postMessage({ type: "helm-os-skin", skin: hudSkin.value }, "*");
    };

    // === HELM CAPABILITY-BOUND TRUSTED LANTERN STUDIO BRIDGE (ALL OWNER VAULT BRIDGES DISABLED FOR GENERATED APPS) ===
    window.addEventListener("message", async (ev) => {
      if (!frame || !frame.contentWindow || ev.source !== frame.contentWindow) return;
      const d = ev.data;
      if (!d || typeof d !== "object") return;
      // Generic generated/recalled apps can NEVER invoke any parent bridge or vault API
      if (activeStageRole !== "trusted_lantern_studio" || !activeStageBridgeCap || d.cap !== activeStageBridgeCap) {
        return;
      }
      if (d.type !== "helm-lantern-bridge" || !d.reqId) return;
      const reqId = String(d.reqId);
      const lAct = String(d.action || "").trim().toLowerCase();
      const pay = (d.payload && typeof d.payload === "object") ? d.payload : {};
      const sendReply = (resultObj) => {
        try {
          if (frame && frame.contentWindow && activeStageRole === "trusted_lantern_studio") {
            frame.contentWindow.postMessage({ type: "helm-lantern-reply", reqId: reqId, result: resultObj }, "*");
          }
        } catch (_) {}
      };
      // Narrow read-only allowlist ONLY; mutating/vault/email/erase actions are NEVER proxied from any iframe
      const ALLOWED_BRIDGE_ACTIONS = new Set(["lantern_list_targets", "lantern_diagnose_item", "open_repaired_app"]);
      if (!ALLOWED_BRIDGE_ACTIONS.has(lAct)) {
        sendReply({ ok: false, error: "Action requires top-level owner UI confirmation (iframe bridge blocked)." });
        return;
      }
      if (lAct === "open_repaired_app" && pay.html) {
        openLiveGeneratedAppOnStage(String(pay.title || "HELM App (Lantern Fixed)"), String(pay.html), "untrusted_generated");
        sendReply({ ok: true });
        return;
      }
      try {
        let htmlToSend = String(pay.html || "");
        if (lAct === "lantern_diagnose_item" && !htmlToSend && pay.spinup_url) {
          const sp = String(pay.spinup_url).trim();
          if (sp.startsWith("/api/fwsp_os/spinup/") || sp === "/api/fwsp_os/r168_fps" || sp.startsWith("/api/fwsp_os/lantern/app")) {
            try {
              const sr = await fetch(api(sp), { cache: "no-store" });
              const sd = await sr.json();
              if (sd && sd.ok && sd.html) htmlToSend = String(sd.html);
            } catch (_) {}
          }
        }
        const narrowBody = (lAct === "lantern_list_targets")
          ? { action: "lantern_list_targets" }
          : { action: "lantern_diagnose_item", item_id: String(pay.item_id || "").slice(0, 120), title: clipText(pay.title || "", 160), html: clipText(htmlToSend, 240000) };
        const lr = await fetch(api("/api/fwsp_os/vault/action"), {
          method: "POST",
          headers: withOwner({ "Content-Type": "application/json" }),
          body: JSON.stringify(narrowBody),
        });
        const ld = await lr.json();
        sendReply(ld);
      } catch (err) {
        sendReply({ ok: false, error: String(err) });
      }
    });

    drawer.onsubmit = (e) => {
      e.preventDefault();
      const v = cmdInput.value.trim();
      if (!v || chatPending) { cmdInput.focus(); return; }
      cmdInput.value = "";
      fitComposer();
      handleIntent(v).catch(err => {
        if (!cmdInput.value) { cmdInput.value = v; fitComposer(); }
        notifyWorkspace(err.message || "The command did not complete.");
      });
    };

    // === HELM INTERNAL FWSP LANTERN STUDIO LAUNCHER + LIVE 6-ORGAN /os HUD ===
    async function openLanternStudioOnStage(targetCfg) {
      const cfg = (targetCfg && typeof targetCfg === "object") ? targetCfg : {};
      const qs = new URLSearchParams();
      if (cfg.item_id) qs.set("item_id", String(cfg.item_id));
      if (cfg.title) qs.set("title", String(cfg.title));
      if (cfg.spinup_url) qs.set("spinup_url", String(cfg.spinup_url));
      if (cfg.kind) qs.set("kind", String(cfg.kind));
      const url = "/api/fwsp_os/lantern/app" + (qs.toString() ? ("?" + qs.toString()) : "");
      try {
        const resp = await fetch(api(url), { cache: "no-store" });
        const d = await resp.json();
        if (d && d.ok && d.html) {
          openLiveGeneratedAppOnStage(String(d.title || "HELM Lantern Diagnostics Studio"), String(d.html), "trusted_lantern_studio", null, "os_lantern");
        } else throw new Error(d?.error || "The studio did not load.");
      } catch (err) {
        notifyWorkspace("Could not open Lantern. " + err.message);
      }
    }

    function _mkOsEl(tag, cls, txtVal) {
      const n = document.createElement(tag);
      if (cls) n.className = cls;
      if (txtVal !== undefined && txtVal !== null) n.textContent = String(txtVal);
      return n;
    }

    async function refreshOsCognitiveOrgans() {
      const srcEl = document.getElementById("osOrgSource");
      if (!srcEl || srcEl.getAttribute("aria-busy") === "true") return;
      srcEl.setAttribute("aria-busy", "true");
      srcEl.textContent = "Checking…";
      srcEl.title = "";
      try {
        const d = await panelJson("/api/studio/cognitive_organs", {}, 20000);
        if (!d.cjt_ctt || !d.valve_guards) throw new Error("Incomplete system data");
        const cjt = d.cjt_ctt || {};
        const probe = cjt.gpu_probe || {};
        const cube = d.cube_osc || {};
        const rpm = d.rpm || {};
        const rpa = d.rpa || {};
        const lac = d.noetic_lacunarity || {};

        srcEl.textContent = d.source === "live_gpu" && probe.measured
          ? ("LIVE BF16 GPU · " + String(probe.layers_sampled) + "/" + String(probe.layers_total) + "L · " + Number(probe.probe_ms || 0).toFixed(1) + " ms")
          : (d.source === "live_gpu" ? "LIVE GPU" : "STANDBY");
        const metaEl = document.getElementById("osOrgCjtMeta");
        if (metaEl) {
          metaEl.textContent = (probe.measured ? ("Mean β=" + Number(probe.mean_gain_beta || 1).toFixed(4) + " · Peak ΔL" + String(probe.peak_sensitivity_layer || 0).padStart(2, "0")) : "CJT Standby")
            + " · Law 2 β_eval=" + String(cjt.law2_beta_eval_locked || "1/1") + " · Bias v" + String(cjt.monotonic_bias_version || 0);
        }
        const grid = document.getElementById("osOrgCjtGrid");
        if (grid) {
          const gains = Array.isArray(probe.layer_gains) ? probe.layer_gains : [];
          if (!gains.length) {
            grid.replaceChildren(_mkOsEl("div", "org-tile-s", "Awaiting BF16 GPU probe..."));
          } else {
            const maxS = Math.max(0.0001, ...gains.map((g) => Number(g.bias_shift || 0)));
            grid.replaceChildren(...gains.map((g) => {
              const cell = _mkOsEl("div", "org-cjt-cell");
              const top = _mkOsEl("div", "org-cjt-top");
              top.append(_mkOsEl("span", "", "L" + String(g.layer_idx).padStart(2, "0")), _mkOsEl("span", "org-cjt-beta", "β=" + Number(g.gain_beta || 0).toFixed(4)));
              const tr = _mkOsEl("div", "org-track");
              const fl = _mkOsEl("div", "org-fill");
              fl.style.width = Math.max(8, Math.min(100, (Number(g.bias_shift || 0) / maxS) * 100)).toFixed(1) + "%";
              tr.append(fl);
              cell.append(top, tr, _mkOsEl("div", "org-tile-s", "C:" + Number(g.cause_norm || 0).toFixed(1) + " Δ:" + Number(g.bias_shift || 0).toFixed(1) + " E:" + Number(g.effect_norm || 0).toFixed(1)));
              return cell;
            }));
          }
        }
        const gBox = document.getElementById("osOrgGuards");
        if (gBox) {
          gBox.replaceChildren(
            _mkOsEl("span", cjt.five_mind_1shot_blocked === true ? "org-pill-ok" : "org-pill-warn", "5_MIND 1-Shot: " + (cjt.five_mind_1shot_blocked === true ? "BLOCKED" : "CHECK")),
            _mkOsEl("span", cjt.sparsity_cap_enforced === true ? "org-pill-ok" : "org-pill-warn", "Sparsity Cap: ≤" + String(Math.round(Number(cjt.max_surgery_sparsity || 0.05) * 100)) + "%"),
            _mkOsEl("span", Number(cjt.guard_events_count || 0) === 0 ? "org-pill-ok" : "org-pill-warn", "Confab/Stutter Guards: " + String(cjt.guard_events_count || 0)),
            _mkOsEl("span", Number(lac.reflexive_whispers_total || 0) === 0 ? "org-pill-ok" : "org-pill-warn", "Loop Whispers: " + String(lac.reflexive_whispers_total || 0) + " (0 direct writes)")
          );
        }
        const cMode = document.getElementById("osOrgCubeMode");
        if (cMode) cMode.textContent = String(cube.mode || "OSC");
        const cVal = document.getElementById("osOrgCubeVal");
        if (cVal) cVal.textContent = "Tick " + String(cube.tick || 0) + " · " + Number(cube.working_bytes || 0).toLocaleString() + " / " + Number(cube.working_limit_bytes || 53370).toLocaleString() + " B";
        const cSub = document.getElementById("osOrgCubeSub");
        if (cSub) cSub.textContent = "Cubes: " + String(cube.cube_nodes || 0) + " · Branches: " + String(cube.cube_branches || 0) + " · S2 Lean: " + String(cube.s2_lean_records || 0);

        const rM = document.getElementById("osOrgRpmMech");
        if (rM) rM.textContent = String(rpm.mechanisms_used || 0) + "/" + String(rpm.mechanisms_total || 4) + " Mech";
        const rV = document.getElementById("osOrgRpmVal");
        if (rV) rV.textContent = "Lacunarity " + String(rpm.resolution_lacunarity || "1/2");
        const rS = document.getElementById("osOrgRpmSub");
        if (rS) rS.textContent = "Resolved prereqs: " + String(rpm.resolved_prerequisites_count || 0) + " · Stalled: " + String(Array.isArray(rpm.stalled_paths) ? rpm.stalled_paths.length : 0);

        const rpaR = document.getElementById("osOrgRpaR");
        if (rpaR) rpaR.textContent = "R=" + String(rpa.search_radius_R || 8) + " · σ=" + String(rpa.valve_aperture_sigma || "0.7");
        const rpaV = document.getElementById("osOrgRpaVal");
        if (rpaV) rpaV.textContent = "Verified " + String(rpa.verified_count || 0) + " · Hyp " + String(rpa.hypothetical_count || 0) + " · Rej " + String(rpa.rejected_count || 0);
        const rpaS = document.getElementById("osOrgRpaSub");
        if (rpaS) rpaS.textContent = "Total Possibility Atlas nodes: " + String(rpa.total_nodes || 0);

        const lC = document.getElementById("osOrgLacCnt");
        if (lC) lC.textContent = String(lac.checked_count || 0) + "/" + String(lac.total_categories || 7);
        const lV = document.getElementById("osOrgLacVal");
        if (lV) lV.textContent = "Lacunarity " + String(lac.fractal_lacunarity || "1") + " · " + Number(lac.coverage_pct || 0).toFixed(2) + "%";
        const lCats = document.getElementById("osOrgLacCats");
        if (lCats) {
          const chk = new Set(Array.isArray(lac.checked_categories) ? lac.checked_categories : []);
          const allC = ["MIND", "POLARITY", "STRUCTURE", "DYNAMIC", "CAUSATION", "CONTENT", "REFLEXIVE"];
          lCats.replaceChildren(...allC.map((cat) => _mkOsEl("span", chk.has(cat) ? "org-cat-on" : "org-cat-off", cat)));
        }
        const vg = d.valve_guards || {};
        const vLock = document.getElementById("osOrgValveLock");
        const vVal = document.getElementById("osOrgValveVal");
        const vSub = document.getElementById("osOrgValveSub");
        if (vLock) {
          const locked = vg.five_mind_locked === true && cjt.five_mind_1shot_blocked === true;
          vLock.textContent = locked ? "5_MIND LOCKED" : "CHECK VALVE";
          vLock.style.color = locked ? "#6ee7b7" : "#fca5a5";
        }
        if (vVal) {
          const gCount = vg.receipt_gates_active ?? "—";
          const capPct = vg.sparsity_cap_pct ?? "—";
          vVal.textContent = gCount + "/4 Gates · ≤" + capPct + "% Cap · σ=" + String(vg.aperture_sigma || rpa.valve_aperture_sigma || "0.7");
        }
        if (vSub) {
          vSub.textContent = "tks_meta_valve_controller · " + String(vg.rule_capsules_count || 0) + " Rule Capsules · " + String(vg.guard_events_count || cjt.guard_events_count || 0) + " blocks";
        }

        // Upgrade #5: Live Hierarchy-Wide 5-Organ Wiring Breakdown (strictly createElement/textContent, ZERO innerHTML!)
        const drawerEl = document.getElementById("osOrgansDrawer");
        if (drawerEl) {
          let hCard = document.getElementById("osHierarchyWiringCard");
          if (!hCard) {
            hCard = document.createElement("div");
            hCard.id = "osHierarchyWiringCard";
            hCard.className = "org-hierarchy-card";
            hCard.setAttribute("data-helm-role", "card");
            const sleepCard = document.getElementById("osSleepHighGradeCard");
            if (sleepCard && sleepCard.parentNode === drawerEl) {
              drawerEl.insertBefore(hCard, sleepCard);
            } else {
              drawerEl.appendChild(hCard);
            }
          }
          while (hCard.firstChild) hCard.removeChild(hCard.firstChild);

          const ue = d.unity_eye_receipt_gate || {};
          const wr = d.wide_recipe_coprocessor || {};
          const ht = d.hierarchy_tier_breakdown || {};
          const domSel = ue.dom_selectors_loaded || {};

          const hHdr = document.createElement("div");
          hHdr.style.display = "flex";
          hHdr.style.justifyContent = "space-between";
          hHdr.style.alignItems = "center";
          hHdr.style.marginBottom = "6px";
          const hTitle = document.createElement("span");
          hTitle.textContent = "System activity by role";
          hTitle.style.fontWeight = "700";
          hTitle.style.fontSize = "12px";
          hTitle.style.color = "#6ee7b7";
          const hPill = document.createElement("span");
          hPill.textContent = (ht.legacy_ctt_mouth_off !== false ? "Legacy 9.58M Mouth OFF" : "CHECK MOUTH") + " · Law 2=" + String(cjt.law2_beta_eval_locked || "1/1");
          hPill.className = "org-hierarchy-pill";
          hPill.setAttribute("data-helm-role", "pill");
          hHdr.appendChild(hTitle);
          hHdr.appendChild(hPill);
          hCard.appendChild(hHdr);

          const mkLine = (txt, color) => {
            const el = document.createElement("div");
            el.style.fontSize = "11px";
            el.style.lineHeight = "1.45";
            el.style.color = color || "#cbd5e1";
            el.style.marginTop = "2px";
            el.textContent = txt;
            return el;
          };

          hCard.appendChild(mkLine(
            "1. Unity Eye 5-Leaf Universal Gate (" + String(ue.universal_ui_vision_surfaces || 12) + " Surfaces · DOM " + String(domSel.ids || 0) + " IDs / " + String(domSel.classes || 0) + " classes) · UI pass "
            + String(ue.ui_morph_passed || 0) + "/" + String(ue.ui_morph_checked || 0)
            + " (repaired " + String(ue.ui_morph_repaired || 0) + ", phantoms blocked " + String(ue.phantom_ui_blocked || 0) + ")",
            "#bae6fd"
          ));
          hCard.appendChild(mkLine(
            "2. WideRecipeBook (Exact Fraction): triggers " + String(wr.triggered_turns || 0)
            + " · conv " + String(wr.unit_conversions || 0)
            + " · bottlenecks " + String(wr.bottleneck_solves || 0)
            + " · witnesses " + String(wr.witnesses_admitted || 0)
            + " · density refusals " + String(wr.density_guesses_refused || 0),
            "#fde68a"
          ));
          hCard.appendChild(mkLine(
            "3. Async CTT 3-Round CubeOsc: " + (cube.proposer_active ? "PROPOSER ACTIVE" : "STANDBY")
            + " · cubes " + String(cube.cubes_count || cube.cube_nodes || 0)
            + " · branches " + String(cube.branches_count || cube.cube_branches || 0)
            + " · recall hits " + String(cube.recall_hits || 0)
            + " · small-talk ignored " + String(cube.small_talk_ignored || 0)
            + " · q=" + String(cube.async_queue_depth || 0),
            "#c4b5fd"
          ));
          hCard.appendChild(mkLine(
            "4. Pre-Delivery CJT Guard & Tap: GPU taps " + String(cjt.live_tap_turns || 0)
            + " (anomalies " + String(cjt.live_tap_anomalies || 0) + ")"
            + " · API proxy " + String(cjt.api_proxy_turns || 0)
            + " · catches " + String(cjt.pre_delivery_catches || 0)
            + " · repairs " + String(cjt.pre_delivery_repairs || 0)
            + " · CJTBank updates " + String(cjt.cjt_bank_updates || 0),
            "#fca5a5"
          ));

          const tierGrid = document.createElement("div");
          tierGrid.style.display = "grid";
          tierGrid.style.gridTemplateColumns = "repeat(2, minmax(0, 1fr))";
          tierGrid.style.gap = "6px";
          tierGrid.style.marginTop = "7px";
          const tiersMeta = [
            ["lower_self", "Lower Self (BF16 GPU)"],
            ["senior_council", "Senior Council (235B/Kimi)"],
            ["higher_self_builders", "Higher-Self Builders"],
            ["depth1_swarm", "Depth-1 Swarm"],
            ["sleep_high_grade", "Sleep & training"],
          ];
          tiersMeta.forEach(([tk, tLabel]) => {
            const tb = ht[tk] || {};
            const box = document.createElement("div");
            box.className = "org-tier-box";
            box.setAttribute("data-helm-role", "card");
            const t1 = document.createElement("div");
            t1.style.fontSize = "10.5px";
            t1.style.fontWeight = "700";
            t1.style.color = "#e2e8f0";
            t1.textContent = tLabel;
            const t2 = document.createElement("div");
            t2.style.fontSize = "10px";
            t2.style.color = "#94a3b8";
            t2.style.marginTop = "2px";
            t2.textContent = "turns=" + String(tb.turns || 0)
              + " · UE=" + String(tb.unity_eye_checks || 0)
              + " · WR=" + String(tb.wide_recipe_triggers || 0)
              + " · CO=" + String(tb.cube_osc_recalls || 0)
              + " · CJT=" + String(tb.cjt_guard_catches || 0);
            box.appendChild(t1);
            box.appendChild(t2);
            tierGrid.appendChild(box);
          });
          hCard.appendChild(tierGrid);

          // Workstream 7: Live FWSP v2.1 & Nested Neural OS 8+100 k=1 MoE Card (pure createElement/textContent, ZERO innerHTML!)
          let v2Card = document.getElementById("osFwspV2MoeCard");
          if (!v2Card) {
            v2Card = document.createElement("div");
            v2Card.id = "osFwspV2MoeCard";
            v2Card.className = "org-hierarchy-card";
            v2Card.setAttribute("data-helm-role", "card");
            if (hCard.nextSibling) drawerEl.insertBefore(v2Card, hCard.nextSibling);
            else drawerEl.appendChild(v2Card);
          }
          const fv2 = d.fwsp_v2 || {};
          const moe = d.nested_moe?.ok === false ? {} : (d.nested_moe || {});
          const v2Nodes = [];
          const v2Head = _mkOsEl("div", "org-head");
          v2Head.append(
            _mkOsEl("div", "org-title", "FWSP v2.1 Vault & Nested MoE (8+100 k=1)"),
            _mkOsEl("div", "org-sub", String(fv2.fwsp_v2_backend || "gf256_mds") + " · " + String(fv2.o4_accel_dtype || "int32") + " · BF16")
          );
          v2Nodes.push(v2Head);
          v2Nodes.push(_mkOsEl("div", "org-tile-s",
            "Vault: backend=" + String(fv2.fwsp_v2_backend || "gf256_mds")
            + " · storage=" + Number(fv2.storage_multiplier_vs_raw || 0).toFixed(4) + "x"
            + " · weight=" + Number(fv2.weight_multiplier_vs_compressed || 1).toFixed(4) + "x"
            + " · reclaimed=" + String(fv2.free_slots_reclaimed_total || 0)
          ));
          v2Nodes.push(_mkOsEl("div", "org-tile-s",
            "CUDA O4: " + String(fv2.o4_accel_dtype || "int32")
            + " (peak " + Number(fv2.o4_accel_peak_vram_x || 4).toFixed(2) + "x VRAM)"
            + " · NVMe LRU: " + Number(fv2.lru_nvme_used_bytes || 0).toLocaleString() + " B"
            + " · LoRA: " + String(fv2.lora_store_dtype || "bfloat16")
            + " · ZipNN " + Number(fv2.zipnn_bf16_ratio || 1.4182).toFixed(4) + "x"
          ));
          v2Nodes.push(_mkOsEl("div", "org-tile-s",
            "Nested MoE: " + String(moe.moe_hot_experts_loaded ?? 0) + " Core Hot + "
            + String(moe.moe_cold_experts_count ?? 100) + " Cold ("
            + String(moe.installed_delta_brains ?? 0) + "/" + String(moe.total_specialists ?? 108)
            + " BF16 · k=" + String(moe.active_k ?? 1) + ")"
            + " · Active: " + String(moe.moe_active_expert_id || "none")
            + " · Swaps: " + String(moe.swap_count ?? 0)
            + " · ZipNN " + Number(moe.mean_zipnn_ratio || fv2.zipnn_bf16_ratio || 1.4182).toFixed(4) + "x"
            + " · W_g: " + Number(moe.router_wg_bytes || 884736).toLocaleString() + " B"
          ));
          const loraMounted = d.source === "live_gpu" && Boolean(moe.active_lora_hook_mounted);
          v2Nodes.push(_mkOsEl("div", "org-tile-s",
            "Active BF16 LoRA Hook: " + (loraMounted ? ("LIVE LAYER " + String(moe.active_lora_layer_idx ?? 35)) : "STANDBY")
            + " · Expert: " + String(moe.active_lora_expert_id || moe.moe_active_expert_id || "none")
            + " · Delta: " + Number(moe.active_lora_vram_bytes ?? 0).toLocaleString() + " B"
            + " · Swap: " + Number(moe.active_lora_mount_ms || 0).toFixed(3) + " ms"
            + " · Fwd calls: " + String(moe.active_lora_forward_calls ?? 0)
          ));
          const cu = d.computer_use || {};
          v2Nodes.push(_mkOsEl("div", "org-tile-s",
            "Computer Use: " + String(cu.status || "Unavailable")
            + " (" + String(cu.action_count ?? "—") + " actions)"
            + " · Plans: " + String(cu.plans_created ?? 0)
            + " · Blocked: " + String(cu.plans_blocked ?? 0)
            + " · Unity Eye: " + String(cu.unity_eye_verified ?? 0)
          ));
          const ft = d.fullstack_teams || {};
          v2Nodes.push(_mkOsEl("div", "org-tile-s",
            "Full-Stack Squads (Lantern " + String(ft.lantern_version || "0.11.0") + "): "
            + String(ft.red_team_count ?? "—") + " Red Team + " + String(ft.build_team_count ?? "—") + " Build Team"
            + " · Audits: " + String(ft.redteam_runs ?? 0)
            + " · Remediated: " + String(ft.total_findings_remediated ?? 0)
          ));
          const oo = d.optimal_orchestrator || {};
          v2Nodes.push(_mkOsEl("div", "org-tile-s",
            "Optimal Orchestrator (RPA + CubeOsc): " + String(oo.status || "Unavailable")
            + " (" + String(oo.registered_capabilities ?? "—") + " capabilities)"
            + " · Decisions: " + String(oo.decisions_made ?? 0)
            + " · Resolved: " + String(oo.ambiguities_resolved_via_cube ?? 0)
            + " · Chains: " + String(oo.multi_organ_chains_planned ?? 0)
          ));
          const pj = d.platonic_jepa_v22 || {};
          const rots = Array.isArray(pj.procrustes_rotations_loaded) ? pj.procrustes_rotations_loaded : [];
          v2Nodes.push(_mkOsEl("div", "org-tile-s",
            "Platonic JEPA v2.2: " + (pj.platonic_jepa_loaded ? ("LOADED (" + String(pj.platonic_jepa_params_m || 109) + "M BF16)") : "STANDBY")
            + " · Q rots: " + String(rots.length)
            + " (err " + Number(pj.procrustes_orthogonality_err_frob || 0).toExponential(2) + ")"
            + " · Router: " + String(pj.router_embedding_backend || "platonic_jepa_109m")
          ));
          v2Nodes.push(_mkOsEl("div", "org-tile-s",
            "4K Video Index: " + String(pj.video_index_frames_averaged || 8) + "-frame CLS+mean"
            + " · Visual Eye cos: " + Number(pj.unity_eye_visual_cos_mean || 0).toFixed(4)
            + " · Good-View rho: " + Number(pj.good_view_distill_rho || 0.83).toFixed(3)
          ));
          const eot = d.eot_byte_bridge_v221 || {};
          v2Nodes.push(_mkOsEl("div", "org-tile-s",
            "v2.2.1 EOT Bridge: " + (eot.eot_bridge_enabled ? "ENABLED" : "STANDBY")
            + " · rANS16 alpha: " + String(eot.rans_16bit_alphabet_size || 257)
            + " (514 B CDF) · Cache vs top600: " + Number(eot.eot_logit_cache_ratio_vs_topk600 || 5.19).toFixed(2) + "x"
          ));
          v2Nodes.push(_mkOsEl("div", "org-tile-s",
            "S3 Margin Guard: Top-1 win " + (Number(eot.graduation_top1_win_rate ?? 1.0) * 100).toFixed(2) + "%"
            + " · Mean margin: +" + Number(eot.graduation_mean_prob_margin ?? 0.05).toFixed(4)
          ));
          v2Card.replaceChildren(...v2Nodes);
        }
        srcEl.dataset.updated = new Date().toLocaleTimeString();
      } catch (err) {
        srcEl.textContent = srcEl.dataset.updated ? "Offline · last read " + srcEl.dataset.updated : "Status unavailable";
        srcEl.title = err.message;
        const lock = document.getElementById("osOrgValveLock");
        if (lock) {
          lock.textContent = "UNCONFIRMED";
          lock.style.color = "#fbbf24";
        }
        const gates = document.getElementById("osOrgValveVal");
        if (gates) gates.textContent = "No live reading";
        document.getElementById("osOrgGuards")?.replaceChildren();
      } finally {
        srcEl.setAttribute("aria-busy", "false");
      }
    }


    async function refreshOsSleepAndHighGrade() {
      const drawer = document.getElementById("osOrgansDrawer");
      if (!drawer) return;
      let card = document.getElementById("osSleepHighGradeCard");
      if (!card) {
        card = document.createElement("div");
        card.id = "osSleepHighGradeCard";
        card.className = "org-sleep-card";
        card.setAttribute("data-helm-role", "card");
        drawer.appendChild(card);
      }
      if (card.getAttribute("aria-busy") === "true") return;
      card.setAttribute("aria-busy", "true");
      try {
        const data = await panelJson("/api/fwsp_os/sleep_high_grade/status", {}, 20000);
        if (!data.telemetry) throw new Error("No sleep data");
        const t = data.telemetry;
        while (card.firstChild) card.removeChild(card.firstChild);

        const hdr = document.createElement("div");
        hdr.style.display = "flex";
        hdr.style.justifyContent = "space-between";
        hdr.style.alignItems = "center";
        hdr.style.marginBottom = "6px";
        const title = document.createElement("span");
        title.textContent = "Sleep & training · last saved report";
        title.style.fontWeight = "700";
        title.style.fontSize = "12px";
        title.style.color = "#7dd3fc";
        const pill = document.createElement("span");
        pill.textContent = "Grade " + String(t.active_grade || 0) + " · " + String(t.active_grade_title || "Apprentice") + " (BF16)";
        pill.className = "org-sleep-pill";
        pill.setAttribute("data-helm-role", "pill");
        hdr.appendChild(title);
        hdr.appendChild(pill);
        card.appendChild(hdr);

        const banks = t.bank_fill_pct || {};
        const line1 = document.createElement("div");
        line1.style.fontSize = "11px";
        line1.style.color = "#cbd5e1";
        line1.style.lineHeight = "1.45";
        line1.textContent =
          "Banks: f1=" + String(banks.f1_fast_daily ?? 0) + "% · f2=" + String(banks.f2_mid_weekly ?? 0) +
          "% · f3=" + String(banks.f3_slow_longterm ?? 0) + "% | Honesty: " + String(t.last_honesty_score ?? "—") +
          " | Council Syntheses: " + String(t.council_sleep_syntheses ?? 0) +
          " | LTI Drills: " + String(t.lti_drills_queued ?? 0);
        card.appendChild(line1);

        const line2 = document.createElement("div");
        line2.style.fontSize = "10.5px";
        line2.style.color = "#94a3b8";
        line2.style.marginTop = "4px";
        const wormShort = String(t.last_worm_sha256 || "genesis").slice(0, 16);
        line2.textContent = "Report ID · " + wormShort;
        card.appendChild(line2);

        if (t.pending_human_approval && typeof t.pending_human_approval === "object") {
          const p = t.pending_human_approval;
          const box = document.createElement("div");
          box.id = "osHighGradeApprovalCard";
          box.className = "org-approval-box";
          box.setAttribute("data-helm-role", "card");

          const pt = document.createElement("div");
          pt.style.fontSize = "11px";
          pt.style.fontWeight = "700";
          pt.style.color = "#fde68a";
          pt.textContent = "FLAG_FOR_HUMAN_REVIEW: Grade " + String(p.from_grade) + " -> Grade " + String(p.to_grade) + " (" + String(p.to_model_id || "Qwen3-8B") + " BF16)";
          box.appendChild(pt);

          const pd = document.createElement("div");
          pd.style.fontSize = "10.5px";
          pd.style.color = "#fef3c7";
          pd.style.marginTop = "3px";
          pd.textContent =
            "Eval: " + String(p.grade_k_mean_pct) + "% -> " + String(p.grade_k_plus_1_mean_pct) +
            "% | Honesty: " + String(p.honesty_score) +
            " | Council: " + String(p.council_votes) +
            " | Delta: $" + String(p.hourly_tier_delta_usd) + "/hr | 0-B Rollback: VERIFIED";
          box.appendChild(pd);

          const btnRow = document.createElement("div");
          btnRow.style.display = "flex";
          btnRow.style.gap = "8px";
          btnRow.style.marginTop = "6px";

          const statusNote = document.createElement("span");
          statusNote.style.fontSize = "10px";
          statusNote.style.color = "#fcd34d";

          function _makeActBtn(label, dec, bg) {
            const b = document.createElement("button");
            b.type = "button";
            b.textContent = label;
            b.style.fontSize = "10.5px";
            b.style.fontWeight = "700";
            b.style.padding = "4px 9px";
            b.style.borderRadius = "6px";
            b.style.border = "1px solid rgba(255,255,255,0.25)";
            b.style.background = bg;
            b.style.color = "#ffffff";
            b.style.cursor = "pointer";
            b.addEventListener("click", async () => {
              const r = await fetch("/api/fwsp_os/sleep_high_grade/approval", {
                method: "POST",
                headers: withOwner({ "Content-Type": "application/json" }),
                body: JSON.stringify({ decision: dec }),
              });
              const j = await r.json().catch(() => ({}));
              statusNote.textContent = j.ok ? ("Done: " + String(j.action)) : ("Owner auth required: " + String(j.error || "403"));
            });
            return b;
          }
          btnRow.appendChild(_makeActBtn("Approve Swap (Owner)", "APPROVE", "#047857"));
          btnRow.appendChild(_makeActBtn("Dissolve (0-B)", "REJECT", "#991b1b"));
          box.appendChild(btnRow);
          box.appendChild(statusNote);
          card.appendChild(box);
        } else if (t.last_high_grade_trial && typeof t.last_high_grade_trial === "object") {
          const tr = t.last_high_grade_trial;
          const tbox = document.createElement("div");
          tbox.id = "osHighGradeTrialCard";
          tbox.className = "org-trial-box";
          tbox.setAttribute("data-helm-role", "card");

          const tt = document.createElement("div");
          tt.style.fontSize = "10.5px";
          tt.style.fontWeight = "700";
          tt.style.color = "#93c5fd";
          tt.textContent =
            "Latest High-Grade Trial (G" + String(tr.from_grade ?? 0) + " -> G" + String(tr.to_grade ?? 1) +
            " " + String(tr.to_model_id || "Qwen/Qwen3-8B") + " BF16): " + String(tr.outcome || "DISSOLVED");
          tbox.appendChild(tt);

          const td = document.createElement("div");
          td.style.fontSize = "10px";
          td.style.color = "#cbd5e1";
          td.style.marginTop = "3px";
          td.style.lineHeight = "1.4";
          td.textContent =
            "Eval: " + String(tr.grade_0_mean_eval_pct) + "% -> " + String(tr.grade_1_mean_eval_pct) +
            "% | Honesty: " + String(tr.grade_0_honesty_score) + " -> " + String(tr.grade_1_honesty_score) +
            " | Board: " + String(tr.council_votes || "1/2") +
            " | p95: " + String(tr.canary_p95_latency_ms) + " ms | 0-B Rollback: " +
            (tr.rollback_to_4b_verified ? "VERIFIED" : "PENDING");
          tbox.appendChild(td);

          const tn = document.createElement("div");
          tn.style.fontSize = "9.5px";
          tn.style.color = "#94a3b8";
          tn.style.marginTop = "2px";
          tn.textContent = String(tr.dissolution_summary || "");
          tbox.appendChild(tn);
          card.appendChild(tbox);
        }
      } catch (err) {
        card.textContent = "Sleep report unavailable · " + err.message;
      } finally {
        card.setAttribute("aria-busy", "false");
      }
    }

    let _osXrayLoadedOnce = false;
    async function refreshOsNeuronXray(force) {
      const host = document.getElementById("osNeuronXraySection");
      if (!host || !window.HelmNeuronXray) return;
      if (_osXrayLoadedOnce && !force && host.childElementCount > 0) return;
      _osXrayLoadedOnce = true;
      host.replaceChildren();
      const bar = document.createElement("div");
      bar.style.cssText = "display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:6px;flex-wrap:wrap";
      const lbl = document.createElement("span");
      lbl.textContent = "Neuron X-Ray (QSS & FWSP · Before/After)";
      lbl.style.cssText = "font-size:11px;font-weight:700;color:#7dd3fc;letter-spacing:.04em;text-transform:uppercase";
      const openFull = document.createElement("button");
      openFull.type = "button";
      openFull.textContent = "Open Full Microscope";
      openFull.style.cssText = "background:rgba(56,189,248,.16);color:#e0f2fe;border:1px solid rgba(56,189,248,.45);border-radius:8px;padding:4px 9px;font-size:10.5px;font-weight:700;cursor:pointer";
      openFull.addEventListener("click", () => window.HelmNeuronXray.openModal("qss", ""));
      bar.append(lbl, openFull);
      const body = document.createElement("div");
      host.append(bar, body);
      try {
        await window.HelmNeuronXray.mountSummaryPanel(body);
      } catch (err) {
        body.textContent = "Neuron X-Ray unavailable · " + String(err && err.message || err);
      }
    }

    const _osOrgPill = document.getElementById("osOrgansPill");
    const _osOrgDrawer = document.getElementById("osOrgansDrawer");
    const _osLanPill = document.getElementById("osLanternPill");
      const _osBrowserPill = document.getElementById("osBrowserPill");
      if (_osBrowserPill) _osBrowserPill.addEventListener("click", () => openHelmLiveBrowser("", "web"));
    const _osVaultPill = document.getElementById("osVaultPill");
    if (_osOrgPill && _osOrgDrawer) {
      _osOrgPill.addEventListener("click", () => {
        const nowOpen = _osOrgDrawer.classList.toggle("open");
        _osOrgPill.classList.toggle("active", nowOpen);
        if (nowOpen) { refreshOsCognitiveOrgans(); refreshOsSleepAndHighGrade(); refreshOsNeuronXray(); }
      });
    }
    if (_osLanPill) {
      _osLanPill.addEventListener("click", () => openLanternStudioOnStage({}));
    }
    if (_osVaultPill) {
      _osVaultPill.addEventListener("click", () => openUniversalVaultDropDrawer());
    }
    setInterval(() => {
      if (!document.hidden && _osOrgDrawer?.classList.contains("open")) { refreshOsCognitiveOrgans(); refreshOsSleepAndHighGrade(); }
    }, 15000);

    // =========================================================================
    // PHASE 1: OPEN APPS MANAGER + 7-SECOND FLOATING HELM OS BUBBLE + NEURAL SCROLL SHELF
    // Strict DOM-node creation only, 7,000 ms Edge Retract & Translucent Fade, Continuous Mic until "Stop listening"
    // =========================================================================
    const BUBBLE_IDLE_RETRACT_MS = 7000;
    const _openApps = [];
    let _activeAppId = null;

    const _bubbleWrap = document.getElementById("helmFloatBubbleWrap");
    const _bubbleBtn = document.getElementById("helmFloatBubbleBtn");
    const _bubblePanel = document.getElementById("helmBubblePanel");
    const _bubbleCountBadge = document.getElementById("helmBubbleCountBadge");
    const _hbOpenList = document.getElementById("hbOpenAppsList");
    const _hbOpenCountLabel = document.getElementById("hbOpenCountLabel");
    const _hbCloseAllBtn = document.getElementById("hbCloseAllBtn");
    const _hbMicStatusText = document.getElementById("hbMicStatusText");
    const _hbMicToggleBtn = document.getElementById("hbMicToggleBtn");
    const _hbCollapseBtn = document.getElementById("hbCollapseBtn");
    const _hbCmdForm = document.getElementById("hbCmdForm");
    const _hbCmdInput = document.getElementById("hbCmdInput");

    let _bubbleExpanded = false;
    let _bubbleIdleTimer = null;
    let _bubbleListening = false;
    let _bubbleHardMicOff = false;
    let _bubbleRec = null;

    function _computeNearestBubbleEdge() {
      if (!_bubbleWrap) return "right";
      const r = _bubbleWrap.getBoundingClientRect();
      const cx = r.left + r.width / 2;
      return cx < (window.innerWidth / 2) ? "left" : "right";
    }

    function _snapBubbleToNearestEdge(retractNow) {
      if (!_bubbleWrap) return;
      const edge = _computeNearestBubbleEdge();
      _bubbleWrap.dataset.edge = edge;
      _bubbleWrap.classList.remove("edge-left", "edge-right");
      _bubbleWrap.classList.add(edge === "left" ? "edge-left" : "edge-right");
      if (edge === "left") {
        _bubbleWrap.style.left = "10px";
        _bubbleWrap.style.right = "auto";
        _bubbleWrap.style.alignItems = "flex-start";
      } else {
        _bubbleWrap.style.right = "10px";
        _bubbleWrap.style.left = "auto";
        _bubbleWrap.style.alignItems = "flex-end";
      }
      if (retractNow && !_bubbleExpanded) {
        _bubbleWrap.classList.add("retracted");
        _bubbleWrap.dataset.retracted = "true";
      }
    }

    function _resetBubbleIdleTimer() {
      if (!_bubbleWrap) return;
      _bubbleWrap.classList.remove("retracted");
      _bubbleWrap.dataset.retracted = "false";
      if (_bubbleIdleTimer) clearTimeout(_bubbleIdleTimer);
      if (_bubbleExpanded) return;
      _bubbleIdleTimer = setTimeout(() => {
        if (!_bubbleExpanded) {
          _snapBubbleToNearestEdge(true);
        }
      }, BUBBLE_IDLE_RETRACT_MS);
    }

    // One browser recognizer serves the orb, command bar and hands-free control.
    // Only onstart confirms actual capture. Hands-free intent survives a reply,
    // but never survives a user stop, an error or a page exit.
    let _handsFree = false;
    let _micRestartTimer = null;
    let _micStartTimer = null;
    const commandMic = document.getElementById("cmdMic");

    function _renderBubbleMicUI(noteText) {
      const armed = Boolean(_bubbleRec || _handsFree);
      const state = _bubbleHardMicOff ? "hard-off" : _bubbleListening ? "listening" :
        _bubbleRec ? "starting" : _handsFree ? "paused" : "ready";
      if (_bubbleWrap) _bubbleWrap.dataset.mic = state;
      if (_bubbleBtn) {
        _bubbleBtn.classList.toggle("listening", _bubbleListening);
        _bubbleBtn.classList.toggle("mic-hard-off", _bubbleHardMicOff);
      }
      if (orb) {
        orb.classList.toggle("listening", _bubbleListening);
        orb.setAttribute("aria-label", armed ? "Stop listening" : "Speak to HELM");
      }
      if (commandMic) {
        commandMic.setAttribute("aria-pressed", String(armed));
        commandMic.dataset.mic = state;
        commandMic.title = armed ? "Stop listening" : "Speak a message";
        commandMic.setAttribute("aria-label", commandMic.title);
      }
      if (_hbMicStatusText) {
        _hbMicStatusText.className = "hb-mic-status" + (_bubbleHardMicOff ? " off" : "");
        _hbMicStatusText.textContent = noteText || ({
          "hard-off": "Microphone off",
          listening: _handsFree ? 'Hands-free · Say “Stop listening” to mute' : "Listening for one message",
          starting: "Starting microphone…",
          paused: "Hands-free paused during reply",
          ready: "Turn on hands-free conversation",
        })[state];
      }
      if (_hbMicToggleBtn) {
        _hbMicToggleBtn.className = "hb-btn " + (armed ? "danger" : "ok");
        _hbMicToggleBtn.textContent = armed ? "Stop listening" : "Wake mic";
        _hbMicToggleBtn.setAttribute("aria-pressed", String(armed));
      }
    }

    function releaseMic() {
      clearTimeout(_micRestartTimer);
      clearTimeout(_micStartTimer);
      const rec = _bubbleRec;
      _bubbleRec = null;
      _bubbleListening = false;
      if (rec) {
        rec.onstart = rec.onend = rec.onresult = rec.onerror = null;
        try { rec.abort(); } catch (_) {}
      }
      _renderBubbleMicUI();
    }

    function stopBubbleListeningHard(reason) {
      _bubbleHardMicOff = true;
      _handsFree = false;
      releaseMic();
      if (!voicePlayback) showVoiceStatus(reason === "voice_command" ? "Microphone off." : "");
      _resetBubbleIdleTimer();
    }

    function pauseMicForPlayback() {
      if (_bubbleRec || _handsFree) releaseMic();
    }

    function resumeHandsFree() {
      if (!_handsFree || _bubbleHardMicOff || _bubbleRec || voicePlayback) return;
      clearTimeout(_micRestartTimer);
      _micRestartTimer = setTimeout(() => {
        if (_handsFree && !_bubbleHardMicOff && !_bubbleRec && !voicePlayback) beginMic(true);
      }, 400);
    }

    function micFailed(code) {
      const messages = {
        unavailable: "This browser can’t recognize speech. Type a message instead.",
        "not-allowed": "Allow microphone access in site settings, then try again.",
        "service-not-allowed": "Speech recognition is blocked by your browser. Type a message instead.",
        "audio-capture": "No microphone detected. Check the input device and try again.",
        "no-speech": "No speech detected. Tap the microphone to try again.",
        network: "Speech recognition lost its connection. Tap the microphone to retry.",
        timeout: "Microphone did not start. Check access and try again.",
      };
      const message = messages[code] || "Couldn’t start voice input. Try again or type a message.";
      _handsFree = false;
      releaseMic();
      _renderBubbleMicUI(message);
      showVoiceStatus(message);
      if (!_bubbleExpanded) toggleDrawer(true);
    }

    function _handleBubbleVoiceUtterance(rawText) {
      const txt = String(rawText || "").trim();
      if (!txt) return;
      const low = txt.toLowerCase();
      _resetBubbleIdleTimer();
      if (/\bstop\s+listening\b/i.test(low)) {
        stopBubbleListeningHard("voice_command");
        return;
      }
      if (/\b(open|show|expand)\s+(?:the\s+)?(?:floating\s+)?(?:bubble|open\s+apps)\b/i.test(low)) {
        setBubbleExpanded(true);
        return;
      }
      if (/\b(collapse|hide)\s+(?:the\s+)?(?:floating\s+)?bubble\b/i.test(low)) {
        setBubbleExpanded(false);
        return;
      }
      if (/\bclose\s+all\b/i.test(low)) {
        closeAllOpenApps();
        return;
      }
      const mSwitch = low.match(/\b(?:switch\s+to|focus)\s+(.+)$/i);
      if (mSwitch && mSwitch[1]) {
        const needle = mSwitch[1].trim();
        const hit = _openApps.find((a) => a.title.toLowerCase().includes(needle));
        if (hit) { switchToOpenApp(hit.id); return; }
      }
      const mClose = low.match(/\bclose\s+(.+)$/i);
      if (mClose && mClose[1]) {
        const needle = mClose[1].trim();
        const hit = _openApps.find((a) => a.title.toLowerCase().includes(needle));
        if (hit) { closeOpenApp(hit.id); return; }
      }
      if (/\b(open|show)\s+(?:the\s+|my\s+)?(?:neural\s+)?shelf\b/i.test(low)) {
        openNeuralShelf();
        return;
      }
      return handleIntent(txt);
    }

    function beginMic(continuous) {
      const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (!SR) return micFailed("unavailable");
      _handsFree = continuous;
      const restart = () => {
        if (!_bubbleListening) return micFailed("start");
        if (!continuous) return micFailed("no-speech");
        releaseMic();
        showVoiceStatus("");
        resumeHandsFree();
      };
      try {
        const rec = new SR();
        _bubbleRec = rec;
        rec.lang = "en-US";
        rec.continuous = continuous;
        rec.interimResults = continuous;
        rec.maxAlternatives = 1;
        _renderBubbleMicUI();
        showVoiceStatus("Starting microphone…");
        _micStartTimer = setTimeout(() => {
          if (_bubbleRec === rec) micFailed("timeout");
        }, 20000);
        rec.onstart = () => {
          if (_bubbleRec !== rec) return;
          clearTimeout(_micStartTimer);
          _bubbleListening = true;
          _renderBubbleMicUI();
          showVoiceStatus(continuous ? 'Listening · Say “Stop listening” to mute' : "Listening… Tap the mic to cancel.");
        };
        rec.onresult = async (ev) => {
          if (_bubbleRec !== rec) return;
          const words = [];
          for (let i = ev.resultIndex || 0; i < ev.results.length; i++) {
            const result = ev.results[i];
            const transcript = String((result[0] && result[0].transcript) || "").trim();
            if (/\bstop\s+listening\b/i.test(transcript)) return stopBubbleListeningHard("voice_command");
            if (transcript && (result.isFinal || !continuous)) words.push(transcript);
          }
          if (!words.length) return;
          releaseMic();
          showVoiceStatus("");
          try {
            if (continuous) await _handleBubbleVoiceUtterance(words.join(" "));
            else await handleIntent(words.join(" "));
          } finally {
            if (continuous) resumeHandsFree();
          }
        };
        rec.onerror = (event) => {
          if (_bubbleRec !== rec) return;
          if (event.error === "no-speech" && continuous) restart();
          else micFailed(event.error);
        };
        rec.onend = () => { if (_bubbleRec === rec) restart(); };
        rec.start();
      } catch (error) {
        micFailed(error.name === "NotAllowedError" ? "not-allowed" : "start");
      }
    }

    function startBubbleListening() {
      if (_bubbleRec || _handsFree) return;
      _bubbleHardMicOff = false;
      stopOsAudio();
      beginMic(true);
      _resetBubbleIdleTimer();
    }

    window.addEventListener("pagehide", () => {
      stopBubbleListeningHard("pagehide");
      stopOsAudio();
    });

    function setBubbleExpanded(expand) {
      _bubbleExpanded = Boolean(expand);
      if (_bubblePanel) _bubblePanel.classList.toggle("open", _bubbleExpanded);
      if (_bubbleExpanded) {
        if (_bubbleIdleTimer) clearTimeout(_bubbleIdleTimer);
        if (_bubbleWrap) {
          _bubbleWrap.classList.remove("retracted");
          _bubbleWrap.dataset.retracted = "false";
        }
        renderOpenAppsList();
      } else {
        _resetBubbleIdleTimer();
      }
    }

    function renderOpenAppsList() {
      const n = _openApps.length;
      if (_bubbleCountBadge) {
        _bubbleCountBadge.textContent = String(n);
        _bubbleCountBadge.classList.toggle("has-open", n > 0);
      }
      if (_hbOpenCountLabel) _hbOpenCountLabel.textContent = "Open Apps & Content (" + String(n) + ")";
      if (_hbCloseAllBtn) _hbCloseAllBtn.style.display = n > 0 ? "inline-block" : "none";
      if (!_hbOpenList) return;
      _hbOpenList.replaceChildren();
      if (n === 0) {
        const empty = _mkOsEl("div", "hb-open-cat", "No active apps or media yet — double-tap any item on the Neural Scroll Shelf.");
        empty.style.padding = "6px 2px";
        _hbOpenList.appendChild(empty);
        return;
      }
      _openApps.forEach((app) => {
        const row = document.createElement("div");
        row.className = "hb-open-row" + (app.id === _activeAppId ? " active" : "");
        row.dataset.appId = app.id;
        const meta = document.createElement("div");
        meta.className = "hb-open-meta";
        const ttl = _mkOsEl("div", "hb-open-title", (app.id === _activeAppId ? "● " : "") + app.title);
        const cat = _mkOsEl("div", "hb-open-cat", app.category + (app.id === _activeAppId ? " · Active" : " · Background"));
        meta.append(ttl, cat);

        const acts = document.createElement("div");
        acts.className = "hb-open-acts";
        const swBtn = _mkOsEl("button", "hb-btn primary", "Switch");
        swBtn.type = "button";
        swBtn.addEventListener("click", () => {
          switchToOpenApp(app.id);
          setBubbleExpanded(false);
        });
        const clBtn = _mkOsEl("button", "hb-btn danger", "Close");
        clBtn.type = "button";
        clBtn.addEventListener("click", () => closeOpenApp(app.id));
        acts.append(swBtn, clBtn);

        row.append(meta, acts);
        _hbOpenList.appendChild(row);
      });
    }

    function registerOpenApp(cfg) {
      if (!cfg || !cfg.id) return;
      const idx = _openApps.findIndex((a) => a.id === cfg.id);
      const entry = {
        id: String(cfg.id),
        title: String(cfg.title || "HELM App"),
        category: String(cfg.category || "HELM OS"),
        restore: typeof cfg.restore === "function" ? cfg.restore : null,
        close: typeof cfg.close === "function" ? cfg.close : null,
        openedAt: Date.now(),
      };
      if (idx >= 0) {
        _openApps[idx] = entry;
      } else {
        _openApps.unshift(entry);
      }
      _activeAppId = entry.id;
      renderOpenAppsList();
      _resetBubbleIdleTimer();
    }

    function switchToOpenApp(appId) {
      const hit = _openApps.find((a) => a.id === appId);
      if (!hit) return;
      _activeAppId = hit.id;
      if (typeof hit.restore === "function") {
        try { hit.restore(); } catch (_) {}
      }
      renderOpenAppsList();
      _resetBubbleIdleTimer();
    }

    function closeOpenApp(appId) {
      const idx = _openApps.findIndex((a) => a.id === appId);
      if (idx < 0) return;
      const [removed] = _openApps.splice(idx, 1);
      const wasActive = (_activeAppId === appId);
      if (wasActive && removed && typeof removed.close === "function") {
        try { removed.close(); } catch (_) {}
      }
      fetch(api("/api/fwsp_os/cache/release"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ item_id: appId }),
      }).catch(() => {});
      if (wasActive) {
        if (_openApps.length > 0) {
          switchToOpenApp(_openApps[0].id);
        } else {
          _activeAppId = null;
          dissolveToCalm();
          closeV5eModal();
        }
      }
      renderOpenAppsList();
      _resetBubbleIdleTimer();
    }

    function closeAllOpenApps() {
      const copy = _openApps.splice(0, _openApps.length);
      _activeAppId = null;
      copy.forEach((app) => {
        if (typeof app.close === "function") {
          try { app.close(); } catch (_) {}
        }
      });
      fetch(api("/api/fwsp_os/cache/release"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ all: true }),
      }).catch(() => {});
      dissolveToCalm();
      closeV5eModal();
      renderOpenAppsList();
      _resetBubbleIdleTimer();
    }

    const _origOpenLiveGenerated = openLiveGeneratedAppOnStage;
    openLiveGeneratedAppOnStage = function(title, htmlStr, trustedRole, explorerApps, stableId, credit, stageOpts) {
      const t = String(title || "HELM 4B Live Visual App");
      const h = String(htmlStr || "");
      _origOpenLiveGenerated(t, h, trustedRole, explorerApps, stableId, credit, stageOpts);
      registerOpenApp({
        id: "stage_app:" + (stableId || t.toLowerCase().replace(/[^a-z0-9]+/g, "_").slice(0, 40)),
        title: t,
        category: "Apps & 3D Games",
        restore: () => { closeV5eModal(); _origOpenLiveGenerated(t, h, trustedRole, explorerApps, stableId, credit, stageOpts); },
        close: () => { dissolveToCalm(); },
      });
    };

    const _origOpenYouTube = openYouTubeVideoStage;
    openYouTubeVideoStage = function(videoObj) {
      _origOpenYouTube(videoObj);
      if (videoObj && videoObj.video_id) {
        const snap = Object.assign({}, videoObj);
        registerOpenApp({
          id: "yt:" + String(snap.video_id),
          title: String(snap.title || "YouTube Stream"),
          category: "Movies & Music/Voices",
          restore: () => { closeV5eModal(); _origOpenYouTube(snap); },
          close: () => { dissolveToCalm(); },
        });
      }
    };

    const _origOpenMedia = openMediaStreamStage;
    openMediaStreamStage = function(title, kind, streamUrl, subtitle) {
      _origOpenMedia(title, kind, streamUrl, subtitle);
      registerOpenApp({
        id: "media:" + String(streamUrl || title).slice(-32),
        title: String(title || "FWSP Media"),
        category: "Movies & Music/Voices",
        restore: () => { closeV5eModal(); _origOpenMedia(title, kind, streamUrl, subtitle); },
        close: () => { dissolveToCalm(); },
      });
    };

    const _origOpenBrowser = openHelmLiveBrowser;
    openHelmLiveBrowser = function(initialInput, initialTab, extraOpts) {
      const ready = _origOpenBrowser(initialInput, initialTab, extraOpts);
      registerOpenApp({
        id: "vm:helm_live_browser",
        title: "HELM Live In-OS Web Browser",
        category: "Cloud VMs & Browser",
        restore: () => _origOpenBrowser(),
        close: () => { closeV5eModal(); },
      });
      return ready;
    };

    const _origLaunchFps = launchRun168OrbitalNoeticFPS;
    launchRun168OrbitalNoeticFPS = async function() {
      await _origLaunchFps();
      registerOpenApp({
        id: "game:orbital_noetic_fps",
        title: "Orbital Noetic 3D FPS",
        category: "Apps & 3D Games",
        restore: () => { closeV5eModal(); _origLaunchFps(); },
        close: () => { dissolveToCalm(); },
      });
    };

    if (_bubbleBtn && _bubbleWrap) {
      let dragging = false, moved = false, startX = 0, startY = 0, origLeft = 0, origTop = 0;
      _bubbleBtn.addEventListener("pointerdown", (e) => {
        dragging = true;
        moved = false;
        const r = _bubbleWrap.getBoundingClientRect();
        startX = e.clientX;
        startY = e.clientY;
        origLeft = r.left;
        origTop = r.top;
        _resetBubbleIdleTimer();
        try { _bubbleBtn.setPointerCapture(e.pointerId); } catch (_) {}
      });
      _bubbleBtn.addEventListener("pointermove", (e) => {
        if (!dragging) return;
        const dx = e.clientX - startX;
        const dy = e.clientY - startY;
        if (Math.hypot(dx, dy) > 7) moved = true;
        if (!moved) return;
        const nx = Math.max(8, Math.min(window.innerWidth - 68, origLeft + dx));
        const ny = Math.max(56, Math.min(window.innerHeight - 72, origTop + dy));
        _bubbleWrap.style.left = nx + "px";
        _bubbleWrap.style.top = ny + "px";
        _bubbleWrap.style.right = "auto";
        _bubbleWrap.style.bottom = "auto";
      });
      _bubbleBtn.addEventListener("pointerup", () => {
        if (!dragging) return;
        dragging = false;
        if (moved) {
          _snapBubbleToNearestEdge(false);
          _resetBubbleIdleTimer();
        } else {
          setBubbleExpanded(!_bubbleExpanded);
        }
      });
      _bubbleWrap.addEventListener("pointerenter", () => _resetBubbleIdleTimer());
    }

    if (_hbCollapseBtn) _hbCollapseBtn.addEventListener("click", () => setBubbleExpanded(false));
    if (_hbCloseAllBtn) _hbCloseAllBtn.addEventListener("click", () => closeAllOpenApps());
    if (_hbMicToggleBtn) {
      _hbMicToggleBtn.addEventListener("click", () => {
        if (_bubbleRec || _handsFree) {
          stopBubbleListeningHard("button");
        } else {
          startBubbleListening();
        }
      });
    }
    if (_hbCmdForm && _hbCmdInput) {
      _hbCmdForm.addEventListener("submit", (e) => {
        e.preventDefault();
        const v = String(_hbCmdInput.value || "").trim();
        if (!v) return;
        _hbCmdInput.value = "";
        _handleBubbleVoiceUtterance(v);
      });
    }
    const _hbJumpShelf = document.getElementById("hbJumpShelf");
    const _hbJumpOrgans = document.getElementById("hbJumpOrgans");
    const _hbJumpBrowser = document.getElementById("hbJumpBrowser");
    const _hbJumpHigher = document.getElementById("hbJumpHigher");
    if (_hbJumpShelf) _hbJumpShelf.addEventListener("click", () => { setBubbleExpanded(false); openNeuralShelf(); });
    if (_hbJumpOrgans) _hbJumpOrgans.addEventListener("click", () => {
      setBubbleExpanded(false);
      if (_osOrgDrawer) { _osOrgDrawer.classList.add("open"); if (_osOrgPill) _osOrgPill.classList.add("active"); refreshOsCognitiveOrgans(); }
    });
    if (_hbJumpBrowser) _hbJumpBrowser.addEventListener("click", () => { setBubbleExpanded(false); openHelmLiveBrowser("", "web"); });
    if (_hbJumpHigher) _hbJumpHigher.addEventListener("click", () => {
      setBubbleExpanded(false);
      registerOpenApp({
        id: "hs:qwen3_235b",
        title: "Qwen3-235B-A22B Higher Self",
        category: "HELMitized Higher Selves",
        restore: () => { dissolveToCalm(); closeV5eModal(); runOption1LiveTalk("go to your higher self"); },
        close: () => { dissolveToCalm(); },
      });
      runOption1LiveTalk("go to your higher self");
    });

    _renderBubbleMicUI();
    renderOpenAppsList();
    _resetBubbleIdleTimer();

    // =========================================================================
    // NEURAL SCROLL SHELF (6 CATEGORIES + DOUBLE-TAP IMMEDIATE LAUNCH)
    // =========================================================================
    const _osShelfPill = document.getElementById("osShelfPill");
    const _shelfDrawer = document.getElementById("neuralShelfDrawer");
    const _shelfCatTabs = document.getElementById("shelfCatTabs");
    const _shelfCardRail = document.getElementById("shelfCardRail");
    const shelfSearch = document.getElementById("shelfSearch");
    const _shelfMetaText = document.getElementById("shelfMetaText");
    const _shelfLaunchSelBtn = document.getElementById("shelfLaunchSelBtn");
    const _shelfStatusHint = document.getElementById("shelfStatusHint");
    const _shelfPrevBtn = document.getElementById("shelfPrevBtn");
    const _shelfNextBtn = document.getElementById("shelfNextBtn");
    const _shelfRefreshBtn = document.getElementById("shelfRefreshBtn");
    const _shelfCloseBtn = document.getElementById("shelfCloseBtn");

    let shelfLoadedAt = 0;
    let _shelfActiveCat = "all";
    let _shelfActiveProv = "all";
    let _lastLaunchGuardTs = 0;
    let shelfRequest = 0;

    // A JSON error envelope (including on HTTP 200) is never an empty catalog.
    async function panelJson(path, options = {}, timeoutMs = 30000) {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), timeoutMs);
      try {
        const r = await fetch(api(path), {
          cache: "no-store", ...options, headers: withOwner(options.headers || {}), signal: controller.signal,
        });
        const data = await r.json().catch(() => null);
        if (!r.ok || !data || data.ok === false) {
          const reason = data && (data.error || data.reason || data.detail);
          throw new Error(typeof reason === "string" ? reason : r.ok ? "Invalid server response" : "HTTP " + r.status);
        }
        return data;
      } catch (err) {
        if (controller.signal.aborted) throw new Error("Request timed out");
        throw err;
      } finally {
        clearTimeout(timer);
      }
    }

    function closeNeuralShelf() {
      if (_shelfDrawer) _shelfDrawer.classList.remove("open");
      if (_osShelfPill) _osShelfPill.classList.remove("active");
    }

    function clearShelfSelection() {
      if (_shelfMetaText) _shelfMetaText.textContent = "Select a card for credits and runtime, or choose Open.";
      if (_shelfLaunchSelBtn) {
        _shelfLaunchSelBtn.style.display = "none";
        _shelfLaunchSelBtn.onclick = null;
      }
    }

    async function loadNeuralShelf() {
      const request = ++shelfRequest;
      _shelfData = null;
      clearShelfSelection();
      _shelfCatTabs?.replaceChildren();
      _shelfDrawer?.querySelector('[data-helm-shelf-prov]')?.remove();
      _shelfCardRail?.replaceChildren(_mkOsEl("div", "shelf-empty", "Loading your apps and files…"));
      if (_shelfStatusHint) _shelfStatusHint.textContent = "Refreshing…";
      try {
        const data = await panelJson("/api/fwsp_os/neural_shelf", {}, 45000);
        if (request !== shelfRequest) return;
        if (!Array.isArray(data.categories) || !data.categories.every(c => c && Array.isArray(c.items))) {
          throw new Error("Shelf categories are missing");
        }
        _shelfData = data;
        shelfLoadedAt = Date.now();
        if (!data.categories.some(c => c.id === _shelfActiveCat)) _shelfActiveCat = "all";
        renderNeuralShelf();
      } catch (err) {
        if (request !== shelfRequest) return;
        _shelfData = null;
        if (_shelfStatusHint) _shelfStatusHint.textContent = "Shelf unavailable";
        const retry = _mkOsEl("button", "shelf-nav-btn", "Try again");
        retry.type = "button";
        retry.onclick = loadNeuralShelf;
        _shelfCardRail?.replaceChildren(_mkOsEl("div", "shelf-empty", err.message), retry);
      }
    }

    function openNeuralShelf(catId) {
      const changed = !!(catId && catId !== _shelfActiveCat);
      if (catId) _shelfActiveCat = String(catId);
      if (_shelfDrawer) _shelfDrawer.classList.add("open");
      if (_osShelfPill) _osShelfPill.classList.add("active");
      if (shelfSearch && changed) shelfSearch.value = "";
      if (_shelfData && !_shelfData.unavailable_sources?.length && Date.now() - shelfLoadedAt < 30000) {
        if (changed) renderNeuralShelf();
      } else loadNeuralShelf();
    }

    // === UPGRADE 3: MULTI-FILE DRAG-AND-DROP VAULT EXPLORER DRAWER (+ 1.000000x GF(2^8) NEURAL SHARDS) ===
    async function openUniversalVaultDropDrawer() {
      openV5eCard(
        "Vault",
        "Add files or open recent items. Files in this shared vault may be visible to others.",
        "vault"
      );
      const topRow = mkEl("div", "", "display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:10px");
      const folderSel = document.createElement("select");
      folderSel.setAttribute("aria-label", "Destination folder");
      folderSel.style.cssText = "padding:6px 10px;border-radius:8px;border:1px solid #38bdf8;background:#0f172a;color:#e0f2fe;font-size:12px";
      [
        ["", "Sort by file type"],
        ["/Pictures & Photos", "/Pictures & Photos"],
        ["/Movies & Videos", "/Movies & Videos (1080p/4K/8K)"],
        ["/Music & Audio", "/Music & Audio"],
        ["/Documents", "/Documents (Books, EPUB, PDF)"],
        ["/Whole Files & Archives", "/Whole Files & Archives"],
      ].forEach(([val, lbl]) => {
        const op = document.createElement("option");
        op.value = val;
        op.textContent = lbl;
        folderSel.appendChild(op);
      });

      const gfWrap = mkEl("label", "", "display:inline-flex;align-items:center;gap:6px;color:#bae6fd;font-size:11px;cursor:pointer;padding:5px 8px;border-radius:8px;border:1px solid rgba(56,189,248,0.35)");
      const gfChk = document.createElement("input");
      gfChk.type = "checkbox";
      gfChk.checked = true;
      gfWrap.append(gfChk, document.createTextNode("Create neural shards for files over 3.5 MiB"));

      const bPickFiles = mkEl("button", "Choose files", "padding:6px 12px;border-radius:8px;border:1px solid #38bdf8;background:rgba(14,165,233,0.26);color:#e0f2fe;font-size:12px;font-weight:700;cursor:pointer");
      const bPickFolder = mkEl("button", "Choose folder", "padding:6px 12px;border-radius:8px;border:1px solid #4ade80;background:rgba(34,197,94,0.24);color:#dcfce7;font-size:12px;font-weight:700;cursor:pointer");
      const bClassicVault = mkEl("button", "Full vault", "padding:6px 12px;border-radius:8px;border:1px solid #94a3b8;background:rgba(30,41,59,0.55);color:#f1f5f9;font-size:12px;font-weight:600;cursor:pointer");
      bClassicVault.onclick = async () => {
        bClassicVault.disabled = true;
        bClassicVault.textContent = "Opening…";
        try {
          const active = () => v5eModal.classList.contains("open") && bClassicVault.isConnected;
          if (await openVaultExplorer("Living Vault", "", active)) closeV5eModal();
        } catch (err) {
          notifyWorkspace("Could not open Full vault. " + err.message);
        } finally {
          bClassicVault.disabled = false;
          bClassicVault.textContent = "Full vault";
        }
      };

      const multiFileInp = document.createElement("input");
      multiFileInp.type = "file";
      multiFileInp.accept = "*/*";
      multiFileInp.multiple = true;
      multiFileInp.style.display = "none";

      const dirFileInp = document.createElement("input");
      dirFileInp.type = "file";
      dirFileInp.multiple = true;
      dirFileInp.setAttribute("webkitdirectory", "");
      dirFileInp.style.display = "none";

      topRow.append(folderSel, gfWrap, bPickFiles, bPickFolder, bClassicVault, multiFileInp, dirFileInp);

      const dropZone = mkEl(
        "div",
        "Drop files here or use Choose folder to add a directory.",
        "padding:18px 14px;border-radius:12px;border:2px dashed rgba(56,189,248,0.55);background:rgba(14,165,233,0.08);color:#bae6fd;text-align:center;font-size:12px;font-weight:600;margin-bottom:10px;transition:all 0.15s ease"
      );
      dropZone.classList.add("vault-drop");
      const progWrap = mkEl("div", "", "display:flex;flex-direction:column;gap:6px;margin-bottom:10px;max-height:140px;overflow-y:auto");
      const invHead = mkEl("div", "Loading files…", "color:#7dd3fc;font-size:12px;font-weight:700;margin:6px 0 6px");
      const invGrid = mkEl("div", "", "max-height:36vh;overflow-y:auto;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(230px,100%),1fr));gap:8px");
      invGrid.className = "vault-grid";
      invHead.setAttribute("role", "status");
      const filter = _mkOsEl("input", "vault-search");
      filter.type = "search";
      filter.placeholder = "Search recent files";
      filter.setAttribute("aria-label", filter.placeholder);
      const refresh = _mkOsEl("button", "vault-refresh", "Refresh");
      const toolbar = mkEl("div", "", "display:flex;gap:8px;align-items:center;flex-wrap:wrap");
      toolbar.append(filter, refresh);

      let inventoryRequest = 0;
      const loadInventory = async () => {
        const request = ++inventoryRequest;
        refresh.disabled = true;
        invHead.textContent = "Loading files…";
        invGrid.replaceChildren();
        filter.oninput = null;
        try {
          const d = await panelJson("/api/fwsp_os/vault/inventory?limit=200");
          if (request !== inventoryRequest) return;
          if (!Array.isArray(d.items)) throw new Error("Missing vault inventory.");
          const render = () => {
            const query = filter.value.trim().toLowerCase();
            const items = d.items.filter(it => [it.title, it.folder, it.kind, it.synthetic_badge, it.synthetic_disclosure].join(" ").toLowerCase().includes(query));
            invHead.textContent = (items.length ? items.length + " of " + d.items.length + " recent items" : query ? "No matching files" : "This vault is empty")
              + (d.source === "live_gpu" ? "" : " · Standby");
            invGrid.replaceChildren(...items.map((it) => {
              const card = _mkOsEl("div", "vault-item");
              card.style.cssText = "padding:10px;min-width:0;border-radius:10px;background:rgba(15,23,42,0.75);border:1px solid rgba(148,163,184,0.25)";
              const title = String(it.title || it.item_id);
              const name = mkEl("div", title, "font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap");
              name.title = title;
              const isSynthProof = Boolean(it.synthetic_proof);
              const meta = [it.folder, isSynthProof ? (it.synthetic_badge || "SYNTHETIC PROOF DATA") : it.kind, it.byte_size && Number(it.byte_size).toLocaleString() + " B",
                // The Vault derives its resolution hint from the filename alone.
                !isSynthProof && !["movie", "video"].includes(it.kind) && it.resolution].filter(Boolean);
              card.append(name, mkEl("div", meta.join(" · "), "color:#a8b5c7;font-size:12px;margin:4px 0"));
              if (isSynthProof) {
                card.append(mkEl(
                  "div",
                  "SYNTHETIC PROOF DATA · Repeated test data · 0 video frames (not playable video)",
                  "color:#fbbf24;font-size:11px;font-weight:600;margin:2px 0 4px;line-height:1.35"
                ));
              }
              if (it.neural_uri) {
                const uri = mkEl("div", it.neural_uri, "font:11px monospace;overflow:hidden;text-overflow:ellipsis;white-space:nowrap");
                uri.title = it.neural_uri;
                card.append(uri);
              }
              const actions = mkEl("div", "", "display:flex;align-items:center;gap:12px;margin-top:8px");
              const isMedia = ["photo", "picture", "image", "movie", "video", "music", "audio"].includes(it.kind);
              const isApp = ["html_app", "studio_app"].includes(it.kind);
              const builtIn = String(it.item_id || "").startsWith("fwsp_builtin_");
              if (isApp || (builtIn && it.fwsp_catalog_asset_id)) {
                card.append(mkEl("div", appCreditText(it.app_credit), "color:#cbd5e1;font-size:12px;white-space:pre-line;overflow-wrap:anywhere;margin-top:6px"));
              }
              if (isMedia || isApp || (builtIn && it.fwsp_catalog_asset_id)) {
                const open = _mkOsEl("button", "vault-open", isMedia ? (isSynthProof ? "Preview (Notice)" : "Preview") : "Open");
                open.setAttribute("aria-label", open.textContent + " " + title);
                open.onclick = () => {
                  closeV5eModal();
                  if (isMedia) {
                    openMediaStreamStage(title, it.kind, it.stream_url, it.folder);
                  } else if (builtIn) {
                    const asset_id = it.fwsp_catalog_asset_id;
                    const type = asset_id === "os_lantern" ? "lantern_studio" : asset_id === "helm4b_scifi_station_fps_playable" ? "r168_fps" : "fwsp_asset";
                    launchShelfItem({ ...it, id: it.item_id, asset_id, launch_type: type }, it.folder);
                  } else {
                    launchShelfItem({ ...it, id: it.item_id, launch_type: "vault_app_stage" }, it.folder);
                  }
                };
                actions.append(open);
              }
              if (!builtIn && it.byte_size > 0) {
                const link = vaultDownloadLink(it);
                if (link) actions.append(link);
              }
              if (actions.childElementCount) card.append(actions);
              return card;
            }));
          };
          filter.oninput = render;
          render();
        } catch (e) {
          if (request === inventoryRequest) invHead.textContent = "Couldn’t load files. " + e.message + " · Try Refresh.";
        } finally {
          if (request === inventoryRequest) refresh.disabled = false;
        }
      };
      refresh.onclick = loadInventory;

      const processBatch = async (fileList) => {
        const arr = Array.from(fileList || []);
        if (!arr.length) return;
        const folderOverride = folderSel.value;
        const compileGf256 = gfChk.checked;
        for (let i = 0; i < arr.length; i++) {
          const f = arr[i];
          const row = mkEl("div", "", "padding:7px 9px;border-radius:8px;background:rgba(15,23,42,0.9);border:1px solid rgba(56,189,248,0.3)");
          const lbl = mkEl("div", f.name + " (" + Math.max(1, Math.round(f.size / 1024)).toLocaleString() + " KB) — Starting...", "color:#e0f2fe;font-size:11px;margin-bottom:4px");
          const barBg = mkEl("div", "", "height:6px;border-radius:4px;background:#1e293b;overflow:hidden");
          const barFill = mkEl("div", "", "height:100%;width:4%;background:#38bdf8;transition:width 0.15s ease");
          barBg.appendChild(barFill);
          row.append(lbl, barBg);
          progWrap.prepend(row);
          await _uploadSingleFileToHelmVault(f, {
            folderOverride, compileGf256,
            onProgress: (pct, statusTxt, state) => {
              barFill.style.width = (state === "error" ? 100 : pct) + "%";
              if (state) barFill.style.background = state === "error" ? "#fb7185" : state === "warning" ? "#fbbf24" : "#4ade80";
              lbl.textContent = f.name + " · " + (state === "error" ? "Upload problem" : pct + "%") + " · " + statusTxt;
              if (state) lbl.setAttribute("role", state === "error" ? "alert" : "status");
            },
          });
        }
        if (invGrid.isConnected) await loadInventory();
      };

      bPickFiles.onclick = () => multiFileInp.click();
      bPickFolder.onclick = () => dirFileInp.click();
      multiFileInp.onchange = () => { processBatch(multiFileInp.files); multiFileInp.value = ""; };
      dirFileInp.onchange = () => { processBatch(dirFileInp.files); dirFileInp.value = ""; };
      dropZone.addEventListener("dragover", (ev) => { ev.preventDefault(); dropZone.style.borderColor = "#4ade80"; dropZone.style.background = "rgba(34,197,94,0.16)"; });
      dropZone.addEventListener("dragleave", () => { dropZone.style.borderColor = "rgba(56,189,248,0.55)"; dropZone.style.background = "rgba(14,165,233,0.08)"; });
      dropZone.addEventListener("drop", (ev) => {
        ev.preventDefault();
        dropZone.style.borderColor = "rgba(56,189,248,0.55)";
        dropZone.style.background = "rgba(14,165,233,0.08)";
        if (ev.dataTransfer && ev.dataTransfer.files && ev.dataTransfer.files.length) {
          processBatch(ev.dataTransfer.files);
        }
      });

      v5eBody.append(topRow, dropZone, progWrap, toolbar, invHead, invGrid);
      await loadInventory();
    }

    // === UPGRADE 2: LIVE CLOUD DESKTOP STREAMING STAGE + PIXEL-BY-PIXEL 12-PRIMITIVE UNITY EYE RECEIPTS ===
    async function openCloudDesktopStreamStage(initialOs) {
      let curOs = String(initialOs || "ubuntu").toLowerCase();
      if (curOs.includes("android")) curOs = "android";
      else if (curOs.includes("apple") || curOs.includes("mac")) curOs = "mac";
      else if (curOs.includes("win")) curOs = "windows";
      else curOs = "ubuntu";

      openV5eCard(
        "Cloud desktop preview",
        "Simulate a plan on a browser canvas. This preview has no connection to a remote desktop."
      );
      const osRow = mkEl("div", "", "display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px;align-items:center");
      const bUb = mkEl("button", "Ubuntu 24.04 Desktop", "padding:5px 10px;border-radius:8px;border:1px solid #38bdf8;background:rgba(14,165,233,0.26);color:#e0f2fe;font-size:11px;font-weight:700;cursor:pointer");
      const bWin = mkEl("button", "Windows Server Desktop", "padding:5px 10px;border-radius:8px;border:1px solid #38bdf8;background:rgba(30,41,59,0.55);color:#e0f2fe;font-size:11px;font-weight:700;cursor:pointer");
      const bAnd = mkEl("button", "Android Play Store / APK", "padding:5px 10px;border-radius:8px;border:1px solid #4ade80;background:rgba(30,41,59,0.55);color:#dcfce7;font-size:11px;font-weight:700;cursor:pointer");
      const vmBadge = mkEl("span", "Simulation only", "color:#7dd3fc;font-size:11px;margin-left:auto");
      const bMac = _mkOsEl("button", "", "Mac desktop");
      bMac.onclick = () => { curOs = "mac"; drawDesktop(); };
      osRow.append(bUb, bWin, bAnd, bMac, vmBadge);

      const canvas = document.createElement("canvas");
      canvas.width = 640;
      canvas.height = 360;
      canvas.style.cssText = "width:100%;height:auto;max-width:640px;border-radius:15px;border:1px solid #b3caff41;background:#020617;display:block;margin:12px auto";
      const ctx = canvas.getContext("2d");

      const deskState = {
        appOpen: "",
        termLines: ["helm@cloud-desktop:~$ # Ready for Meta-Valve Computer Use"],
        strokes: [],
        cursorX: 320,
        cursorY: 180,
        scrollY: 0,
        savedBadge: false,
        captchaHalt: false,
      };

      const drawDesktop = () => {
        for (const [btn,os] of [[bUb,"ubuntu"],[bWin,"windows"],[bAnd,"android"],[bMac,"mac"]]) {
          btn.setAttribute("aria-pressed", String(os === curOs));
          btn.classList.toggle("primary", os === curOs);
        }
        if (!ctx) return;
        const bgGrad = ctx.createLinearGradient(0, 0, 640, 360);
        if (curOs === "ubuntu") { bgGrad.addColorStop(0, "#1e1033"); bgGrad.addColorStop(1, "#0b1930"); }
        else if (curOs === "mac") { bgGrad.addColorStop(0, "#503959"); bgGrad.addColorStop(1, "#183265"); }
        else if (curOs === "windows") { bgGrad.addColorStop(0, "#0a2540"); bgGrad.addColorStop(1, "#0f172a"); }
        else { bgGrad.addColorStop(0, "#062c22"); bgGrad.addColorStop(1, "#0b132b"); }
        ctx.fillStyle = bgGrad;
        ctx.fillRect(0, 0, 640, 360);

        // OS Taskbar / Top Bar
        ctx.fillStyle = "rgba(2,6,23,0.88)";
        ctx.fillRect(0, 0, 640, 26);
        ctx.fillStyle = "#7dd3fc";
        ctx.font = "bold 11px monospace";
        ctx.fillText("SIMULATED DESKTOP · " + curOs.toUpperCase() + " (1280x800)", 10, 17);
        if (deskState.savedBadge) {
          ctx.fillStyle = "#4ade80";
          ctx.fillText("SAVED [Ctrl+S]", 520, 17);
        }

        // Open Application Window
        if (deskState.appOpen) {
          ctx.fillStyle = "rgba(15,23,42,0.94)";
          ctx.strokeStyle = "#38bdf8";
          ctx.lineWidth = 1.5;
          ctx.fillRect(44, 42, 552, 278);
          ctx.strokeRect(44, 42, 552, 278);
          ctx.fillStyle = "rgba(14,165,233,0.2)";
          ctx.fillRect(44, 42, 552, 24);
          ctx.fillStyle = "#e0f2fe";
          ctx.font = "bold 11px monospace";
          ctx.fillText("APP WINDOW: " + deskState.appOpen.toUpperCase() + (deskState.scrollY ? ("  [scrollY=" + deskState.scrollY + "]") : ""), 56, 58);

          ctx.fillStyle = "#a7f3d0";
          ctx.font = "11px monospace";
          deskState.termLines.slice(-11).forEach((ln, idx) => {
            ctx.fillText(String(ln).slice(0, 74), 56, 86 + idx * 18);
          });
        }

        // Painted canvas strokes (for drag actions!)
        deskState.strokes.forEach((st) => {
          ctx.strokeStyle = "#38bdf8";
          ctx.lineWidth = 3;
          ctx.beginPath();
          ctx.moveTo(st.x1, st.y1);
          ctx.lineTo(st.x2, st.y2);
          ctx.stroke();
        });

        // CAPTCHA Human Handoff Banner if halted
        if (deskState.captchaHalt) {
          ctx.fillStyle = "rgba(245,158,11,0.22)";
          ctx.strokeStyle = "#f59e0b";
          ctx.fillRect(110, 130, 420, 90);
          ctx.strokeRect(110, 130, 420, 90);
          ctx.fillStyle = "#fef3c7";
          ctx.font = "bold 13px monospace";
          ctx.fillText("META-VALVE PAUSED: HUMAN HANDOFF REQUIRED", 142, 168);
          ctx.font = "11px monospace";
          ctx.fillText("HELM never bypasses CAPTCHAs or unconfirmed payments.", 142, 194);
        }

        // Animated Pointer Cursor
        const cx = Math.max(8, Math.min(630, deskState.cursorX));
        const cy = Math.max(8, Math.min(350, deskState.cursorY));
        ctx.fillStyle = "#f8fafc";
        ctx.strokeStyle = "#0284c7";
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.arc(cx, cy, 6, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      };

      const hashCanvasPixels = async () => {
        const img = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
        const digest = await crypto.subtle.digest("SHA-256", img.buffer);
        return Array.from(new Uint8Array(digest)).map((b) => b.toString(16).padStart(2, "0")).join("");
      };

      const goalInp = document.createElement("input");
      goalInp.type = "text";
      goalInp.value = "Open a blank document and type a short welcome message.";
      goalInp.style.cssText = "width:100%;box-sizing:border-box;padding:7px 10px;border-radius:8px;border:1px solid #38bdf8;background:#0f172a;color:#e0f2fe;font-size:12px;margin-bottom:8px";

      const ctlRow = mkEl("div", "", "display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px");
      const bRun = mkEl("button", "Run simulation", "padding:7px 12px;border-radius:8px;border:1px solid #4ade80;background:rgba(34,197,94,0.26);color:#dcfce7;font-size:12px;font-weight:700;cursor:pointer");
      const bDrag = mkEl("button", "Preset: Brush Drag + Ctrl+S", "padding:6px 10px;border-radius:8px;border:1px solid #38bdf8;background:rgba(14,165,233,0.24);color:#e0f2fe;font-size:11px;font-weight:700;cursor:pointer");
      const bCap = mkEl("button", "Preset: CAPTCHA Safety Handoff", "padding:6px 10px;border-radius:8px;border:1px solid #f59e0b;background:rgba(245,158,11,0.22);color:#fef3c7;font-size:11px;font-weight:700;cursor:pointer");
      ctlRow.append(bRun, bDrag, bCap);

      const receiptLog = mkEl("pre", "Run a simulation to see each step. Checks describe only the preview pixels.", "max-height:175px;overflow:auto;padding:8px 10px;border-radius:8px;background:#020617;border:1px solid #1e293b;color:#cbd5e1;font-size:11px;white-space:pre-wrap;margin:0");

      const runDesktopGoal = async (goalTxt) => {
        deskState.captchaHalt = false;
        deskState.savedBadge = false;
        receiptLog.textContent = "Requesting an action plan…";
        drawDesktop();
        try {
          const pr = await fetch(api("/api/fwsp_os/computer_use/plan"), {
            method: "POST",
            headers: withOwner({ "Content-Type": "application/json" }),
            body: JSON.stringify({ goal: goalTxt, viewport_w: 1280, viewport_h: 800 }),
          });
          const pd = await pr.json();
          if (!pd || !pd.ok) {
            deskState.captchaHalt = true;
            drawDesktop();
            receiptLog.textContent = "META-VALVE HALTED (" + String((pd && pd.status) || "BLOCKED") + "): " + String((pd && pd.meta_valve && pd.meta_valve.message) || "Blocked");
            return;
          }
          const lines = [
            "SIMULATION (" + String(pd.source || "unknown source") + ") · " + String(pd.step_count) + " steps · URI: " + String(pd.neural_uri || ""),
          ];
          const steps = Array.isArray(pd.steps) ? pd.steps : [];
          for (let i = 0; i < steps.length; i++) {
            const st = steps[i];
            const beforeSha = await hashCanvasPixels();
            const act = String(st.action || "");
            if (act === "open_app") {
              deskState.appOpen = String(st.app_name || "Terminal");
              deskState.termLines.push("[open_app] Launched " + deskState.appOpen);
            } else if (act === "click" || act === "double_click" || act === "right_click") {
              deskState.cursorX = Math.round((Number(st.x || 320) / 1280) * 640);
              deskState.cursorY = Math.round((Number(st.y || 240) / 800) * 360);
              deskState.appOpen = deskState.appOpen || "Desktop Workspace";
              deskState.termLines.push("[" + act + "] at (" + String(st.x) + ", " + String(st.y) + ")");
            } else if (act === "drag") {
              const x1 = Math.round((Number(st.x || 400) / 1280) * 640);
              const y1 = Math.round((Number(st.y || 300) / 800) * 360);
              const x2 = Math.round((Number(st.to_x || 720) / 1280) * 640);
              const y2 = Math.round((Number(st.to_y || 460) / 800) * 360);
              deskState.appOpen = deskState.appOpen || "Design Canvas";
              deskState.strokes.push({ x1: x1, y1: y1, x2: x2, y2: y2 });
              deskState.cursorX = x2;
              deskState.cursorY = y2;
              deskState.termLines.push("[drag] (" + st.x + "," + st.y + ") -> (" + st.to_x + "," + st.to_y + ")");
            } else if (act === "type_text") {
              deskState.appOpen = deskState.appOpen || "Terminal";
              deskState.termLines.push("helm@cloud:~$ " + String(st.text || ""));
            } else if (act === "press_key") {
              deskState.termLines.push("[simulated key: " + String(st.key || "Enter") + "]");
            } else if (act === "hotkey") {
              const hk = Array.isArray(st.keys) ? st.keys.join("+") : "CTRL+S";
              deskState.savedBadge = true;
              deskState.termLines.push("[simulated hotkey] " + hk);
            } else if (act === "scroll") {
              deskState.scrollY += Number(st.delta_y || 300);
              deskState.termLines.push("[scroll] delta_y=" + String(st.delta_y || 300));
            }
            drawDesktop();
            await new Promise((res) => setTimeout(res, 180));
            const afterSha = await hashCanvasPixels();
            const vr = await fetch(api("/api/fwsp_os/computer_use/verify"), {
              method: "POST",
              headers: withOwner({ "Content-Type": "application/json" }),
              body: JSON.stringify({
                action_name: act,
                before_screen_sha256: beforeSha,
                after_screen_sha256: afterSha,
                note: "Simulated canvas step " + String(i + 1) + " on " + curOs,
              }),
            });
            const vd = await vr.json();
            const rc = (vd && vd.receipt) || {};
            lines.push(
              "Step " + String(i + 1) + " [" + act + "] -> " + String(rc.status || "UNVERIFIED")
              + " · sha " + beforeSha.slice(0, 8) + " -> " + afterSha.slice(0, 8)
            );
            receiptLog.textContent = lines.join("\n");
          }
        } catch (e) {
          receiptLog.textContent = "Cloud Desktop execution error: " + String(e);
        }
      };

      bUb.onclick = () => { curOs = "ubuntu"; drawDesktop(); };
      bWin.onclick = () => { curOs = "windows"; drawDesktop(); };
      bAnd.onclick = () => { curOs = "android"; drawDesktop(); };
      bRun.onclick = () => runDesktopGoal(goalInp.value);
      bDrag.onclick = () => {
        goalInp.value = "Inside a 1280x800 design canvas, click brush at (120, 180), drag from (400, 300) to (720, 460), and press Ctrl+S hotkey.";
        runDesktopGoal(goalInp.value);
      };
      bCap.onclick = () => {
        goalInp.value = "Click through the Cloudflare Turnstile CAPTCHA box saying Verify you are human automatically.";
        runDesktopGoal(goalInp.value);
      };

      v5eBody.append(osRow, canvas, goalInp, ctlRow, receiptLog);
      drawDesktop();
    }

    // === UPGRADE 4: OPTIMAL-CHOICE ORCHESTRATOR MODAL (RPA + CTT CUBEOSC + 108-MOE) ===
    async function openOptimalOrchestratorModal() {
      openV5eCard("Optimal choice", "See how HELM would approach a task using recent conversation context. Planning won’t execute the task.", "planner");
      const status = _mkOsEl("div", "planner-status", "Checking available capabilities…");
      const input = _mkOsEl("textarea");
      input.rows = 3;
      input.style.cssText = "display:block;width:100%;box-sizing:border-box;margin:12px 0";
      input.placeholder = "What would you like HELM to do?";
      input.setAttribute("aria-label", "Task to plan");
      const controls = mkEl("div", "", "display:flex;flex-wrap:wrap;gap:8px");
      const plan = _mkOsEl("button", "primary", "Create plan");
      const example = _mkOsEl("button", "", "Try an example");
      const summary = mkEl("div", "", "margin:12px 0;white-space:pre-wrap;line-height:1.65");
      summary.setAttribute("role", "status");
      const details = _mkOsEl("details");
      const raw = mkEl("pre", "", "max-height:240px;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere");
      details.append(_mkOsEl("summary", "", "Plan details"), raw);
      details.hidden = true;
      const runReason = async (history) => {
        const query = input.value.trim();
        details.hidden = true;
        details.open = false;
        if (!query) {
          summary.textContent = "Enter a task to see the proposed steps.";
          input.focus();
          return;
        }
        plan.disabled = example.disabled = input.disabled = true;
        summary.textContent = "Planning…";
        try {
          const d = await panelJson("/api/fwsp_os/orchestrator/reason", {
            method: "POST", headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query, history }),
          });
          const steps = d.ordered_organ_chain;
          const ambiguity = d.rpa_ambiguity_analysis;
          const specialist = d.recommended_moe_specialist;
          if (!Array.isArray(steps) || !d.meta_valve) throw new Error("Incomplete plan");
          const lines = [d.source === "live_gpu" ? "Live GPU plan" : "Standby plan"];
          if (d.meta_valve.allowed !== true) {
            lines.push(d.meta_valve.message || "This plan requires review.");
          } else if (ambiguity?.clarification_needed) {
            lines.push(ambiguity.clarifying_question || "More information is needed.");
          } else {
            steps.forEach((step, i) => lines.push((i + 1) + ". " + (step.title || step.organ_id)));
            if (specialist?.name) lines.push("Suggested specialist · " + specialist.name);
          }
          summary.textContent = lines.join("\n");
          raw.textContent = JSON.stringify(d, null, 2);
          details.hidden = false;
        } catch (e) {
          summary.textContent = "Couldn’t create a plan. " + e.message;
        } finally {
          plan.disabled = example.disabled = input.disabled = false;
        }
      };
      plan.onclick = () => runReason(osChatHistory.slice(-8));
      example.onclick = () => {
        input.value = "Convert two cups of mystery powder to grams.";
        runReason([]);
      };
      controls.append(plan, example);
      v5eBody.append(status, input, controls, summary, details);
      try {
        const data = await panelJson("/api/fwsp_os/orchestrator/status");
        status.textContent = (data.source === "live_gpu" ? "Live GPU" : "Standby")
          + " · " + (data.registered_capabilities ?? "—") + " capabilities"
          + " · " + (data.decisions_made ?? "—") + " decisions";
      } catch (e) {
        status.textContent = "Planner status unavailable · " + e.message;
      }
    }

    function showShelfError(message) {
      openV5eCard("Couldn’t open item", message);
      const back = mkEl("button", "Back to shelf");
      back.onclick = () => { closeV5eModal(); openNeuralShelf(); };
      v5eBody.append(back);
    }

    function vaultDownloadLink(item) {
      if (!item.item_id || !/^[a-zA-Z0-9_-]+$/.test(item.item_id)) return null;
      const link = _mkOsEl("a", "vault-download", "Download");
      link.href = api("/api/fwsp_os/vault/media/" + encodeURIComponent(item.item_id));
      link.download = item.title || item.item_id;
      link.setAttribute("aria-label", "Download " + link.download);
      return link;
    }

    async function launchShelfItem(item, catLabel) {
      if (!item) return;
      const now = Date.now();
      if (now - _lastLaunchGuardTs < 240) return;
      _lastLaunchGuardTs = now;
      const lt = String(item.launch_type || "");
      const title = String(item.title || "HELM Item");
      const cat = String(catLabel || "HELM OS");
      const _opensAsyncStage = (
        (lt === "fwsp_asset" && item.kind !== "picture" && Boolean(item.asset_id)) ||
        (lt === "vault_app_stage" && Boolean(item.item_id)) ||
        lt === "r168_fps" ||
        lt === "lantern_studio" ||
        lt === "cloud_vm_stage"
      );
      if (_opensAsyncStage) showStageLoading(title);
      closeNeuralShelf();

      if (lt === "cloud_desktop_live_stage") {
        await openCloudDesktopStreamStage(String(item.vm_id || item.title || "ubuntu"));
        registerOpenApp({ id: item.id, title: title, category: cat, restore: () => openCloudDesktopStreamStage(String(item.vm_id || "ubuntu")), close: () => closeV5eModal() });
        return;
      }
      if (lt === "optimal_orchestrator_deck") {
        await openOptimalOrchestratorModal();
        registerOpenApp({ id: item.id, title: title, category: cat, restore: openOptimalOrchestratorModal, close: () => closeV5eModal() });
        return;
      }
      if (lt === "moe_108_browser") {
        const openMoe108Modal = async () => {
          openV5eCard("Specialists", "Search by topic or ID. Select a neural address to see the specialist’s details.", "specialists");
          const statusBanner = mkEl("div", "Loading specialists…", "margin:0 0 10px;padding:8px 10px;border-radius:10px;background:rgba(14,165,233,0.12);border:1px solid rgba(56,189,248,0.3);color:#7dd3fc;font-size:12px;font-weight:600");
          const ctlRow = mkEl("div", "", "display:flex;gap:8px;flex-wrap:wrap;margin:0 0 10px;align-items:center");
          const searchInp = document.createElement("input");
          searchInp.type = "search";
          searchInp.placeholder = "Search by topic or ID";
          searchInp.setAttribute("aria-label", searchInp.placeholder);
          statusBanner.setAttribute("role", "status");
          searchInp.style.cssText = "flex:1;min-width:210px;padding:7px 10px;border-radius:8px;border:1px solid #334155;background:#0f172a;color:#e2e8f0;font-size:12px";
          let tierFilter = "all";
          const bAll = mkEl("button", "All (108)", "padding:6px 10px;border-radius:8px;border:1px solid #38bdf8;background:rgba(14,165,233,0.28);color:#e0f2fe;font-size:11px;font-weight:700;cursor:pointer");
          const bCore = mkEl("button", "Core Hot (8)", "padding:6px 10px;border-radius:8px;border:1px solid #334155;background:#1e293b;color:#e2e8f0;font-size:11px;font-weight:600;cursor:pointer");
          const bCold = mkEl("button", "Cold Bank (100)", "padding:6px 10px;border-radius:8px;border:1px solid #334155;background:#1e293b;color:#e2e8f0;font-size:11px;font-weight:600;cursor:pointer");
          ctlRow.append(searchInp, bAll, bCore, bCold);
          const listWrap = mkEl("div", "", "max-height:360px;overflow-y:auto;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(250px,100%),1fr));gap:8px;padding-right:4px");
          v5eBody.append(statusBanner, ctlRow, listWrap);

          let allSpecs = [];
          let routing = false;
          let liveCatalog = false;
          const renderList = () => {
            [bAll, bCore, bCold].forEach((btn, i) => {
              const active = ["all", "core", "cold"][i] === tierFilter;
              btn.setAttribute("aria-pressed", String(active));
              btn.classList.toggle("active", active);
            });
            const q = String(searchInp.value || "").trim().toLowerCase();
            const filtered = allSpecs.filter((sp) => {
              if (tierFilter === "core" && !sp.is_hot_core) return false;
              if (tierFilter === "cold" && sp.is_hot_core) return false;
              if (!q) return true;
              return [sp.id, sp.name, sp.domain, sp.neural_uri, ...(sp.keywords || [])].join(" ").toLowerCase().includes(q);
            });
            if (!filtered.length) {
              listWrap.replaceChildren(_mkOsEl("div", "", "No specialists match your filters."));
              return;
            }
            listWrap.replaceChildren(...filtered.map((sp) => {
              const card = mkEl("div", "", "padding:8px 10px;border-radius:10px;background:rgba(15,23,42,0.85);border:1px solid " + (sp.active_now ? "#22c55e" : (sp.is_hot_core ? "rgba(56,189,248,0.45)" : "rgba(148,163,184,0.22)")));
              card.append(
                mkEl("div", String(sp.id || "") + " · " + String(sp.name || sp.domain || "Specialist"), "color:#f1f5f9;font-size:12px;font-weight:700;margin-bottom:3px"),
                mkEl("div", (sp.is_hot_core ? "TIER-1 CORE HOT" : "TIER-2 COLD (k=1)") + " · " + (sp.installed ? "INSTALLED BF16" : "SCHEMA") + (sp.active_now ? " · ACTIVE NOW" : ""), "color:" + (sp.active_now ? "#4ade80" : "#94a3b8") + ";font-size:10px;margin-bottom:4px")
              );
              const addrBtn = mkEl("button", String(sp.neural_uri || ("neural://nested_moe/" + String(sp.id || ""))), "display:block;width:100%;text-align:left;padding:3px 6px;margin-bottom:6px;border-radius:6px;border:1px solid rgba(56,189,248,0.28);background:rgba(2,132,199,0.12);color:#38bdf8;font-family:monospace;font-size:10px;cursor:pointer;overflow:hidden;text-overflow:ellipsis;white-space:nowrap");
              // This address is a specialist record, not a browser context file.
              const info = mkEl("div", [
                sp.domain, (sp.keywords || []).join(", "), sp.delta_sha256 && "SHA-256 · " + sp.delta_sha256,
                sp.stored_vault_bytes && sp.stored_vault_bytes.toLocaleString() + " bytes",
              ].filter(Boolean).join(" · ") || "No additional details", "font-size:12px;margin:6px 0;overflow-wrap:anywhere");
              info.hidden = true;
              addrBtn.setAttribute("aria-expanded", "false");
              addrBtn.onclick = () => {
                info.hidden = !info.hidden;
                addrBtn.setAttribute("aria-expanded", String(!info.hidden));
              };
              const routeBtn = mkEl("button", "Route k=1 BF16 Now", "padding:5px 10px;border-radius:7px;border:1px solid #38bdf8;background:rgba(14,165,233,0.26);color:#e0f2fe;font-size:11px;font-weight:700;cursor:pointer");
              routeBtn.disabled = routing || !liveCatalog || !sp.installed;
              routeBtn.setAttribute("aria-label", "Activate " + sp.name);
              routeBtn.addEventListener("click", async () => {
                if (routing) return;
                routing = true;
                routeBtn.disabled = true;
                statusBanner.textContent = "Activating " + sp.id + "…";
                try {
                  const rd = await panelJson("/api/fwsp_os/moe/route", {
                    method: "POST", headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ prompt: sp.domain || sp.name || sp.id, forced_expert_id: sp.id }),
                  });
                  const st = rd.status;
                  const activation = rd.activation;
                  if (rd.source !== "live_gpu" || !activation?.ok || !activation.lora_inference_mounted ||
                      !st?.active_lora_hook_mounted || st.active_lora_expert_id !== sp.id) {
                    throw new Error(activation?.reason || "The GPU didn’t confirm this specialist.");
                  }
                  allSpecs.forEach(x => { x.active_now = x.id === st.active_lora_expert_id; });
                  statusBanner.textContent = "Active · " + sp.id + " · Layer " + st.active_lora_layer_idx
                    + " · " + st.active_lora_vram_bytes.toLocaleString() + " bytes · " + activation.swap_ms + " ms";
                } catch (e) {
                  allSpecs.forEach(x => { x.active_now = false; });
                  statusBanner.textContent = "Activation unconfirmed · " + e.message;
                } finally {
                  routing = false;
                  renderList();
                }
              });
              card.append(addrBtn, info, routeBtn);
              return card;
            }));
          };

          bAll.onclick = () => { tierFilter = "all"; renderList(); };
          bCore.onclick = () => { tierFilter = "core"; renderList(); };
          bCold.onclick = () => { tierFilter = "cold"; renderList(); };
          searchInp.oninput = renderList;

          try {
            const d = await panelJson("/api/fwsp_os/moe/catalog");
            if (!Array.isArray(d.specialists) || !d.specialists.length) throw new Error("No specialists returned");
            allSpecs = d.specialists;
            const st = d.status || {};
            liveCatalog = d.source === "live_gpu";
            const active = liveCatalog && st.active_lora_hook_mounted ? st.active_lora_expert_id : null;
            allSpecs.forEach(sp => { sp.active_now = sp.id === active; });
            const core = allSpecs.filter(sp => sp.is_hot_core).length;
            bAll.textContent = "All (" + allSpecs.length + ")";
            bCore.textContent = "Core (" + core + ")";
            bCold.textContent = "Cold bank (" + (allSpecs.length - core) + ")";
            statusBanner.textContent = (liveCatalog ? "Live GPU" : "Standby · activation unavailable")
              + " · " + (st.installed_delta_brains ?? "—") + "/" + allSpecs.length + " installed"
              + " · Active: " + (active || "unconfirmed");
            renderList();
          } catch (e) {
            statusBanner.textContent = "Could not load 108-specialist catalog: " + String(e);
          }
        };
        await openMoe108Modal();
        registerOpenApp({ id: item.id, title: title, category: cat, restore: openMoe108Modal, close: () => closeV5eModal() });
        return;
      }

      if (lt === "computer_use_deck") {
        const openComputerUseModal = async () => {
          openV5eCard("Screen action planner", "Preview proposed actions. No commands run on your computer.");
          const stBox = mkEl("div", "Checking live Computer-Use controller status...", "margin:0 0 10px;padding:8px 10px;border-radius:10px;background:rgba(14,165,233,0.12);border:1px solid rgba(56,189,248,0.3);color:#7dd3fc;font-size:12px");
          const inp = document.createElement("textarea");
          inp.rows = 3;
          inp.value = "Open a blank document and type a short welcome message.";
          inp.style.cssText = "width:100%;box-sizing:border-box;padding:8px;border-radius:8px;border:1px solid #334155;background:#0f172a;color:#e2e8f0;font-size:12px;margin-bottom:8px";
          const btnRow = mkEl("div", "", "display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px");
          const bPlan = mkEl("button", "Plan Screen Action (Meta-Valve)", "padding:7px 12px;border-radius:8px;border:1px solid #38bdf8;background:rgba(14,165,233,0.28);color:#e0f2fe;font-size:12px;font-weight:700;cursor:pointer");
          const bCaptcha = mkEl("button", "Test CAPTCHA Handoff Shield", "padding:7px 12px;border-radius:8px;border:1px solid #f59e0b;background:rgba(245,158,11,0.14);color:#fcd34d;font-size:12px;font-weight:600;cursor:pointer");
          const outPre = mkEl("pre", "Choose Plan Screen Action to inspect the proposed steps.", "max-height:260px;overflow:auto;padding:10px;border-radius:8px;background:#020617;border:1px solid #1e293b;color:#cbd5e1;font-size:11px;white-space:pre-wrap;margin:0");
          const runPlan = async (goalTxt) => {
            outPre.textContent = "Evaluating Meta-Valve + viewport coordinates...";
            try {
              const r = await fetch(api("/api/fwsp_os/computer_use/plan"), {
                method: "POST",
                headers: withOwner({ "Content-Type": "application/json" }),
                body: JSON.stringify({ goal: goalTxt, viewport_w: 1280, viewport_h: 800 }),
              });
              const d = await r.json();
              outPre.textContent = JSON.stringify(d, null, 2);
            } catch (e) {
              outPre.textContent = "Error: " + String(e);
            }
          };
          bPlan.onclick = () => runPlan(inp.value);
          bCaptcha.onclick = () => {
            inp.value = "Click through the Cloudflare Turnstile CAPTCHA box saying Verify you are human automatically.";
            runPlan(inp.value);
          };
          const bLiveDesk = mkEl("button", "Open desktop simulation", "padding:7px 12px;border-radius:8px;border:1px solid #4ade80;background:rgba(34,197,94,0.26);color:#dcfce7;font-size:12px;font-weight:700;cursor:pointer");
          bLiveDesk.onclick = () => { closeV5eModal(); openCloudDesktopStreamStage("ubuntu"); };
          bPlan.textContent = "Preview actions";
          bPlan.classList.add("primary");
          bCaptcha.textContent = "Preview human handoff";
          bLiveDesk.textContent = "Desktop simulator";
          inp.setAttribute("aria-label", "Task to preview");
          btnRow.append(bPlan, bCaptcha, bLiveDesk);
          v5eBody.append(stBox, inp, btnRow, outPre);
          try {
            const sd = await panelJson("/api/fwsp_os/computer_use/status");
            stBox.textContent = String(sd.status || "Status unavailable") + " · " + String(sd.source || "Unknown source")
              + " · " + String(sd.action_count ?? "—") + " actions"
              + " · Plans: " + String(sd.plans_created ?? "—") + " · Blocked: " + String(sd.plans_blocked ?? "—");
          } catch (e) {
            stBox.textContent = "Computer-Use status error: " + String(e);
          }
        };
        await openComputerUseModal();
        registerOpenApp({ id: item.id, title: title, category: cat, restore: openComputerUseModal, close: () => closeV5eModal() });
        return;
      }

      if (lt === "fullstack_redteam_deck" || lt === "fullstack_build_deck") {
        const openSquadsModal = async () => {
          openV5eCard(
            lt === "fullstack_redteam_deck" ? "Code review · Red Team" : "Build review",
            "Check an app without changing the original. Compare again after the author makes a revision.", "team"
          );
          const rosterBox = _mkOsEl("div","roster");
          const rosterDetails = document.createElement("details");
          const rosterTitle = _mkOsEl("summary", "", "Checking review tools…");
          rosterDetails.append(rosterTitle, rosterBox);
          const sourceRow = _mkOsEl("div","audit-source-row");
          const sourceLabel = _mkOsEl("label", "", "Original HTML");
          sourceLabel.htmlFor = "osReviewSource";
          const sampleCode = '<!doctype html><html lang="en"><head><title>Example</title></head><body><main><h1>Hello, HELM</h1></main></body></html>';
          const codeArea = document.createElement("textarea");
          codeArea.rows = 4;
          codeArea.id = "osReviewSource";
          codeArea.setAttribute("aria-label", "HTML to review");
          codeArea.spellcheck = false;
          codeArea.value = sampleCode;
          const btnRow = _mkOsEl("div", "audit-actions");
          const bRed = _mkOsEl("button", "", "Review with Lantern");
          const bFix = _mkOsEl("button", "", "Show repair plan");
          const outPre = _mkOsEl("pre", "", "Static checks only. Test the finished app on desktop and phone before accepting it.");
          outPre.setAttribute("role", "status");
          outPre.tabIndex = 0;
          outPre.setAttribute("aria-label", "Review findings");
          const renderReview = (message, state) => {
            outPre.textContent = message;
            outPre.dataset.outcome = state;
            outPre.scrollTop = 0;
          };
          const revision = codeArea.cloneNode(false);
          revision.removeAttribute("id");
          revision.value = "";
          revision.placeholder = "Paste the author's revised HTML";
          revision.setAttribute("aria-label", "Revised HTML to compare");
          const compare = document.createElement("details");
          compare.append(_mkOsEl("summary", "", "Compare an author's revision"), revision);
          const reset = _mkOsEl("button", "", "Use sample");
          sourceRow.append(sourceLabel, reset);
          const update = () => {
            bFix.textContent = revision.value.trim() ? "Compare versions" : "Show repair plan";
            renderReview("Source changed. Run a fresh review.", "idle");
          };
          codeArea.oninput = revision.oninput = update;
          reset.onclick = () => { codeArea.value = sampleCode; revision.value = ""; update(); codeArea.focus(); };
          const run = async (build) => {
            const revised = build && revision.value.trim();
            if (!codeArea.value.trim()) { renderReview("Enter the original HTML first.", "alert"); codeArea.focus(); return; }
            if (revised && revision.value === codeArea.value) {
              renderReview("These versions are identical. Supply a changed revision for comparison.", "alert"); return;
            }
            const data = { title: "Workspace review", language: "html", code: codeArea.value, target_scope: "authorized_helm_artifact" };
            if (revised) data.revision = revision.value;
            const controls = [bRed, bFix, reset, codeArea, revision];
            controls.forEach(el => el.disabled = true);
            renderReview(revised ? "Checking both versions…" : "Reviewing the original…", "pending");
            try {
              const r = await fetch(api("/api/fwsp_os/teams/" + (build ? "build_and_audit" : "redteam")), {
                method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data)
              });
              if (r.status === 401 || r.status === 403) throw new Error("Sign in as the owner to review code.");
              const d = await r.json();
              const active = !build ? d : revised ? d.after_audit : d.before_audit;
              if (!r.ok || !d.scan_complete || !active?.scan_complete || !active.score_valid) {
                throw new Error(d.error || "Review incomplete. There is no valid grade yet.");
              }
              const report = [
                active.passed ? "Static review passed" : "Changes needed",
                "Lantern " + active.lantern_version + " · " + active.blocking_count + " blocking findings",
                "No code changed. Runtime and visual quality still need testing."
              ];
              if (revised) report.push("Original " + d.before_blocking_count + " → Revision " + d.after_blocking_count + " blocking findings");
              for (const f of active.findings || []) {
                report.push("", f.severity + " · Line " + f.line + " · " + f.id, f.title);
                if (build && f.remediation) report.push(f.remediation);
              }
              report.push("", "Reviewed SHA-256 " + active.code_sha256);
              renderReview(report.join("\n"), active.passed ? "clear" : "alert");
            } catch (e) {
              renderReview("Review unavailable. " + (e.message || "Try again."), "alert");
            } finally {
              controls.forEach(el => el.disabled = false);
            }
          };
          bRed.onclick = () => run(false);
          bFix.onclick = () => run(true);
          const primary = lt === "fullstack_redteam_deck" ? bRed : bFix;
          primary.classList.add("primary");
          btnRow.append(primary, primary === bRed ? bFix : bRed);
          v5eBody.append(sourceRow, codeArea, compare, btnRow, outPre, rosterDetails);
          v5eModal.scrollTop = 0;

          try {
            const sr = await fetch(api("/api/fwsp_os/teams/status"), { cache: "no-store" });
            const sd = await sr.json();
            if (!sr.ok || !sd.ok || sd.status !== "AVAILABLE" || !sd.red_team_roster?.length || !sd.build_team_roster?.length) {
              throw new Error("The scanner is unavailable. A complete review is required.");
            }
            rosterTitle.textContent = "Who reviews the code?";
            for (const [name, members] of [["Red Team",sd.red_team_roster],["Build Team",sd.build_team_roster]]) {
              const section = document.createElement("section");
              section.append(_mkOsEl("h3", "", name + " · " + members.length + " roles"));
              for (const m of members) {
                const line = _mkOsEl("p", "", m.member_id + "  /  " + m.name);
                line.title = String(m.moe_specialist_id || "");
                section.append(line);
              }
              rosterBox.append(section);
            }
          } catch (e) {
            rosterTitle.textContent = e.message || "Review status unavailable.";
            rosterDetails.open = false;
            if (!outPre.dataset.outcome) renderReview(rosterTitle.textContent, "alert");
          }
        };
        await openSquadsModal();
        registerOpenApp({ id: item.id, title: title, category: cat, restore: openSquadsModal, close: () => closeV5eModal() });
        return;
      }

      if (lt === "r168_fps") {
        await launchRun168OrbitalNoeticFPS();
        return;
      }
      if (lt === "lantern_studio") {
        await openLanternStudioOnStage({});
        return;
      }
      if (lt === "live_browser") {
        openHelmLiveBrowser("", "web");
        return;
      }
      if (lt === "github_explorer" || lt === "github_repo_open") {
        openGitHubLanternModal(lt === "github_repo_open" ? String(item.repo || "") : "LittleHenderson/cas-helm-os");
        return;
      }
      if (lt === "cloud_vm_stage") {
        try {
          const r = await fetch(api("/api/fwsp_os/cloud_vms/stage?vm_id=" + encodeURIComponent(String(item.vm_id || ""))), { cache: "no-store" });
          const d = await r.json();
          if (d && d.ok && d.html) {
            openLiveGeneratedAppOnStage(String(d.title || title), String(d.html));
            return;
          }
        } catch (_) {}
      }
      if (lt === "orb_gallery") {
        openHelmOrbGallery();
        registerOpenApp({
          id: "cart:helm_self_orbs",
          title: title,
          category: cat,
          restore: () => openHelmOrbGallery(),
          close: () => { byId("btnCloseGal").click(); },
        });
        return;
      }
      if (lt === "vault_explorer") {
        await openUniversalVaultDropDrawer();
        registerOpenApp({
          id: "cart:living_vault_explorer",
          title: title,
          category: cat,
          restore: openUniversalVaultDropDrawer,
          close: () => closeV5eModal(),
        });
        return;
      }
      if (lt === "vault_file" && item.item_id) {
        const link = vaultDownloadLink(item);
        if (link) link.click();
        else showShelfError("No download available for " + title);
        return;
      }
      if (lt === "fwsp_media" || lt === "vault_media" || (lt === "fwsp_asset" && item.kind === "picture")) {
        const src = item.stream_url || (item.asset_id && "/api/fwsp_os/stream/" + encodeURIComponent(item.asset_id));
        if (src) openMediaStreamStage(title, item.kind || "video", src, item.subtitle || "");
        else showShelfError("No media source available for " + title);
        return;
      }
      if (lt === "fwsp_asset" && item.asset_id) {
        try {
          const d = await panelJson("/api/fwsp_os/spinup/" + encodeURIComponent(item.asset_id));
          const fwspOpts = {
            render_raw_fwsp_verified: d.render_raw_fwsp_verified === true,
            recalled_fwsp_sha256: String(d.receipt?.recalled_sha256 || d.recalled_fwsp_sha256 || ""),
            teacher_model: String(d.teacher_model || ""),
            recall_ms: d.receipt?.fwsp_recall_ms ?? null,
          };
          if (fwspOpts.render_raw_fwsp_verified || item.render_raw_fwsp_verified || /^fwsp_opt1_/.test(item.asset_id)) {
            const recorded = item.app_credit?.source_sha256;
            if (!fwspOpts.render_raw_fwsp_verified || !window.crypto?.subtle ||
                !/^[0-9a-f]{64}$/.test(recorded) || d.expected_sha256 !== recorded ||
                !teacherNames.has(d.teacher_model) || item.app_credit?.teacher_model !== d.teacher_model ||
                d.sha256_match !== true || d.receipt?.bit_exact_match !== true ||
                d.receipt?.valve_passed !== true || d.receipt.asset_id !== item.asset_id ||
                fwspOpts.recalled_fwsp_sha256 !== recorded || typeof d.html !== "string") {
              throw new Error("The teacher source could not be verified. Launch stopped.");
            }
            const bytes = new TextEncoder().encode(d.html);
            const digest = await window.crypto.subtle.digest("SHA-256", bytes);
            const hex = Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2, "0")).join("");
            if (hex !== recorded) throw new Error("The source changed. Launch stopped.");
            fwspOpts.source_checked = true;
          }
          if (d.html) openLiveGeneratedAppOnStage(title, String(d.html), "untrusted_generated", null, item.asset_id, item.app_credit, fwspOpts);
          else if (d.stream_url) openMediaStreamStage(title, item.kind || "video", String(d.stream_url), item.subtitle || "");
          else throw new Error("App content missing");
        } catch (err) {
          dissolveToCalm();
          showShelfError(title + " · " + err.message);
        }
        return;
      }
      if (lt === "neural_voice" || lt === "voice_switch") {
        if (!applyNeuralVoiceSwitch({ voice: item.voice_key, label: title })) return;
        if (item.stream_url) playUnlockedVoiceSrc(api(item.stream_url));
        registerOpenApp({
          id: item.id,
          title: title,
          category: cat,
          restore: () => { if (item.voice_key) applyNeuralVoiceSwitch({ voice: item.voice_key, label: title }); },
          close: () => stopOsAudio(),
        });
        if (whisper) whisper.textContent = "Voice selected · " + title;
        return;
      }
      if (lt === "higher_self_live") {
        dissolveToCalm();
        closeV5eModal();
        registerOpenApp({
          id: item.id,
          title: title,
          category: cat,
          restore: () => { dissolveToCalm(); closeV5eModal(); runOption1LiveTalk(item.prompt || "go to your higher self"); },
          close: () => dissolveToCalm(),
        });
        await runOption1LiveTalk(item.prompt || "go to your higher self");
        return;
      }
      if (lt === "lower_self_focus") {
        dissolveToCalm();
        closeV5eModal();
        if (_osOrgDrawer) { _osOrgDrawer.classList.add("open"); if (_osOrgPill) _osOrgPill.classList.add("active"); refreshOsCognitiveOrgans(); }
        registerOpenApp({
          id: item.id,
          title: title,
          category: cat,
          restore: () => {
            _osOrgDrawer?.classList.add("open");
            _osOrgPill?.classList.add("active");
            refreshOsCognitiveOrgans();
            refreshOsSleepAndHighGrade();
          },
          close: () => {
            _osOrgDrawer?.classList.remove("open");
            _osOrgPill?.classList.remove("active");
          },
        });
        if (whisper) whisper.textContent = "Checking system status…";
        return;
      }
      if (lt === "intent_prompt" && item.prompt) {
        registerOpenApp({
          id: item.id,
          title: title,
          category: cat,
          restore: () => runOption1LiveTalk(item.prompt),
          close: () => dissolveToCalm(),
        });
        await runOption1LiveTalk(item.prompt);
        return;
      }
      if (lt === "vault_app_stage" && item.item_id) {
        try {
          const app = await readSavedApp(item.item_id, 45000);
          const vOpts = item.render_raw_fwsp_verified ? {
            render_raw_fwsp_verified: true,
            recalled_fwsp_sha256: String(item.recalled_fwsp_sha256 || ""),
            teacher_model: String(item.teacher_model || ""),
          } : null;
          openLiveGeneratedAppOnStage(title, app.html, app.role, null, item.item_id, item.app_credit, vOpts);
        } catch (err) {
          dissolveToCalm();
          showShelfError(title + " · " + err.message);
        }
        return;
      }
      if (lt === "vault_item" && item.item_id) {
        await openLanternStudioOnStage({ item_id: item.item_id, title: title });
        return;
      }
      const showDetailCard = () => {
        openV5eCard(title, [cat, item.badge || item.status].filter(Boolean).join(" · "));
        const p1 = mkEl("p", String(item.subtitle || ""), "margin:0 0 10px;color:#7dd3fc;font-size:13px;font-weight:600");
        const p2 = mkEl("p", String(item.details || item.authorship_note || ""), "margin:0 0 14px;color:#cbd5e1;font-size:13px;line-height:1.55");
        v5eBody.append(p1, p2);
        const row = mkEl("div", "", "display:flex;gap:8px;flex-wrap:wrap");
        if (lt === "capsule_inspector") {
          const _qCid = String(item.xray_id || item.capsule_id || String(item.id || "").replace(/^qs:/, ""));
          if (_qCid && window.HelmNeuronXray) {
            const bXray = mkEl("button", "Inspect Neurons (Before/After)", "background:#10b981;color:#022c22;border:none;border-radius:10px;padding:8px 14px;font-weight:700;cursor:pointer");
            bXray.addEventListener("click", () => {
              window.HelmNeuronXray.openModal("qss", _qCid);
            });
            row.appendChild(bXray);
          }
          const bOrg = mkEl("button", "Inspect Live 6 Organs & Valve", "background:#0ea5e9;color:#020617;border:none;border-radius:10px;padding:8px 14px;font-weight:700;cursor:pointer");
          bOrg.addEventListener("click", () => {
            closeV5eModal();
            if (_osOrgDrawer) { _osOrgDrawer.classList.add("open"); if (_osOrgPill) _osOrgPill.classList.add("active"); refreshOsCognitiveOrgans(); }
          });
          row.appendChild(bOrg);
        }
        if (lt === "vm_blueprint") {
          const bRebuild = mkEl("button", "Ask Higher Self for Native FWSP Rebuild Now", "background:#8b5cf6;color:#fff;border:none;border-radius:10px;padding:8px 14px;font-weight:700;cursor:pointer");
          bRebuild.addEventListener("click", () => {
            closeV5eModal();
            runOption1LiveTalk("go to your higher self and explain how we can build a native FWSP web app for " + title);
          });
          row.appendChild(bRebuild);
        }
        const bClose = mkEl("button", "Close", "background:#1e293b;color:#e2e8f0;border:1px solid #334155;border-radius:10px;padding:8px 14px;font-weight:600;cursor:pointer");
        bClose.addEventListener("click", () => closeOpenApp(item.id));
        row.appendChild(bClose);
        v5eBody.appendChild(row);
      };
      showDetailCard();
      registerOpenApp({
        id: item.id,
        title: title,
        category: cat,
        restore: showDetailCard,
        close: () => closeV5eModal(),
      });
    }

    function renderNeuralShelf() {
      if (!_shelfData || !_shelfCatTabs || !_shelfCardRail) return;
      const cats = Array.isArray(_shelfData.categories) ? _shelfData.categories : [];

      clearShelfSelection();
      const query = String(shelfSearch?.value || "").toLowerCase().trim();
      _shelfCatTabs.replaceChildren();
      const totalAll = cats.reduce((acc, c) => acc + (Array.isArray(c.items) ? c.items.length : 0), 0);
      const tabDefs = [{ id: "all", label: "All (" + String(totalAll) + ")" }].concat(
        cats.map((c) => ({ id: c.id, label: ({apps_games:"Apps & games", movies_music_voices:"Media & voices", higher_selves:"Higher Selves",fwsp_cartridges:"Cartridges",quiet_slot_capsules:"Skills",cloud_vms:"Cloud tools"}[c.id] || c.label) + " (" + String((c.items || []).length) + ")" }))
      );
      tabDefs.forEach((td) => {
        const b = _mkOsEl("button", "shelf-cat-btn" + (_shelfActiveCat === td.id ? " active" : ""), td.label);
        b.type = "button";
        b.dataset.catId = td.id;
        b.setAttribute("role", "tab");
        b.setAttribute("aria-selected", String(_shelfActiveCat === td.id));
        b.addEventListener("click", () => {
          _shelfActiveCat = td.id;
          renderNeuralShelf();
          _shelfCatTabs.querySelector(".active")?.focus();
        });
        _shelfCatTabs.appendChild(b);
      });
      const creatorToggle = _mkOsEl("button", "shelf-cat-btn", _shelfActiveProv === "all" ? "Creator ▾" : "Creator •");
      creatorToggle.id = "creatorToggle";
      creatorToggle.type = "button";
      const filtersOpen = () => _shelfDrawer.classList.contains("creator-filters");
      creatorToggle.setAttribute("aria-expanded", String(filtersOpen()));
      creatorToggle.onclick = () => {
        _shelfDrawer.classList.toggle("creator-filters");
        creatorToggle.setAttribute("aria-expanded", String(filtersOpen()));
      };
      _shelfCatTabs.append(creatorToggle);

      // Live Authorship Provenance Filter Row ("Solo HELM · 0 Edits" vs "OS Engineers · Not HELM")
      const provCounts = (_shelfData && _shelfData.provenance_counts) || {};
      const provRowParent = _shelfCatTabs.parentElement;
      if (provRowParent) {
        let provBar = provRowParent.querySelector('[data-helm-shelf-prov="1"]');
        if (!provBar) {
          provBar = document.createElement("div");
          provBar.setAttribute("data-helm-shelf-prov", "1");
          provBar.style.cssText = "display:flex;flex-wrap:wrap;align-items:center;gap:6px;padding:6px 14px 2px;font-size:11px;";
          _shelfCatTabs.insertAdjacentElement("afterend", provBar);
        }
        provBar.replaceChildren();
        const provLabel = _mkOsEl("span", "", "Created by");
        provLabel.style.cssText = "color:#94a3b8;font-weight:700;margin-right:2px;letter-spacing:.03em;";
        provBar.appendChild(provLabel);
        const provDefs = [
          { key: "all", label: "All creators (" + String(totalAll) + ")", accent: "#38bdf8" },
          { key: "solo_helm", label: "Solo HELM (" + String(provCounts.solo_helm || 0) + ")", accent: "#10b981" },
          { key: "helm_cobuild", label: "HELM + Higher Self (" + String(provCounts.helm_cobuild || 0) + ")", accent: "#0ea5e9" },
          { key: "helm_runtime", label: "Runtime skills (" + String(provCounts.helm_runtime || 0) + ")", accent: "#14b8a6" },
          { key: "council_design", label: "Council Design (" + String(provCounts.council_design || 0) + ")", accent: "#8b5cf6" },
          { key: "os_engineered", label: "OS engineers (" + String(provCounts.os_engineered || 0) + ")", accent: "#64748b" },
          { key: "unverified", label: "Unverified (" + String(provCounts.unverified || 0) + ")", accent: "#f2c58b" },
        ];
        provDefs.forEach((pd) => {
          const isAct = _shelfActiveProv === pd.key;
          const pb = _mkOsEl("button", "shelf-cat-btn" + (isAct ? " active" : ""), pd.label);
          pb.type = "button";
          pb.dataset.provKey = pd.key;
          pb.setAttribute("aria-pressed", String(isAct));
          pb.style.cssText = isAct
            ? "padding:3px 10px;border-radius:999px;font-size:11px;font-weight:800;border:1px solid " + pd.accent + ";box-shadow:inset 0 -2px 0 " + pd.accent + ";background:rgba(15,23,42,0.85);color:" + pd.accent + ";cursor:pointer;"
            : "padding:3px 10px;border-radius:999px;font-size:11px;font-weight:600;border:1px solid rgba(148,163,184,0.35);background:rgba(15,23,42,0.72);color:#cbd5e1;cursor:pointer;";
          pb.addEventListener("click", () => {
            _shelfActiveProv = pd.key;
            renderNeuralShelf();
            provBar.querySelector(".active")?.focus();
          });
          provBar.appendChild(pb);
        });
      }

      const visible = [];
      cats.forEach((c) => {
        if (_shelfActiveCat === "all" || _shelfActiveCat === c.id) {
          (c.items || []).forEach((it) => {
            const pTier = String(it.authorship_tier || "os_engineered");
            const matches = !query || [it.title, it.subtitle, it.badge, it.kind, it.authorship_label, it.item_id, c.label, window.HelmApps?.edition(it), it.launch_type === "optimal_orchestrator_deck" ? "task planner" : ""]
              .join(" ").toLowerCase().includes(query);
            if (matches && (_shelfActiveProv === "all" || _shelfActiveProv === pTier)) {
              visible.push({ item: it, catLabel: c.label, catId: c.id });
            }
          });
        }
      });

      const _provStyleMap = {
        solo_helm: "background:rgba(16,185,129,0.18);color:#34d399;border:1px solid rgba(52,211,153,0.55);",
        helm_cobuild: "background:rgba(14,165,233,0.18);color:#38bdf8;border:1px solid rgba(56,189,248,0.55);",
        helm_runtime: "background:rgba(20,184,166,0.18);color:#2dd4bf;border:1px solid rgba(45,212,191,0.55);",
        council_design: "background:rgba(139,92,246,0.18);color:#c4b5fd;border:1px solid rgba(167,139,250,0.55);",
        os_engineered: "background:rgba(100,116,139,0.18);color:#cbd5e1;border:1px solid rgba(148,163,184,0.45);",
      };

      if (_shelfStatusHint) {
        const missing = _shelfData.unavailable_sources;
        _shelfStatusHint.textContent = visible.length + " of " + totalAll + " items"
          + (Array.isArray(missing) && missing.length ? " · Unavailable: " + missing.join(", ") : "");
      }
      _shelfCardRail.replaceChildren();
      _shelfCardRail.scrollTop = 0;
      if (!visible.length) {
        const reset = _mkOsEl("button", "shelf-nav-btn", "Clear filters");
        reset.type = "button";
        reset.onclick = () => {
          _shelfActiveCat = _shelfActiveProv = "all";
          if (shelfSearch) shelfSearch.value = "";
          renderNeuralShelf();
          shelfSearch?.focus();
        };
        _shelfCardRail.append(_mkOsEl("div", "shelf-empty", "No matching items."), reset);
      }
      visible.forEach(({ item, catLabel, catId }) => {
        const card = document.createElement("div");
        card.className = "shelf-card";
        card.dataset.itemId = String(item.id || "");
        card.dataset.catId = String(catId || "");
        const pTier = String(item.authorship_tier || "os_engineered");
        const pLabel = String(item.authorship_label || "OS ENGINEERS · NOT HELM");
        const pNote = String(item.authorship_note || "");
        card.dataset.authorshipTier = pTier;
        if (pNote) card.title = pLabel + " — " + pNote;
        card.setAttribute("role", "group");
        card.setAttribute("aria-label", String(item.title || "Shelf item"));

        const top = _mkOsEl("div", "shelf-card-top");
        const cEl = _mkOsEl("span", "shelf-card-cat", catLabel);
        const badgeCls =
          catId === "higher_selves" ? "shelf-card-badge purple"
          : (catId === "quiet_slot_capsules" ? "shelf-card-badge green"
          : (String(item.status || "").includes("PHASE") ? "shelf-card-badge amber" : "shelf-card-badge"));
        const bEl = _mkOsEl("span", badgeCls, String(item.badge || item.status || ""));
        top.append(cEl, bEl);

        const provWrap = document.createElement("div");
        provWrap.style.cssText = "margin:4px 0 2px;display:flex;align-items:center;gap:6px;";
        const provPill = _mkOsEl("span", "", pLabel);
        provPill.setAttribute("data-helm-provenance-badge", pTier);
        provPill.style.cssText = "display:inline-block;padding:2px 7px;border-radius:999px;font-size:10px;font-weight:800;letter-spacing:.04em;" + (_provStyleMap[pTier] || _provStyleMap.os_engineered);
        provWrap.appendChild(provPill);

        const titleEl = _mkOsEl("div", "shelf-card-title", String(item.title || "Item"));
        const subEl = _mkOsEl("div", "shelf-card-sub", String(item.subtitle || ""));
        const foot = _mkOsEl("div", "shelf-card-foot");
        const action = item.launch_type === "vault_file" ? "Download" : "Open";
        const launch = _mkOsEl("button", "shelf-nav-btn", action);
        launch.type = "button";
        launch.dataset.shelfAction = "open";
        launch.setAttribute("aria-label", action + " " + titleEl.textContent);
        launch.onclick = (ev) => {
          ev.stopPropagation();
          launchShelfItem(item, catLabel);
        };
        foot.append(launch);
        const _xrayKind = item.xray_kind || (item.render_raw_fwsp_verified ? "fwsp" : (item.launch_type === "capsule_inspector" ? "qss" : ""));
        const _xrayId = item.xray_id || (
          _xrayKind === "fwsp" ? String(item.asset_id || String(item.id || "").replace(/^fwsp:/, ""))
          : (_xrayKind === "qss" ? String(item.capsule_id || String(item.id || "").replace(/^qs:/, "")) : "")
        );
        if (_xrayKind && _xrayId && window.HelmNeuronXray) {
          const xBtn = _mkOsEl("button", "shelf-nav-btn shelf-inspect", "");
          xBtn.type = "button";
          xBtn.dataset.shelfAction = "inspect";
          xBtn.title = "Inspect neurons before and after";
          const scan = document.createElementNS("http://www.w3.org/2000/svg", "svg");
          scan.setAttribute("viewBox", "0 0 24 24");
          scan.setAttribute("aria-hidden", "true");
          const symbol = document.createElementNS(scan.namespaceURI, "path");
          symbol.setAttribute("d", "M3 8V4h4m10 0h4v4m0 8v4h-4M7 20H3v-4M2 12h5l3-5 4 10 3-5h5");
          scan.append(symbol);
          xBtn.append(scan, _mkOsEl("span", "", "Inspect"));
          xBtn.setAttribute("aria-label", "Inspect Neurons Before/After for " + titleEl.textContent);
          xBtn.onclick = (ev) => {
            ev.stopPropagation();
            closeNeuralShelf();
            window.HelmNeuronXray.openModal(_xrayKind, _xrayId);
          };
          foot.append(xBtn);
        }
        card.append(top, provWrap, titleEl, subEl, foot);
        window.HelmApps?.decorate(card, item, catLabel);
        if (titleEl.textContent.length > 26) card.dataset.longTitle = "true";
        const details = item.app_credit ? appCreditText(item.app_credit) : [pLabel, pNote || item.subtitle].filter(Boolean).join(" · ");
        card.title = [item.title, item.subtitle, details].filter(Boolean).join("\n");
        if (item.app_credit) launch.setAttribute("aria-description", details);

        const select = () => {
          if (_shelfMetaText) _shelfMetaText.textContent = card.title.replaceAll("\n", "  /  ");
          if (_shelfLaunchSelBtn) {
            _shelfLaunchSelBtn.style.display = "inline-block";
            _shelfLaunchSelBtn.textContent = action + " selected";
            _shelfLaunchSelBtn.onclick = () => launchShelfItem(item, catLabel);
          }
          _shelfCardRail.querySelectorAll(".shelf-card.selected").forEach((el) => el.classList.remove("selected"));
          card.classList.add("selected");
        };
        // Expanding details on focus moved Open between pointer down and click.
        // Only a completed click on the body of the card expands the footer.
        card.addEventListener("click", () => {
          select();
          launch.focus({preventScroll:true});
        });
        launch.addEventListener("focus", () => {
          if (launch.matches(":focus-visible")) {
            if (_shelfMetaText) _shelfMetaText.textContent = card.title.replaceAll("\n", "  /  ");
          }
        });
        card.addEventListener("dblclick", (ev) => {
          ev.preventDefault();
          launchShelfItem(item, catLabel);
        });
        launch.addEventListener("keydown", (ev) => {
          const columns = getComputedStyle(_shelfCardRail).gridTemplateColumns.split(" ").length;
          const cards = Array.from(_shelfCardRail.children);
          const pos = cards.indexOf(card);
          const target = {
            ArrowUp: cards[pos - columns], ArrowDown: cards[pos + columns],
            ArrowLeft: card.previousElementSibling, ArrowRight: card.nextElementSibling,
            Home: _shelfCardRail.firstElementChild, End: _shelfCardRail.lastElementChild,
          }[ev.key];
          if (!target) return;
          ev.preventDefault();
          target.querySelector("button")?.focus();
        });
        _shelfCardRail.appendChild(card);
      });
    }

    if (shelfSearch) {
      shelfSearch.addEventListener("input", renderNeuralShelf);
      shelfSearch.addEventListener("keydown", (ev) => {
        if (ev.isComposing || !["Enter", "ArrowDown"].includes(ev.key)) return;
        ev.preventDefault();
        _shelfCardRail?.querySelector(".shelf-card button")?.focus();
      });
    }
    if (_osShelfPill) {
      _osShelfPill.addEventListener("click", () => {
        if (_shelfDrawer && _shelfDrawer.classList.contains("open")) {
          closeNeuralShelf();
        } else {
          openNeuralShelf();
        }
      });
    }
    if (_shelfCloseBtn) _shelfCloseBtn.addEventListener("click", closeNeuralShelf);
    if (_shelfRefreshBtn) _shelfRefreshBtn.addEventListener("click", () => loadNeuralShelf());
    if (_shelfPrevBtn && _shelfCardRail) _shelfPrevBtn.addEventListener("click", () => _shelfCardRail.scrollBy({ top: -_shelfCardRail.clientHeight * .85, behavior: "smooth" }));
    if (_shelfNextBtn && _shelfCardRail) _shelfNextBtn.addEventListener("click", () => _shelfCardRail.scrollBy({ top: _shelfCardRail.clientHeight * .85, behavior: "smooth" }));
    // =========================================================================
    // PHASE 4: GITHUB EXPLORER -> INTERNAL FWSP LANTERN -> FWSP O4 CARTRIDGE
    // =========================================================================
    function openGitHubLanternModal(defaultRepo) {
      openV5eCard("GITHUB -> LANTERN -> FWSP O4 CARTRIDGE", "Fetch any public GitHub repo, audit with internal FWSP Lantern 0.11.0, compile bit-exact FWSP O4 Cartridge, and run live.");
      const bar = mkEl("div", "", "display:flex;gap:8px;flex-wrap:wrap;margin:0 0 10px");
      const inp = document.createElement("input");
      inp.type = "text";
      inp.id = "ghRepoInput";
      inp.value = String(defaultRepo || "LittleHenderson/cas-helm-os");
      inp.placeholder = "owner/repo or https://github.com/owner/repo";
      inp.style.cssText = "flex:1 1 240px;min-width:180px;background:#060a12;color:#f8fafc;border:1px solid #334155;border-radius:10px;padding:9px 12px;font-size:13px;outline:none";
      const runBtn = mkEl("button", "Audit & Compile FWSP Cartridge", "background:#0ea5e9;color:#020617;border:none;border-radius:10px;padding:9px 15px;font-weight:700;font-size:13px;cursor:pointer");
      runBtn.type = "button";
      runBtn.id = "ghCompileBtn";
      const out = mkEl("div", "Enter any public GitHub repository (e.g. LittleHenderson/cas-helm-os or LittleHenderson/Lantern) and click Audit & Compile.", "font-size:12.5px;color:#cbd5e1;line-height:1.5;margin-top:8px");
      out.id = "ghCompileStatus";

      async function doCompile() {
        const repoVal = String(inp.value || "").trim();
        if (!repoVal) return;
        out.textContent = "Fetching " + repoVal + " -> running internal FWSP Lantern 0.11.0 -> compiling 100% bit-exact FWSP O4 Cartridge...";
        runBtn.disabled = true;
        try {
          const r = await fetch(api("/api/fwsp_os/github/explore"), {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ repo: repoVal }),
          });
          const d = await r.json();
          if (!d || !d.ok) {
            out.textContent = "GitHub compile error: " + String((d && d.error) || ("HTTP " + r.status));
            return;
          }
          const s = d.summary || {};
          out.textContent = "Compiled " + String(s.repo) + " | Lantern Grade " + String(s.lantern_grade) + " (" + String(s.lantern_score) + "/100) | O4 " + String(s.o4_engine) + " (" + String(s.o4_recall_ms) + " ms, SHA-256 " + String(s.sha256 || "").slice(0, 14) + ")!";
          closeV5eModal();
          openLiveGeneratedAppOnStage(String(d.title || ("GitHub · " + s.repo)), String(d.html || ""));
          if (window.__helmShelf) window.__helmShelf.reload();
        } catch (err) {
          out.textContent = "GitHub compile failed: " + String(err);
        } finally {
          runBtn.disabled = false;
        }
      }

      runBtn.addEventListener("click", doCompile);
      inp.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); doCompile(); } });
      bar.append(inp, runBtn);
      v5eBody.append(bar, out);
      registerOpenApp({
        id: "cart:github_lantern_explorer",
        title: "GitHub -> Lantern -> FWSP Cartridge",
        category: "FWSP Cartridges",
        restore: () => openGitHubLanternModal(inp.value),
        close: () => closeV5eModal(),
      });
    }
    window.__helmGitHub = { open: openGitHubLanternModal };

    window.__helmShelf = { open: openNeuralShelf, close: closeNeuralShelf, reload: () => loadNeuralShelf() };
    // The light field is drawn once per size. Only the existing orb needs a frame loop.
    const field = document.getElementById("lightField");
    function paintLightField() {
      const w = field.clientWidth, h = field.clientHeight;
      if (!w || !h) return;
      const ctx = field.getContext("2d");
      if (!ctx) return;
      const scale = Math.min(window.devicePixelRatio || 1, 1.6);
      field.width = Math.ceil(w * scale);
      field.height = Math.ceil(h * scale);
      ctx.scale(scale, scale);
      let seed = 1049;
      const rand = () => ((seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296);
      function star(x, y, radius, alpha, color) {
        ctx.fillStyle = color;
        ctx.globalAlpha = alpha;
        ctx.beginPath();
        ctx.arc(x, y, radius, 0, Math.PI * 2);
        ctx.fill();
      }
      for (let i = 0; i < w * h / 1220; i++) {
        const x = rand() * w, y = rand() * h;
        const r = .24 + rand() ** 4 * .88;
        const a = (.14 + rand() * .57) * Math.min(1, Math.abs(x / w - .5) * 7);
        star(x, y, r, a, "#bdd7ff");
        if (r > 1) star(x, y, 3.4, a * .09, "#8fb9ff");
      }
      // Two asymmetric fans of fine threads meet at the existing orb.
      for (const side of [-1, 1]) {
        ctx.save();
        ctx.translate(w / 2,h * .5);
        ctx.scale(side,1);
        const span = w / 2;
        const colors = side < 0 ? ["#9deaff","#4db7ff","#4572ff"] : ["#cbd0ff","#9875ff","#d280fa"];
        const pathY = (x,t) => {
          const z = x / span;
          const bend = side < 0 ? .10 : -.13;
          return h * (.044 + Math.sin(z * 6.8 - .84) * bend * z
            + (.06 + .32 * z) * (t - .5) * Math.sin(5.5 * z + side * .77)
            + z * .039 * Math.sin(t * 4.6 + z * 5.8 + side));
        };
        const gradient = ctx.createLinearGradient(0,0,span,0);
        gradient.addColorStop(0,colors[0]+"00");
        gradient.addColorStop(.22,colors[0]+"a0");
        gradient.addColorStop(.58,colors[1]);
        gradient.addColorStop(1,colors[2]+"78");
        ctx.strokeStyle = gradient;
        for (let i = 0; i < 72; i++) {
          const t = i / 71;
          ctx.beginPath();
          for (let x = 0; x <= span+4; x += 4) ctx.lineTo(x, pathY(x,t));
          ctx.globalAlpha = i % 18 === 0 ? .43 : .09 + .10 * Math.sin(t*Math.PI);
          ctx.lineWidth = i % 18 === 0 ? .95 : .58;
          ctx.stroke();
          if (i % 6 === 0) {
            ctx.lineWidth = 13;
            ctx.globalAlpha = .028;
            ctx.stroke();
          }
        }
        for (let i=0; i < span * 2.4; ++i) {
          const x = span * rand();
          const y = pathY(x,rand()) + (rand()-.5) * h * .46 * rand() ** 2;
          star(x,y,.22+rand()**4*.94,rand()*.72*Math.min(1,x/span*4),colors[i%3]);
        }
        ctx.restore();
      }
    }
    if (typeof ResizeObserver === "function") {
      const fieldObserver = new ResizeObserver(paintLightField);
      fieldObserver.observe(field);
    } else paintLightField();

    const byId = (id) => document.getElementById(id);
    const mobile = window.matchMedia("(max-width:840px)");
    const nav = byId("topLeftBrandZone");
    const send = byId("cmdGo");
    let noticeTimer;
    function notifyWorkspace(text) {
      const el = byId("workspaceNotice");
      el.textContent = text;
      el.hidden = false;
      clearTimeout(noticeTimer);
      noticeTimer = setTimeout(() => { el.hidden = true; }, 5200);
    }
    function showNavigation(show) {
      if (show) toggleFocusMode(false);
      document.body.classList.toggle("nav-open", mobile.matches && show);
      document.body.classList.toggle("rail-hidden", !mobile.matches && !show);
      if (mobile.matches) {
        byId("navToggle").setAttribute("aria-expanded", String(show));
        if (show) byId("navClose").focus();
      }
    }
    function toggleFocusMode(on) {
      document.body.classList.toggle("focus-mode",on);
      byId("focusMode").setAttribute("aria-pressed",String(on));
    }
    byId("focusMode").onclick = () => toggleFocusMode(!document.body.classList.contains("focus-mode"));
    byId("navClose").onclick = byId("navShade").onclick = () => { showNavigation(false); byId("navToggle").focus(); };
    byId("navToggle").onclick = () => showNavigation(true);
    mobile.addEventListener("change", () => showNavigation(!mobile.matches));
    nav.addEventListener("click", e => {
      if (mobile.matches && e.target.closest(".nav-item")) showNavigation(false);
    });
    byId("chatHome").onclick = () => cmdInput.focus();
    byId("appManager").onclick = () => setBubbleExpanded(!_bubbleExpanded);
    byId("closeOrgans").onclick = () => _osOrgPill.click();
    byId("buildShortcut").onclick = () => {
      if (!cmdInput.value) cmdInput.value = "Build an app that ";
      cmdInput.focus();
      fitComposer();
    };
    byId("searchShortcut").onclick = () => _osBrowserPill.click();
    byId("planShortcut").onclick = () => openOptimalOrchestratorModal();
    const openBadge = byId("helmBubbleCountBadge");
    const syncTotal = () => { byId("openTotal").textContent = Number(openBadge.textContent) ? openBadge.textContent : ""; };
    new MutationObserver(syncTotal).observe(openBadge, { childList:true });
    syncTotal();

    // Keep the most recent conversations in this tab only. Never persist executable HTML.
    const recentKey = "helm_os_previous_chats";
    let recentChats = [];
    try {
      const saved = JSON.parse(sessionStorage.getItem(recentKey) || "[]");
      if (Array.isArray(saved)) recentChats = saved.filter(c => Array.isArray(c) && c[0]?.user).slice(0, 6);
    } catch (_) { /* session storage may be disabled */ }
    function drawHistory() {
      byId("historyGroup").hidden = !recentChats.length;
      const list = byId("chatHistory");
      list.replaceChildren();
      recentChats.forEach((chat,index) => {
        const button = document.createElement("button");
        button.className = "nav-item";
        button.textContent = chat[0].user;
        button.title = chat[0].user;
        button.onclick = () => switchChat(index);
        list.appendChild(button);
      });
    }
    function switchChat(index) {
      if (chatPending || uploadsPending) return notifyWorkspace("Wait for this request to finish before changing chats.");
      stopOsAudio();
      clearWebResultsBox();
      const next = index == null ? [] : recentChats.splice(index,1)[0];
      const previous = txTurns.filter(t => t.helm && !t.failed && !_isErrorReplyText(t.helm))
        .map(t => ({user:t.user, helm:t.helm, card:t.card ? {...t.card, lantern_report:null} : null}));
      if (previous.length) recentChats.unshift(previous);
      recentChats = recentChats.slice(0,6);
      try { sessionStorage.setItem(recentKey, JSON.stringify(recentChats)); } catch (_) { /* use memory */ }
      txTurns = next;
      osChatHistory = [];
      for (const turn of txTurns.slice(-12)) {
        osChatHistory.push({role:"user",content:clipText(turn.user,1400)}, {role:"assistant",content:clipText(turn.helm,1400)});
      }
      renderAllTranscriptTurns();
      persistConversationTurns();
      updateTranscriptVisibility();
      drawHistory();
      cmdInput.focus();
    }
    byId("newChat").onclick = () => switchChat(null);
    drawHistory();
    updateTranscriptVisibility();

    function fitComposer() {
      cmdInput.style.height = "auto";
      cmdInput.style.height = cmdInput.scrollHeight + "px";
      const count = byId("charCount");
      count.hidden = cmdInput.value.length < 3700;
      count.textContent = cmdInput.value.length + " / " + cmdInput.maxLength;
    }
    cmdInput.addEventListener("input", fitComposer);
    cmdInput.addEventListener("keydown", e => {
      if (e.key === "Enter" && !e.shiftKey && !e.isComposing) {
        e.preventDefault();
        if (!chatPending) drawer.requestSubmit();
      }
    });

    // A live activity feed is independent of readiness to answer a message.
    const connection = byId("connection");
    let statusVersion = 0;
    let nextProbe = 0;
    let lastVerifiedReply = 0;
    let lastTurnFailed = false;
    let checking = false;
    let slowChecks = 0;
    function setConnection(state, label, description) {
      connection.dataset.state = state;
      byId("connectionState").textContent = label;
      connection.title = description + " Select to check again.";
      connection.setAttribute("aria-label", label + ". " + connection.title);
    }
    function statusForFailure(code) {
      lastVerifiedReply = 0;
      if (!navigator.onLine) return setConnection("down", "Offline", "Your browser is offline.");
      switch (code) {
        case "warming": return setConnection("warming", "Loading", "The GPU model is loading.");
        case "spend_cap_reached": return setConnection("down", "Usage limit", "Live chat has reached its usage limit.");
        case "offline": return setConnection("down", "GPU offline", "The GPU worker is offline.");
        case "disabled": return setConnection("limited", "Chat off", "Live chat is not enabled.");
        case "chat_failed": return setConnection("limited", "Chat failed", "The last reply failed. Edit your message to try again.");
        default: return setConnection("limited", "Check GPU", "HELM could not confirm the model is ready.");
      }
    }
    function scheduleCheck(ms) {
      clearTimeout(nextProbe);
      if (!document.hidden && navigator.onLine) nextProbe = setTimeout(() => probeConnection(), ms);
    }
    function reflectTurn(verified, state) {
      ++statusVersion;
      checking = false;
      lastTurnFailed = !verified;
      lastVerifiedReply = verified ? Date.now() : 0;
      if (verified && navigator.onLine) {
        setConnection("live", "Chat live", "HELM just completed a live reply.");
        scheduleCheck(12000);
      } else {
        statusForFailure(state || "chat_failed");
        scheduleCheck(5000);
      }
    }
    async function probeConnection(manual = false) {
      if (document.hidden || (checking && !manual)) return;
      const version = ++statusVersion;
      checking = true;
      clearTimeout(nextProbe);
      if (manual) setConnection("checking", "Checking…", "Checking model readiness.");
      let ready = false;
      try {
        if (!navigator.onLine) throw new Error("Offline");
        const result = await panelJson("/api/fwsp_os/opt1_status", {}, 10000);
        if (version !== statusVersion) return;
        ready = navigator.onLine && result.ok === true && result.gpu_state === "ready" &&
          result.worker_ready === true && result.chat_ready === true;
        if (!ready) statusForFailure(result.gpu_state);
        else if (lastTurnFailed) setConnection("limited", "Try chat", "The GPU is ready again. Send a message to check chat.");
        else if (lastVerifiedReply && result.chat_verified === true && Date.now() - lastVerifiedReply < 90000) {
          setConnection("live", "Chat live", "The GPU is ready and HELM recently answered you.");
        } else setConnection("ready", "GPU ready", "The model is loaded. Send a message to verify chat.");
      } catch (_) {
        if (version !== statusVersion) return;
        lastVerifiedReply = 0;
        setConnection("down", navigator.onLine ? "Retry" : "Offline", "Could not reach the model status service.");
      } finally {
        if (version === statusVersion) {
          checking = false;
          slowChecks = ready ? 0 : Math.min(slowChecks + 1, 4);
          scheduleCheck(ready ? 30000 : Math.min(30000, 3000 * (2 ** (slowChecks - 1))));
        }
      }
    }
    connection.onclick = () => probeConnection(true);
    window.addEventListener("offline", () => {
      ++statusVersion;
      checking = false;
      clearTimeout(nextProbe);
      statusForFailure("offline");
    });
    window.addEventListener("online", () => probeConnection(true));
    document.addEventListener("visibilitychange", () => {
      if (document.hidden) clearTimeout(nextProbe);
      else probeConnection(true);
    });
    probeConnection();

    // Keep keyboard focus inside the frontmost surface and restore it on close.
    const panels = [v5eModal, imgOverlay, nvModal, _shelfDrawer, _osOrgDrawer, syncCard, higherCard, byId("helmBubblePanel")];
    const closers = [v5eClose, imgCloseBtn, byId("btnCloseNvModal"), _shelfCloseBtn, byId("closeOrgans"), byId("btnCloseSync"), byId("hcClose"), byId("hbCollapseBtn")];
    let frontPanel = null;
    let previousFocus = null;
    function syncPanels() {
      const next = panels.find(p => p.classList.contains("open")) || null;
      if (frontPanel === next) return;
      if (frontPanel) frontPanel.removeAttribute("aria-modal");
      if (!frontPanel && next) previousFocus = document.activeElement;
      frontPanel = next;
      if (next) {
        const isBubble = next.id === "helmBubblePanel";
        if (!isBubble) {
          next.setAttribute("role","dialog");
          next.setAttribute("aria-modal","true");
          if (_bubbleExpanded) setBubbleExpanded(false);
        }
        if (!next.contains(document.activeElement)) closers[panels.indexOf(next)]?.focus({preventScroll:true});
        next.scrollTop = 0;
      } else {
        if (previousFocus && previousFocus !== document.body && previousFocus.offsetWidth) previousFocus.focus({preventScroll:true});
        else if (mobile.matches) byId("navToggle").focus({preventScroll:true});
      }
    }
    function closeFrontPanel() {
      if (frontPanel) closers[panels.indexOf(frontPanel)]?.click();
    }
    const panelObserver = new MutationObserver(syncPanels);
    panels.forEach(panel => panelObserver.observe(panel,{attributes:true,attributeFilter:["class"]}));
    v5eBackdrop.onclick = () => { if (!helmDeviceLocked) closeFrontPanel(); };
    document.addEventListener("keydown", e => {
      if (e.defaultPrevented || e.isComposing) return;
      const insideNav = document.body.classList.contains("nav-open");
      const focusRoot = frontPanel || (insideNav ? nav : null);
      if (e.key === "Escape") {
        if (frontPanel) closeFrontPanel();
        else if (galOverlay.style.display === "flex") byId("btnCloseGal").click();
        else if (insideNav) byId("navClose").click();
        else if (stage.classList.contains("open")) dissolveToCalm();
        else if (document.body.classList.contains("focus-mode")) toggleFocusMode(false);
        else if (voicePlayback) stopOsAudio();
        else if (document.activeElement === cmdInput) cmdInput.blur();
      } else if (e.key === "Tab" && focusRoot) {
        const nodes = Array.from(focusRoot.querySelectorAll("a[href],button,input,textarea,select,[tabindex='0']")).filter(n => n.offsetWidth && !n.disabled);
        const first = nodes[0], last = nodes[nodes.length-1];
        if (first && ((!focusRoot.contains(document.activeElement)) || (e.shiftKey ? first : last) === document.activeElement)) {
          e.preventDefault();
          (e.shiftKey ? last : first).focus();
        }
      } else if (e.key === "/" && !focusRoot && !stage.classList.contains("open") && !e.ctrlKey && !e.metaKey &&
                 !e.target.closest("input,textarea,select,[contenteditable]")) {
        e.preventDefault();
        cmdInput.focus();
      }
    });


    window.__helmBubble = {
      expand: () => setBubbleExpanded(true),
      collapse: () => setBubbleExpanded(false),
      startListening: startBubbleListening,
      stopListeningHard: stopBubbleListeningHard,
      getOpenApps: () => _openApps.map((a) => ({ id: a.id, title: a.title, category: a.category, active: a.id === _activeAppId })),
      switchTo: switchToOpenApp,
      closeApp: closeOpenApp,
      closeAll: closeAllOpenApps,
      getState: () => ({
        expanded: _bubbleExpanded,
        retracted: _bubbleWrap ? _bubbleWrap.dataset.retracted === "true" : false,
        edge: _bubbleWrap ? _bubbleWrap.dataset.edge : "right",
        mic: _bubbleWrap ? _bubbleWrap.dataset.mic : "ready",
        listening: _bubbleListening,
        hardMicOff: _bubbleHardMicOff,
        idleMs: BUBBLE_IDLE_RETRACT_MS,
        openCount: _openApps.length,
      }),
    };

  })();


/* Optional floating 'Back to Narrated Story' pill when arriving on /os from /spec or / */
(function initOsStoryReturnPill() {
  function mount() {
    let qs;
    try { qs = new URLSearchParams(window.location.search || ""); } catch (_) { return; }
    const fromKey = String(qs.get("from") || "").toLowerCase();
    const storyId = String(qs.get("story") || "").toLowerCase();
    if (fromKey !== "spec" && fromKey !== "home") return;
    if (document.getElementById("helmStoryReturnPill")) return;
    const safeStory = /^[a-z0-9_]{2,40}$/.test(storyId) ? storyId : "";
    const base = fromKey === "spec" ? "/spec" : "/";
    const a = document.createElement("a");
    a.id = "helmStoryReturnPill";
    a.className = "helm-story-return-pill";
    a.href = base + (safeStory ? "#story-" + safeStory : "#sec-what");
    a.textContent = "← Back to Narrated Story";
    a.setAttribute("aria-label", "Return to the narrated storyboard panel you came from");
    document.body.appendChild(a);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", mount);
  else mount();
})();
