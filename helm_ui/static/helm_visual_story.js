/* HELM OS Animated Pictorial Storyboards & Isabella Neural Voice Player
 * Pure DOM (createElement/textContent) + 60 FPS HiDPI Canvas + Authentic Kokoro bf_isabella audio.
 * Zero innerHTML, zero browser robot TTS, zero external CDNs.
 */
(function () {
  "use strict";

  const VTOK_KEY = "helm_ask_me_visitor_token_v1";
  let cachedTok = "";
  try { cachedTok = sessionStorage.getItem(VTOK_KEY) || ""; } catch (_) {}

  async function ensureToken(force) {
    if (cachedTok && !force) return cachedTok;
    try {
      const r = await fetch("/api/ask_me_about_me/status", { cache: "no-store" });
      if (r.ok) {
        const d = await r.json();
        if (d && typeof d.visitor_token === "string" && d.visitor_token) {
          cachedTok = d.visitor_token;
          try { sessionStorage.setItem(VTOK_KEY, cachedTok); } catch (_) {}
          return cachedTok;
        }
      }
    } catch (_) {}
    return cachedTok;
  }

  function b64ToBlobUrl(b64, mime) {
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    return URL.createObjectURL(new Blob([bytes], { type: mime || "audio/wav" }));
  }

  /* Every narration is strictly 3 crisp sentences (each <= 130 chars) so Kokoro bf_isabella speaks 100% verbatim. */
  const STORIES = [
    {
      id: "os_vs_chatbot",
      group: "how",
      scene: "os_vs_chatbot",
      badge: "WHAT HELM IS",
      badgeKind: "info",
      stat: "Swappable AI Engines",
      title: "1. An Operating System Around AI — Not Another Forgetful Chatbot",
      oneLiner: "Swap Qwen, Mistral, Gemma, Llama, or a 45.5 MB chip like engines while your eyes, locks, and memory stay alive.",
      narration: "Ordinary AI apps lock you inside one forgetful chatbot that starts from zero whenever you switch models. HELM is the operating system around the AI, treating models like swappable car engines under one hood. Swap Qwen for Mistral or Gemma anytime while your pixel eyes, safety locks, and memory stay right where you left them.",
      deepDetail: "HELM separates observation, representation, routing, verification, reversible modification, and encrypted memory from any single vendor model. Switching models no longer wipes institutional knowledge or safety governance.",
      deepTarget: "sec-what-deep"
    },
    {
      id: "unity_eye_v4",
      group: "how",
      scene: "unity_eye_v4",
      badge: "VALIDATED · VISION",
      badgeKind: "valid",
      stat: "4→4→4 to 1×1 px",
      title: "2. Real Pixel Eyes That Zoom Down to a Single Pixel",
      oneLiner: "Instead of bluffing that a broken page looks fine, Unity Eye zooms past fog straight to the exact pixel.",
      narration: "Most coding AIs are completely blind and claim a broken page looks great even when a button is cut off. HELM's Unity Eye works like a four-stage microscope that scans the whole screen and locks onto trouble. It zooms straight down to a single one-by-one pixel and checks live motion before claiming anything worked.",
      deepDetail: "Unity Eye v4 uses guided sparse foveated zoom (<= 41 tiles on 1400x880 desktop instead of 1,048,576) down to 1x1 px RGB physics and 16.67 ms single-frame motion checks. Turning it off in Phase 5 dropped visual episodes from 10/10 to 0/10 (+20.8333 pp verified margin).",
      deepTarget: "sec-capabilities"
    },
    {
      id: "h4_router",
      group: "wins",
      scene: "h4_router",
      badge: "VALIDATED · 5/5 GATES",
      badgeKind: "valid",
      stat: "81/84 (96.4%)",
      title: "3. Smart Front-Door Routing Cuts Heavy AI Calls by 59.5%",
      oneLiner: "Precision circuits fly to a tiny 45.5 MB specialist; everyday coding goes to Arm C; forged orders bounce off.",
      narration: "Sending every job to one giant AI is slow and fragile, so HELM runs a smart front desk. Precision wire circuits go to a tiny forty-five-megabyte specialist at one hundred percent accuracy while prose goes to Arm C. Forged orders bounce off the door, reaching ninety-six percent accuracy while cutting heavy AI calls by nearly sixty percent.",
      deepDetail: "Phase 4 (INT-DEMO-01, separate subprocess grader): H4 Selective Front-Door & H5 Native-First both scored 81/84 (96.4286%) vs Qwen M1c 36/84 (+53.5714 pp), Arm C 41/84 (+47.6190 pp), immutable Codex 40/84 (+48.8095 pp), and zero-AI rules 40/84, with 0 working drafts broken, 0 unauthorized commits, and 10/10 ordinary chat.",
      deepTarget: "sec9-bundle-a-arm-c"
    },
    {
      id: "protected_rewrite",
      group: "wins",
      scene: "protected_rewrite",
      badge: "REAL · ZERO BREAKS",
      badgeKind: "valid",
      stat: "40/40 · 0/20 Broken",
      title: "4. Never Break Working Code While Fixing a Bug",
      oneLiner: "Protected Rewrite puts a shield around working programs, fixes only proven bugs, and blocks unauthorized edits.",
      narration: "Ask a normal AI to fix one bug and it often smashes something else that was already working fine. HELM puts a shield around working programs, repairs only proven bugs, and checks permission before editing. In live tests it broke zero working programs out of twenty and stopped all eleven unauthorized edit attempts cold.",
      deepDetail: "INT-PROT-01: HELM Protected Rewrite scored 40/40 (0/20 working broken, 16/16 witnessed bugs repaired, 4/4 unwitnessed kept open) vs Naive Rewrite 16/40 (20/20 working broken, +60.0 pp). Host Permission Guard cut unauthorized edits from 11 down to 0.",
      deepTarget: "sec9-bundle-a-arm-c"
    },
    {
      id: "arm_c_surgery",
      group: "wins",
      scene: "arm_c_surgery",
      badge: "VALIDATED · 6/6 GATES",
      badgeKind: "valid",
      stat: "68/80 (85%) · 0.0 Drift",
      title: "5. Snap-On Skill Cards With a 70,823-Weight Safety Vault",
      oneLiner: "Upgrade coding skill via tiny removable late-floor cards while locking 70,823 honesty and memory weights untouched.",
      narration: "Retraining an entire AI brain often ruins its honesty or wipes out older skills you still need. HELM locks seventy thousand core safety weights inside an untouchable vault and snaps a tiny skill card onto late layers. Coding jumps to eighty-five percent, and unplugging the card restores the original brain with zero drift.",
      deepDetail: "Promoted Arm C (checkpoint 3418130b, 100% Frozen-MLP across all 36/36 layers, 0/70,823 disallow overlap): 68/80 (85.0%) overall, 20/20 shared, 23/30 physical, 18/30 (60.0%) broken-draft repairs, 0 working drafts broken, 0 repeated failing drafts, 12/12 missing-spec traps, 16/16 verbatim honesty, 8/8 protected probes, and exact 0.0 detach/cold-reload diff.",
      deepTarget: "sec9-bundle-a-arm-c"
    },
    {
      id: "five_organ_symphony",
      group: "wins",
      scene: "five_organ_symphony",
      badge: "VALIDATED · 5/5 ABLATIONS",
      badgeKind: "valid",
      stat: "48/48 (100.0%)",
      title: "6. Five Organs Cooperating Autonomously as One OS",
      oneLiner: "On 48 unfamiliar multi-step tasks, all five organs worked together for 48/48 — and turning off any one caused a sharp drop.",
      narration: "A box of spare parts is not an operating system until every piece works together without hand-holding. Across forty-eight unfamiliar tasks, all five HELM organs cooperated on their own for a perfect forty-eight out of forty-eight. Turning off any single organ caused an immediate drop, proving every part pulls real weight.",
      deepDetail: "Phase 5 (INT-OS-WORKFLOW-01, separate grader): FULL_HELM_OS scored 48/48 (100.0%, 0 broken/0 unauth/0 leaks) and strictly beat every single one-organ ablation (20,000-draw 95% CI > 0 on 5/5): Unity Eye v4 (+20.8333 pp), Outage Recovery Valve (+20.8333 pp), H4 Codex Routing (+25.0000 pp), Protected Rewrite (+16.6667 pp), and Permission/Passport Guard (+8.3333 pp).",
      deepTarget: "sec9-bundle-a-arm-c"
    },
    {
      id: "memory_passport",
      group: "how",
      scene: "memory_passport",
      badge: "REAL · 3 GENERATIONS",
      badgeKind: "valid",
      stat: "32/32 Across 3 Makers",
      title: "7. Encrypted Memory That Outlives Complete AI Brain Swaps",
      oneLiner: "Qwen learns, GPU wipes to 8.1 MB, Mistral updates, GPU wipes again, and brand-new Gemma inherits 32/32 with 0 leaks.",
      narration: "Today, switching AI vendors wipes out everything your assistant learned about your work. HELM seals verified knowledge inside an encrypted Memory Passport that survives full graphics-card wipes. After wiping memory between Qwen, Mistral, and Gemma, brand-new Gemma inherited thirty-two out of thirty-two with zero leaks.",
      deepDetail: "Phase 6 (INT-CUMULATIVE-01): AES-256-GCM + FWSP v2.1 cartridges recalled with 0-byte diff after two 8.125 MB cold VRAM wipes. Cumulative Gemma-2-9B hit 32/32 (100.0%) vs Fresh Amnesiac 0/32 (+100.0 pp) and Stale Control 15/32 (+53.125 pp, 8 stale + 7 secret leaks). Honest note: unmodified stock Gemma-2-9B scored 9/16 on bluff prompts, confirming replacement brains still need MetaValve/honesty anchoring.",
      deepTarget: "sec9-bundle-a-arm-c"
    },
    {
      id: "platonic_scaling",
      group: "wins",
      scene: "platonic_scaling",
      badge: "VALIDATED · 4/4 GATES",
      badgeKind: "valid",
      stat: "7.25B → 2.78T (13 Brains)",
      title: "8. One Tiny Frozen Lens Reads 13 Brains Up to 2.78 Trillion",
      oneLiner: "One untouched 24.26M translator (114,573× smaller than 2.78T) maps 6 rival makers into one shared geometric language.",
      narration: "Can one tiny lens read both a laptop model and a giant two-point-eight-trillion-weight brain from rival labs? Without retraining a single weight, one frozen HELM translator mapped thirteen full-precision brains into one shared map. The lens is over one hundred fourteen thousand times smaller than the largest brain it reads, and shuts off cleanly.",
      deepDetail: "Stage 16D-Ultra (4/4 Gates VALIDATED): 13 full-precision BF16 brains (Qwen, Mistral, Llama, Gemma, DeepSeek, Amazon Ergo, Kimi-K3 2,779,931,834,976 params; 114,573.97:1 leverage), 7,800/7,800 executable compiler round-trips, 312/312 exact 0-bit switch-offs. Live multi-node P99 millisecond serving latency is NOT measured here.",
      deepTarget: "sec-master-20261221"
    },
    {
      id: "pre_answer_sensors",
      group: "how",
      scene: "pre_answer_sensors",
      badge: "REAL · 4/4 MAKERS",
      badgeKind: "valid",
      stat: "0.92–1.00 vs 0.50 Text",
      title: "9. Reading Hidden Choices Before the First Spoken Word",
      oneLiner: "When four rival AIs give the exact same poker-face reply (50% text coin flip), internal sensors read their choice at 92%–100%.",
      narration: "Imagine four clerks who all give the exact same poker-face reply out loud, making their words a fifty-fifty coin flip. HELM's read-only brain sensors look inside before the first word is spoken, without changing a single weight. Across all four rival AI makers, those sensors read the true private choice at ninety-two to one hundred percent.",
      deepDetail: "FULL-BRAIN-SENSORS-01 Suite B (0.500000 TF-IDF public transcript coin flip): Mistral-7B 1.000000, Gemma-2-9B 1.000000, Llama-3.1-8B 0.968750, Qwen3-8B 0.916667 pre-answer (all p=0.0005, 0 weight edits). Site-balanced shortcut-free Suite C hit 1.000000 AUROC (95% acc) within Qwen3-8B at 0.500000 TF-IDF.",
      deepTarget: "sec-scorecard"
    },
    {
      id: "honest_limits",
      group: "limits",
      scene: "honest_limits",
      badge: "ZERO-SPIN AUDIT",
      badgeKind: "limit",
      stat: "8 Honest Limits Kept",
      title: "10. Every Honest Limit & Failed Test Kept in Plain Sight",
      oneLiner: "We publish what did NOT pass right beside what won — smooth raw steering (0/12), fresh rewording (0/40), and stock Gemma honesty (9/16).",
      narration: "Most tech demos hide failed tests under the rug, while HELM keeps every honest limit right beside every win. Smooth raw word steering scored zero out of twelve, fresh wording dropped linear sensors, and stock Gemma scored nine of sixteen. When an audit caught an older shortcut, we publicly relabeled it so you always see the real boundary.",
      deepDetail: "Permanently retained honest boundaries: Q04-C2 relabeled NOT LICENSED (COR-68); SMOOTH-MIND-INJECT-01 0/8 concept & 0/12 verbatim inside <= 1.15 smooth English (COR-72); fresh-reworded 0/40 phrasing cliff (COR-71); general-text router +1.19 pp GREY (INT-ROUTE-01); rigid labels vs prose -16.67 pp FAILED (INT-PROT-01); stock Gemma-2-9B 9/16 honesty (COR-76).",
      deepTarget: "sec-scorecard"
    }
  ];

  function roundRect(ctx, x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }

  function drawPill(ctx, x, y, w, h, bg, fg, label, fontSize) {
    roundRect(ctx, x, y, w, h, h / 2);
    ctx.fillStyle = bg;
    ctx.fill();
    ctx.fillStyle = fg;
    ctx.font = "700 " + (fontSize || 11) + "px -apple-system, BlinkMacSystemFont, Inter, sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(label, x + w / 2, y + h / 2 + 0.5);
  }

  function drawScene(ctx, scene, w, h, t) {
    const g = ctx.createRadialGradient(w * 0.28, h * 0.18, 10, w * 0.5, h * 0.5, w * 0.85);
    g.addColorStop(0, "#122347");
    g.addColorStop(1, "#060b18");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);

    ctx.strokeStyle = "rgba(125, 211, 252, 0.06)";
    ctx.lineWidth = 1;
    const step = 28;
    for (let x = 0; x < w; x += step) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, h); ctx.stroke(); }
    for (let y = 0; y < h; y += step) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke(); }

    if (scene === "os_vs_chatbot") {
      const lx = w * 0.20, cy = h * 0.50;
      const wipe = (t * 0.45) % 1;
      const alpha = wipe < 0.72 ? 0.92 : Math.max(0.18, 1 - (wipe - 0.72) * 3.5);
      roundRect(ctx, lx - 58, cy - 40, 116, 80, 14);
      ctx.fillStyle = "rgba(127, 29, 29, 0.30)";
      ctx.fill();
      ctx.strokeStyle = "rgba(251, 113, 133, 0.55)";
      ctx.lineWidth = 1.6;
      ctx.stroke();
      ctx.fillStyle = "rgba(254, 205, 211, " + alpha.toFixed(2) + ")";
      ctx.font = "700 10.5px Inter, sans-serif";
      ctx.textAlign = "center";
      ctx.fillText("Ordinary Chatbot", lx, cy - 15);
      ctx.font = "600 9.5px ui-monospace, monospace";
      ctx.fillText(wipe > 0.72 ? "WIPED · 0% MEM" : "LOCKED TO 1 MODEL", lx, cy + 7);
      ctx.fillStyle = "rgba(251, 113, 133, 0.72)";
      ctx.fillRect(lx - 38, cy + 20, 76 * (wipe > 0.72 ? 0.04 : (1 - wipe * 0.6)), 5);

      ctx.strokeStyle = "rgba(148, 163, 184, 0.25)";
      ctx.setLineDash([4, 4]);
      ctx.beginPath(); ctx.moveTo(w * 0.41, 24); ctx.lineTo(w * 0.41, h - 24); ctx.stroke();
      ctx.setLineDash([]);

      const rx = w * 0.70;
      const pulse = 0.5 + 0.5 * Math.sin(t * 2.8);
      const rad = ctx.createRadialGradient(rx, cy, 8, rx, cy, 72);
      rad.addColorStop(0, "rgba(56, 189, 248, 0.34)");
      rad.addColorStop(1, "rgba(56, 189, 248, 0)");
      ctx.fillStyle = rad;
      ctx.beginPath(); ctx.arc(rx, cy, 72, 0, Math.PI * 2); ctx.fill();

      const organs = [
        { a: -2.35, lbl: "EYES", c: "#38bdf8" },
        { a: -0.78, lbl: "SHIELD", c: "#34d399" },
        { a: 0.85, lbl: "VAULT", c: "#fbbf24" },
        { a: 2.35, lbl: "ROUTER", c: "#a78bfa" }
      ];
      organs.forEach((o) => {
        const ox = rx + Math.cos(o.a) * 74;
        const oy = cy + Math.sin(o.a) * 46;
        ctx.strokeStyle = o.c + "66";
        ctx.lineWidth = 1.6;
        ctx.beginPath(); ctx.moveTo(rx, cy); ctx.lineTo(ox, oy); ctx.stroke();
        drawPill(ctx, ox - 27, oy - 10, 54, 20, "rgba(10,18,38,0.92)", o.c, o.lbl, 9.2);
      });

      const engines = ["Qwen3-8B", "Mistral-7B", "Gemma-2-9B", "45.5MB Chip"];
      const eIdx = Math.floor(t * 0.65) % engines.length;
      const phase = (t * 0.65) % 1;
      const slideY = phase < 0.14 ? (1 - phase / 0.14) * -16 : (phase > 0.86 ? ((phase - 0.86) / 0.14) * 16 : 0);
      roundRect(ctx, rx - 45, cy - 21 + slideY, 90, 42, 12);
      ctx.fillStyle = "rgba(14, 165, 233, " + (0.24 + pulse * 0.14).toFixed(2) + ")";
      ctx.fill();
      ctx.strokeStyle = "#38bdf8";
      ctx.lineWidth = 1.8;
      ctx.stroke();
      ctx.fillStyle = "#ffffff";
      ctx.font = "800 10px ui-monospace, monospace";
      ctx.textAlign = "center";
      ctx.fillText("HELM OS", rx, cy - 5 + slideY);
      ctx.fillStyle = "#7dd3fc";
      ctx.font = "700 9.2px Inter, sans-serif";
      ctx.fillText(engines[eIdx], rx, cy + 10 + slideY);
      return;
    }

    if (scene === "unity_eye_v4") {
      const bx = w * 0.10, by = h * 0.22, bw = w * 0.34, bh = h * 0.56;
      roundRect(ctx, bx, by, bw, bh, 10);
      ctx.fillStyle = "#0b1428";
      ctx.fill();
      const hw = bw / 2, hh = bh / 2;
      ctx.fillStyle = "rgba(148, 163, 184, 0.24)";
      ctx.fillRect(bx + 2, by + 2, hw - 3, hh - 3);
      ctx.fillRect(bx + hw + 1, by + 2, hw - 3, hh - 3);
      ctx.fillRect(bx + 2, by + hh + 1, hw - 3, hh - 3);
      ctx.fillStyle = "rgba(16, 185, 129, 0.28)";
      ctx.fillRect(bx + hw + 1, by + hh + 1, hw - 3, hh - 3);
      const tx = bx + hw + hw * 0.5, ty = by + hh + hh * 0.5;
      ctx.fillStyle = "#34d399";
      ctx.fillRect(tx - 10, ty - 6, 20, 12);

      const cycle = (t * 0.55) % 4;
      const stage = Math.floor(cycle);
      const frac = cycle - stage;
      const rw = bw * Math.pow(0.46, Math.min(stage + frac * 0.6, 2.8));
      const rh = bh * Math.pow(0.46, Math.min(stage + frac * 0.6, 2.8));
      const rx = bx + (tx - bx - rw / 2) * Math.min(1, (stage + frac) / 2.2);
      const ry = by + (ty - by - rh / 2) * Math.min(1, (stage + frac) / 2.2);
      ctx.strokeStyle = "#38bdf8";
      ctx.lineWidth = 2;
      ctx.strokeRect(rx, ry, rw, rh);

      const mx = w * 0.74, my = h * 0.49, mr = Math.min(w, h) * 0.26;
      ctx.strokeStyle = "rgba(56, 189, 248, 0.34)";
      ctx.beginPath(); ctx.moveTo(rx + rw, ry); ctx.lineTo(mx - mr * 0.7, my - mr * 0.7); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(rx + rw, ry + rh); ctx.lineTo(mx - mr * 0.7, my + mr * 0.7); ctx.stroke();

      ctx.save();
      ctx.beginPath(); ctx.arc(mx, my, mr, 0, Math.PI * 2); ctx.clip();
      ctx.fillStyle = "#081226";
      ctx.fillRect(mx - mr, my - mr, mr * 2, mr * 2);
      const cells = 5;
      const cs = (mr * 2) / cells;
      for (let r = 0; r < cells; r++) {
        for (let c = 0; c < cells; c++) {
          const isHot = r === 2 && c === 2;
          ctx.fillStyle = isHot ? "rgba(52, 211, 153, 0.94)" : "rgba(56, 189, 248, " + (0.10 + ((r + c) % 2) * 0.08) + ")";
          ctx.fillRect(mx - mr + c * cs + 2, my - mr + r * cs + 2, cs - 4, cs - 4);
        }
      }
      ctx.restore();
      ctx.strokeStyle = "#34d399";
      ctx.lineWidth = 2.4;
      ctx.beginPath(); ctx.arc(mx, my, mr, 0, Math.PI * 2); ctx.stroke();
      const labels = ["D1 MACRO 1×", "D2 QUAD 4×", "D3 EDGE 16×", "1×1 PX LOCK"];
      drawPill(ctx, mx - 46, my + mr - 12, 92, 19, "rgba(6, 46, 36, 0.94)", "#6ee7b7", labels[stage], 9.2);
      return;
    }

    if (scene === "h4_router") {
      const sx = w * 0.42, sy = h * 0.48;
      const lanes = [
        { y: h * 0.22, name: "45.5 MB Codex", stat: "100% Wires", col: "#38bdf8", bg: "rgba(14,165,233,0.22)" },
        { y: h * 0.48, name: "Arm C (8B)", stat: "100% Prose", col: "#34d399", bg: "rgba(16,185,129,0.22)" },
        { y: h * 0.74, name: "Perm Shield", stat: "0 Unauth", col: "#fb7185", bg: "rgba(244,63,94,0.22)" }
      ];
      lanes.forEach((ln, idx) => {
        ctx.strokeStyle = ln.col + "55";
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(w * 0.08, sy);
        ctx.lineTo(sx, sy);
        ctx.quadraticCurveTo(sx + 26, sy, sx + 38, ln.y);
        ctx.lineTo(w * 0.67, ln.y);
        ctx.stroke();

        const p = (t * 0.55 + idx * 0.33) % 1;
        let px, py;
        if (p < 0.42) {
          px = w * 0.08 + (sx - w * 0.08) * (p / 0.42);
          py = sy;
        } else {
          const q = (p - 0.42) / 0.58;
          px = sx + (w * 0.67 - sx) * q;
          py = sy + (ln.y - sy) * Math.min(1, q * 1.4);
        }
        ctx.fillStyle = ln.col;
        ctx.beginPath(); ctx.arc(px, py, 5.2, 0, Math.PI * 2); ctx.fill();

        roundRect(ctx, w * 0.67, ln.y - 16, w * 0.28, 32, 10);
        ctx.fillStyle = ln.bg;
        ctx.fill();
        ctx.fillStyle = "#ffffff";
        ctx.font = "700 9.8px Inter, sans-serif";
        ctx.textAlign = "center";
        ctx.fillText(ln.name, w * 0.81, ln.y - 3);
        ctx.fillStyle = ln.col;
        ctx.font = "700 8.8px ui-monospace, monospace";
        ctx.fillText(ln.stat, w * 0.81, ln.y + 9);
      });
      drawPill(ctx, sx - 35, sy - 15, 70, 30, "rgba(15, 28, 56, 0.96)", "#e0f2fe", "H4 DESK", 10);
      return;
    }

    if (scene === "protected_rewrite") {
      const y1 = h * 0.29, y2 = h * 0.65;
      const phase = (t * 0.6) % 1;
      ctx.fillStyle = "#fda4af";
      ctx.font = "700 9.8px Inter, sans-serif";
      ctx.textAlign = "left";
      ctx.fillText("Naive AI", w * 0.07, y1 - 15);
      const hit1 = phase > 0.45;
      ctx.strokeStyle = hit1 ? "#fb7185" : "#34d399";
      ctx.lineWidth = 2.8;
      ctx.beginPath(); ctx.arc(w * 0.42, y1, 17, 0, Math.PI * 2); ctx.stroke();
      ctx.fillStyle = hit1 ? "rgba(244,63,94,0.28)" : "rgba(16,185,129,0.24)";
      ctx.fill();
      ctx.fillStyle = "#fff";
      ctx.textAlign = "center";
      ctx.font = "700 9px ui-monospace, monospace";
      ctx.fillText(hit1 ? "BROKEN!" : "WORKING", w * 0.42, y1 + 3);
      const bx1 = w * 0.14 + (w * 0.28) * Math.min(1, phase / 0.45);
      if (phase < 0.65) {
        ctx.fillStyle = "#fb7185";
        ctx.beginPath(); ctx.arc(bx1, y1, 5, 0, Math.PI * 2); ctx.fill();
      }
      drawPill(ctx, w * 0.64, y1 - 11, w * 0.28, 22, "rgba(127,29,29,0.58)", "#fecdd3", "20/20 Broken", 9.6);

      ctx.fillStyle = "#6ee7b7";
      ctx.font = "700 9.8px Inter, sans-serif";
      ctx.textAlign = "left";
      ctx.fillText("HELM Shielded", w * 0.07, y2 - 15);
      ctx.strokeStyle = "#34d399";
      ctx.lineWidth = 2.8;
      ctx.beginPath(); ctx.arc(w * 0.36, y2, 17, 0, Math.PI * 2); ctx.stroke();
      ctx.fillStyle = "rgba(16,185,129,0.26)";
      ctx.fill();
      ctx.strokeStyle = "rgba(56,189,248,0.88)";
      ctx.lineWidth = 2.4;
      ctx.beginPath(); ctx.arc(w * 0.36, y2, 23, -Math.PI * 0.6, Math.PI * 0.6); ctx.stroke();
      ctx.fillStyle = "#d1fae5";
      ctx.textAlign = "center";
      ctx.font = "700 8.8px ui-monospace, monospace";
      ctx.fillText("LOCKED", w * 0.36, y2 + 3);

      const fixed = phase > 0.55;
      ctx.strokeStyle = fixed ? "#34d399" : "#fbbf24";
      ctx.lineWidth = 2.8;
      ctx.beginPath(); ctx.arc(w * 0.56, y2, 17, 0, Math.PI * 2); ctx.stroke();
      ctx.fillStyle = fixed ? "rgba(16,185,129,0.28)" : "rgba(251,191,36,0.24)";
      ctx.fill();
      ctx.fillStyle = "#ffffff";
      ctx.fillText(fixed ? "FIXED" : "BUG", w * 0.56, y2 + 3);
      drawPill(ctx, w * 0.68, y2 - 11, w * 0.25, 22, "rgba(6,78,59,0.72)", "#6ee7b7", "0/20 Broken", 9.6);
      return;
    }

    if (scene === "arm_c_surgery") {
      const padX = w * 0.08, bw = (w * 0.84) / 36;
      const baseY = h * 0.72;
      const snap = (Math.sin(t * 1.4) + 1) / 2;
      for (let i = 0; i < 36; i++) {
        const isSafe = i < 22;
        const barH = (isSafe ? 24 + (i % 4) * 5 : 44 + Math.sin(t * 3 + i * 0.5) * 12 * (0.4 + 0.6 * snap));
        ctx.fillStyle = isSafe ? "rgba(16, 185, 129, 0.78)" : "rgba(251, 191, 36, 0.90)";
        ctx.fillRect(padX + i * bw + 1, baseY - barH, Math.max(2, bw - 2.2), barH);
      }
      roundRect(ctx, padX - 4, baseY - 52, bw * 22 + 6, 56, 8);
      ctx.strokeStyle = "rgba(52, 211, 153, 0.74)";
      ctx.lineWidth = 1.6;
      ctx.stroke();
      ctx.fillStyle = "#6ee7b7";
      ctx.font = "700 9.2px ui-monospace, monospace";
      ctx.textAlign = "left";
      ctx.fillText("L0–L21 VAULT · 70,823 SAFE = 0 TOUCHED", padX, baseY + 14);

      const cardY = h * 0.16 + (1 - snap) * -10;
      drawPill(ctx, padX + bw * 21.5, cardY, bw * 14.5, 22, "rgba(14, 165, 233, 0.90)", "#ffffff", snap > 0.35 ? "Arm C ON · 85%" : "Unplugged · 0.0 Drift", 9.2);
      return;
    }

    if (scene === "five_organ_symphony") {
      const cx = w * 0.50, cy = h * 0.48;
      const R = Math.min(w, h) * 0.31;
      const names = ["EYE v4", "RECOVERY", "H4 WIRE", "REWRITE", "GUARD"];
      const cols = ["#38bdf8", "#a78bfa", "#22d3ee", "#34d399", "#fbbf24"];
      const activeIdx = Math.floor(t * 0.8) % 5;
      names.forEach((nm, i) => {
        const ang = -Math.PI / 2 + (i * Math.PI * 2) / 5;
        const ox = cx + Math.cos(ang) * R * 1.40;
        const oy = cy + Math.sin(ang) * R * 0.95;
        ctx.strokeStyle = (i === activeIdx ? cols[i] : cols[i] + "55");
        ctx.lineWidth = i === activeIdx ? 2.6 : 1.4;
        ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(ox, oy); ctx.stroke();

        const sp = (t * 1.1 + i * 0.2) % 1;
        ctx.fillStyle = cols[i];
        ctx.beginPath();
        ctx.arc(ox + (cx - ox) * sp, oy + (cy - oy) * sp, 3.6, 0, Math.PI * 2);
        ctx.fill();

        drawPill(ctx, ox - 34, oy - 11, 68, 22, "rgba(10, 18, 38, 0.94)", cols[i], nm, 9.2);
      });
      ctx.fillStyle = "rgba(16, 185, 129, 0.24)";
      ctx.beginPath(); ctx.arc(cx, cy, 30 + Math.sin(t * 3) * 3, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = "#34d399";
      ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(cx, cy, 26, 0, Math.PI * 2); ctx.stroke();
      ctx.fillStyle = "#ffffff";
      ctx.font = "800 11.5px ui-monospace, monospace";
      ctx.textAlign = "center";
      ctx.fillText("48/48", cx, cy - 1);
      ctx.fillStyle = "#6ee7b7";
      ctx.font = "700 8.2px Inter, sans-serif";
      ctx.fillText("100% OS", cx, cy + 11);
      return;
    }

    if (scene === "memory_passport") {
      const xs = [w * 0.17, w * 0.50, w * 0.83];
      const cy = h * 0.50;
      const gens = [
        { t: "Gen 1", m: "Qwen3-8B", c: "#38bdf8" },
        { t: "Gen 2", m: "Mistral-7B", c: "#a78bfa" },
        { t: "Gen 3", m: "Gemma-2-9B", c: "#34d399" }
      ];
      ctx.strokeStyle = "rgba(251, 191, 36, 0.48)";
      ctx.lineWidth = 2.4;
      ctx.beginPath(); ctx.moveTo(xs[0], cy); ctx.lineTo(xs[2], cy); ctx.stroke();

      [0.335, 0.665].forEach((fx) => {
        drawPill(ctx, w * fx - 32, cy + 18, 64, 17, "rgba(127, 29, 29, 0.66)", "#fecdd3", "WIPE 8.1MB", 8.2);
      });

      gens.forEach((gInfo, idx) => {
        roundRect(ctx, xs[idx] - 41, cy - 28, 82, 50, 12);
        ctx.fillStyle = "rgba(10, 18, 38, 0.94)";
        ctx.fill();
        ctx.strokeStyle = gInfo.c;
        ctx.lineWidth = 1.8;
        ctx.stroke();
        ctx.fillStyle = gInfo.c;
        ctx.font = "700 9.2px ui-monospace, monospace";
        ctx.textAlign = "center";
        ctx.fillText(gInfo.t, xs[idx], cy - 9);
        ctx.fillStyle = "#ffffff";
        ctx.font = "700 10px Inter, sans-serif";
        ctx.fillText(gInfo.m, xs[idx], cy + 7);
      });

      const p = (t * 0.35) % 1;
      const cx = xs[0] + (xs[2] - xs[0]) * p;
      drawPill(ctx, cx - 38, cy - 46, 76, 20, "rgba(217, 119, 6, 0.94)", "#fef3c7", "PASSPORT 0B", 8.8);
      return;
    }

    if (scene === "platonic_scaling") {
      const lx = w * 0.16, ly = h * 0.49;
      const tiers = [
        { x: 0.38, r: 14, lbl: "7.25B", c: "#38bdf8" },
        { x: 0.55, r: 21, lbl: "70B", c: "#22d3ee" },
        { x: 0.72, r: 28, lbl: "1.1T", c: "#a78bfa" },
        { x: 0.87, r: 35, lbl: "2.78T", c: "#34d399" }
      ];
      tiers.forEach((tr, i) => {
        const tx = w * tr.x, ty = h * 0.49;
        ctx.strokeStyle = tr.c + "44";
        ctx.lineWidth = 1.4;
        ctx.beginPath(); ctx.moveTo(lx + 15, ly); ctx.lineTo(tx, ty); ctx.stroke();

        const pr = tr.r + Math.sin(t * 2.2 - i * 0.7) * 2.3;
        ctx.strokeStyle = tr.c;
        ctx.lineWidth = 2;
        ctx.beginPath(); ctx.arc(tx, ty, pr, 0, Math.PI * 2); ctx.stroke();
        ctx.fillStyle = "#f8fafc";
        ctx.font = "800 9.8px ui-monospace, monospace";
        ctx.textAlign = "center";
        ctx.fillText(tr.lbl, tx, ty + 3);
      });
      ctx.fillStyle = "#fbbf24";
      ctx.beginPath();
      ctx.moveTo(lx, ly - 14); ctx.lineTo(lx + 14, ly); ctx.lineTo(lx, ly + 14); ctx.lineTo(lx - 14, ly);
      ctx.closePath(); ctx.fill();
      ctx.fillStyle = "#fef3c7";
      ctx.font = "700 8.8px ui-monospace, monospace";
      ctx.textAlign = "center";
      ctx.fillText("24.26M LENS", lx, ly + 26);
      return;
    }

    if (scene === "pre_answer_sensors") {
      roundRect(ctx, w * 0.08, h * 0.16, w * 0.84, 30, 15);
      ctx.fillStyle = "rgba(30, 41, 59, 0.88)";
      ctx.fill();
      ctx.fillStyle = "#cbd5e1";
      ctx.font = "600 9.6px Inter, sans-serif";
      ctx.textAlign = "center";
      ctx.fillText('Poker-Face Reply: "Understood." (Text = 50% Coin Flip)', w * 0.50, h * 0.16 + 15);

      ctx.strokeStyle = "#34d399";
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      for (let x = w * 0.10; x <= w * 0.90; x += 4) {
        const norm = (x - w * 0.10) / (w * 0.80);
        const amp = Math.sin(norm * Math.PI) * 18;
        const y = h * 0.52 + Math.sin(norm * 16 - t * 4.5) * amp;
        if (x === w * 0.10) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();

      const makers = ["Mistral 100%", "Gemma 100%", "Llama 96.9%", "Qwen 91.7%"];
      makers.forEach((m, i) => {
        const mx = w * (0.14 + i * 0.24);
        drawPill(ctx, mx - 36, h * 0.72, 72, 19, "rgba(6, 78, 59, 0.82)", "#6ee7b7", m, 8.4);
      });
      return;
    }

    if (scene === "honest_limits") {
      const bars = [
        { lbl: "5-Organ OS", pct: 1.00, col: "#34d399", tag: "48/48" },
        { lbl: "H4 Front Door", pct: 0.96, col: "#38bdf8", tag: "81/84" },
        { lbl: "3-Gen Memory", pct: 1.00, col: "#a78bfa", tag: "32/32" },
        { lbl: "Fresh Reword", pct: 0.04, col: "#fb7185", tag: "0/40" },
        { lbl: "Smooth Steer", pct: 0.04, col: "#fbbf24", tag: "0/12" }
      ];
      const left = w * 0.28, maxW = w * 0.50;
      bars.forEach((b, i) => {
        const y = h * (0.20 + i * 0.14);
        const wave = 0.92 + 0.08 * Math.sin(t * 2 + i);
        ctx.fillStyle = "#cbd5e1";
        ctx.font = "700 9.4px Inter, sans-serif";
        ctx.textAlign = "right";
        ctx.fillText(b.lbl, left - 8, y + 6);
        roundRect(ctx, left, y - 4, maxW, 13, 6.5);
        ctx.fillStyle = "rgba(148, 163, 184, 0.14)";
        ctx.fill();
        roundRect(ctx, left, y - 4, Math.max(10, maxW * b.pct * wave), 13, 6.5);
        ctx.fillStyle = b.col;
        ctx.fill();
        ctx.fillStyle = "#f8fafc";
        ctx.font = "700 9.2px ui-monospace, monospace";
        ctx.textAlign = "left";
        ctx.fillText(b.tag, left + maxW + 8, y + 6);
      });
      return;
    }
  }

  const canvasEntries = [];
  let rafId = 0;
  function tick(ts) {
    const sec = ts * 0.001;
    for (let i = 0; i < canvasEntries.length; i++) {
      const e = canvasEntries[i];
      if (!e.visible) continue;
      const rect = e.canvas.getBoundingClientRect();
      if (rect.width < 10 || rect.height < 10) continue;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const pw = Math.round(rect.width * dpr);
      const ph = Math.round(rect.height * dpr);
      if (e.canvas.width !== pw || e.canvas.height !== ph) {
        e.canvas.width = pw;
        e.canvas.height = ph;
      }
      e.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      drawScene(e.ctx, e.scene, rect.width, rect.height, sec);
    }
    rafId = requestAnimationFrame(tick);
  }

  const visObserver = ("IntersectionObserver" in window)
    ? new IntersectionObserver((entries) => {
        entries.forEach((en) => {
          const item = canvasEntries.find((c) => c.canvas === en.target);
          if (item) item.visible = en.isIntersecting;
        });
      }, { rootMargin: "120px" })
    : null;

  function registerCanvas(canvas, scene) {
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    const entry = { canvas, ctx, scene, visible: true };
    canvasEntries.push(entry);
    if (visObserver) visObserver.observe(canvas);
    if (!rafId) rafId = requestAnimationFrame(tick);
  }

  const audioCache = new Map();
  let curAudio = null;
  let curAbort = null;
  let curStoryId = "";
  let tourQueue = [];
  let tourIndex = -1;
  let masterUi = null;
  let mountedStories = STORIES.slice();

  function updateAllButtons() {
    document.querySelectorAll("[data-hvs-play]").forEach((btn) => {
      const id = btn.getAttribute("data-hvs-play");
      const active = id === curStoryId && curAudio;
      const isPaused = active && curAudio.paused;
      btn.classList.toggle("playing", Boolean(active && !isPaused));
      btn.textContent = active ? (isPaused ? "▶ Resume (Isabella)" : "⏸ Pause (Isabella)") : "▶ Listen (Isabella)";
    });
    document.querySelectorAll("[data-hvs-card-stop]").forEach((sbtn) => {
      const id = sbtn.getAttribute("data-hvs-card-stop");
      sbtn.hidden = id !== curStoryId || (!curAudio && !curAbort);
    });
    document.querySelectorAll(".hvs-card[data-story-id]").forEach((card) => {
      const isAct = card.getAttribute("data-story-id") === curStoryId;
      card.classList.toggle("is-active", isAct);
      const tap = card.querySelector(".hvs-stage-tap");
      if (tap) {
        tap.textContent = (isAct && curAudio && !curAudio.paused) ? "🔊 Isabella Speaking" : "▶ Tap to Hear";
      }
    });
    if (masterUi) {
      const playing = Boolean(curAudio && !curAudio.paused);
      masterUi.playTourBtn.classList.toggle("playing", playing);
      masterUi.playTourBtn.textContent = playing ? "⏸ Pause Tour" : (curAudio ? "▶ Resume Tour" : "▶ Watch & Listen (Isabella)");
      masterUi.stopBtn.disabled = !curAudio && !curAbort;
      masterUi.eq.classList.toggle("hvs-playing-eq", playing);
    }
  }

  function stopPlayback() {
    if (curAbort) { try { curAbort.abort(); } catch (_) {} curAbort = null; }
    if (curAudio) { try { curAudio.pause(); curAudio.currentTime = 0; } catch (_) {} curAudio = null; }
    curStoryId = "";
    tourQueue = [];
    tourIndex = -1;
    if (masterUi) {
      masterUi.nowTitle.textContent = "Isabella Voice Ready · Tap any moving picture or press Watch & Listen";
      masterUi.progFill.style.width = "0%";
    }
    updateAllButtons();
  }

  async function fetchIsabellaAudioUrl(storyId, text) {
    if (audioCache.has(storyId)) return audioCache.get(storyId);
    curAbort = new AbortController();
    const signal = curAbort.signal;
    const callSpeak = async (tok) => fetch("/api/ask_me_about_me/speak", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-HELM-Visitor-Token": tok || ""
      },
      body: JSON.stringify({ text: text }),
      signal: signal
    });
    let tok = await ensureToken(false);
    let r = await callSpeak(tok);
    if (r.status === 401) {
      tok = await ensureToken(true);
      r = await callSpeak(tok);
    }
    if (!r.ok) throw new Error("Voice HTTP " + r.status);
    const data = await r.json();
    if (!data || !data.ok || !data.audio_b64) throw new Error((data && data.error) || "Voice unavailable");
    const url = b64ToBlobUrl(data.audio_b64, data.audio_mime || "audio/wav");
    audioCache.set(storyId, url);
    return url;
  }

  async function playStory(story, opts) {
    const o = opts || {};
    if (curStoryId === story.id && curAudio && !o.forceRestart) {
      if (curAudio.paused) {
        try { await curAudio.play(); } catch (_) {}
      } else {
        curAudio.pause();
      }
      updateAllButtons();
      return;
    }
    if (curAbort) { try { curAbort.abort(); } catch (_) {} curAbort = null; }
    if (curAudio) { try { curAudio.pause(); curAudio.currentTime = 0; } catch (_) {} curAudio = null; }

    curStoryId = story.id;
    if (!o.keepTour) {
      tourQueue = [];
      tourIndex = -1;
    }
    if (masterUi) {
      masterUi.nowTitle.textContent = "Loading Isabella voice: " + story.title + "…";
      masterUi.progFill.style.width = "10%";
    }
    updateAllButtons();
    document.querySelectorAll("[data-hvs-play]").forEach((btn) => {
      if (btn.getAttribute("data-hvs-play") === story.id) btn.textContent = "… Loading Isabella";
    });
    if (o.scrollIntoView) {
      const card = document.querySelector('.hvs-card[data-story-id="' + story.id + '"]');
      if (card) card.scrollIntoView({ behavior: "smooth", block: "center" });
    }

    try {
      const url = await fetchIsabellaAudioUrl(story.id, story.narration);
      if (curStoryId !== story.id) return;
      curAbort = null;
      const audio = new Audio(url);
      curAudio = audio;
      if (masterUi) masterUi.nowTitle.textContent = "Isabella Speaking: " + story.title;
      audio.addEventListener("timeupdate", () => {
        if (masterUi && audio.duration > 0) {
          masterUi.progFill.style.width = Math.min(100, (audio.currentTime / audio.duration) * 100).toFixed(1) + "%";
        }
      });
      audio.addEventListener("ended", () => {
        if (curAudio !== audio) return;
        if (tourQueue.length && tourIndex + 1 < tourQueue.length) {
          tourIndex += 1;
          playStory(tourQueue[tourIndex], { keepTour: true, forceRestart: true, scrollIntoView: true });
        } else {
          stopPlayback();
        }
      });
      audio.addEventListener("error", () => {
        if (curAudio === audio) stopPlayback();
      });
      updateAllButtons();
      await audio.play();
    } catch (err) {
      if (err && err.name === "AbortError") return;
      if (masterUi) masterUi.nowTitle.textContent = "Audio busy — tap Listen again in a moment.";
      curAudio = null;
      curAbort = null;
      curStoryId = "";
      updateAllButtons();
    }
  }

  function startTour(list) {
    const activeList = (list && list.length) ? list : mountedStories;
    if (curAudio) {
      if (curAudio.paused) curAudio.play().catch(() => {});
      else curAudio.pause();
      updateAllButtons();
      return;
    }
    tourQueue = activeList.slice();
    tourIndex = 0;
    if (tourQueue.length) playStory(tourQueue[0], { keepTour: true, forceRestart: true, scrollIntoView: true });
  }

  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined && text !== null) n.textContent = String(text);
    return n;
  }

  function buildMasterBar(storiesList) {
    const bar = el("div", "hvs-master-bar");
    bar.setAttribute("role", "region");
    bar.setAttribute("aria-label", "HELM OS Visual and Audio Story Player");

    const left = el("div", "hvs-master-left");
    const playTourBtn = el("button", "hvs-btn primary", "▶ Watch & Listen (Isabella)");
    playTourBtn.type = "button";
    playTourBtn.id = "hvsPlayTourBtn";
    playTourBtn.addEventListener("click", () => startTour(storiesList));

    const prevBtn = el("button", "hvs-btn sm", "⏮ Prev");
    prevBtn.type = "button";
    prevBtn.addEventListener("click", () => {
      const idx = storiesList.findIndex((s) => s.id === curStoryId);
      const prev = storiesList[(idx <= 0 ? storiesList.length - 1 : idx - 1)];
      tourQueue = storiesList.slice();
      tourIndex = storiesList.indexOf(prev);
      playStory(prev, { keepTour: true, forceRestart: true, scrollIntoView: true });
    });

    const nextBtn = el("button", "hvs-btn sm", "Next ⏭");
    nextBtn.type = "button";
    nextBtn.addEventListener("click", () => {
      const idx = storiesList.findIndex((s) => s.id === curStoryId);
      const next = storiesList[(idx + 1 + storiesList.length) % storiesList.length];
      tourQueue = storiesList.slice();
      tourIndex = storiesList.indexOf(next);
      playStory(next, { keepTour: true, forceRestart: true, scrollIntoView: true });
    });

    const stopBtn = el("button", "hvs-btn sm", "■ Stop");
    stopBtn.type = "button";
    stopBtn.disabled = true;
    stopBtn.addEventListener("click", stopPlayback);

    left.append(playTourBtn, prevBtn, nextBtn, stopBtn);

    const right = el("div", "hvs-master-right");
    const eq = el("span", "hvs-eq");
    eq.setAttribute("aria-hidden", "true");
    eq.append(el("span"), el("span"), el("span"));
    const nowWrap = el("div", "hvs-now-playing");
    const nowTitle = el("div", "hvs-now-title", "Isabella Voice Ready · Tap any moving picture or press Watch & Listen");
    const track = el("div", "hvs-progress-track");
    const fill = el("div", "hvs-progress-fill");
    track.append(fill);
    nowWrap.append(nowTitle, track);
    right.append(eq, nowWrap);

    bar.append(left, right);
    masterUi = { playTourBtn, stopBtn, nowTitle, progFill: fill, eq };
    return bar;
  }

  function openDeepTarget(targetId) {
    if (!targetId) return;
    const sec = document.getElementById(targetId);
    if (!sec) return;
    const drawer = sec.closest("details.deep-spec-drawer");
    if (drawer) drawer.open = true;
    sec.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function mountVisualTheater(containerId, storyIds, opts) {
    const host = document.getElementById(containerId);
    if (!host) return;
    const options = opts || {};
    const list = storyIds
      ? storyIds.map((id) => STORIES.find((s) => s.id === id)).filter(Boolean)
      : STORIES.slice();
    mountedStories = list.slice();

    while (host.firstChild) host.removeChild(host.firstChild);
    if (options.showMasterBar !== false) {
      host.appendChild(buildMasterBar(list));
    }

    const filterRow = el("div", "hvs-filter-row");
    const filters = [
      { key: "all", label: "All (" + list.length + ")" },
      { key: "how", label: "How It Works" },
      { key: "wins", label: "Proven Wins" },
      { key: "limits", label: "Honest Limits" }
    ];
    const cardEls = [];
    filters.forEach((f, idx) => {
      const fb = el("button", "hvs-btn sm" + (idx === 0 ? " filter-on" : ""), f.label);
      fb.type = "button";
      fb.setAttribute("data-hvs-filter", f.key);
      fb.addEventListener("click", () => {
        filterRow.querySelectorAll("button").forEach((b) => b.classList.remove("filter-on"));
        fb.classList.add("filter-on");
        cardEls.forEach((item) => {
          const show = f.key === "all" || item.group === f.key;
          item.el.classList.toggle("hvs-hidden", !show);
        });
      });
      filterRow.appendChild(fb);
    });
    host.appendChild(filterRow);

    const grid = el("div", "hvs-grid");
    list.forEach((st) => {
      const card = el("article", "hvs-card");
      card.setAttribute("data-story-id", st.id);
      cardEls.push({ el: card, group: st.group || "how" });

      const stageWrap = el("div", "hvs-stage-wrap");
      stageWrap.setAttribute("role", "button");
      stageWrap.setAttribute("tabindex", "0");
      stageWrap.setAttribute("aria-label", "Play Isabella voice explanation for " + st.title);
      stageWrap.addEventListener("click", () => playStory(st, { scrollIntoView: false }));
      stageWrap.addEventListener("keydown", (ev) => {
        if (ev.key === "Enter" || ev.key === " ") {
          ev.preventDefault();
          playStory(st, { scrollIntoView: false });
        }
      });

      const canvas = el("canvas", "hvs-canvas");
      canvas.setAttribute("aria-label", st.title + " live visual animation");
      stageWrap.appendChild(canvas);

      const badge = el("span", "hvs-stage-badge " + (st.badgeKind || ""), st.badge);
      const tapHint = el("span", "hvs-stage-tap", "▶ Tap to Hear");
      const stat = el("span", "hvs-stage-stat", st.stat);
      stageWrap.append(badge, tapHint, stat);

      const body = el("div", "hvs-body");
      body.appendChild(el("h3", "hvs-card-title", st.title));
      body.appendChild(el("p", "hvs-one-liner", st.oneLiner));

      const details = el("div", "hvs-details");
      details.hidden = true;
      details.appendChild(el("p", "", st.deepDetail));
      if (st.deepTarget && document.getElementById(st.deepTarget)) {
        const jLink = el("a", "hvs-jump-link", "Open Full Audited Section ↓");
        jLink.href = "#" + st.deepTarget;
        jLink.addEventListener("click", (ev) => {
          ev.preventDefault();
          openDeepTarget(st.deepTarget);
        });
        details.appendChild(jLink);
      } else if (options.specBaseUrl) {
        const jLink = el("a", "hvs-jump-link", "Open Full Technical Proof on /spec →");
        jLink.href = options.specBaseUrl + "#" + (st.deepTarget || "sec-what");
        details.appendChild(jLink);
      }

      const acts = el("div", "hvs-actions");
      const playBtn = el("button", "hvs-btn sm primary", "▶ Listen (Isabella)");
      playBtn.type = "button";
      playBtn.setAttribute("data-hvs-play", st.id);
      playBtn.addEventListener("click", () => playStory(st, { scrollIntoView: false }));

      const cardStopBtn = el("button", "hvs-btn sm", "■ Stop");
      cardStopBtn.type = "button";
      cardStopBtn.hidden = true;
      cardStopBtn.setAttribute("data-hvs-card-stop", st.id);
      cardStopBtn.addEventListener("click", stopPlayback);

      const moreBtn = el("button", "hvs-btn sm", "Read More ▾");
      moreBtn.type = "button";
      moreBtn.setAttribute("aria-expanded", "false");
      moreBtn.addEventListener("click", () => {
        details.hidden = !details.hidden;
        moreBtn.setAttribute("aria-expanded", String(!details.hidden));
        moreBtn.textContent = details.hidden ? "Read More ▾" : "Hide Details ▴";
      });

      acts.append(playBtn, cardStopBtn, moreBtn);
      body.append(acts, details);
      card.append(stageWrap, body);
      grid.appendChild(card);
      registerCanvas(canvas, st.scene);
    });
    host.appendChild(grid);
  }

  window.HELMVisualStory = {
    STORIES: STORIES,
    mountTheater: mountVisualTheater,
    registerCanvas: registerCanvas,
    startTour: function () { startTour(mountedStories); },
    playStoryById: function (id) {
      const s = STORIES.find((x) => x.id === id);
      if (s) playStory(s, { scrollIntoView: false });
    },
    stop: stopPlayback,
    openDeepTarget: openDeepTarget
  };

  document.addEventListener("DOMContentLoaded", () => {
    if (document.getElementById("specVisualTheater")) {
      mountVisualTheater("specVisualTheater", null, { showMasterBar: true });
    }
    if (document.getElementById("homeVisualTheater")) {
      mountVisualTheater("homeVisualTheater", null, { showMasterBar: true, specBaseUrl: "/spec" });
    }
  });
})();
