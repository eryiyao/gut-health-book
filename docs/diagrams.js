// 6 Bespoke Stylistically-Unified SVG Scientific Diagrams & Finale Illustration
// Palette locked to book art bible:
// Paper Cream #FAF6EE | Warm Linen #F2EBE0 | Forest Ink #1E352F
// Terracotta #C86446 | Sage #4E7A65 | Honey Ochre #D49B42 | Slate Blue #5C7B8A

window.BOOK_DIAGRAMS = {
  // 图 03 · ISAPP 2026 肠道健康六大支柱（支持轻点击探索，不打断阅读）
  svg_pillars: function () {
    const pillars = [
      { id: 'microbiome', name: '肠道菌群', sub: 'Microbiome', x: 380, y: 78, color: '#4E7A65', desc: '种类丰富、富有弹性，能在日常波动后迅速恢复稳态，并持续产出短链脂肪酸等有益代谢物。' },
      { id: 'barrier', name: '肠屏障功能', sub: 'Gut Barrier', x: 615, y: 175, color: '#C86446', desc: '由黏液防火墙与紧密相连的肠上皮细胞组成，精准放行营养，同时将病菌与大分子毒素挡在门外。' },
      { id: 'motility', name: '蠕动与分泌', sub: 'GI Physiology', x: 615, y: 345, color: '#D49B42', desc: '胃酸、胆汁、消化酶按节律分泌，平滑肌平稳推进，带来规律、轻松、不费力的排便体验。' },
      { id: 'gutbrain', name: '肠—脑轴', sub: 'Gut-Brain Axis', x: 380, y: 442, color: '#5C7B8A', desc: '肠神经系统与大脑通过迷走神经和激素双向对话，情绪与痛觉敏感度处于和谐不“过激”的状态。' },
      { id: 'immune', name: '免疫平衡', sub: 'Immune Function', x: 145, y: 345, color: '#B56B55', desc: '驻扎着人体约 70% 的免疫细胞，能精准识别致病外敌，同时对日常食物与友好菌保持宽容、不乱发炎。' },
      { id: 'metabolism', name: '代谢支持', sub: 'Metabolism', x: 145, y: 175, color: '#5A856D', desc: '通过发酵产物（如丁酸）与饱腹激素（GLP-1、PYY）协同调控血糖、血脂与全身能量平衡。' }
    ];

    const lines = pillars.map(p =>
      `<line x1="380" y1="260" x2="${p.x}" y2="${p.y}" stroke="${p.color}" stroke-width="2" stroke-dasharray="5 5" opacity="0.45"/>`
    ).join('');

    const nodes = pillars.map((p, idx) => `
      <g class="pillar-node ${idx === 0 ? 'is-active' : ''}" data-pillar="${p.id}" data-title="${p.name}（${p.sub}）" data-desc="${p.desc}" tabindex="0" role="button" aria-label="${p.name}" style="cursor:pointer">
        <rect x="${p.x - 98}" y="${p.y - 34}" width="196" height="68" rx="18" fill="#FDFBF7" stroke="${p.color}" stroke-width="2.2" class="pillar-box"/>
        <circle cx="${p.x - 72}" cy="${p.y}" r="11" fill="${p.color}" opacity="0.18"/>
        <circle cx="${p.x - 72}" cy="${p.y}" r="5.5" fill="${p.color}"/>
        <text x="${p.x + 8}" y="${p.y - 4}" text-anchor="middle" font-size="16" font-weight="700" fill="#1E352F">${p.name}</text>
        <text x="${p.x + 8}" y="${p.y + 17}" text-anchor="middle" font-size="11.5" fill="#687A73" letter-spacing="0.4">${p.sub}</text>
      </g>
    `).join('');

    return `
      <div class="diagram-card diagram-pillars" data-diagram="pillars">
        <div class="diagram-header">
          <span class="diagram-badge badge-consensus">ISAPP 2026 国际共识</span>
          <span class="diagram-hint">点击任意支柱查看核心含义</span>
        </div>
        <svg viewBox="0 0 760 520" class="diagram-svg" role="img" aria-label="ISAPP 2026 肠道健康六大支柱示意图">
          <defs>
            <radialGradient id="pillarGlow" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stop-color="#E6B89C" stop-opacity="0.28"/>
              <stop offset="100%" stop-color="#FAF6EE" stop-opacity="0"/>
            </radialGradient>
          </defs>
          <rect width="760" height="520" rx="16" fill="#FAF6EE"/>
          <circle cx="380" cy="260" r="210" fill="url(#pillarGlow)"/>
          <polygon points="380,84 590,175 590,345 380,436 170,345 170,175" fill="none" stroke="#D5C8B8" stroke-width="1.5" stroke-dasharray="3 6"/>
          ${lines}
          <!-- Center Medallion -->
          <circle cx="380" cy="260" r="82" fill="#1E352F" stroke="#D49B42" stroke-width="3"/>
          <circle cx="380" cy="260" r="73" fill="none" stroke="#FAF6EE" stroke-width="1" stroke-dasharray="3 4" opacity="0.5"/>
          <text x="380" y="242" text-anchor="middle" font-size="19" font-weight="700" fill="#FAF6EE">肠道健康</text>
          <text x="380" y="266" text-anchor="middle" font-size="12" fill="#E6B89C">功能正常 · 无活动性疾病</text>
          <text x="380" y="284" text-anchor="middle" font-size="12" fill="#E6B89C">无困扰生活的胃肠症状</text>
          ${nodes}
        </svg>
        <div class="diagram-note-box" id="pillarDetailBox">
          <strong class="diagram-note-title">肠道菌群（Microbiome）</strong>
          <p class="diagram-note-text">种类丰富、富有弹性，能在日常波动后迅速恢复稳态，并持续产出短链脂肪酸等有益代谢物。</p>
        </div>
      </div>
    `;
  },

  // 图 04 · 布里斯托大便分类与“金发姑娘区间”
  svg_bristol: function () {
    const types = [
      { n: 1, title: '1 型 · 干硬坚果粒', zone: '偏慢 / 便秘', color: '#B85D43', tip: '在结肠停留过久、水分被过度吸收。常提示膳食纤维或饮水不足、缺乏活动，细菌易转向发酵蛋白质。' },
      { n: 2, title: '2 型 · 凹凸硬块条', zone: '轻度偏慢', color: '#C87846', tip: '排便常感费力，处于便秘边缘。可循序增加燕麦、绿叶菜、猕猴桃等纤维与饮水。' },
      { n: 3, title: '3 型 · 微裂香肠状', zone: '理想区间', color: '#4E7A65', tip: '非常健康的正常形态！含水量与纤维结构良好，排便顺畅不费力。' },
      { n: 4, title: '4 型 · 光滑香蕉状', zone: '黄金模范生', color: '#3D6B55', tip: '消化科医生眼中的教科书级完美形态：柔软顺滑、排空轻松、易于擦净。' },
      { n: 5, title: '5 型 · 柔软小团块', zone: '偏软 / 纤维略少', color: '#D49B42', tip: '边缘清晰的柔软断块，偶发属正常；若长期偏软，可适当增加可溶性纤维帮助塑形。' },
      { n: 6, title: '6 型 · 蓬松糊状', zone: '轻度腹泻', color: '#5C7B8A', tip: '通过结肠速度偏快，水分来不及充分吸收。可能受饮食刺激、压力或轻度肠胃不适影响。' },
      { n: 7, title: '7 型 · 完全水样', zone: '明显腹泻', color: '#476270', tip: '几乎无固体形态。需注意补水与电解质；若持续超过数日、伴发热或便血，应及时就医。' }
    ];

    const shapes = [
      // Type 1: separate hard lumps
      `<g fill="#8B5A3C" stroke="#1E352F" stroke-width="1.3">
        <circle cx="-18" cy="-6" r="7"/><circle cx="0" cy="-10" r="6.5"/><circle cx="17" cy="-4" r="7.5"/>
        <circle cx="-9" cy="9" r="6.5"/><circle cx="10" cy="10" r="6"/>
      </g>`,
      // Type 2: lumpy sausage
      `<g fill="#9A6440" stroke="#1E352F" stroke-width="1.3">
        <path d="M-28,0 C-28,-11 -16,-14 -8,-9 C0,-15 12,-14 18,-7 C26,-10 32,-2 28,6 C24,13 13,13 6,9 C-2,15 -14,13 -20,8 C-27,10 -28,4 -28,0 Z"/>
        <circle cx="-14" cy="-2" r="2.2" fill="#7B4B2E" stroke="none"/><circle cx="4" cy="2" r="2.4" fill="#7B4B2E" stroke="none"/><circle cx="17" cy="-1" r="2" fill="#7B4B2E" stroke="none"/>
      </g>`,
      // Type 3: sausage with cracks
      `<g fill="#8E6743" stroke="#1E352F" stroke-width="1.3">
        <rect x="-30" y="-10" width="60" height="20" rx="10"/>
        <path d="M-16,-10 L-12,-2 M-2,10 L3,2 M14,-10 L11,-1" stroke="#4D3622" stroke-width="1.4" fill="none"/>
      </g>`,
      // Type 4: smooth banana (star!)
      `<g>
        <path d="M-31,4 C-22,-11 18,-13 31,2 C33,5 30,11 24,10 C12,3 -14,4 -25,11 C-30,13 -33,8 -31,4 Z" fill="#8C6B42" stroke="#1E352F" stroke-width="1.4"/>
        <path d="M-16,-1 C-4,-6 10,-6 20,-1" stroke="#FAF6EE" stroke-width="1.5" stroke-linecap="round" opacity="0.45" fill="none"/>
      </g>`,
      // Type 5: soft blobs
      `<g fill="#A87E4E" stroke="#1E352F" stroke-width="1.2">
        <ellipse cx="-19" cy="-2" rx="11" ry="8"/><ellipse cx="3" cy="-5" rx="10" ry="7.5"/><ellipse cx="19" cy="5" rx="11" ry="7.5"/><ellipse cx="-4" cy="9" rx="9" ry="6"/>
      </g>`,
      // Type 6: mushy ragged
      `<g fill="#B58E5A" stroke="#1E352F" stroke-width="1.1">
        <path d="M-28,6 C-31,-3 -20,-8 -12,-6 C-6,-13 8,-12 13,-4 C22,-8 31,-1 27,7 C23,13 11,11 3,12 C-7,15 -24,13 -28,6 Z"/>
      </g>`,
      // Type 7: watery
      `<g fill="#5C7B8A" opacity="0.72" stroke="#1E352F" stroke-width="1.1">
        <path d="M-30,4 C-24,-6 -10,-9 0,-6 C12,-10 26,-5 30,4 C32,10 18,13 0,12 C-18,13 -33,10 -30,4 Z"/>
        <path d="M-18,2 Q-8,-2 2,2 T20,2" fill="none" stroke="#FAF6EE" stroke-width="1.4" opacity="0.7"/>
      </g>`
    ];

    const cells = types.map((t, i) => {
      const cx = 62 + i * 106;
      const isGolden = t.n === 3 || t.n === 4;
      return `
        <g class="bristol-item ${t.n === 4 ? 'is-active' : ''}" data-bristol="${t.n}" data-title="${t.title} · ${t.zone}" data-desc="${t.tip}" tabindex="0" role="button" style="cursor:pointer">
          <rect x="${cx - 47}" y="58" width="94" height="148" rx="14" fill="${isGolden ? '#EFF5F0' : '#FDFBF7'}" stroke="${isGolden ? '#4E7A65' : '#DDD2C2'}" stroke-width="${isGolden ? '2.2' : '1.4'}" class="bristol-card"/>
          ${isGolden ? `<rect x="${cx - 32}" y="46" width="64" height="20" rx="10" fill="#4E7A65"/><text x="${cx}" y="60" text-anchor="middle" font-size="10.5" font-weight="700" fill="#FAF6EE">理想形态</text>` : ''}
          <text x="${cx}" y="86" text-anchor="middle" font-size="15" font-weight="700" fill="${t.color}">${t.n} 型</text>
          <g transform="translate(${cx}, 126)">${shapes[i]}</g>
          <text x="${cx}" y="175" text-anchor="middle" font-size="11.5" font-weight="600" fill="#1E352F">${t.title.split('· ')[1]}</text>
          <text x="${cx}" y="194" text-anchor="middle" font-size="10.5" fill="${t.color}">${t.zone}</text>
        </g>
      `;
    }).join('');

    return `
      <div class="diagram-card diagram-bristol" data-diagram="bristol">
        <div class="diagram-header">
          <span class="diagram-badge badge-correlation">临床工具 + 2024 金发姑娘区间</span>
          <span class="diagram-hint">点击 1–7 型卡片查看解读</span>
        </div>
        <svg viewBox="0 0 760 326" class="diagram-svg" role="img" aria-label="布里斯托大便分类与排便频率金发姑娘区间示意图">
          <rect width="760" height="326" rx="16" fill="#FAF6EE"/>
          <text x="380" y="28" text-anchor="middle" font-size="15" font-weight="700" fill="#1E352F">布里斯托大便分类（Bristol Stool Scale）与肠道通过速度</text>
          ${cells}
          <!-- Goldilocks Frequency Bar -->
          <rect x="26" y="226" width="708" height="82" rx="14" fill="#F2EBE0" stroke="#DDD2C2" stroke-width="1.2"/>
          <text x="44" y="250" font-size="12.5" font-weight="700" fill="#1E352F">排便频率与代谢节律（2024 年 Cell Reports Medicine 1,400+ 人群观察）</text>
          <!-- Three segments -->
          <rect x="38" y="262" width="218" height="32" rx="8" fill="#F5E3DC" stroke="#C86446" stroke-width="1.2"/>
          <text x="147" y="282" text-anchor="middle" font-size="10.8" font-weight="600" fill="#9E4228">过慢(≤2次/周)：易产蛋白发酵毒素</text>

          <rect x="266" y="262" width="228" height="32" rx="8" fill="#DFECE4" stroke="#4E7A65" stroke-width="1.8"/>
          <text x="380" y="282" text-anchor="middle" font-size="11.5" font-weight="700" fill="#2A5440">★ 金发姑娘区间：每天 1–2 次</text>

          <rect x="504" y="262" width="218" height="32" rx="8" fill="#E3ECF0" stroke="#5C7B8A" stroke-width="1.2"/>
          <text x="613" y="282" text-anchor="middle" font-size="10.8" font-weight="600" fill="#3D5A68">过快(频繁腹泻)：扰动菌群与稳态</text>
        </svg>
        <div class="diagram-note-box" id="bristolDetailBox">
          <strong class="diagram-note-title">4 型 · 光滑香蕉状 · 黄金模范生</strong>
          <p class="diagram-note-text">消化科医生眼中的教科书级完美形态：柔软顺滑、排空轻松、易于擦净。</p>
        </div>
      </div>
    `;
  },

  // 图 09 · 膳食纤维、丁酸与结肠黏液防火墙对比图
  svg_mucus_scfa: function () {
    return `
      <div class="diagram-card">
        <div class="diagram-header">
          <span class="diagram-badge badge-rct">机制图解 · 城墙保卫战</span>
          <span class="diagram-hint">高纤维滋养态 vs 长期缺纤态</span>
        </div>
        <svg viewBox="0 0 760 440" class="diagram-svg" role="img" aria-label="膳食纤维发酵产丁酸保护结肠黏液层与缺纤维导致黏液变薄的对比剖面图">
          <rect width="760" height="440" rx="16" fill="#FAF6EE"/>

          <!-- LEFT PANEL: High Fiber -->
          <g transform="translate(18, 18)">
            <rect width="354" height="404" rx="16" fill="#FDFBF7" stroke="#4E7A65" stroke-width="2"/>
            <rect width="354" height="42" rx="16" fill="#4E7A65"/>
            <rect y="22" width="354" height="20" fill="#4E7A65"/>
            <text x="177" y="27" text-anchor="middle" font-size="15" font-weight="700" fill="#FAF6EE">充足膳食纤维：城墙稳固</text>

            <!-- Lumen space -->
            <text x="18" y="66" font-size="11.5" font-weight="700" fill="#4E7A65">① 结肠肠腔（纤维充足）</text>
            <!-- Fiber particles -->
            <g opacity="0.9">
              <rect x="34" y="78" width="24" height="9" rx="4.5" fill="#D49B42" transform="rotate(-12 46 82)"/>
              <rect x="115" y="74" width="28" height="9" rx="4.5" fill="#4E7A65" transform="rotate(14 129 78)"/>
              <rect x="210" y="80" width="26" height="9" rx="4.5" fill="#D49B42" transform="rotate(-8 223 84)"/>
              <rect x="285" y="75" width="24" height="9" rx="4.5" fill="#4E7A65" transform="rotate(18 297 79)"/>
            </g>
            <!-- Friendly diverse microbes -->
            <g>
              <ellipse cx="78" cy="120" rx="18" ry="11" fill="#4E7A65" stroke="#1E352F" stroke-width="1.3"/>
              <circle cx="72" cy="118" r="1.8" fill="#FAF6EE"/><circle cx="82" cy="118" r="1.8" fill="#FAF6EE"/>
              <circle cx="152" cy="114" r="13" fill="#5C7B8A" stroke="#1E352F" stroke-width="1.3"/>
              <circle cx="148" cy="112" r="1.7" fill="#FAF6EE"/><circle cx="156" cy="112" r="1.7" fill="#FAF6EE"/>
              <ellipse cx="235" cy="122" rx="19" ry="10" fill="#D49B42" stroke="#1E352F" stroke-width="1.3"/>
              <circle cx="230" cy="120" r="1.7" fill="#1E352F"/><circle cx="240" cy="120" r="1.7" fill="#1E352F"/>
              <circle cx="305" cy="114" r="12" fill="#6F9A7E" stroke="#1E352F" stroke-width="1.3"/>
            </g>
            <text x="177" y="152" text-anchor="middle" font-size="11.5" fill="#355847">友好菌发酵纤维 → 源源不断产出「丁酸」</text>

            <!-- Thick Outer & Inner Mucus Layer -->
            <rect x="12" y="164" width="330" height="44" rx="8" fill="#E3EFE8"/>
            <text x="24" y="183" font-size="11" font-weight="600" fill="#3C6B54">② 外层黏液</text>
            <rect x="12" y="208" width="330" height="48" rx="8" fill="#CBE1D5" stroke="#4E7A65" stroke-width="1.2" stroke-dasharray="4 3"/>
            <text x="24" y="236" font-size="11.5" font-weight="700" fill="#1E4A35">③ 厚实无菌内层黏液防火墙（挡住细菌贴墙）</text>

            <!-- Butyrate golden sparkles moving down -->
            <g fill="#D49B42" stroke="#9A6B1E" stroke-width="0.9">
              <circle cx="95" cy="196" r="5"/><circle cx="177" cy="212" r="5.5"/><circle cx="260" cy="198" r="5"/>
              <path d="M95,204 L95,250 M177,220 L177,252 M260,206 L260,250" stroke="#D49B42" stroke-width="2" stroke-dasharray="3 3"/>
            </g>
            <rect x="130" y="172" width="94" height="22" rx="11" fill="#D49B42"/>
            <text x="177" y="187" text-anchor="middle" font-size="11" font-weight="700" fill="#FAF6EE">丁酸 SCFA ↓</text>

            <!-- Epithelial Wall with Tight Junctions -->
            <g transform="translate(16, 260)">
              ${[0,1,2,3,4,5].map(i => `
                <rect x="${i*54}" y="0" width="50" height="58" rx="8" fill="#F0CBB6" stroke="#C86446" stroke-width="1.6"/>
                <ellipse cx="${i*54+25}" cy="34" rx="10" ry="12" fill="#DC9F82" opacity="0.8"/>
                ${i < 5 ? `<rect x="${i*54+49}" y="12" width="6" height="14" rx="2" fill="#4E7A65"/>` : ''}
              `).join('')}
            </g>
            <text x="177" y="338" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1E352F">④ 结肠上皮细胞获得能量 · 紧密连接严丝合缝</text>

            <!-- Calm Immune System -->
            <rect x="16" y="350" width="322" height="40" rx="10" fill="#EEF5F0"/>
            <text x="177" y="374" text-anchor="middle" font-size="12" font-weight="600" fill="#2E5B45">⑤ 免疫哨兵平和镇定 · 释放 GLP-1 饱腹信号</text>
          </g>

          <!-- RIGHT PANEL: Fiber Deprived -->
          <g transform="translate(388, 18)">
            <rect width="354" height="404" rx="16" fill="#FDFBF7" stroke="#C86446" stroke-width="2"/>
            <rect width="354" height="42" rx="16" fill="#C86446"/>
            <rect y="22" width="354" height="20" fill="#C86446"/>
            <text x="177" y="27" text-anchor="middle" font-size="15" font-weight="700" fill="#FAF6EE">长期缺纤维：黏液告急</text>

            <text x="18" y="66" font-size="11.5" font-weight="700" fill="#B24A2E">① 结肠肠腔（精制食物在上游已吸光）</text>
            <text x="177" y="102" text-anchor="middle" font-size="11.5" fill="#8D6E63">几乎没有植物纤维抵达下游餐桌……</text>

            <!-- Starving microbes diving down to chew mucus -->
            <g>
              <ellipse cx="90" cy="182" rx="17" ry="10" fill="#A06B58" stroke="#1E352F" stroke-width="1.3" transform="rotate(16 90 182)"/>
              <ellipse cx="177" cy="192" rx="18" ry="10" fill="#8C6258" stroke="#1E352F" stroke-width="1.3"/>
              <ellipse cx="268" cy="184" rx="17" ry="10" fill="#A06B58" stroke="#1E352F" stroke-width="1.3" transform="rotate(-14 268 184)"/>
              <path d="M90,140 L90,166 M177,140 L177,174 M268,140 L268,168" stroke="#C86446" stroke-width="1.8" stroke-dasharray="3 3"/>
            </g>
            <text x="177" y="132" text-anchor="middle" font-size="11.5" font-weight="600" fill="#B24A2E">饥饿细菌被迫转向降解黏液糖蛋白（小鼠机制）</text>

            <!-- Eroded Thin Mucus Layer -->
            <path d="M14,218 Q60,206 105,222 T200,214 T290,224 L340,216 L340,248 L14,248 Z" fill="#F0DFD8" stroke="#C86446" stroke-width="1.2" stroke-dasharray="4 3"/>
            <text x="177" y="240" text-anchor="middle" font-size="11" font-weight="700" fill="#9E3F24">② 保护性黏液层明显变薄 · 细菌逼近肠壁</text>

            <!-- Stressed Epithelial Wall with Loosened Gaps -->
            <g transform="translate(16, 260)">
              ${[0,1,2,3,4,5].map(i => {
                const gap = i >= 3 ? i * 55 + 4 : i * 53;
                return `
                  <rect x="${gap}" y="0" width="46" height="58" rx="8" fill="#F4CFC2" stroke="#B84B2E" stroke-width="1.6"/>
                  <ellipse cx="${gap+23}" cy="34" rx="9" ry="11" fill="#D98B72" opacity="0.8"/>
                `;
              }).join('')}
              <!-- Gap alert arrows -->
              <path d="M161,-4 L161,56" stroke="#C86446" stroke-width="2.4" stroke-dasharray="4 3"/>
            </g>
            <text x="177" y="338" text-anchor="middle" font-size="11.5" font-weight="700" fill="#9E3F24">③ 丁酸供能不足 · 肠屏障承压、通透性升高风险</text>

            <!-- Inflammatory Alert -->
            <rect x="16" y="350" width="322" height="40" rx="10" fill="#FAE7E1" stroke="#C86446" stroke-width="1"/>
            <text x="177" y="374" text-anchor="middle" font-size="12" font-weight="600" fill="#9E3F24">④ 免疫系统拉响低度炎症警报 · 抵御力下降</text>
          </g>
        </svg>
      </div>
    `;
  },

  // 图 11 · 肠—脑轴双向通讯与证据分层图
  svg_gut_brain: function () {
    return `
      <div class="diagram-card">
        <div class="diagram-header">
          <span class="diagram-badge badge-consensus">肠—脑轴机制 & 证据分级</span>
          <span class="diagram-hint">分清“确凿通路”与“流言误区”</span>
        </div>
        <svg viewBox="0 0 760 470" class="diagram-svg" role="img" aria-label="肠脑轴双向通讯路径与肠道血清素无法穿越血脑屏障示意图">
          <rect width="760" height="470" rx="16" fill="#FAF6EE"/>

          <!-- TOP: Brain -->
          <rect x="210" y="20" width="340" height="84" rx="20" fill="#E6EEF2" stroke="#5C7B8A" stroke-width="2.2"/>
          <text x="380" y="52" text-anchor="middle" font-size="17" font-weight="700" fill="#1E352F">中枢大脑（情绪 · 压力 · 痛觉解码）</text>
          <text x="380" y="76" text-anchor="middle" font-size="12" fill="#46616E">情绪相关的血清素在此独立合成与调控</text>

          <!-- Blood-Brain Barrier Band -->
          <rect x="34" y="128" width="692" height="44" rx="10" fill="#F9E8E2" stroke="#C86446" stroke-width="1.8" stroke-dasharray="6 4"/>
          <text x="380" y="148" text-anchor="middle" font-size="13" font-weight="700" fill="#9E3F24">血脑屏障（Blood-Brain Barrier）—— 严密关卡</text>
          <text x="380" y="165" text-anchor="middle" font-size="11.5" fill="#9E3F24">✕ 肠道合成的 90%–95% 血清素无法直接穿越此屏障进入大脑！</text>

          <!-- 4 Communication Channels -->
          <!-- Channel 1: Vagus Nerve -->
          <g transform="translate(34, 194)">
            <rect width="162" height="136" rx="14" fill="#FDFBF7" stroke="#5C7B8A" stroke-width="1.8"/>
            <rect x="14" y="12" width="68" height="20" rx="10" fill="#4E7A65"/>
            <text x="48" y="26" text-anchor="middle" font-size="10.5" font-weight="700" fill="#FAF6EE">生理共识</text>
            <text x="81" y="56" text-anchor="middle" font-size="14" font-weight="700" fill="#1E352F">迷走神经光纤</text>
            <text x="81" y="78" text-anchor="middle" font-size="11.5" fill="#4D5F59">双向高速电信号</text>
            <text x="81" y="98" text-anchor="middle" font-size="11.5" fill="#4D5F59">多数信号自肠向脑</text>
            <text x="81" y="118" text-anchor="middle" font-size="11.5" fill="#5C7B8A" font-weight="600">↑↓ 实时快传</text>
          </g>

          <!-- Channel 2: Stress / Cortisol -->
          <g transform="translate(210, 194)">
            <rect width="162" height="136" rx="14" fill="#FDFBF7" stroke="#C86446" stroke-width="1.8"/>
            <rect x="14" y="12" width="68" height="20" rx="10" fill="#4E7A65"/>
            <text x="48" y="26" text-anchor="middle" font-size="10.5" font-weight="700" fill="#FAF6EE">临床共识</text>
            <text x="81" y="56" text-anchor="middle" font-size="14" font-weight="700" fill="#1E352F">压力激素下行</text>
            <text x="81" y="78" text-anchor="middle" font-size="11.5" fill="#4D5F59">焦虑释放皮质醇</text>
            <text x="81" y="98" text-anchor="middle" font-size="11.5" fill="#4D5F59">扰乱蠕动与痛觉</text>
            <text x="81" y="118" text-anchor="middle" font-size="11.5" fill="#C86446" font-weight="600">↓ 解释开会肚子痛</text>
          </g>

          <!-- Channel 3: SCFA & Immune -->
          <g transform="translate(386, 194)">
            <rect width="162" height="136" rx="14" fill="#FDFBF7" stroke="#4E7A65" stroke-width="1.8"/>
            <rect x="14" y="12" width="90" height="20" rx="10" fill="#5C7B8A"/>
            <text x="59" y="26" text-anchor="middle" font-size="10.5" font-weight="700" fill="#FAF6EE">机制+人群关联</text>
            <text x="81" y="56" text-anchor="middle" font-size="14" font-weight="700" fill="#1E352F">丁酸与免疫降温</text>
            <text x="81" y="78" text-anchor="middle" font-size="11.5" fill="#4D5F59">减少全身炎性因子</text>
            <text x="81" y="98" text-anchor="middle" font-size="11.5" fill="#4D5F59">间接保护血脑屏障</text>
            <text x="81" y="118" text-anchor="middle" font-size="11.5" fill="#4E7A65" font-weight="600">↑ 温和护脑</text>
          </g>

          <!-- Channel 4: Tryptophan & Psychobiotics boundary -->
          <g transform="translate(562, 194)">
            <rect width="164" height="136" rx="14" fill="#FDFBF7" stroke="#D49B42" stroke-width="1.8"/>
            <rect x="14" y="12" width="96" height="20" rx="10" fill="#D49B42"/>
            <text x="62" y="26" text-anchor="middle" font-size="10.5" font-weight="700" fill="#FAF6EE">早期探索 / 假说</text>
            <text x="82" y="56" text-anchor="middle" font-size="14" font-weight="700" fill="#1E352F">色氨酸与情绪益菌</text>
            <text x="82" y="78" text-anchor="middle" font-size="11.5" fill="#4D5F59">菌群影响原料分流</text>
            <text x="82" y="98" text-anchor="middle" font-size="11.5" fill="#4D5F59">小鼠实验线索丰富</text>
            <text x="82" y="118" text-anchor="middle" font-size="11" fill="#A6741E" font-weight="600">⚠ 尚不能治抑郁症</text>
          </g>

          <!-- Vertical Connectors -->
          <g stroke="#8A9B94" stroke-width="2" opacity="0.6">
            <line x1="115" y1="104" x2="115" y2="194" stroke-dasharray="4 3"/>
            <line x1="291" y1="104" x2="291" y2="194" stroke-dasharray="4 3"/>
            <line x1="467" y1="104" x2="467" y2="194" stroke-dasharray="4 3"/>
            <line x1="644" y1="104" x2="644" y2="194" stroke-dasharray="4 3"/>
            <line x1="115" y1="330" x2="115" y2="366"/>
            <line x1="291" y1="330" x2="291" y2="366"/>
            <line x1="467" y1="330" x2="467" y2="366"/>
            <line x1="644" y1="330" x2="644" y2="366"/>
          </g>

          <!-- BOTTOM: Gut & ENS -->
          <rect x="34" y="366" width="692" height="84" rx="20" fill="#EAF2EC" stroke="#4E7A65" stroke-width="2.2"/>
          <text x="380" y="398" text-anchor="middle" font-size="17" font-weight="700" fill="#1E352F">肠道 · 肠神经系统（上亿神经元）· 38 万亿微生态</text>
          <text x="380" y="424" text-anchor="middle" font-size="12" fill="#3B614E">本地血清素在此指挥蠕动与痛觉 · 肠易激综合征（IBS）属于典型的“肠—脑互动障碍”</text>
        </svg>
      </div>
    `;
  },

  // 图 13 · 社区花园四维概念辨析图
  svg_garden_four: function () {
    const cards = [
      {
        x: 22, y: 22, color: '#4E7A65', bg: '#EFF6F1',
        role: '定制有机肥', title: '益生元 Prebiotics', live: '不是活菌（是底物）',
        foods: '洋葱、大蒜、燕麦、鹰嘴豆、青香蕉、冷杂粮饭',
        tip: '吃对天然高纤植物，每天就能免费给本土好菌施肥。',
        icon: `<circle cx="38" cy="38" r="22" fill="#4E7A65" opacity="0.16"/><path d="M38,50 L38,26 M38,38 C30,36 27,29 31,24 C36,24 38,31 38,38 M38,34 C46,32 49,25 45,20 C40,20 38,27 38,34" stroke="#4E7A65" stroke-width="2.4" fill="none" stroke-linecap="round"/>`
      },
      {
        x: 392, y: 22, color: '#C86446', bg: '#FBF1ED',
        role: '持证特种兵', title: '益生菌 Probiotics', live: '特定活微生物（须标菌株号）',
        foods: '如 LGG、BB-12 等具临床试验的特定菌株制剂',
        tip: '健康人不必盲目常吃；有明确症状时认准菌株对症用。',
        icon: `<circle cx="38" cy="38" r="22" fill="#C86446" opacity="0.16"/><rect x="26" y="30" width="24" height="16" rx="8" fill="#FAF6EE" stroke="#C86446" stroke-width="2.2"/><path d="M38,30 L38,46" stroke="#C86446" stroke-width="2"/>`
      },
      {
        x: 22, y: 226, color: '#D49B42', bg: '#FDF7EB',
        role: '社区美食嘉年华', title: '发酵食品 Fermented', live: '部分含活菌（视是否杀菌）',
        foods: '冷藏无糖酸奶、开菲尔、自然泡菜、纳豆、味噌',
        tip: '斯坦福试验证实可增多样性降炎症；避开高糖盐。',
        icon: `<circle cx="38" cy="38" r="22" fill="#D49B42" opacity="0.18"/><rect x="28" y="27" width="20" height="24" rx="5" fill="#FAF6EE" stroke="#D49B42" stroke-width="2.2"/><circle cx="35" cy="37" r="2" fill="#D49B42"/><circle cx="42" cy="42" r="2.2" fill="#D49B42"/><circle cx="39" cy="32" r="1.6" fill="#D49B42"/>`
      },
      {
        x: 392, y: 226, color: '#5C7B8A', bg: '#EEF4F7',
        role: '微生物工具箱', title: '后生元 Postbiotics', live: '灭活菌体 / 代谢产物',
        foods: '热灭活特定菌体及发酵活性小分子成分',
        tip: '耐胃酸易储存，但健康人长期获益仍在早期研究。',
        icon: `<circle cx="38" cy="38" r="22" fill="#5C7B8A" opacity="0.16"/><rect x="26" y="29" width="24" height="18" rx="4" fill="#FAF6EE" stroke="#5C7B8A" stroke-width="2.2"/><path d="M33,29 L33,25 L43,25 L43,29 M26,37 L50,37" stroke="#5C7B8A" stroke-width="2" fill="none"/>`
      }
    ];

    return `
      <div class="diagram-card">
        <div class="diagram-header">
          <span class="diagram-badge badge-consensus">ISAPP / WGO 概念辨析</span>
          <span class="diagram-hint">一图分清货架上的四个“益生”词</span>
        </div>
        <svg viewBox="0 0 760 426" class="diagram-svg" role="img" aria-label="益生元、益生菌、发酵食品与后生元四维概念对比图">
          <rect width="760" height="426" rx="16" fill="#FAF6EE"/>
          ${cards.map(c => `
            <g transform="translate(${c.x}, ${c.y})">
              <rect width="346" height="182" rx="16" fill="${c.bg}" stroke="${c.color}" stroke-width="1.8"/>
              ${c.icon}
              <rect x="72" y="16" width="112" height="22" rx="11" fill="${c.color}"/>
              <text x="128" y="31" text-anchor="middle" font-size="11.5" font-weight="700" fill="#FAF6EE">${c.role}</text>
              <text x="72" y="60" font-size="16" font-weight="700" fill="#1E352F">${c.title}</text>
              <line x1="20" y1="76" x2="326" y2="76" stroke="${c.color}" stroke-width="1" opacity="0.25"/>
              <text x="20" y="98" font-size="12" fill="#5C6C66"><tspan font-weight="700" fill="#1E352F">身份：</tspan>${c.live}</text>
              <text x="20" y="122" font-size="12" fill="#5C6C66"><tspan font-weight="700" fill="#1E352F">代表：</tspan>${c.foods}</text>
              <rect x="16" y="138" width="314" height="30" rx="8" fill="#FDFBF7"/>
              <text x="26" y="157" font-size="11" font-weight="600" fill="${c.color}">💡 ${c.tip}</text>
            </g>
          `).join('')}
        </svg>
      </div>
    `;
  },

  // 图 18 · 尾声动态绘本插画：一个月后的体内绿色生态花园
  svg_epilogue_garden: function () {
    return `
      <div class="diagram-card diagram-epilogue-art">
        <svg viewBox="0 0 820 430" class="diagram-svg epilogue-svg" role="img" aria-label="一个月后的周一清晨：体内生机勃勃的绿色生态花园动态插画">
          <defs>
            <linearGradient id="dawnSky" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stop-color="#F7E8CF"/>
              <stop offset="55%" stop-color="#FAF4E8"/>
              <stop offset="100%" stop-color="#FAF6EE"/>
            </linearGradient>
            <radialGradient id="morningSun" cx="50%" cy="42%" r="48%">
              <stop offset="0%" stop-color="#E8B65A" stop-opacity="0.45"/>
              <stop offset="60%" stop-color="#E6B89C" stop-opacity="0.16"/>
              <stop offset="100%" stop-color="#FAF6EE" stop-opacity="0"/>
            </radialGradient>
            <clipPath id="archClip">
              <path d="M130,390 L130,190 A280,175 0 0,1 690,190 L690,390 Z"/>
            </clipPath>
          </defs>

          <rect width="820" height="430" rx="18" fill="#FAF6EE"/>

          <!-- Soft Botanical Archway -->
          <g clip-path="url(#archClip)">
            <rect x="120" y="10" width="580" height="385" fill="url(#dawnSky)"/>
            <circle cx="410" cy="155" r="190" fill="url(#morningSun)"/>
            <!-- Rising Monday Morning Sun -->
            <circle cx="410" cy="150" r="46" fill="#E9B85B" opacity="0.88" class="svg-pulse-soft"/>
            <!-- Soft Sunbeams -->
            <g stroke="#D49B42" stroke-width="2" opacity="0.28" stroke-linecap="round">
              <line x1="410" y1="88" x2="410" y2="54"/>
              <line x1="355" y1="108" x2="328" y2="82"/>
              <line x1="465" y1="108" x2="492" y2="82"/>
              <line x1="332" y1="150" x2="296" y2="150"/>
              <line x1="488" y1="150" x2="524" y2="150"/>
            </g>

            <!-- Distant Soft Hills (Gut Villi Hills) -->
            <path d="M120,315 Q240,235 370,285 T695,275 L695,395 L120,395 Z" fill="#D9E5DC"/>
            <path d="M120,342 Q300,268 475,320 T700,305 L700,395 L120,395 Z" fill="#BBD1C2"/>
            <!-- Winding Water Stream -->
            <path d="M355,395 C365,355 435,342 448,312 C455,295 430,284 418,274" fill="none" stroke="#5C7B8A" stroke-width="22" stroke-linecap="round" opacity="0.45"/>
            <path d="M355,395 C365,355 435,342 448,312 C455,295 430,284 418,274" fill="none" stroke="#FAF6EE" stroke-width="3" stroke-dasharray="10 12" stroke-linecap="round" opacity="0.7"/>

            <!-- Swaying Botanical Foliage Left -->
            <g class="svg-sway-left" style="transform-origin: 215px 380px;">
              <path d="M215,385 Q205,300 180,225" fill="none" stroke="#4E7A65" stroke-width="4" stroke-linecap="round"/>
              <ellipse cx="186" cy="255" rx="22" ry="10" fill="#4E7A65" transform="rotate(-28 186 255)"/>
              <ellipse cx="212" cy="285" rx="24" ry="11" fill="#63917A" transform="rotate(24 212 285)"/>
              <ellipse cx="192" cy="316" rx="25" ry="11" fill="#4E7A65" transform="rotate(-22 192 316)"/>
              <!-- Oat wheat stalks -->
              <path d="M250,388 Q258,315 278,242" fill="none" stroke="#C59139" stroke-width="3" stroke-linecap="round"/>
              <ellipse cx="272" cy="254" rx="11" ry="5.5" fill="#D49B42" transform="rotate(-35 272 254)"/>
              <ellipse cx="281" cy="268" rx="11" ry="5.5" fill="#E3B15B" transform="rotate(28 281 268)"/>
              <ellipse cx="266" cy="282" rx="11" ry="5.5" fill="#D49B42" transform="rotate(-30 266 282)"/>
            </g>

            <!-- Swaying Botanical Foliage Right -->
            <g class="svg-sway-right" style="transform-origin: 605px 380px;">
              <path d="M605,385 Q615,298 640,220" fill="none" stroke="#4E7A65" stroke-width="4" stroke-linecap="round"/>
              <ellipse cx="628" cy="248" rx="22" ry="10" fill="#4E7A65" transform="rotate(26 628 248)"/>
              <ellipse cx="604" cy="282" rx="25" ry="11" fill="#63917A" transform="rotate(-24 604 282)"/>
              <ellipse cx="624" cy="318" rx="24" ry="11" fill="#4E7A65" transform="rotate(20 624 318)"/>
              <!-- Berry bush -->
              <path d="M552,388 Q544,325 524,265" fill="none" stroke="#4E7A65" stroke-width="3" stroke-linecap="round"/>
              <circle cx="522" cy="266" r="8" fill="#5C7B8A"/><circle cx="536" cy="276" r="7.5" fill="#4C6B7A"/><circle cx="516" cy="282" r="7" fill="#6A8B9B"/>
              <circle cx="546" cy="312" r="9" fill="#C86446"/><circle cx="560" cy="322" r="8" fill="#D97B5E"/>
            </g>

            <!-- Foreground Rich Terracotta Soil & Thick Mucus Meadow -->
            <path d="M120,360 Q280,330 410,352 T700,348 L700,395 L120,395 Z" fill="#4E7A65" opacity="0.88"/>

            <!-- Happy Diverse Microbe Gardeners -->
            <g class="svg-bob-1">
              <ellipse cx="290" cy="348" rx="21" ry="15" fill="#C86446" stroke="#1E352F" stroke-width="1.8"/>
              <circle cx="283" cy="345" r="2.2" fill="#1E352F"/><circle cx="297" cy="345" r="2.2" fill="#1E352F"/>
              <path d="M286,351 Q290,355 294,351" fill="none" stroke="#1E352F" stroke-width="1.6" stroke-linecap="round"/>
            </g>
            <g class="svg-bob-2">
              <circle cx="385" cy="336" r="18" fill="#D49B42" stroke="#1E352F" stroke-width="1.8"/>
              <circle cx="379" cy="333" r="2.1" fill="#1E352F"/><circle cx="391" cy="333" r="2.1" fill="#1E352F"/>
              <path d="M381,339 Q385,343 389,339" fill="none" stroke="#1E352F" stroke-width="1.6" stroke-linecap="round"/>
              <!-- Tiny sprout hat -->
              <path d="M385,318 L385,308 M385,311 C378,308 377,302 383,303 M385,311 C392,308 393,302 387,303" stroke="#4E7A65" stroke-width="2" fill="none" stroke-linecap="round"/>
            </g>
            <g class="svg-bob-3">
              <ellipse cx="485" cy="346" rx="22" ry="14" fill="#5C7B8A" stroke="#1E352F" stroke-width="1.8"/>
              <circle cx="478" cy="344" r="2.1" fill="#FAF6EE"/><circle cx="492" cy="344" r="2.1" fill="#FAF6EE"/>
              <path d="M481,349 Q485,353 489,349" fill="none" stroke="#FAF6EE" stroke-width="1.6" stroke-linecap="round"/>
            </g>

            <!-- Floating Golden Butyrate Fireflies -->
            <g fill="#E9B85B" class="svg-float-glow">
              <circle cx="245" cy="215" r="4.5" opacity="0.85"/>
              <circle cx="332" cy="186" r="3.8" opacity="0.75"/>
              <circle cx="498" cy="196" r="5" opacity="0.85"/>
              <circle cx="566" cy="232" r="4" opacity="0.78"/>
              <circle cx="422" cy="245" r="4.2" opacity="0.82"/>
            </g>
          </g>

          <!-- Delicate Arch Border Frame -->
          <path d="M130,390 L130,190 A280,175 0 0,1 690,190 L690,390 Z" fill="none" stroke="#C86446" stroke-width="2.4" opacity="0.72"/>
          <path d="M122,396 L122,190 A288,183 0 0,1 698,190 L698,396 Z" fill="none" stroke="#4E7A65" stroke-width="1.2" stroke-dasharray="4 6" opacity="0.55"/>

          <!-- Small Minimalist Caption Banner Underneath Arch -->
          <text x="410" y="418" text-anchor="middle" font-size="13" fill="#5D6E68" letter-spacing="2">三十八万亿伙伴的静谧花园 · 细水长流，越养越茂盛</text>
        </svg>
      </div>
    `;
  }
};
