// Runs only in the AWS browser check. No microphone capture or live synthesis.
// Intercept in the page so a deliberately late response can still arrive after abort.
module.exports = async function checkVoice(page) {
  const checks = await page.evaluate(async () => {
    const byId = id => document.getElementById(id);
    const state = () => window.__helmBubble.getState();
    const checks = [];
    const assert = (condition, name) => {
      if (!condition) throw new Error("Voice check failed: " + name);
      checks.push(name);
    };
    const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
    const wait = async (condition, name) => {
      for (let tries = 0; tries < 100 && !condition(); ++tries) await delay(20);
      assert(condition(), name);
    };
    const original = {
      fetch: window.fetch, sr: window.SpeechRecognition, webkit: window.webkitSpeechRecognition,
      play: HTMLMediaElement.prototype.play,
      src: Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype, "src"),
      voice: byId("osVoiceSel").value,
      toggle: byId("osSpeechToggle").dataset.enabled,
      savedVoice: localStorage.getItem("helm_os_voice"),
      savedSpeech: localStorage.getItem("helm_os_spoken_replies"),
    };
    const calls = [], turns = [], plays = [], recognizers = [];
    let hold = null, release, reply = "Voice check received.", mode = "ok";
    const click = id => byId(id).click();
    const listening = () => state().listening;
    const getRecognizer = () => recognizers.at(-1);
    class TestRecognizer {
      constructor() { recognizers.push(this); }
      start() {
        if (mode === "throw") throw new DOMException("Denied", "NotAllowedError");
        if (mode !== "wait") this.onstart();
      }
      abort() { this.aborted = true; }
      say(text, isFinal = true) {
        return this.onresult({ resultIndex: 0, results: [{ 0: { transcript: text }, isFinal }] });
      }
    }
    const json = data => new Response(JSON.stringify(data), {headers: {"Content-Type": "application/json"}});
    try {
      window.SpeechRecognition = window.webkitSpeechRecognition = undefined;
      click("cmdMic");
      assert(!listening() && byId("osVoiceStatus").textContent.includes("browser"), "unsupported mic");
      click("hbMicToggleBtn");
      assert(!listening() && !byId("helmFloatBubbleBtn").classList.contains("listening"), "unsupported hands-free");
      window.SpeechRecognition = TestRecognizer;
      mode = "throw";
      click("cmdMic");
      assert(!listening() && byId("osVoiceStatus").textContent.includes("Allow"), "blocked mic");
      mode = "wait";
      click("cmdMic");
      assert(!listening() && state().mic === "starting", "pending permission");
      const stale = getRecognizer().onstart;
      click("orbBtn");
      stale();
      assert(!listening() && getRecognizer().aborted, "late start ignored");
      mode = "ok";
      click("hbMicToggleBtn");
      assert(listening(), "hands-free started");
      const failed = getRecognizer();
      failed.onerror({ error: "network" });
      await delay(550);
      assert(!listening() && getRecognizer() === failed && failed.aborted, "no restart on error");

      window.fetch = async (input, init) => {
        const url = new URL(input.url || input, location.href);
        if (url.pathname === "/api/fwsp_os/live_talk") {
          turns.push(JSON.parse(init.body));
          return json({ok:true, reply_text:reply});
        }
        if (url.pathname === "/api/fwsp_os/speak") {
          const {voice, text} = JSON.parse(init.body);
          calls.push({voice, text, signal:init.signal});
          if (hold) await hold;
          return json({ok:true, active_voice:voice, audio_b64:"UklGRg=="});
        }
        return original.fetch(input, init);
      };
      const sources = new WeakMap();
      Object.defineProperty(HTMLMediaElement.prototype, "src", {
        configurable: true, set(value) { sources.set(this, value); }, get() { return sources.get(this); }
      });
      HTMLMediaElement.prototype.play = async function () {
        // Ignore the app's inaudible WAV that unlocks browser playback on a gesture.
        if (/^data:audio\/wav;base64,UklGRigAA/.test(this.src || "")) return;
        if (mode === "blocked") throw new DOMException("User gesture required","NotAllowedError");
        plays.push(this);
        this.dispatchEvent(new Event("playing"));
      };
      const toggle = byId("osSpeechToggle");
      if (toggle.dataset.enabled !== "true") click("osSpeechToggle");
      byId("osVoiceSel").value = "bella";
      byId("osVoiceSel").dispatchEvent(new Event("change"));
      hold = new Promise(resolve => { release = resolve; });
      click("cmdMic");
      await getRecognizer().say("Hello HELM");
      await wait(() => calls.length === 1, "one-shot sends once");
      assert(turns.length === 1 && calls[0].voice === "af_bella" && !listening(), "Bella voice routing");
      click("osSpeechStop");
      assert(calls[0].signal.aborted && byId("osSpeechStop").hidden, "stop aborts fetch");
      hold = null;
      release();
      await delay(100);
      assert(plays.length === 0, "late result silent");

      click("osSpeechToggle");
      click("cmdMic");
      await getRecognizer().say("Hello HELM");
      assert(turns.length === 2 && calls.length === 1 && localStorage.getItem("helm_os_spoken_replies") === "off", "mute keeps text");
      click("osSpeechToggle");
      mode = "blocked";
      click("hbMicToggleBtn");
      await getRecognizer().say("Hello HELM");
      const retry = () => byId("osVoiceStatus").querySelector("button");
      await wait(() => !!retry(), "blocked autoplay shows retry");
      mode = "ok";
      retry().click();
      await wait(() => plays.length === 1, "tap plays reply");
      await delay(500);
      assert(!listening() && state().mic === "paused", "no microphone feedback");
      plays.at(-1).dispatchEvent(new Event("ended"));
      await wait(listening, "hands-free resumes after audio");
      await getRecognizer().say("Stop listening", false);
      await delay(500);
      assert(state().hardMicOff && !listening() && turns.length === 3, "hard mute stops restart");

      reply = "This is the first sentence of a long spoken answer. " + "Every word matters. ".repeat(76).trim();
      const start = calls.length;
      click("cmdMic");
      await getRecognizer().say("Hello HELM");
      let count = 0;
      while (!byId("osSpeechStop").hidden && count < 12) {
        await wait(() => plays.length >= count + 2, "ordered clip " + (count + 1));
        plays.at(-1).dispatchEvent(new Event("ended"));
        count++;
        await delay(10);
      }
      const chunks = calls.slice(start).map(item => item.text);
      assert(chunks.join(" ") === reply && chunks.every(s => s.length <= 420) && chunks.length === count,
        "all long reply chunks spoken");
      return checks;
    } finally {
      window.__helmBubble.stopListeningHard("test");
      click("osSpeechStop");
      if (release) release();
      window.fetch = original.fetch;
      window.SpeechRecognition = original.sr;
      window.webkitSpeechRecognition = original.webkit;
      HTMLMediaElement.prototype.play = original.play;
      Object.defineProperty(HTMLMediaElement.prototype, "src", original.src);
      byId("osVoiceSel").value = original.voice;
      if (byId("osSpeechToggle").dataset.enabled !== original.toggle) click("osSpeechToggle");
      const reset = (key, value) => value === null ? localStorage.removeItem(key) : localStorage.setItem(key, value);
      reset("helm_os_voice", original.savedVoice);
      reset("helm_os_spoken_replies", original.savedSpeech);
    }
  });
  console.log("OK voice UI with simulated speech and microphone", checks.length, checks.join(", "));
};
