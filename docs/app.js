// 《怎样把肠道养好？》—— 互动阅读与书末实验室引擎（零外部依赖，离线即开即用）
(function () {
  'use strict';

  const DATA = window.BOOK_INTERACTIVE_DATA || { foods: [], presets: [], quiz: [] };

  // Safe storage wrapper (works even under strict file:// security policies)
  const store = {
    get(k, fallback) {
      try { return localStorage.getItem(k) || fallback; } catch (_) { return fallback; }
    },
    set(k, v) {
      try { localStorage.setItem(k, v); } catch (_) {}
    }
  };

  /* ================= 1. Theme, Font Size & TOC Drawer ================= */
  const htmlEl = document.documentElement;
  const themeBtn = document.getElementById('themeToggle');
  const fontBtn = document.getElementById('fontToggle');
  const tocBtn = document.getElementById('tocToggle');
  const tocClose = document.getElementById('tocClose');
  const tocDrawer = document.getElementById('tocDrawer');
  const tocBackdrop = document.getElementById('tocBackdrop');

  const fontSizes = ['sm', 'md', 'lg'];
  const fontLabels = { sm: '字号·小', md: '字号·中', lg: '字号·大' };

  function applyTheme(t) {
    htmlEl.setAttribute('data-theme', t);
    store.set('gutbook_theme', t);
    if (themeBtn) {
      themeBtn.innerHTML = t === 'dark'
        ? '☀ <span class="btn-label-hide-sm">纸感日间</span>'
        : '☾ <span class="btn-label-hide-sm">护眼夜间</span>';
    }
  }

  function applyFont(sz) {
    htmlEl.setAttribute('data-fontsize', sz);
    store.set('gutbook_font', sz);
    if (fontBtn) {
      fontBtn.innerHTML = `Aa <span class="btn-label-hide-sm">${fontLabels[sz] || '字号·中'}</span>`;
    }
  }

  applyTheme(store.get('gutbook_theme', 'light'));
  applyFont(store.get('gutbook_font', 'md'));

  if (themeBtn) {
    themeBtn.addEventListener('click', () => {
      const next = htmlEl.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      applyTheme(next);
    });
  }

  if (fontBtn) {
    fontBtn.addEventListener('click', () => {
      const cur = htmlEl.getAttribute('data-fontsize') || 'md';
      const next = fontSizes[(fontSizes.indexOf(cur) + 1) % fontSizes.length];
      applyFont(next);
    });
  }

  function setDrawer(open) {
    if (!tocDrawer || !tocBackdrop) return;
    tocDrawer.classList.toggle('open', open);
    tocBackdrop.classList.toggle('open', open);
    tocDrawer.setAttribute('aria-hidden', String(!open));
  }

  if (tocBtn) tocBtn.addEventListener('click', () => setDrawer(true));
  if (tocClose) tocClose.addEventListener('click', () => setDrawer(false));
  if (tocBackdrop) tocBackdrop.addEventListener('click', () => setDrawer(false));
  document.querySelectorAll('.toc-link').forEach(link => {
    link.addEventListener('click', () => setDrawer(false));
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') setDrawer(false);
  });

  /* ================= 2. Scroll Progress & Active Chapter ================= */
  const progressFill = document.getElementById('readingProgress');
  const chapterLabel = document.getElementById('currentChapterLabel');
  const sections = Array.from(document.querySelectorAll('[data-section-title]'));
  const tocLinks = Array.from(document.querySelectorAll('.toc-link'));

  function onScroll() {
    const doc = document.documentElement;
    const scrollTop = window.scrollY || doc.scrollTop;
    const maxScroll = Math.max(1, doc.scrollHeight - window.innerHeight);
    const pct = Math.min(100, Math.max(0, (scrollTop / maxScroll) * 100));
    if (progressFill) progressFill.style.width = pct.toFixed(2) + '%';

    let activeId = sections[0] ? sections[0].id : '';
    let activeTitle = sections[0] ? sections[0].getAttribute('data-section-title') : '';
    for (let i = 0; i < sections.length; i++) {
      const rect = sections[i].getBoundingClientRect();
      if (rect.top <= 140) {
        activeId = sections[i].id;
        activeTitle = sections[i].getAttribute('data-section-title');
      }
    }
    if (chapterLabel && activeTitle) chapterLabel.textContent = activeTitle;
    tocLinks.forEach(a => {
      a.classList.toggle('active', a.getAttribute('href') === '#' + activeId);
    });
  }

  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* ================= 3. Gentle Reveal on Scroll ================= */
  const revealEls = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach(ent => {
        if (ent.isIntersecting) {
          ent.target.classList.add('visible');
          io.unobserve(ent.target);
        }
      });
    }, { threshold: 0.06, rootMargin: '0px 0px -30px 0px' });
    revealEls.forEach(el => io.observe(el));
  } else {
    revealEls.forEach(el => el.classList.add('visible'));
  }

  /* ================= 4. Mount Bespoke SVG Scientific Diagrams ================= */
  document.querySelectorAll('[data-svg-diagram]').forEach(slot => {
    const id = slot.getAttribute('data-svg-diagram');
    if (window.BOOK_DIAGRAMS && typeof window.BOOK_DIAGRAMS[id] === 'function') {
      slot.innerHTML = window.BOOK_DIAGRAMS[id]();
    }
  });

  // Wire light click/keyboard inspection for ISAPP Pillars & Bristol Stool Chart
  document.querySelectorAll('.pillar-node').forEach(node => {
    const activate = () => {
      document.querySelectorAll('.pillar-node').forEach(n => n.classList.remove('is-active'));
      node.classList.add('is-active');
      const box = document.getElementById('pillarDetailBox');
      if (box) {
        box.querySelector('.diagram-note-title').textContent = node.getAttribute('data-title');
        box.querySelector('.diagram-note-text').textContent = node.getAttribute('data-desc');
      }
    };
    node.addEventListener('click', activate);
    node.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); activate(); } });
  });

  document.querySelectorAll('.bristol-item').forEach(item => {
    const activate = () => {
      document.querySelectorAll('.bristol-item').forEach(n => n.classList.remove('is-active'));
      item.classList.add('is-active');
      const box = document.getElementById('bristolDetailBox');
      if (box) {
        box.querySelector('.diagram-note-title').textContent = item.getAttribute('data-title');
        box.querySelector('.diagram-note-text').textContent = item.getAttribute('data-desc');
      }
    };
    item.addEventListener('click', activate);
    item.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); activate(); } });
  });

  /* ================= 5. End-of-Book Module 1: Colon Ecosystem Sandbox ================= */
  (function initColonSimulator() {
    const canvas = document.getElementById('gutCanvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    const fiberSlider = document.getElementById('simFiber');
    const fermSlider = document.getElementById('simFerm');
    const ultraSlider = document.getElementById('simUltra');
    const fiberValEl = document.getElementById('simFiberVal');
    const fermValEl = document.getElementById('simFermVal');
    const ultraValEl = document.getElementById('simUltraVal');
    const pauseBtn = document.getElementById('simPauseBtn');

    const teleMucus = document.getElementById('teleMucus');
    const teleButyrate = document.getElementById('teleButyrate');
    const teleDiversity = document.getElementById('teleDiversity');
    const teleGas = document.getElementById('teleGas');
    const simCaption = document.getElementById('simCaption');
    const presetBtns = document.querySelectorAll('[data-sim-preset]');

    const state = {
      fiber: 78,
      ferm: 72,
      ultra: 20,
      suddenSpike: false,
      running: true,
      t: 0
    };

    const presets = {
      refined: {
        fiber: 15, ferm: 10, ultra: 85, suddenSpike: false,
        caption: '【精制外卖模式】白面和糖油在小肠前半程就被抢光了，大肠餐桌空荡荡的。好菌变少、丁酸跟不上，肠壁那层保护黏液明显变薄，底下的免疫哨兵开始紧张。'
      },
      balanced: {
        fiber: 80, ferm: 75, ultra: 18, suddenSpike: false,
        caption: '【均衡养肠模式】各种植物纤维和发酵食品安安稳稳送到大肠：不同派系的好菌热闹又和气，金色丁酸不断喂饱肠壁上皮细胞，保护性黏液厚厚实实！'
      },
      overload: {
        fiber: 100, ferm: 30, ultra: 10, suddenSpike: true,
        caption: '【突然猛灌纤维模式】平时一天只吃 10 克，今天一口气塞进 45 克豆子和奇亚籽！细菌兴奋得疯狂发酵产气，满肚子冒泡——记得花两三周慢慢加量，顺便多喝水。'
      }
    };

    // Entity pools
    const microbes = [];
    const fibers = [];
    const butyrates = [];
    const bubbles = [];

    const paletteGood = ['#4E7A65', '#5C7B8A', '#D49B42', '#6C9A7F', '#84A59D'];
    const paletteStress = ['#A6634B', '#9E7368', '#8F6A56'];

    function resizeCanvas() {
      const rect = canvas.getBoundingClientRect();
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.max(300, Math.floor(rect.width * dpr));
      canvas.height = Math.max(240, Math.floor(rect.height * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function seedEntities() {
      const w = canvas.getBoundingClientRect().width || 800;
      const h = canvas.getBoundingClientRect().height || 320;
      microbes.length = 0;
      fibers.length = 0;
      butyrates.length = 0;
      bubbles.length = 0;
      for (let i = 0; i < 34; i++) {
        microbes.push({
          x: Math.random() * w,
          y: 28 + Math.random() * (h * 0.45),
          vx: (Math.random() - 0.5) * 0.7,
          vy: (Math.random() - 0.5) * 0.45,
          r: 7 + Math.random() * 6,
          kind: i < 24 ? 'good' : 'opp',
          colorIdx: i % paletteGood.length,
          phase: Math.random() * Math.PI * 2
        });
      }
      for (let i = 0; i < 26; i++) {
        fibers.push({
          x: Math.random() * w,
          y: 18 + Math.random() * (h * 0.42),
          vx: 0.35 + Math.random() * 0.55,
          angle: Math.random() * Math.PI,
          len: 12 + Math.random() * 10
        });
      }
      for (let i = 0; i < 28; i++) {
        butyrates.push({
          x: Math.random() * w,
          y: h * 0.42 + Math.random() * (h * 0.35),
          vy: 0.35 + Math.random() * 0.55,
          r: 2.5 + Math.random() * 2.5
        });
      }
      for (let i = 0; i < 24; i++) {
        bubbles.push({
          x: Math.random() * w,
          y: h * 0.55 - Math.random() * (h * 0.45),
          vy: 0.6 + Math.random() * 0.9,
          r: 4 + Math.random() * 9
        });
      }
    }

    function updateTelemetry() {
      const f = state.fiber / 100;
      const fe = state.ferm / 100;
      const u = state.ultra / 100;
      const mucusScore = Math.max(15, Math.min(98, Math.round(35 + f * 58 - u * 35 + fe * 10)));
      const butyrateScore = Math.max(10, Math.min(98, Math.round(18 + f * 72 + fe * 12 - u * 20)));
      const divScore = Math.max(20, Math.min(98, Math.round(28 + f * 35 + fe * 40 - u * 28)));

      fiberValEl.textContent = state.fiber + '%';
      fermValEl.textContent = state.ferm + '%';
      ultraValEl.textContent = state.ultra + '%';

      teleMucus.textContent = mucusScore >= 70 ? `厚实 (${mucusScore}%)` : mucusScore >= 45 ? `中等 (${mucusScore}%)` : `偏薄告急 (${mucusScore}%)`;
      teleMucus.style.color = mucusScore >= 70 ? '#4E7A65' : mucusScore >= 45 ? '#B88128' : '#C86446';

      teleButyrate.textContent = butyrateScore >= 70 ? `充沛 (${butyrateScore}%)` : butyrateScore >= 45 ? `平稳 (${butyrateScore}%)` : `偏低 (${butyrateScore}%)`;
      teleButyrate.style.color = butyrateScore >= 70 ? '#B88128' : '#61746D';

      teleDiversity.textContent = divScore >= 70 ? `繁茂 (${divScore}%)` : divScore >= 45 ? `一般 (${divScore}%)` : `单一 (${divScore}%)`;
      teleDiversity.style.color = divScore >= 70 ? '#4E7A65' : '#5C7B8A';

      if (state.suddenSpike) {
        teleGas.textContent = '产气偏猛 · 需循序加量';
        teleGas.style.color = '#C86446';
      } else if (mucusScore < 45) {
        teleGas.textContent = '低度炎症警戒';
        teleGas.style.color = '#C86446';
      } else {
        teleGas.textContent = '平和顺畅';
        teleGas.style.color = '#4E7A65';
      }
    }

    function applyPreset(key) {
      const p = presets[key];
      if (!p) return;
      state.fiber = p.fiber;
      state.ferm = p.ferm;
      state.ultra = p.ultra;
      state.suddenSpike = p.suddenSpike;
      fiberSlider.value = p.fiber;
      fermSlider.value = p.ferm;
      ultraSlider.value = p.ultra;
      presetBtns.forEach(b => b.classList.toggle('active', b.getAttribute('data-sim-preset') === key));
      if (simCaption) simCaption.textContent = p.caption;
      updateTelemetry();
    }

    presetBtns.forEach(btn => {
      btn.addEventListener('click', () => applyPreset(btn.getAttribute('data-sim-preset')));
    });

    function onManualSlider() {
      state.fiber = Number(fiberSlider.value);
      state.ferm = Number(fermSlider.value);
      state.ultra = Number(ultraSlider.value);
      state.suddenSpike = state.fiber >= 95 && state.ferm < 45;
      presetBtns.forEach(b => b.classList.remove('active'));
      if (simCaption) {
        if (state.suddenSpike) {
          simCaption.textContent = '自定义模式：纤维一下子拉满容易让菌群突然大量产气，建议循序渐进加量、配足饮水并搭配温和发酵食品。';
        } else if (state.fiber >= 65 && state.ultra <= 35) {
          simCaption.textContent = '自定义模式：膳食纤维和发酵食品配合良好，丁酸持续为肠壁供能，黏液防火墙保持健康厚度。';
        } else if (state.fiber <= 30 || state.ultra >= 65) {
          simCaption.textContent = '自定义模式：大肠纤维供应偏少或超加工负担较重，友好菌活力下降，黏液层承受侵蚀压力。';
        } else {
          simCaption.textContent = '自定义模式：处于日常过渡状态——再多添一盘深色蔬菜或一碗杂粮，就能明显推高丁酸与屏障厚度！';
        }
      }
      updateTelemetry();
    }

    [fiberSlider, fermSlider, ultraSlider].forEach(sl => sl.addEventListener('input', onManualSlider));

    if (pauseBtn) {
      pauseBtn.addEventListener('click', () => {
        state.running = !state.running;
        pauseBtn.textContent = state.running ? '⏸ 暂停动画' : '▶ 继续动画';
      });
    }

    function drawFrame() {
      const w = canvas.getBoundingClientRect().width;
      const h = canvas.getBoundingClientRect().height;
      if (state.running) state.t += 0.02;

      const f = state.fiber / 100;
      const fe = state.ferm / 100;
      const u = state.ultra / 100;
      const health = Math.max(0, Math.min(1, 0.25 + f * 0.65 + fe * 0.2 - u * 0.45));

      // 1. Background Lumen
      ctx.fillStyle = '#FAF6EE';
      ctx.fillRect(0, 0, w, h);

      // Epithelial floor height & dynamic mucus thickness
      const cellTop = h - 56;
      const mucusH = 14 + health * 52;
      const mucusTop = cellTop - mucusH;

      // 2. Gas bubbles when suddenSpike
      if (state.suddenSpike) {
        bubbles.forEach(b => {
          if (state.running) {
            b.y -= b.vy;
            b.x += Math.sin(state.t * 2 + b.r) * 0.4;
            if (b.y < 14) { b.y = mucusTop - 6; b.x = Math.random() * w; }
          }
          ctx.beginPath();
          ctx.arc(b.x, b.y, b.r, 0, Math.PI * 2);
          ctx.fillStyle = 'rgba(212, 155, 66, 0.18)';
          ctx.strokeStyle = 'rgba(200, 100, 70, 0.45)';
          ctx.lineWidth = 1.2;
          ctx.fill();
          ctx.stroke();
        });
      }

      // 3. Dietary Fiber strands floating in lumen
      const activeFibers = Math.round(fibers.length * f);
      for (let i = 0; i < activeFibers; i++) {
        const fb = fibers[i];
        if (state.running) {
          fb.x += fb.vx;
          fb.y += Math.sin(state.t + i) * 0.25;
          if (fb.x > w + 20) fb.x = -20;
          if (fb.y > mucusTop - 16) fb.y = 24;
        }
        ctx.save();
        ctx.translate(fb.x, fb.y);
        ctx.rotate(fb.angle + Math.sin(state.t + i) * 0.08);
        ctx.fillStyle = i % 2 === 0 ? '#D49B42' : '#4E7A65';
        ctx.beginPath();
        ctx.roundRect(-fb.len / 2, -3.5, fb.len, 7, 3.5);
        ctx.fill();
        ctx.restore();
      }

      // 4. Mucus Protective Barrier (Wavy Soft Sage Band)
      ctx.beginPath();
      ctx.moveTo(0, cellTop);
      ctx.lineTo(0, mucusTop);
      for (let x = 0; x <= w; x += 24) {
        const wave = Math.sin(x * 0.02 + state.t) * (state.suddenSpike ? 4 : 2.5);
        ctx.lineTo(x, mucusTop + wave);
      }
      ctx.lineTo(w, cellTop);
      ctx.closePath();
      const grad = ctx.createLinearGradient(0, mucusTop, 0, cellTop);
      if (health > 0.45) {
        grad.addColorStop(0, 'rgba(78, 122, 101, 0.18)');
        grad.addColorStop(1, 'rgba(78, 122, 101, 0.42)');
      } else {
        grad.addColorStop(0, 'rgba(200, 100, 70, 0.16)');
        grad.addColorStop(1, 'rgba(200, 100, 70, 0.34)');
      }
      ctx.fillStyle = grad;
      ctx.fill();

      // Label inside mucus layer
      ctx.fillStyle = health > 0.45 ? '#26533E' : '#963A20';
      ctx.font = '600 11.5px "PingFang SC", sans-serif';
      ctx.fillText(health > 0.45 ? '无菌内层黏液防火墙（保护肠壁）' : '黏液变薄警告 · 细菌逼近肠壁', 14, cellTop - Math.max(8, mucusH * 0.36));

      // 5. Golden Butyrate Sparkles drifting down into epithelial cells
      const activeButyrate = Math.round(butyrates.length * Math.max(0.1, f * 0.85 + fe * 0.2));
      for (let i = 0; i < activeButyrate; i++) {
        const bt = butyrates[i];
        if (state.running) {
          bt.y += bt.vy;
          if (bt.y > cellTop + 26) {
            bt.y = Math.max(30, mucusTop - 36);
            bt.x = Math.random() * w;
          }
        }
        ctx.beginPath();
        ctx.arc(bt.x, bt.y, bt.r, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(212, 155, 66, 0.88)';
        ctx.fill();
      }

      // 6. Microbes (Good vs Opportunistic)
      const activeGood = Math.round(24 * Math.max(0.25, 0.25 + f * 0.45 + fe * 0.4 - u * 0.25));
      const activeOpp = Math.round(10 * Math.max(0.15, 0.15 + u * 0.85 - f * 0.2));

      microbes.forEach((m, idx) => {
        const isGood = m.kind === 'good';
        if (isGood && idx >= activeGood) return;
        if (!isGood && (idx - 24) >= activeOpp) return;

        if (state.running) {
          m.x += m.vx;
          m.y += m.vy + Math.sin(state.t * 1.4 + m.phase) * 0.22;
          if (m.x < 16) { m.x = 16; m.vx *= -1; }
          if (m.x > w - 16) { m.x = w - 16; m.vx *= -1; }
          // When fiber is starving, microbes creep down toward mucus!
          const floorLimit = health < 0.4 ? cellTop - 10 : mucusTop - 10;
          if (m.y < 24) { m.y = 24; m.vy = Math.abs(m.vy); }
          if (m.y > floorLimit) { m.y = floorLimit; m.vy = -Math.abs(m.vy); }
        }

        ctx.save();
        ctx.translate(m.x, m.y);
        ctx.fillStyle = isGood
          ? paletteGood[(m.colorIdx + (fe > 0.5 ? idx : 0)) % paletteGood.length]
          : paletteStress[idx % paletteStress.length];
        ctx.strokeStyle = '#1E352F';
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        if (idx % 2 === 0) {
          ctx.ellipse(0, 0, m.r * 1.3, m.r * 0.85, 0, 0, Math.PI * 2);
        } else {
          ctx.arc(0, 0, m.r, 0, Math.PI * 2);
        }
        ctx.fill();
        ctx.stroke();

        // Cute subtle eyes
        ctx.fillStyle = '#FAF6EE';
        ctx.beginPath();
        ctx.arc(-m.r * 0.35, -1, 1.4, 0, Math.PI * 2);
        ctx.arc(m.r * 0.35, -1, 1.4, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      });

      // 7. Intestinal Epithelial Cells Wall at bottom
      const cellCount = Math.max(7, Math.floor(w / 54));
      const gap = health < 0.4 ? 6 : 2;
      const cellW = (w - 16 - (cellCount - 1) * gap) / cellCount;
      for (let i = 0; i < cellCount; i++) {
        const cx = 8 + i * (cellW + gap);
        ctx.fillStyle = health > 0.45 ? '#ECC6B1' : '#E7A792';
        ctx.strokeStyle = '#C86446';
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.roundRect(cx, cellTop, cellW, 48, 8);
        ctx.fill();
        ctx.stroke();

        // Nucleus
        ctx.fillStyle = 'rgba(200, 100, 70, 0.32)';
        ctx.beginPath();
        ctx.ellipse(cx + cellW / 2, cellTop + 28, cellW * 0.2, 9, 0, 0, Math.PI * 2);
        ctx.fill();

        // Tight Junction clamp when healthy
        if (i < cellCount - 1 && health >= 0.45) {
          ctx.fillStyle = '#4E7A65';
          ctx.fillRect(cx + cellW - 1, cellTop + 9, gap + 2, 11);
        }
      }

      // Subtle legend pill top-right
      ctx.fillStyle = 'rgba(253, 251, 247, 0.88)';
      ctx.strokeStyle = '#E4DACB';
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.roundRect(w - 234, 10, 222, 28, 14);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = '#1E352F';
      ctx.font = '600 11px "PingFang SC", sans-serif';
      ctx.fillText('● 纤维条   ● 金色丁酸   ● 肠道菌群', w - 222, 28);

      requestAnimationFrame(drawFrame);
    }

    resizeCanvas();
    seedEntities();
    applyPreset('balanced');
    window.addEventListener('resize', () => { resizeCanvas(); });
    requestAnimationFrame(drawFrame);
  })();

  /* ================= 6. End-of-Book Module 2: Dietary Fiber Estimator ================= */
  (function initFiberEstimator() {
    const grid = document.getElementById('foodGrid');
    if (!grid || !DATA.foods.length) return;

    const qty = {};
    let activeCat = 'all';

    const totalEl = document.getElementById('fiberTotalNum');
    const barFill = document.getElementById('fiberBarFill');
    const plantEl = document.getElementById('plantCountNum');
    const fermEl = document.getElementById('fermCountNum');
    const adviceEl = document.getElementById('fiberAdviceBox');
    const presetRow = document.getElementById('fiberPresetRow');
    const resetBtn = document.getElementById('fiberResetBtn');

    // Render presets
    if (presetRow && DATA.presets) {
      presetRow.innerHTML = DATA.presets.map(p =>
        `<button type="button" class="chip-btn" data-food-preset="${p.id}" title="${p.desc}">${p.name}</button>`
      ).join('');
      presetRow.querySelectorAll('[data-food-preset]').forEach(btn => {
        btn.addEventListener('click', () => {
          const preset = DATA.presets.find(p => p.id === btn.getAttribute('data-food-preset'));
          if (!preset) return;
          Object.keys(qty).forEach(k => delete qty[k]);
          Object.assign(qty, preset.items);
          presetRow.querySelectorAll('.chip-btn').forEach(b => b.classList.toggle('active', b === btn));
          renderFoods();
          updateStats();
        });
      });
    }

    // Category tabs
    document.querySelectorAll('[data-food-cat]').forEach(tab => {
      tab.addEventListener('click', () => {
        activeCat = tab.getAttribute('data-food-cat');
        document.querySelectorAll('[data-food-cat]').forEach(t => t.classList.toggle('active', t === tab));
        renderFoods();
      });
    });

    if (resetBtn) {
      resetBtn.addEventListener('click', () => {
        Object.keys(qty).forEach(k => delete qty[k]);
        if (presetRow) presetRow.querySelectorAll('.chip-btn').forEach(b => b.classList.remove('active'));
        renderFoods();
        updateStats();
      });
    }

    function updateStats() {
      let totalFiber = 0;
      let plantCount = 0;
      let fermCount = 0;
      DATA.foods.forEach(f => {
        const q = qty[f.id] || 0;
        if (q > 0) {
          totalFiber += f.fiber * q;
          if (f.plant) plantCount += 1;
          if (f.fermented) fermCount += q;
        }
      });

      const rounded = Math.round(totalFiber * 10) / 10;
      totalEl.innerHTML = `${rounded.toFixed(1)}<small>克 / 目标 25–30g</small>`;
      const pct = Math.min(100, (rounded / 30) * 100);
      barFill.style.width = pct.toFixed(1) + '%';
      plantEl.textContent = `${plantCount} 种`;
      fermEl.textContent = `${fermCount} 份`;

      let msg = '';
      if (rounded === 0) {
        msg = '点一下上面的常见餐单，或者按你今天吃过的饭菜逐项加减，看看自己给肚子里的 38 万亿房客送去了多少克口粮。';
      } else if (rounded < 15) {
        msg = `今天大约吃到 ${rounded.toFixed(1)} 克，跟大多数国人的日常均值（10 克上下）差不多，离 25–30 克的目标还差 ${(25 - rounded).toFixed(1)} 克。别急着一步到位，明天先挑最顺手的一步改：比如午饭换杂粮饭，或者多加一盘深绿青菜，花两三周慢慢加上去、同步多喝水，肚子才不会胀。`;
      } else if (rounded < 25) {
        msg = `已经比大多数人吃得好不少啦！现在大约 ${rounded.toFixed(1)} 克，离 25 克线就差临门一脚（约 ${(25 - rounded).toFixed(1)} 克）：下午啃一颗带皮苹果、加一小碟泡发黑木耳，或者往酸奶里撒一勺奇亚籽，立马轻松够线。`;
      } else if (rounded <= 38) {
        msg = `🎉 稳稳进入 25–30 克以上的舒服区间啦！今天已经凑齐 ${plantCount} 种植物${fermCount > 0 ? `，还顺手搭了 ${fermCount} 份天然发酵食品` : '（如果再配一小碗无糖酸奶或几筷子自然泡菜就更赞了）'}，肚子里的好菌正在踏踏实实帮你造丁酸呢。`;
      } else {
        msg = `今天的纤维量相当充沛（${rounded.toFixed(1)} 克，${plantCount} 种植物）！如果你平时已经吃习惯了，非常棒；如果是刚突然加量，记得多喝点温水，要是觉得肚子发胀，稍微慢一点加量就好。`;
      }
      adviceEl.textContent = msg;
    }

    function renderFoods() {
      const list = activeCat === 'all'
        ? DATA.foods
        : DATA.foods.filter(f => f.category === activeCat);

      grid.innerHTML = list.map(f => {
        const q = qty[f.id] || 0;
        return `
          <div class="food-card ${q > 0 ? 'has-qty' : ''}" data-fid="${f.id}">
            <div class="food-info">
              <span class="food-name">${f.name}</span>
              <span class="food-meta">${f.unit} · <strong>${f.fiber}g</strong> · ${f.type}</span>
            </div>
            <div class="food-stepper">
              <button type="button" class="step-btn" data-act="dec" data-id="${f.id}" aria-label="减少${f.name}">−</button>
              <span class="step-qty">${q}</span>
              <button type="button" class="step-btn" data-act="inc" data-id="${f.id}" aria-label="增加${f.name}">+</button>
            </div>
          </div>
        `;
      }).join('');

      grid.querySelectorAll('.step-btn').forEach(btn => {
        btn.addEventListener('click', () => {
          const id = btn.getAttribute('data-id');
          const act = btn.getAttribute('data-act');
          const cur = qty[id] || 0;
          qty[id] = act === 'inc' ? Math.min(6, cur + 1) : Math.max(0, cur - 1);
          if (presetRow) presetRow.querySelectorAll('.chip-btn').forEach(b => b.classList.remove('active'));
          renderFoods();
          updateStats();
        });
      });
    }

    // Load the relatable "轻改良工作日" preset by default or start clean? Start with "典型外卖上班族" so reader immediately sees how low 10g looks!
    if (DATA.presets && DATA.presets[0]) {
      Object.assign(qty, DATA.presets[0].items);
      const firstBtn = presetRow && presetRow.querySelector('[data-food-preset="office"]');
      if (firstBtn) firstBtn.classList.add('active');
    }
    renderFoods();
    updateStats();
  })();

  /* ================= 7. End-of-Book Module 3: Common Myths Quiz ================= */
  (function initMythsQuiz() {
    const listEl = document.getElementById('quizList');
    if (!listEl || !DATA.quiz.length) return;

    const progressEl = document.getElementById('quizProgressText');
    const summaryEl = document.getElementById('quizSummary');
    const retryBtn = document.getElementById('quizRetryBtn');
    const answered = {};

    function updateSummary() {
      const total = DATA.quiz.length;
      const done = Object.keys(answered).length;
      const right = Object.values(answered).filter(Boolean).length;
      if (progressEl) progressEl.textContent = `已完成 ${done} / ${total} 题 · 答对 ${right} 题`;

      if (done === total && summaryEl) {
        let rank = '';
        let desc = '';
        if (right >= 9) {
          rank = '🏆 38 万亿房客认证的“五星级房东”';
          desc = '你已经练就了火眼金睛，既懂肠道微生态的底层科学，又能轻松识破网红营销话术！';
        } else if (right >= 6) {
          rank = '🌿 稳步进阶的“花园园艺师”';
          desc = '大部分核心概念都牢牢掌握了，回头再扫一眼刚才踩坑的那几道解析，明天买菜点单就能更游刃有余！';
        } else {
          rank = '🌱 刚刚推开大门的“肠道新朋友”';
          desc = '这正是这本小书存在的意义！很多听起来像常识的说法其实都是流行多年的误区，现在记住了就稳赚不赔。';
        }
        summaryEl.querySelector('h4').textContent = `最终得分：${right} / ${total} · ${rank}`;
        summaryEl.querySelector('p').textContent = desc;
        summaryEl.classList.add('show');
      } else if (summaryEl) {
        summaryEl.classList.remove('show');
      }
    }

    function renderQuiz() {
      listEl.innerHTML = DATA.quiz.map((q, idx) => `
        <div class="quiz-card" id="quiz-card-${q.id}">
          <span class="quiz-qnum">第 ${idx + 1} 题 / 共 ${DATA.quiz.length} 题</span>
          <p class="quiz-statement">${q.statement}</p>
          <div class="quiz-btns">
            <button type="button" class="quiz-choice" data-qid="${q.id}" data-val="true">✔ 我觉得这是真的</button>
            <button type="button" class="quiz-choice" data-qid="${q.id}" data-val="false">✕ 我觉得这是误区</button>
          </div>
          <div class="quiz-feedback" id="quiz-fb-${q.id}">
            <div class="quiz-feedback-head">
              <span class="tier-pill tier-consensus">${q.badge}</span>
              <strong class="evidence-topic">${q.answerTitle}</strong>
            </div>
            <p>${q.explanation}</p>
          </div>
        </div>
      `).join('');

      listEl.querySelectorAll('.quiz-choice').forEach(btn => {
        btn.addEventListener('click', () => {
          const qid = btn.getAttribute('data-qid');
          if (qid in answered) return;
          const q = DATA.quiz.find(item => item.id === qid);
          const userVal = btn.getAttribute('data-val') === 'true';
          const isRight = userVal === q.isTrue;
          answered[qid] = isRight;

          const card = document.getElementById('quiz-card-' + qid);
          const fb = document.getElementById('quiz-fb-' + qid);
          card.classList.add(isRight ? 'answered-right' : 'answered-wrong');
          btn.classList.add(isRight ? 'chosen-correct' : 'chosen-wrong');
          card.querySelectorAll('.quiz-choice').forEach(b => { b.disabled = true; });
          fb.classList.add('show');
          updateSummary();
        });
      });
      updateSummary();
    }

    if (retryBtn) {
      retryBtn.addEventListener('click', () => {
        Object.keys(answered).forEach(k => delete answered[k]);
        renderQuiz();
      });
    }

    renderQuiz();
  })();
})();
