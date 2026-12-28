// Runs inside the MDE.tv window. Shows only the Cable Box, and lets the remote drive it.
(() => {
  if (window.top !== window || !/(^|\.)mde\.tv$/.test(location.hostname) || window.__cbtv) return;

  const COLORS = ['--primary-color', '--primary-color-light', '--secondary-color',
    '--text-color', '--link-color', '--terminal-color'];
  const hidden = !!window.__cbtvHidden;   // no window on the PC: only play while a TV is connected
  let siteView = false;   // true = normal MDE.tv site (for signing in and changing theme)
  let full = false;       // true = video fills the screen
  let cur = null, lastRect = null;
  let prefix = null, styleEl = null, banner = null, bannerTimer = 0;
  let pair = null, pairBox = null, live = null, restTimer = 0;
  let fitKey = '', tunedOnce = false, lastRetry = 0, cursorTimer = 0;

  const root = () => document.querySelector('main [data-theme][data-text]');
  const cls = n => `.${prefix}_${n}`;
  const q = n => prefix && document.querySelector(cls(n));
  const text = n => (q(n)?.innerText || '').trim();
  const video = () => document.querySelector('main video');
  const modal = () => [...document.querySelectorAll('body > [class*="_modal"]')].pop() || null;
  const visible = e => { const r = e.getBoundingClientRect(); return r.width > 2 && r.height > 2; };
  const active = () => !siteView && location.pathname.startsWith('/cable-box') && !!root();

  function css() {
    const c = cls;
    return `
html.cbtv, html.cbtv body { overflow: hidden !important; }
html.cbtv #app > *:not(main):not([style*="9999"]) { display: none !important; }
html.cbtv main { position: fixed !important; inset: 0 !important; margin: 0 !important; padding: 0 !important;
  width: auto !important; max-width: none !important; height: auto !important; z-index: 1; }
html.cbtv main > footer, html.cbtv ${c('pitch')}, html.cbtv ${c('infoToggle')}, html.cbtv ${c('guideToggle')} { display: none !important; }
html.cbtv ${c('page')} { position: absolute; inset: 0; margin: 0 !important; box-sizing: border-box;
  overflow: hidden auto; scrollbar-width: none; zoom: var(--cbtv-zoom, 1); }
html.cbtv ${c('top')}:not(${c('infoHidden')}) { grid-template-columns: minmax(0,1fr) minmax(0,1fr) !important; }
html.cbtv ${c('detail')} { position: fixed; left: 8px; right: 8px; bottom: 8px; z-index: 20; outline: 3px solid var(--live-accent); }
html.cbtv.cbtv-full ${c('page')} { overflow: hidden; }
html.cbtv.cbtv-full ${c('screen')} { position: fixed !important; inset: 0 !important; width: auto !important; height: auto !important;
  aspect-ratio: auto !important; border: 0 !important; outline: 0 !important; z-index: 100; }
html.cbtv.cbtv-idle, html.cbtv.cbtv-idle * { cursor: none !important; }
[data-cbtv-focus] { outline: 4px solid var(--live-accent, #fff105) !important; outline-offset: -4px !important; z-index: 5; filter: brightness(1.3); }
#cbtv-banner { position: fixed; left: 4vw; right: 4vw; bottom: 5vh; z-index: 200; padding: 2vh 2vw; display: none;
  font-weight: 700; box-shadow: 0 0 0 3px #000, 6px 6px 0 #000; text-shadow: 2px 2px 0 #000; }
#cbtv-banner.on { display: block; }
#cbtv-banner .a { font-size: 2.6vh; } #cbtv-banner .b { font-size: 4.6vh; } #cbtv-banner .c { font-size: 2.8vh; }
#cbtv-banner .bar { height: 1vh; margin: 1.2vh 0; background: #000; } #cbtv-banner .bar i { display: block; height: 100%; }
#cbtv-pair { position: fixed; right: 3vw; bottom: 5vh; z-index: 300; background: #fff; color: #000; padding: 16px;
  text-align: center; font: 700 16px Arial, sans-serif; box-shadow: 6px 6px 0 #000; max-width: 300px; }
#cbtv-pair svg { width: 240px; height: 240px; display: block; margin: 0 auto 8px; }
#cbtv-pair small { font-weight: 400; display: block; margin-top: 4px; overflow-wrap: anywhere; }`;
  }

  function mark(e) {
    if (cur && cur !== e) cur.removeAttribute('data-cbtv-focus');
    cur = e;
    if (!e) return;
    e.setAttribute('data-cbtv-focus', '');
    e.focus({ preventScroll: true });
    e.scrollIntoView({ block: 'nearest' });
    lastRect = e.getBoundingClientRect();
  }

  function candidates() {
    const m = modal();
    if (m) return [...m.querySelectorAll('button, a[href], input')].filter(e => visible(e) && !e.disabled);
    const d = q('detail');
    if (d) return [...d.querySelectorAll('button')].filter(e => visible(e) && !e.disabled);
    const skip = ['infoToggle', 'guideToggle', 'guideBell', 'bellSmall', 'guideArrow'].map(cls).join(',');
    return [...root().querySelectorAll('button')].filter(e =>
      visible(e) && !e.disabled && !e.matches(skip) && !e.closest(cls('channelButtons')) &&
      !e.closest('.media-skin, .media-container'));
  }

  const mid = r => [(r.left + r.right) / 2, (r.top + r.bottom) / 2];
  function nearest(list, r) {
    const [x, y] = mid(r);
    return list.map(e => { const b = mid(e.getBoundingClientRect()); return [Math.abs(b[0] - x) + 3 * Math.abs(b[1] - y), e]; })
      .sort((a, b) => a[0] - b[0])[0]?.[1] || null;
  }
  function ensure() {
    const list = candidates();
    if (cur && cur.isConnected && list.includes(cur)) return list;
    const start = !modal() && !q('detail') && !lastRect && document.querySelector(`${cls('tuned')} ${cls('guideChannel')}`);
    // Details open on "Close", so a double press never sets a reminder by accident.
    mark(start || (modal() ? list[0] : q('detail') ? list[list.length - 1] : lastRect ? nearest(list, lastRect) : list[0]) || null);
    return list;
  }

  function move(dir) {
    const had = cur && cur.isConnected;
    const list = ensure();
    if (!cur || !had) return;
    const a = cur.getBoundingClientRect(), horiz = dir === 'left' || dir === 'right';
    const sign = dir === 'right' || dir === 'down' ? 1 : -1;
    let best = null, score = Infinity;
    for (const e of list) {
      if (e === cur) continue;
      const b = e.getBoundingClientRect();
      const gap = horiz ? (sign > 0 ? b.left - a.right : a.left - b.right) : (sign > 0 ? b.top - a.bottom : a.top - b.bottom);
      if (gap < -4) continue;
      const over = horiz ? Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) : Math.min(a.right, b.right) - Math.max(a.left, b.left);
      if (horiz && over < 4) continue;                       // stay on the same row
      const off = over > 0 ? 0 : -over;
      const s = Math.max(0, gap) * 4 + off * 2 + (horiz ? 0 : Math.abs(b.left - a.left) * 0.05);
      if (s < score) { score = s; best = e; }
    }
    if (best) return mark(best);
    if (horiz && cur.closest(cls('guide'))) {                // edge of the guide: page through time
      const arrow = document.querySelectorAll(cls('guideArrow'))[sign > 0 ? 1 : 0];
      if (arrow && !arrow.disabled) {
        const row = cur.closest(cls('guideRow'));
        arrow.click();
        setTimeout(() => {
          const cells = row ? [...row.querySelectorAll(cls('guideCell'))] : [];
          mark((sign > 0 ? cells[0] : cells[cells.length - 1]) || null);
        }, 150);
      }
    }
  }

  function setFull(on) {
    full = on;
    document.documentElement.classList.toggle('cbtv-full', on);
    if (on) { const p = root(); if (p) p.scrollTop = 0; showBanner(); } else { hideBanner(); ensure(); }
  }

  function ok() {
    if (full && !modal()) {
      const b = q('tuneIn') || q('screen')?.querySelector(cls('cardButton'));
      if (b) return b.click();
      return banner?.classList.contains('on') ? hideBanner() : showBanner();
    }
    const before = cur;
    ensure();
    if (!cur || cur !== before) return;                      // first press only shows the highlight
    const row = cur.closest(cls('guideRow'));
    const live = cur.matches(cls('guideChannel')) || cur.matches(cls('onNow'));
    if (row && live) {                                       // a channel, or what's on it now: watch it
      if (!row.matches(cls('tuned'))) {
        row.querySelector(cls('guideChannel'))?.click();
        setTimeout(() => { if (full) showBanner(); }, 200);  // once the new channel's details are in
      }
      return setFull(true);
    }
    cur.click();
    setTimeout(() => { if (q('detail') || modal()) ensure(); }, 200);
  }

  function back() {
    const m = modal();
    if (m) return m.querySelector('button[aria-label="Close"], button[class*="close" i]')?.click();
    if (full) return setFull(false);
    const d = q('detail');
    if (d) return [...d.querySelectorAll(cls('detailClose'))].pop()?.click();
    q('themeDone')?.click();
  }

  function channel(step) {
    const b = document.querySelectorAll(`${cls('channelButtons')} button`)[step > 0 ? 1 : 0];
    b?.click();
    if (full) setTimeout(showBanner, 200);
  }
  function tune(n) {
    [...document.querySelectorAll(cls('guideChannel'))]
      .find(e => e.querySelector(cls('guideChannelNumber'))?.textContent.trim() === String(n))?.click();
    if (full) setTimeout(showBanner, 200);
  }
  function volume(step) {
    const v = video(); if (!v) return;
    if (step === 0) v.muted = !v.muted;
    else { v.muted = false; v.volume = Math.min(1, Math.max(0, Math.round((v.volume + step) * 20) / 20)); }
  }

  function hideBanner() { banner?.classList.remove('on'); clearTimeout(bannerTimer); }
  function showBanner() {
    const p = root(); if (!p) return;
    if (!banner) {
      banner = document.createElement('div'); banner.id = 'cbtv-banner';
      for (const k of ['a', 'b', 'c', 'bar', 'd']) { const e = document.createElement('div'); e.className = k === 'd' ? 'c' : k; banner.append(e); }
      banner.children[3].append(document.createElement('i'));
      document.body.append(banner);
    }
    const s = info(), v = getComputedStyle(p), g = k => v.getPropertyValue(k).trim();
    Object.assign(banner.style, { background: g('--live-cell'), color: g('--live-text'), fontFamily: g('--live-font') });
    banner.children[0].style.color = g('--live-accent');
    banner.children[0].textContent = `${s.channel}   ${s.time}`;
    banner.children[1].textContent = s.series;
    banner.children[2].textContent = s.title;
    banner.children[3].firstChild.style.cssText = `width:${s.progress}%;background:${g('--live-accent')}`;
    banner.children[4].textContent = s.next;
    banner.classList.add('on');
    clearTimeout(bannerTimer); bannerTimer = setTimeout(hideBanner, 6000);
  }

  function info() {
    const bar = q('progress')?.firstElementChild;
    return {
      channel: (document.querySelector(`${cls('infoChannel')} > span`)?.textContent || '').trim(),
      series: text('infoSeries'), title: text('infoTitle'), time: text('infoTime'),
      progress: Math.round(parseFloat(bar?.style.width) || 0),
      next: text('infoNext').replace(/\s+/g, ' '),
    };
  }
  function theme() {
    const s = getComputedStyle(document.documentElement), colors = {};
    for (const k of COLORS) colors[k] = s.getPropertyValue(k).trim();
    const m = /url\(["']?([^"')]+)/.exec(s.getPropertyValue('--background-image'));
    let background = null;
    try { if (m) background = new URL(m[1], location.href).href; } catch {}
    return { colors, background, cover: document.body.classList.contains('fullscreenBackground') };
  }
  function state() {
    tick();
    const v = video(), on = !!root() && !!prefix;
    return {
      theme: theme(), siteView: !active(), full, casting: peers.size,
      now: on ? info() : null,
      notice: on ? (modal() ? 'Look at the TV: MDE.tv is asking for something' : text('tuneInLabel') || text('cardTitle')) : '',
      volume: v ? Math.round(v.volume * 100) : null, muted: v ? v.muted : false,
    };
  }

  function fit() {
    const p = root(), g = q('guide'); if (!p || !g || full) return;
    const key = [innerWidth, innerHeight, p.dataset.theme, p.dataset.text, !!q('themes'), g.children.length].join();
    if (key === fitKey) return;
    fitKey = key;
    const html = document.documentElement;
    for (let z = 2.6; z >= 0.6; z -= 0.05) {
      html.style.setProperty('--cbtv-zoom', z.toFixed(2));
      if (g.getBoundingClientRect().bottom + p.scrollTop <= innerHeight - 6) break;
    }
  }

  function drawPair() {
    if (!pair) { pairBox?.remove(); pairBox = null; return; }
    if (pairBox?.isConnected) return;
    pairBox = document.createElement('div'); pairBox.id = 'cbtv-pair';
    const n = pair.qr.length, ns = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(ns, 'svg'), path = document.createElementNS(ns, 'path');
    svg.setAttribute('viewBox', `-4 -4 ${n + 8} ${n + 8}`); svg.setAttribute('shape-rendering', 'crispEdges');
    let d = ''; pair.qr.forEach((r, y) => [...r].forEach((c, x) => { if (c === '1') d += `M${x} ${y}h1v1h-1z`; }));
    path.setAttribute('d', d); svg.append(path);
    const t = document.createElement('div'), s = document.createElement('small');
    t.textContent = 'Scan for the remote'; s.textContent = `${pair.url} - goes away when you press a button on the remote, or F2 here`;
    pairBox.append(svg, t, s); document.body.append(pairBox);
  }

  function tick() {
    const p = root(), idle = hidden && !live;
    if (idle && video() && !video().paused) video().pause();
    if (p) {
      const m = [...p.classList].map(c => /^(.+)_page$/.exec(c)).find(Boolean);
      if (m && m[1] !== prefix) { prefix = m[1]; styleEl?.remove(); styleEl = null; }
      if (prefix && !styleEl?.isConnected) {
        styleEl = document.createElement('style'); styleEl.textContent = css(); document.head.append(styleEl);
      }
    }
    const on = active() && !!prefix, html = document.documentElement;
    html.classList.toggle('cbtv', on);
    html.classList.toggle('cbtv-full', on && full);
    if (!on) { hideBanner(); if (cur) mark(null); fitKey = ''; }
    else {
      const showInfo = q('infoToggle'), showGuide = q('guideToggle');
      if (showInfo?.getAttribute('aria-expanded') === 'false') showInfo.click();
      if (showGuide?.getAttribute('aria-expanded') === 'false') showGuide.click();
      fit();
      if (!full && !modal() && q('tuned')) ensure();         // keep a highlight up, so OK works on the first press
      // Start playing on launch. "Still watching?" is left for the viewer to answer.
      if (!tunedOnce && !idle && text('tuneInLabel').toLowerCase() === 'press to tune in') { tunedOnce = true; q('tuneIn').click(); }
      if (!idle && text('cardTitle').toLowerCase() === 'signal lost' && Date.now() - lastRetry > 20000) {
        lastRetry = Date.now(); q('cardButton')?.click();
      }
    }
    if (document.body) drawPair();
  }

  function cmd(name) {
    // A remote press counts as the viewer being there, the same as a click on the page.
    window.dispatchEvent(new PointerEvent('pointerdown'));
    if (name === 'site') {
      if (!location.pathname.startsWith('/cable-box')) { location.href = '/cable-box'; return; }
      siteView = !siteView; full = false; tick(); return;
    }
    if (!active() || !prefix) return;
    if (full && !modal() && (name === 'up' || name === 'down')) return channel(name === 'up' ? 1 : -1);
    if (full && !modal() && (name === 'left' || name === 'right')) return showBanner();
    if (['up', 'down', 'left', 'right'].includes(name)) return move(name);
    if (/^[1-9]$/.test(name)) return tune(name);
    ({ ok, back, info: () => full ? ok() : setFull(true), full: () => setFull(!full),
      chup: () => channel(1), chdown: () => channel(-1),
      volup: () => volume(0.05), voldown: () => volume(-0.05), mute: () => volume(0) })[name]?.();
  }

  const KEYS = { ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right', Enter: 'ok',
    Escape: 'back', Backspace: 'back', PageUp: 'chup', PageDown: 'chdown', f: 'full', m: 'mute' };
  addEventListener('keydown', e => {
    if (!e.isTrusted) return;
    if (e.key === 'F2') { e.preventDefault(); window.__cbtv.pairToggle = true; return; }
    if (e.key === 'F4' && !e.altKey) { e.preventDefault(); return cmd('site'); }
    if (!active() || e.ctrlKey || e.altKey || e.metaKey || /^(INPUT|TEXTAREA)$/.test(e.target.tagName) || modal()) return;
    const c = KEYS[e.key] || (/^[1-9]$/.test(e.key) ? e.key : null);
    if (c) { e.preventDefault(); e.stopPropagation(); cmd(c); }
  }, true);
  addEventListener('mousemove', () => {
    document.documentElement.classList.remove('cbtv-idle');
    clearTimeout(cursorTimer);
    cursorTimer = setTimeout(() => document.documentElement.classList.add('cbtv-idle'), 3000);
  }, true);

  // Live picture and sound of this page for the TV's browser. Returns the WebRTC answer.
  // Width, height, bits per second. The TV asks for the next one down when it can't keep up.
  const QUALITY = [[1920, 1080, 8e6], [1280, 720, 4e6], [960, 540, 2e6]];
  const peers = new Set();
  function drop(p) {
    peers.delete(p); p.close();
    clearTimeout(restTimer);
    restTimer = setTimeout(() => {                             // hidden: allow a minute for the TV to come back
      if (peers.size || !live) return;
      live.getTracks().forEach(t => t.stop()); live = null;    // sound returns to the PC
      if (hidden) return location.reload();                    // stop the channel until a TV connects again
      if (document.fullscreenElement === document.documentElement) document.exitFullscreen().catch(() => {});
    }, hidden ? 60000 : 0);
  }
  async function cast(sdp, level) {
    const [width, height, maxBitrate] = QUALITY[level];
    const size = { frameRate: { max: 30 }, width: { max: width }, height: { max: height } };
    if (!live || live.getTracks().some(t => t.readyState === 'ended')) {
      live = await navigator.mediaDevices.getDisplayMedia({
        video: size,
        audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false, channelCount: 2,
          suppressLocalAudioPlayback: true },
        preferCurrentTab: true });
      live.getVideoTracks()[0].contentHint = 'motion';
    } else await live.getVideoTracks()[0].applyConstraints(size);
    if (hidden && video()?.paused) video().play().catch(() => {});
    const p = new RTCPeerConnection();
    peers.add(p);
    p.onconnectionstatechange = () => {
      if (/failed|closed/.test(p.connectionState)) return drop(p);
      if (p.connectionState === 'disconnected') setTimeout(() => { if (p.connectionState === 'disconnected') drop(p); }, 5000);
    };
    try {
      await p.setRemoteDescription({ type: 'offer', sdp });
      for (const t of live.getTracks()) p.addTrack(t, live);
      const tv = p.getTransceivers().find(t => t.sender.track?.kind === 'video');
      const h264 = c => /h264/i.test(c.mimeType);              // TVs decode H.264 in hardware
      const codecs = RTCRtpReceiver.getCapabilities('video').codecs;
      tv.setCodecPreferences([...codecs.filter(h264), ...codecs.filter(c => !h264(c))]);
      await p.setLocalDescription(await p.createAnswer());
      const q = tv.sender.getParameters();
      q.degradationPreference = 'maintain-resolution';
      q.encodings[0].maxBitrate = maxBitrate;
      await tv.sender.setParameters(q);
      for (let i = 0; i < 30 && p.iceGatheringState !== 'complete'; i++) await new Promise(r => setTimeout(r, 100));
      return p.localDescription.sdp;
    } catch (e) { drop(p); throw e; }
  }

  window.__cbtv = { cmd, state, cast, pairToggle: false, setPair: p => { pair = p; if (document.body) drawPair(); } };
  setInterval(tick, 500);
})();
