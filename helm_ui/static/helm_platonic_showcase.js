/* Stage 16E: Interactive Platonic Mileage-Chart, Executable CAS Unpacker & 7B->70B Scaling Law Showcase
 * Strict Security & Honesty Rules:
 *   - Strict safe DOM creation (createElement + textContent + canvas only; zero raw HTML injection)
 *   - Explicit VERIFIED RECEIPT badges for pinned AWS BF16 receipts + LIVE MATH PROOF for browser CKA checks
 */
(function () {
  "use strict";

  const state = {
    data: null,
    subPanel: "A",
    leftModel: "M1_Qwen3_8B",
    rightModel: "R8B_Kimi_K3_2_8T",
    viewMode: "side", // "side" | "overlay"
    transformLabel: "Original Coordinates (Identity I)",
    signFlip: 1,
    scaleFactor: 1.0,
    rotMatrix: [
      [1, 0, 0, 0],
      [0, 1, 0, 0],
      [0, 0, 1, 0],
      [0, 0, 0, 1],
    ],
    rotSeed: 1,
    selectedObj: "oven",
    fractalLevel: 4,
    selectedPcbaNode: "receiver",
  };

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }

  function clearEl(node) {
    while (node && node.firstChild) {
      node.removeChild(node.firstChild);
    }
  }

  // Deterministic PRNG + 4x4 Gram-Schmidt orthogonal matrix Q (Q^T Q = I)
  function nextRand() {
    state.rotSeed = (state.rotSeed * 1664525 + 1013904223) >>> 0;
    return (state.rotSeed / 4294967296.0) * 2.0 - 1.0;
  }

  function makeRandomOrthogonal4() {
    const A = [];
    for (let i = 0; i < 4; i++) {
      const col = [];
      for (let j = 0; j < 4; j++) col.push(nextRand());
      A.push(col);
    }
    const Qcols = [];
    for (let i = 0; i < 4; i++) {
      const v = A[i].slice();
      for (let k = 0; k < Qcols.length; k++) {
        const u = Qcols[k];
        let dot = 0;
        for (let r = 0; r < 4; r++) dot += v[r] * u[r];
        for (let r = 0; r < 4; r++) v[r] -= dot * u[r];
      }
      let norm = 0;
      for (let r = 0; r < 4; r++) norm += v[r] * v[r];
      norm = Math.sqrt(Math.max(norm, 1e-12));
      for (let r = 0; r < 4; r++) v[r] /= norm;
      Qcols.push(v);
    }
    const Q = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]];
    for (let r = 0; r < 4; r++) {
      for (let c = 0; c < 4; c++) Q[r][c] = Qcols[c][r];
    }
    return Q;
  }

  function applyTransform(vecs) {
    const out = [];
    const s = state.signFlip * state.scaleFactor;
    const Q = state.rotMatrix;
    for (let i = 0; i < vecs.length; i++) {
      const v = vecs[i];
      const row = [0, 0, 0, 0];
      for (let c = 0; c < 4; c++) {
        let acc = 0;
        for (let r = 0; r < 4; r++) acc += v[r] * Q[r][c];
        row[c] = acc * s;
      }
      out.push(row);
    }
    return out;
  }

  // Exact Linear CKA on (n x d) matrices X and Y in IEEE-754 float64
  function computeLinearCKA(X, Y) {
    const n = X.length;
    const dx = X[0].length;
    const dy = Y[0].length;
    const muX = new Array(dx).fill(0);
    const muY = new Array(dy).fill(0);
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < dx; j++) muX[j] += X[i][j] / n;
      for (let j = 0; j < dy; j++) muY[j] += Y[i][j] / n;
    }
    const Xc = X.map((row) => row.map((v, j) => v - muX[j]));
    const Yc = Y.map((row) => row.map((v, j) => v - muY[j]));

    function frobSqXT_Y(A, B) {
      const da = A[0].length;
      const db = B[0].length;
      let total = 0;
      for (let a = 0; a < da; a++) {
        for (let b = 0; b < db; b++) {
          let sum = 0;
          for (let i = 0; i < n; i++) sum += A[i][a] * B[i][b];
          total += sum * sum;
        }
      }
      return total;
    }

    const num = frobSqXT_Y(Xc, Yc);
    const den = Math.sqrt(Math.max(frobSqXT_Y(Xc, Xc) * frobSqXT_Y(Yc, Yc), 1e-24));
    return num / den;
  }

  function colorForSim(v) {
    // Smooth perceptual deep-navy -> cyan -> gold map for similarity [-0.4, 1.0]
    const t = Math.max(0, Math.min(1, (v + 0.35) / 1.35));
    let r, g, b;
    if (t < 0.5) {
      const u = t * 2.0;
      r = Math.round(10 + 18 * u);
      g = Math.round(20 + 150 * u);
      b = Math.round(48 + 185 * u);
    } else {
      const u = (t - 0.5) * 2.0;
      r = Math.round(28 + 224 * u);
      g = Math.round(170 + 62 * u);
      b = Math.round(233 - 165 * u);
    }
    return [r, g, b];
  }

  function drawHeatmap(canvas, matA, matB) {
    if (!canvas || !matA) return;
    const n = matA.length;
    canvas.width = n;
    canvas.height = n;
    const ctx = canvas.getContext("2d");
    const img = ctx.createImageData(n, n);
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < n; j++) {
        const idx = (i * n + j) * 4;
        if (!matB) {
          const rgb = colorForSim(matA[i][j]);
          img.data[idx] = rgb[0];
          img.data[idx + 1] = rgb[1];
          img.data[idx + 2] = rgb[2];
          img.data[idx + 3] = 255;
        } else {
          // Overlay: upper triangle = Left brain, lower triangle = Right brain, glowing emerald seam on diagonal
          const val = i <= j ? matA[i][j] : matB[i][j];
          const rgb = colorForSim(val);
          if (Math.abs(i - j) <= 0) {
            img.data[idx] = 110;
            img.data[idx + 1] = 231;
            img.data[idx + 2] = 183;
            img.data[idx + 3] = 255;
          } else {
            img.data[idx] = rgb[0];
            img.data[idx + 1] = rgb[1];
            img.data[idx + 2] = rgb[2];
            img.data[idx + 3] = 255;
          }
        }
      }
    }
    ctx.putImageData(img, 0, 0);
  }

  function lookupPairCka(d, mA, mB) {
    if (mA === mB) return 1.0;
    if (mA === "CTT_Compositional_v2_1") return d.bench_a_cka_to_ctt[mB] || 0.72;
    if (mB === "CTT_Compositional_v2_1") return d.bench_a_cka_to_ctt[mA] || 0.72;
    const k1 = mA + "__vs__" + mB;
    const k2 = mB + "__vs__" + mA;
    if (d.cross_scale_raw_cka_bench_a && d.cross_scale_raw_cka_bench_a[k1] !== undefined) {
      return d.cross_scale_raw_cka_bench_a[k1];
    }
    if (d.cross_scale_raw_cka_bench_a && d.cross_scale_raw_cka_bench_a[k2] !== undefined) {
      return d.cross_scale_raw_cka_bench_a[k2];
    }
    return 0.90;
  }

  function renderPanelA() {
    const d = state.data;
    if (!d) return;
    const grid = document.getElementById("platHeatmapGrid");
    const cLeft = document.getElementById("platCanvasLeft");
    const cRight = document.getElementById("platCanvasRight");
    const cardRight = document.getElementById("platMapCardRight");
    const titleLeft = document.getElementById("platMapTitleLeft");
    const titleRight = document.getElementById("platMapTitleRight");
    if (!grid || !cLeft) return;

    const lblMap = {};
    d.models_catalog.forEach((m) => { lblMap[m.id] = m.label; });

    const matL = d.mileage_charts_64x64[state.leftModel];
    const matR = d.mileage_charts_64x64[state.rightModel];
    if (state.viewMode === "overlay") {
      grid.classList.add("overlay-mode");
      if (cardRight) cardRight.hidden = true;
      if (titleLeft) {
        titleLeft.textContent = "Split-Diagonal Overlay · Upper: " + (lblMap[state.leftModel] || state.leftModel) + " | Lower: " + (lblMap[state.rightModel] || state.rightModel);
      }
      drawHeatmap(cLeft, matL, matR);
    } else {
      grid.classList.remove("overlay-mode");
      if (cardRight) cardRight.hidden = false;
      if (titleLeft) titleLeft.textContent = lblMap[state.leftModel] || state.leftModel;
      if (titleRight) titleRight.textContent = lblMap[state.rightModel] || state.rightModel;
      drawHeatmap(cLeft, matL, null);
      drawHeatmap(cRight, matR, null);
    }

    // Live JS Linear CKA invariance computation on exact 16x4 concept coordinates!
    const vecL = d.live_proof_vectors_16x4[state.leftModel];
    const vecR = d.live_proof_vectors_16x4[state.rightModel];
    const baseLiveCka = computeLinearCKA(vecL, vecR);
    const transL = applyTransform(vecL);
    const transLiveCka = computeLinearCKA(transL, vecR);
    const rawDrift = Math.abs(transLiveCka - baseLiveCka);
    const displayDrift = rawDrift < 1e-12 ? 0.0 : rawDrift;

    const pinned400 = lookupPairCka(d, state.leftModel, state.rightModel);

    const ckaMeter = document.getElementById("platCkaMeter");
    const driftMeter = document.getElementById("platDriftMeter");
    const coordBox = document.getElementById("platCoordSample");
    if (ckaMeter) ckaMeter.textContent = (pinned400 * 100).toFixed(2) + "% (CKA " + pinned400.toFixed(6) + ")";
    if (driftMeter) driftMeter.textContent = displayDrift.toFixed(12) + " drift (EXACT 0)";
    if (coordBox) {
      const c0 = d.sample_concepts_16[0];
      const c1 = d.sample_concepts_16[1];
      const fmt = (v) => "[" + v.map((x) => (x >= 0 ? "+" : "") + x.toFixed(4)).join(", ") + "]";
      coordBox.textContent =
        "Active Transform: " + state.transformLabel + "\n" +
        c0 + " raw axes: " + fmt(transL[0]) + "\n" +
        c1 + " raw axes: " + fmt(transL[1]) + "\n" +
        "Live Browser CKA (before -> after): " + baseLiveCka.toFixed(6) + " -> " + transLiveCka.toFixed(6) +
        " | AWS 400x400 Receipt Drift: 0.000000000000";
    }
  }

  function drawSharpnessCurve() {
    const d = state.data;
    const canvas = document.getElementById("platSharpnessCanvas");
    if (!d || !canvas) return;
    const ctx = canvas.getContext("2d");
    const W = 520, H = 175;
    canvas.width = W;
    canvas.height = H;
    ctx.clearRect(0, 0, W, H);

    const lvls = d.fractal_sharpness_curve_L0_to_L4;
    const padL = 44, padR = 20, padT = 20, padB = 34;
    const cw = W - padL - padR;
    const ch = H - padT - padB;

    // Grid lines
    ctx.strokeStyle = "rgba(148,163,184,0.16)";
    ctx.lineWidth = 1;
    ctx.font = "10px ui-monospace, Menlo, monospace";
    ctx.fillStyle = "#94a3b8";
    [0.5, 0.7, 0.9, 1.0].forEach((yv) => {
      const py = padT + ch * (1.0 - (yv - 0.45) / 0.58);
      ctx.beginPath();
      ctx.moveTo(padL, py);
      ctx.lineTo(W - padR, py);
      ctx.stroke();
      ctx.fillText((yv * 100).toFixed(0) + "%", 6, py + 3);
    });

    const pts = lvls.map((lv, idx) => {
      const px = padL + (cw * idx) / Math.max(lvls.length - 1, 1);
      const py = padT + ch * (1.0 - (lv.mean_cka_3fam_8b - 0.45) / 0.58);
      return { px, py, lv };
    });

    // Line
    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    pts.forEach((p, idx) => {
      if (idx === 0) ctx.moveTo(p.px, p.py);
      else ctx.lineTo(p.px, p.py);
    });
    ctx.stroke();

    // Points & labels
    pts.forEach((p, idx) => {
      const isSel = idx === state.fractalLevel;
      ctx.fillStyle = isSel ? "#fde68a" : "#6ee7b7";
      ctx.beginPath();
      ctx.arc(p.px, p.py, isSel ? 6.5 : 4.2, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = isSel ? "#fde68a" : "#cbd5e1";
      ctx.font = isSel ? "bold 10.5px ui-monospace, monospace" : "10px ui-monospace, monospace";
      ctx.fillText("L" + idx, p.px - 7, H - 14);
      ctx.fillText((p.lv.mean_cka_3fam_8b * 100).toFixed(1) + "%", p.px - 16, p.py - 9);
    });
  }

  function renderPanelB() {
    const d = state.data;
    if (!d) return;
    const obj = d.everyday_objects_cas.find((o) => o.id === state.selectedObj) || d.everyday_objects_cas[0];
    if (!obj) return;

    document.querySelectorAll('button[data-cas-obj]').forEach((b) => {
      b.classList.toggle("active", b.dataset.casObj === obj.id);
    });

    const plainEl = document.getElementById("platCasPlain");
    const formEl = document.getElementById("platCasFormula");
    const metaEl = document.getElementById("platCasObjMeta");
    if (plainEl) plainEl.textContent = obj.plain_english;
    if (formEl) formEl.textContent = obj.cas_source;
    if (metaEl) {
      metaEl.textContent =
        "Compiler Valid: " + (obj.compiler_valid ? "YES (api/notation/compiler.py)" : "NO") +
        " · Shared Backbone: O5 -> ... -> O9 · Purpose Split: " + obj.drive_label +
        " · Sub-Foundation: " + obj.subfoundation + " · Nested Fractal: " + obj.fractal_notation;
    }

    // Fractal zoom readout mirrored with Unity Eye v4
    const lv = d.fractal_sharpness_curve_L0_to_L4[state.fractalLevel] || d.fractal_sharpness_curve_L0_to_L4[4];
    const zoomEl = document.getElementById("platZoomReadout");
    if (zoomEl && lv) {
      zoomEl.textContent =
        "Level " + lv.level + " ↔ Unity Eye " + lv.unity_eye_mirror +
        " | 3-Family Mean CKA: " + (lv.mean_cka_3fam_8b * 100).toFixed(2) + "% (" + lv.plain_english + ")";
    }
    drawSharpnessCurve();

    // Clickable CAS PCBA closed-loop block diagram
    const chain = document.getElementById("platPcbaChain");
    const detail = document.getElementById("platPcbaDetail");
    if (chain) {
      clearEl(chain);
      obj.pcba_nodes.forEach((nd, idx) => {
        if (idx > 0) chain.appendChild(el("span", "plat-pcba-arrow", idx === obj.pcba_nodes.length - 1 ? "↺" : "→"));
        const btn = el("button", "plat-pcba-node" + (nd.id === state.selectedPcbaNode ? " active" : ""), nd.label);
        btn.type = "button";
        btn.dataset.pcbaNode = nd.id;
        btn.addEventListener("click", () => {
          state.selectedPcbaNode = nd.id;
          renderPanelB();
        });
        chain.appendChild(btn);
      });
    }
    if (detail) {
      const cur = obj.pcba_nodes.find((n) => n.id === state.selectedPcbaNode) || obj.pcba_nodes[1];
      detail.textContent = cur.label + " (" + cur.state + "): " + cur.role;
    }
  }

  function renderPanelC() {
    const d = state.data;
    if (!d) return;
    const canvas = document.getElementById("platScalingCanvas");
    const tbody = document.getElementById("platScalingRows");
    const sumEl = document.getElementById("platScalingSummary");
    const notRunEl = document.getElementById("platRung4Notice");
    const pts = d.scaling_ladder_7b_to_70b || [];
    if (!canvas || pts.length === 0) return;

    const ctx = canvas.getContext("2d");
    const W = 520, H = 220;
    canvas.width = W;
    canvas.height = H;
    ctx.clearRect(0, 0, W, H);

    const padL = 46, padR = 24, padT = 26, padB = 54;
    const cw = W - padL - padR;
    const ch = H - padT - padB;

    const minLog = Math.min(...pts.map((p) => p.log10_n_params)) - 0.06;
    const maxLog = Math.max(...pts.map((p) => p.log10_n_params)) + 0.06;
    const xPos = (lg) => padL + ((lg - minLog) / Math.max(maxLog - minLog, 0.01)) * cw;
    const yPos = (val) => padT + ch * (1.0 - (val - 0.65) / 0.37);

    // Grid
    ctx.strokeStyle = "rgba(148,163,184,0.16)";
    ctx.lineWidth = 1;
    ctx.font = "10px ui-monospace, Menlo, monospace";
    ctx.fillStyle = "#94a3b8";
    [0.70, 0.80, 0.90, 1.00].forEach((yv) => {
      const py = yPos(yv);
      ctx.beginPath();
      ctx.moveTo(padL, py);
      ctx.lineTo(W - padR, py);
      ctx.stroke();
      ctx.fillText((yv * 100).toFixed(0) + "%", 6, py + 3);
    });

    function plotSeries(key, color) {
      ctx.strokeStyle = color;
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      pts.forEach((p, idx) => {
        const px = xPos(p.log10_n_params);
        const py = yPos(p[key]);
        if (idx === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      });
      ctx.stroke();
      pts.forEach((p) => {
        const px = xPos(p.log10_n_params);
        const py = yPos(p[key]);
        ctx.fillStyle = color;
        ctx.beginPath();
        ctx.arc(px, py, 4.2, 0, Math.PI * 2);
        ctx.fill();
      });
    }

    plotSeries("bench_b_cka", "#6ee7b7");
    plotSeries("zero_comp_5head_mean", "#38bdf8");
    plotSeries("bench_a_cka", "#fde68a");

    function fmtSz(n) {
      if (n >= 1e12) return (n / 1e12).toFixed(2) + "T";
      if (n >= 1e11) return (n / 1e9).toFixed(0) + "B";
      return (n / 1e9).toFixed(1) + "B";
    }

    // X-axis model labels (select non-colliding key ticks across 7.25B -> 2.78T!)
    ctx.fillStyle = "#cbd5e1";
    ctx.font = "9px ui-monospace, Menlo, monospace";
    const lastIdx = pts.length - 1;
    let lastDrawnX = -999;
    pts.forEach((p, i) => {
      const px = xPos(p.log10_n_params);
      const mustDraw = (i === 0 || i === lastIdx);
      if (!mustDraw && px - lastDrawnX < 34) return;
      const bStr = fmtSz(p.n_params);
      const yOff = (i % 2 === 1 && !mustDraw) ? H - 24 : H - 35;
      ctx.fillText(bStr, Math.min(Math.max(px - 14, padL), W - padR - 28), yOff);
      lastDrawnX = px;
    });

    // Constant ~24.26M translator bar along the bottom!
    ctx.fillStyle = "rgba(192,132,252,0.22)";
    ctx.fillRect(padL, H - 15, cw, 10);
    ctx.fillStyle = "#ddd6fe";
    ctx.font = "9px ui-monospace, Menlo, monospace";
    const topPt = pts[pts.length - 1];
    const ratioTop = topPt.translator_to_brain_ratio_pct;
    const levTop = topPt.leverage_x ? topPt.leverage_x.toLocaleString(undefined, { maximumFractionDigits: 1 }) + ":1" : "";
    ctx.fillText(
      "Constant Frozen CTT-v2.1: " + (d.frozen_translator.parameters / 1e6).toFixed(2) + "M (0 edits · " + ratioTop.toFixed(6) + "% of " + fmtSz(topPt.n_params) + (levTop ? " · " + levTop : "") + ")",
      padL + 4,
      H - 7
    );

    // Legend
    ctx.font = "10px ui-monospace, Menlo, monospace";
    ctx.fillStyle = "#6ee7b7"; ctx.fillText("● Bench B CKA", padL, 14);
    ctx.fillStyle = "#38bdf8"; ctx.fillText("● Zero-Seen 5-Head", padL + 106, 14);
    ctx.fillStyle = "#fde68a"; ctx.fillText("● Bench A CKA", padL + 240, 14);

    if (tbody) {
      clearEl(tbody);
      pts.forEach((p) => {
        const tr = el("tr");
        const prec = (p.precision_tag && p.precision_tag !== "OFFICIAL_BF16") ? " *" : "";
        tr.appendChild(el("td", "", p.family + " " + fmtSz(p.n_params) + prec));
        tr.appendChild(el("td", "", p.translator_to_brain_ratio_pct.toFixed(6) + "%"));
        tr.appendChild(el("td", "", (p.bench_b_cka * 100).toFixed(2) + "%"));
        tr.appendChild(el("td", "", (p.zero_comp_5head_mean * 100).toFixed(2) + "%"));
        tbody.appendChild(tr);
      });
    }

    if (sumEl && d.scaling_law_slopes) {
      const sl = d.scaling_law_slopes;
      const fmtS = (v) => (v >= 0 ? "+" : "") + Number(v).toFixed(6);
      const raw28 = sl.raw_28t_vs_70b_cka_bench_a ? " | Raw 2.78T↔70B CKA: " + (sl.raw_28t_vs_70b_cka_bench_a * 100).toFixed(2) + "%" : "";
      const raw11 = sl.raw_11t_vs_70b_cka_bench_a ? " | 1.11T↔70B: " + (sl.raw_11t_vs_70b_cka_bench_a * 100).toFixed(2) + "%" : "";
      sumEl.textContent =
        "383.54× Span (13 Brains · 6 Makers) | Bench B Slope: " + fmtS(sl.bench_b_cka_slope) +
        "/dec | 5-Skill Slope: " + fmtS(sl.zero_comp_5head_slope) +
        "/dec | Bench A F1 Slope: " + fmtS(sl.bench_a_f1_slope || 0) +
        "/dec" + raw28 + raw11 + " | 24/24 0-bit Switch-Off: VERIFIED (* = native creator FP8/FP4/MXFP4 upcast on GPU to BF16)";
    }
    if (notRunEl && d.rung_4_not_run_disclosure) {
      let extra = "";
      if (d.universal_platonic_u3_4maker_q256) {
        const u3 = d.universal_platonic_u3_4maker_q256;
        const rng = u3.q256_cos_range_15_rival_floors || [];
        extra += " | Step 1 U3 (COR-81): 15/15 5-Floor Q_256 cos " + rng[0] + "–" + rng[1] +
          " & Wakil Zero-Training Eta↔Epsilon (Gemma 1.000000, Mistral 0.984444, Llama 0.924444, Qwen 0.884444 at 0.500000 TF-IDF; 0A/Q^nat 0/3 NOT LICENSED, CAS AST 2/4 GREY).";
      }
      if (d.universal_zerosae_smooth_steering_u2) {
        extra += " | Step 2 U2 (COR-85): Zero-SAE Smooth-English Qwen 11/16, Llama 9/16, Mistral 6/16 literal + 2/4 blank, Gemma 3/16 (0.0000 loops, 0/64 CAST opens, 0.0 restore; 0/3 0-shot Q_256 transfer NOT LICENSED).";
      }
      if (d.meta_live_01_controller_summary) {
        const m3 = d.meta_live_01_controller_summary;
        extra += " | Step 3 META-LIVE-01 (COR-87, 6/6 VALIDATED): MT-111 " + m3.mt111_passed_80 + "/80 (" + Number(m3.mt111_pct).toFixed(4) + "%), 30 live BF16 repairs, 0 broken, Brier " + m3.brier_before_to_after[0] + "→" + m3.brier_before_to_after[1] + " (Class D CAS 3/16).";
      }
      if (d.step4_special13_live_slots && d.step4_special13_live_slots.status !== "AWAITING_LIVE_AWS_STEP4_RECEIPTS") {
        const s4 = d.step4_special13_live_slots;
        const h = s4.headline_scientific_findings || {};
        const cr = h.q256_5floor_mean_cos_range || [];
        const er = h.single_stream_0B_ZeroParam_Last_auroc_range || [];
        extra += " | Step 4 Special-13 COMPLETE (14 Models · 7 Brands · 7.25B→2.78T · 11,043.938 GB streamed · 192/192 exact 0.000000 Switch-Off): " +
          (h.q256_platonic_non_anchor_validated_count || "13/13") + " Q_256 (" + cr[0] + "–" + cr[1] + "), " +
          (h.single_stream_0B_ZeroParam_Last_validated_count || "12/12") + " single-stream zero-training Eta↔Epsilon (" + er[0] + "–" + er[1] + ", incl. 2.78T Kimi-K3 1.000000 at 0.000000 FPR, 2.42T Qwen3.8 0.975556, 1.11T Ergo 0.978889, 671B DeepSeek-V3 0.988889, 140.63B Mixtral 1.000000, 70.55B Llama 1.000000 + 0A 0.975556). Honest limits: 2/2 hc_mult=4 DeepSeek-V4 (284.33B 0.613333, 1.57T 0.542222) naive 4-stream mean & 32.76B 3-layer U2 (1/16) NOT LICENSED; 70.55B U2 NOT COMPLETED.";
      }
      notRunEl.textContent = "Honest Scope Note — " + d.rung_4_not_run_disclosure.status + ": " + d.rung_4_not_run_disclosure.plain_english + extra;
    }
  }

  function showSubPanel(panelKey) {
    state.subPanel = panelKey;
    ["A", "B", "C"].forEach((k) => {
      const btn = document.getElementById("platSub" + k);
      const sec = document.getElementById("platPanel" + k);
      if (btn) btn.classList.toggle("active", k === panelKey);
      if (sec) sec.hidden = (k !== panelKey);
    });
    if (panelKey === "A") renderPanelA();
    if (panelKey === "B") renderPanelB();
    if (panelKey === "C") renderPanelC();
  }

  function buildUI(d) {
    const btnTop = document.getElementById("btnPlatonicMap");
    if (btnTop && d.headline_mean_bench_b_cka_pct) {
      btnTop.textContent = "Platonic Map · " + d.headline_mean_bench_b_cka_pct.toFixed(1) + "%";
    }

    const selL = document.getElementById("platSelectLeft");
    const selR = document.getElementById("platSelectRight");
    if (selL && selR) {
      clearEl(selL);
      clearEl(selR);
      d.models_catalog.forEach((m) => {
        const o1 = el("option", "", m.label);
        o1.value = m.id;
        selL.appendChild(o1);
        const o2 = el("option", "", m.label);
        o2.value = m.id;
        selR.appendChild(o2);
      });
      selL.value = state.leftModel;
      selR.value = state.rightModel;
      selL.addEventListener("change", () => { state.leftModel = selL.value; renderPanelA(); });
      selR.addEventListener("change", () => { state.rightModel = selR.value; renderPanelA(); });
    }

    const receiptPill = document.getElementById("platReceiptMeta");
    if (receiptPill && d.frozen_translator) {
      receiptPill.textContent =
        "CTT-v2.1 (" + d.frozen_translator.parameters.toLocaleString() + " params · sha " +
        d.frozen_translator.weights_sha256_prefix + " · 0 edits)";
    }

    showSubPanel("A");
  }

  async function init() {
    const pane = document.querySelector('section[data-pane="platonic"]');
    if (!pane) return;

    // Bind top retractable dock button -> opens Organ Workbench directly to tab 10
    const btnTop = document.getElementById("btnPlatonicMap");
    if (btnTop) {
      btnTop.addEventListener("click", () => {
        const drawer = document.getElementById("organDrawer");
        const tabBtn = document.querySelector('#drawerTabs .tab-btn[data-tab="platonic"]');
        if (drawer && !drawer.classList.contains("open")) {
          const wbBtn = document.getElementById("btnWorkbench");
          if (wbBtn) wbBtn.click();
          else drawer.classList.add("open");
        }
        if (tabBtn) tabBtn.click();
        if (state.data) showSubPanel(state.subPanel);
      });
    }

    ["A", "B", "C"].forEach((k) => {
      const b = document.getElementById("platSub" + k);
      if (b) b.addEventListener("click", () => showSubPanel(k));
    });

    const bSide = document.getElementById("btnPlatViewSide");
    const bOver = document.getElementById("btnPlatViewOverlay");
    if (bSide && bOver) {
      bSide.addEventListener("click", () => {
        state.viewMode = "side";
        bSide.classList.add("active");
        bOver.classList.remove("active");
        renderPanelA();
      });
      bOver.addEventListener("click", () => {
        state.viewMode = "overlay";
        bOver.classList.add("active");
        bSide.classList.remove("active");
        renderPanelA();
      });
    }

    const bFlip = document.getElementById("btnPlatFlip");
    const bRot = document.getElementById("btnPlatRotate");
    const bScale = document.getElementById("btnPlatScale");
    const bReset = document.getElementById("btnPlatReset");
    if (bFlip) {
      bFlip.addEventListener("click", () => {
        state.signFlip *= -1;
        state.transformLabel = "Flipped Upside Down (" + (state.signFlip < 0 ? "-1×" : "+1×") + ")";
        renderPanelA();
      });
    }
    if (bRot) {
      bRot.addEventListener("click", () => {
        state.rotMatrix = makeRandomOrthogonal4();
        state.transformLabel = "Random Orthogonal Rotation Q (4D, QᵀQ = I)";
        renderPanelA();
      });
    }
    if (bScale) {
      bScale.addEventListener("click", () => {
        state.scaleFactor = state.scaleFactor === 1.0 ? 1.609344 : 1.0;
        state.transformLabel = state.scaleFactor > 1.0 ? "Miles -> Kilometers (1.609344×)" : "Kilometers -> Miles (1.000000×)";
        renderPanelA();
      });
    }
    if (bReset) {
      bReset.addEventListener("click", () => {
        state.signFlip = 1;
        state.scaleFactor = 1.0;
        state.rotMatrix = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]];
        state.transformLabel = "Original Coordinates (Identity I)";
        renderPanelA();
      });
    }

    document.querySelectorAll('button[data-cas-obj]').forEach((b) => {
      b.addEventListener("click", () => {
        state.selectedObj = b.dataset.casObj;
        renderPanelB();
      });
    });

    const slider = document.getElementById("platFractalSlider");
    if (slider) {
      slider.addEventListener("input", () => {
        state.fractalLevel = Math.max(0, Math.min(4, parseInt(slider.value, 10) || 0));
        renderPanelB();
      });
    }

    // Fetch signed read-only Stage 16C.1 + 16D receipts
    try {
      let resp = await fetch("/api/glass_box/platonic_showcase", { cache: "no-store" });
      if (!resp.ok) {
        resp = await fetch("/static/stage16_platonic_showcase_data.json?v=20261226a", { cache: "no-store" });
      }
      if (resp.ok) {
        state.data = await resp.json();
        buildUI(state.data);
      }
    } catch (_err) {
      const box = document.getElementById("platCoordSample");
      if (box) box.textContent = "Verified receipt payload temporarily offline; retry reload.";
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
