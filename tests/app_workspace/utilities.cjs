// Run the same local interactions in both launch paths. No network or device requests.
module.exports = async ({frame, id, assert}) => {
  const at = selector => frame.locator(selector);
  const text = selector => at(selector).textContent();
  const click = selector => at(selector).click();
  const type = (selector, value) => at(selector).fill(value);
  const enter = selector => at(selector).press('Enter');
  const named = name => frame.getByRole('button',{name,exact:true});
  const image = {
    name:'pixel.gif',mimeType:'image/gif',
    buffer:Buffer.from('R0lGODlhAQABAIAAAAAAAP///ywAAAAAAQABAAACAkwBADs=','base64')
  };
  assert.equal(await at('.u-app h1').count(),1,'utility view missing');
  switch (id) {
    case 'os_calm_orb': {
      await click('#goBtn');
      assert.equal(await text('#cue'),'Breathe in');
      assert.equal(await at('#goBtn').getAttribute('aria-pressed'),'true');
      await click('#goBtn');
      assert.equal(await text('#cue'),'Paused');
      await click('#goBtn');
      assert.equal(await text('#cue'),'Breathe in');
      await click('#goBtn');
      return 'Breathing starts, pauses and restarts at inhale';
    }
    case 'os_camera': {
      await at('#photoPicker').setInputFiles(image);
      await at('#shot').waitFor({state:'visible'});
      assert.match(await text('#camMsg'),/pixel\.gif.*1 × 1/);
      assert.equal(await at('#shot').evaluate(c => c.width),1);
      await named('Discard photo').click();
      assert.equal(await at('#shot').isVisible(),false);
      return 'Device-picker fixture renders and clears without granting camera access';
    }
    case 'os_phone': {
      await named('Mom · 555-0101').click();
      await named('Delete digit').click();
      await at('#pad button').filter({hasText:/^2$/}).click();
      await enter('#num');
      assert.match(await text('#log'),/555-0102.*\nNo call was placed/);
      await click('#clrBtn');
      assert.equal(await at('#num').inputValue(),'');
      return 'Local contact, dial pad, number review and clear';
    }
    case 'os_messages': {
      await type('#to','Design');
      await type('#msgIn','Keep <b>literal</b>');
      await enter('#msgIn');
      assert.match(await text('#thread'),/Design.*Keep <b>literal<\/b>/);
      assert.equal(await at('#thread b').count(),0);
      await named('Use again').click();
      assert.equal(await at('#msgIn').inputValue(),'Keep <b>literal</b>');
      await named('Remove Design').click();
      assert.equal(await at('#thread .u-entry').count(),0);
      return 'Saved and recalled a literal-text draft locally';
    }
    case 'os_clock': {
      await type('#mins','3');
      await click('#stBtn');
      assert.equal(await at('#mins').isDisabled(),true);
      await click('#paBtn');
      assert.equal(await text('#stBtn'),'Resume');
      assert.match(await text('#cd'),/^(03:00|02:5\d)$/);
      await click('#stBtn');
      await click('#rsBtn');
      assert.equal(await text('#cd'),'03:00');
      assert.equal(await at('#mins').isEnabled(),true);
      return 'A custom three-minute countdown starts, pauses, resumes and resets';
    }
    case 'os_calendar': {
      await type('#evDate','2028-12-15');
      await type('#evTxt','Later');
      await click('#addEv');
      await type('#evDate','2028-12-13');
      await type('#evTxt','Earlier');
      await enter('#evTxt');
      assert.match(await at('#evList .u-entry').first().textContent(),/Earlier/);
      assert.equal(await at('.u-week button').count(),7);
      await named('Remove 2028-12-13').click();
      assert.equal(await at('#evList .u-entry').count(),1);
      return 'Two dates sort chronologically and entries can be removed';
    }
    case 'os_notes': {
      await type('#pad','line one\nsecond');
      assert.equal(await text('#cnt'),'3 words · 2 lines');
      await at('#pad').press('Control+Enter');
      assert.match(await text('#pinned'),/line one\nsecond/);
      await named('Use again').click();
      await click('#clrBtn');
      assert.equal(await at('#pad').inputValue(),'');
      await click('#clrBtn');
      assert.equal(await at('#pad').inputValue(),'line one\nsecond');
      return 'Counted, pinned and restored a multiline note';
    }
    case 'os_calculator': {
      await type('#a','317');
      await type('#b','9');
      await click('#go');
      assert.equal(await text('#res'),'326');
      await at('#op').selectOption('div');
      await type('#b','0');
      assert.match(await text('#res'),/divide by zero/);
      await at('#op').selectOption('c2f');
      await type('#a','100');
      await enter('#a');
      assert.equal(await text('#res'),'212');
      assert.equal(await at('#b').isVisible(),false);
      return 'Checked arithmetic, zero divisor and Celsius conversion';
    }
    case 'os_weather': {
      await type('#city','Tokyo');
      await at('select').selectOption('Tomorrow');
      await enter('#city');
      const value = await at('textarea').inputValue();
      assert.match(value,/Tokyo tomorrow/);
      assert.equal(await at('textarea').evaluate(t => t.selectionEnd - t.selectionStart), value.length);
      return 'Prepared and selected a forecast question without a live lookup';
    }
    case 'os_video_player': {
      await at('#spd').selectOption('1.5');
      assert.equal(await at('#vp').evaluate(v => v.playbackRate),1.5);
      await click('#muteBtn');
      assert.equal(await at('#vp').evaluate(v => v.muted),true);
      await click('#muteBtn');
      await at('#fileIn').setInputFiles({name:'broken.mp4',mimeType:'video/mp4',buffer:Buffer.from('invalid')});
      await at('#vstat').filter({hasText:/could not play/}).waitFor();
      return 'Verified playback speed, mute and invalid-file feedback';
    }
    case 'os_streaming_hub': {
      await at('#svc').selectOption({index:1});
      await type('#lim','9');
      await click('#bioBtn');
      assert.equal(await at('#lim').isEnabled(),true);
      await type('#lim','18');
      await click('#bioBtn');
      assert.match(await text('.u-meta'),/Watching on YouTube/);
      assert.equal(await at('#lim').isDisabled(),true);
      await named('Reset').click();
      assert.equal(await text('#sbox'),'18:00');
      return 'Validated watch limits and local reminder, no streaming sign-in';
    }
    case 'os_music': {
      await click('#toneBtn');
      assert.equal(await text('#toneBtn'),'Stop Focus Hum');
      await at('#freq').selectOption('256');
      assert.match(await text('#ast'),/256 Hz/);
      await click('#toneBtn');
      assert.equal(await text('#toneBtn'),'Play Calm Focus Hum');
      assert.equal(await at('.u-wave.active').count(),0);
      // One second of unsigned 8-bit mono PCM silence, generated entirely in memory.
      const wav = Buffer.alloc(8044);
      wav.write('RIFF');
      wav.writeUInt32LE(8036,4);
      wav.write('WAVEfmt ',8);
      wav.writeUInt32LE(16,16);
      wav.writeUInt16LE(1,20);
      wav.writeUInt16LE(1,22);
      wav.writeUInt32LE(8000,24);
      wav.writeUInt32LE(8000,28);
      wav.writeUInt16LE(1,32);
      wav.writeUInt16LE(8,34);
      wav.write('data',36);
      wav.writeUInt32LE(8000,40);
      wav.fill(128,44);
      await at('#audIn').setInputFiles({name:'quiet.wav',mimeType:'audio/wav',buffer:wav});
      await at('#ast').filter({hasText:/Ready.*quiet\.wav/}).waitFor();
      assert.equal(await at('#ap').evaluate(a => a.duration),1);
      return 'Changed a running Web Audio tone, stopped it and decoded a WAV fixture';
    }
    case 'os_photos': {
      await at('#pin').setInputFiles(image);
      await at('#im').waitFor({state:'visible'});
      await click('#rotBtn');
      assert.match(await text('#pst'),/90°/);
      await at('input[type=range]').press('ArrowRight');
      assert.match(await text('#pst'),/110%/);
      await named('Fit').click();
      assert.match(await text('#pst'),/0° · 100%/);
      return 'Loaded a local image, rotated, zoomed and reset it';
    }
    case 'os_code_ide': {
      await type('#ed','// function pretend() {}\nfunction demo() {}');
      await click('#runBtn');
      assert.equal(await text('#out'),'Line 2 · demo');
      await click('#fmtBtn');
      assert.match(await text('#out'),/Lines: 2/);
      await at('#skinSel').selectOption('paper-light');
      assert.equal(await at('body').getAttribute('data-skin'),'paper-light');
      return 'Found named function on line two and changed editor theme';
    }
    case 'os_terminal': {
      await type('#cmd','help');
      await enter('#cmd');
      assert.match(await text('#log'),/Commands.*vault/);
      await at('#cmd').press('ArrowUp');
      assert.equal(await at('#cmd').inputValue(),'help');
      await type('#cmd','skin');
      await click('#ex');
      assert.match(await text('#log'),/Theme ·/);
      await named('clear').click();
      assert.equal(await text('#log'),'');
      return 'Ran built-in help, history, theme and clear in practice console';
    }
    case 'os_browser': {
      await type('#q','https://example.org/charts');
      await enter('#q');
      assert.match(await text('#res'),/Website · example.org/);
      await type('#q','ftp://example.org');
      await click('#go');
      assert.match(await text('#res'),/HTTP or HTTPS/);
      await type('#q','How are rainbows formed?');
      await click('#go');
      assert.match(await text('#res'),/Search question.*rainbows/);
      return 'Reviewed addresses and a question locally without navigation';
    }
    case 'os_files': {
      await type('#fn','test.txt');
      await type('#fc','café');
      await enter('#fc');
      assert.match(await text('#flist'),/test.txt · 5 B/);
      await named('Use again').click();
      assert.equal(await at('#fc').inputValue(),'café');
      return 'Measured UTF-8 byte count and recalled a draft';
    }
    case 'os_budget': {
      for (const value of ['0.10','0.20','-0.01']) {
        await type('#amt',value);
        await enter('#amt');
      }
      assert.equal(await text('.u-display'),'$0.29');
      await click('#clrR');
      assert.equal(await text('.u-display'),'$0.00');
      await named('Undo removal').click();
      assert.equal(await text('.u-display'),'$0.29');
      return 'Summed integer cents, applied a credit, cleared and restored the ledger';
    }
    case 'os_family_guard': {
      await at('#prof').selectOption({index:1});
      assert.equal(await at('#cap').inputValue(),'60');
      await click('#armBtn');
      await type('#pinIn','0000');
      await enter('#pinIn');
      assert.match(await text('.u-meta'),/still running/);
      await type('#pinIn','1234');
      await click('#ovrBtn');
      assert.equal(await text('#armBtn'),'Resume');
      await named('Reset').click();
      assert.equal(await text('#gst'),'60:00');
      return 'Verified practice profile, example PIN pause and local reset';
    }
    case 'os_study': {
      await click('#chk');
      assert.match(await text('#sc'),/0 \/ 0/);
      await type('#ans','56');
      await enter('#ans');
      assert.match(await text('#sc'),/Correct!.*\nScore: 1 \/ 1/);
      assert.equal(await at('#chk').isDisabled(),true);
      await click('#nxt');
      assert.notEqual(await text('#qbox'),'7 × 8 = ?');
      return 'Ignored blank answer, scored once and advanced to another card';
    }
    case 'os_draw': {
      const canvas = at('#c');
      const painted = () => canvas.evaluate(c => c.getContext('2d').getImageData(c.width/2,c.height/2,1,1).data[3]);
      await canvas.click();
      assert.ok(await painted());
      await named('Undo').click();
      assert.equal(await painted(),0);
      await named('Redo').click();
      assert.ok(await painted());
      await click('#clr');
      assert.equal(await painted(),0);
      await canvas.press('Space');
      await canvas.press('ArrowRight');
      await canvas.press('Space');
      assert.ok(await painted());
      return 'Pointer and keyboard paint real pixels, with undo, redo and clear';
    }
    default: throw new Error('Unexpected utility ' + id);
  }
};
