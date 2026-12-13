// Called by the AWS Playwright shelf and Vault tours in a fresh sandbox.
module.exports = async ({frame, id, index, assert}) => {
  const at = s => frame.locator(s);
  const click = s => at(s).click();
  const text = s => at(s).textContent();
  const state = s => at(s).getAttribute('aria-pressed');
  const ready = fn => frame.waitForFunction(fn, null, {timeout:5000});
  const changeRange = async (selector, value) => at(selector).evaluate((input, n) => {
    input.value = n;
    input.dispatchEvent(new Event('input',{bubbles:true}));
  },value);
  assert.equal(await at('html').getAttribute('data-helm-app'),id);
  assert.equal(await at('body').getAttribute('data-studio'),String(index));
  assert.equal(await at('[role=main]').count(),1);

  if (index === 3 || index === 4) {
    const full = index === 4;
    const tempo = full ? '#bpmSlider' : '#bpm';
    const play = full ? '#playBtn' : '#play';
    assert.equal(await at('.cell').count(),full ? 32 : 24);
    assert.equal(await at('.hs-key').count(),full ? 48 : 4);
    const key = at('.hs-key').nth(full ? 9 : 0);
    assert.ok(Math.abs(Number(await key.getAttribute('data-freq')) - (full ? 440 : 349.23)) < .01);
    await key.click();
    await click('#snare');
    const step = '.cell[aria-label="Kick step 1"]';
    assert.equal(await state(step),'true');
    await click(step);
    assert.equal(await state(step),'false');
    await changeRange(tempo,160);
    assert.equal(await text(full ? '#bpmValue' : '#bpm-value'),'160');
    await click(play);
    await ready(() => document.querySelector('.cell.head')?.getAttribute('aria-label') !== 'Kick step 1' && !!document.querySelector('.cell.head'));
    assert.ok(await at(play).isDisabled());
    await click(full ? '#pauseBtn' : '#pause');
    assert.ok(await at(play).isEnabled());
    if (full) {
      await click('#startBtn');
      assert.ok(await at(play).isDisabled());
    }
    await click(full ? '#resetBtn' : '#reset');
    assert.equal(await state(step),'true');
    assert.equal(await at(tempo).inputValue(),'120');
    assert.equal(await at('.cell.head').count(),0);
    return (full ? '48-key A4 tuning and restart' : 'F4 pad tuning') + ', step editing, playhead, tempo, pause and reset';
  }

  if (index === 5) {
    const key = '[data-chord="Cmaj7"]';
    await click(key);
    await click('[data-chord="Am7"]');
    assert.equal(await at('[data-chord][aria-pressed=true]').count(),2);
    await changeRange('#filter-resonance',270);
    assert.equal(await text('.dial output'),'270');
    await click('#play-pause');
    assert.equal(await text('#play-pause'),'Play');
    await click('#play-pause');
    await click(key);
    assert.equal(await state(key),'false');
    await click('#reset');
    assert.equal(await at('[data-chord][aria-pressed=true]').count(),0);
    assert.equal(await at('#filter-resonance').inputValue(),'100');
    return 'Chord layering, filter, pause, release and reset';
  }

  if (index === 6 || index === 7) {
    const wave = index === 7;
    const play = wave ? '#playButton' : '#playBtn';
    await click('#ts-68');
    assert.equal(await text('.meterName'),'6/8 time');
    if (wave) {
      await click('#ts-custom');
      await at('#customMeter').selectOption('9/8');
      assert.equal(await text('.meterName'),'9/8 time');
    }
    await click(wave ? '#tapButton' : '#tapTempo');
    await changeRange('#bpmSlider',210);
    assert.equal(await text('#bpmDisplay'),'210');
    await click(play);
    await ready(() => +document.querySelector('#currentBeat').textContent > 1);
    await click(play);
    assert.equal(await text(play),'Play');
    await click('#studioSound');
    assert.equal(await state('#studioSound'),'false');
    await click('#resetBtn');
    assert.equal(await text('#currentBeat'),'1');
    assert.equal(await text('.meterName'),'4/4 time');
    assert.equal(await text('#bpmDisplay'),'120');
    return 'Tempo, beat progression, ' + (wave ? 'custom 9/8' : '6/8') + ', pause, mute and reset';
  }

  if (index === 8) {
    await ready(() => document.querySelector('#status').textContent.includes('Θ='));
    const initial = await text('#status');
    await click('#startBtn');
    assert.equal(await text('#simulationState'),'Running');
    await frame.waitForFunction(previous => document.querySelector('#status').textContent !== previous, initial);
    await click('#pauseBtn');
    assert.equal(await text('#simulationState'),'Paused');
    assert.ok(await at('#canvas').evaluate(c => c.getContext('2d').getImageData(c.width/2,c.height/2,1,1).data[3] > 0));
    await click('#resetBtn');
    assert.equal(await text('#simulationState'),'Ready');
    assert.equal(await text('#status'),initial);
    return 'State vector evolves, simulation renders, pause and reset restore the initial values';
  }

  if (index === 9) {
    await ready(() => parseFloat(document.querySelector('#elapsed').textContent) > 0);
    await click('#play-pause');
    assert.equal(await text('#play-pause'),'Resume');
    await changeRange('#speed-slider',3.5);
    assert.equal(await text('#speed-value'),'3.5x');
    await at('[data-planet="Earth"]').press('Enter');
    assert.equal(await text('#selected-planet'),'Earth');
    await at('.tracker').waitFor();
    assert.ok(await at('#solarCanvas').evaluate(c => {
      const rgba = c.getContext('2d').getImageData(c.width/2,c.height/2,1,1).data;
      return rgba[0] > 200 && rgba[1] > 140;
    }), 'Sun should be at the center');
    await click('#solarCanvas');
    await ready(() => document.querySelector('#comet-count').textContent === '1');
    await click('#reset');
    assert.equal(await text('#comet-count'),'0');
    assert.equal(await text('#selected-planet'),'None');
    assert.equal(await text('#speed-value'),'1.0x');
    return 'Elapsed timer, Sun position, keyboard planet selection, speed and comet reset';
  }

  if (index === 10 || index === 11) {
    const flock = index === 10;
    await changeRange('#swarmCount',100);
    await ready(() => (document.querySelector('#particleCounter,#particleCount').textContent === '100'));
    const fps = Number(await text(flock ? '#fpsCounter' : '#fps'));
    assert.ok(Number.isFinite(fps) && fps > 0);
    await changeRange('#trailLength',10);
    await changeRange('#gravityPull',flock ? .8 : 80);
    const theme = flock ? 'deepSea' : 'sunset';
    await at('#colorTheme').selectOption(theme);
    assert.equal(await at('#colorTheme').inputValue(),theme);
    await click('#foldControls');
    assert.ok(await at('.controls').isHidden());
    await click('#canvas');
    await click('#foldControls');
    await click('#pauseBtn');
    assert.equal(await text('#pauseBtn'),'Resume');
    await click('#resetBtn');
    assert.equal(await text('#pauseBtn'),'Pause');
    return 'Swarm count, finite FPS, shorter trails, ' + theme + ' palette, pulse, controls and reset';
  }

  assert.ok(index >= 12 && index <= 17);
  const image = async () => {
    await at('#appCanvas[aria-busy=false]').waitFor();
    return at('#appCanvas').evaluate(canvas => {
      const rgba = canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data;
      const samples = new Set();
      let hash = 17;
      for (let i = 0; i < rgba.length; i += 4 * 127) {
        const rgb = rgba[i] * 65536 + rgba[i+1] * 256 + rgba[i+2];
        samples.add(rgb);
        hash = (Math.imul(hash,31) + rgb) >>> 0;
      }
      return {hash,diversity:samples.size};
    });
  };
  const original = await image();
  assert.ok(original.diversity > 12,'Expected a nonuniform Mandelbrot image');
  await click('#appCanvas');
  assert.equal(await text('#zoomHUD,#zoomReadout'),'2×');
  await at('#appCanvas').press('ArrowRight');
  assert.notEqual((await image()).hash,original.hash);
  await click('#resetView');
  assert.equal((await image()).hash,original.hash);
  await click('#modeToggle,#toggleMode');
  assert.equal(await text('#fractalMode'),'Julia');
  const julia = await image();
  assert.notEqual(julia.hash,original.hash);
  assert.ok(julia.diversity > 12);
  await click('.change-palette');
  assert.notEqual((await image()).hash,julia.hash);
  const slider = at('input[type=range]').first();
  const depth = Number(await slider.inputValue());
  await slider.press('ArrowRight');
  assert.ok(Number(await text('#iterReadout')) > depth);
  if (index === 12) {
    await changeRange('#zoomLevel',6);
    assert.equal(await text('#zoomHUD'),'6×');
  }
  await image();
  return 'Mandelbrot and Julia pixel changes, tap zoom, keyboard pan, exact reset, palette and iteration control';
};
