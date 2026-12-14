/* ==========================================================================
   AADSS Universitas Airlangga v3 — Offline-Ready Web Client
   Montserrat Bold · Color-Only Risk Coding · Animated Opening Page
   ========================================================================== */

const state = {
  meta: null,
  viewMode: 'landing', // 'landing' | 'app'
  role: '',
  menu: '',
  period: 5,
  advisor: '',
  kpsAdvisorFilter: 'Semua Dosen Wali',
  prodiFilter: 'Semua Program Studi S1 FST (8 Prodi)',
  univCampus: 'Semua',
  univFaculty: 'Semua Fakultas',
  univOnlyPriority: false,
  statusFilter: 'Semua',
  searchQuery: '',
  page: 1,
  pageSize: 10,
  selectedNim: '18724003',
  plannedSks: null,
  noteToast: '',
  mahasiswaNim: '18724001',
  mahasiswaPlanned: null,
  manualForm: {
    semester_akan: 5,
    nama: '',
    nim: '',
    ips: 3.2,
    ipk: 3.1,
    sks_lulus: 76,
    sks_d: 0,
    rencana_sks: 20,
  },
  manualResult: null,
  manualErrors: null,
  showAllCourses: false,
  animRafId: null,
  chartMode: 'count', // 'count' | 'pct'
  landingStageTab: 'dosen', // 'dosen' | 'kps' | 'fakultas' | 'universitas'
};

const $ = (id) => document.getElementById(id);

function esc(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function fmt2(n) {
  return typeof n === 'number' && !Number.isNaN(n) ? n.toFixed(2) : '-';
}

/* Color-only risk badge — NO shapes/icons! */
function riskBadge(tingkat, shortLabel) {
  const label = shortLabel || (tingkat === 2 ? 'Prioritas' : tingkat === 1 ? 'Perhatian' : 'Tanpa peringatan');
  return `<span class="risk-badge level-${tingkat}">${esc(label)}</span>`;
}

function advisingBadge(status) {
  const s = status || 'Belum Konsultasi';
  const cls = s === 'KRS Disetujui' ? 'approved' : s === 'Sudah Konsultasi' ? 'consulted' : 'pending';
  return `<span class="advising-badge ${cls}">${esc(s)}</span>`;
}

const RULE_BASIS_MAP = {
  IPK: 'Pedoman Pendidikan UNAIR · Ambang IPK Minimum 2,00',
  EVAL_4: 'Pedoman Pendidikan UNAIR · Evaluasi Studi I (Akhir Semester 4: min. 40 SKS & IPK 2,00)',
  EVAL_8: 'Pedoman Pendidikan UNAIR · Evaluasi Studi II (Akhir Semester 8: min. 80 SKS & IPK 2,00)',
  D: 'Pedoman Pendidikan UNAIR · Batas Proporsi Nilai D Maksimal 20%',
  KRS: 'Pedoman Pendidikan UNAIR · Batas Maksimum SKS Berdasarkan IPS Terakhir',
  PROGRES: 'Target Masa Studi Normal S1 · 8 Semester (144 SKS)',
  LAJU_NOL: 'Evaluasi Keaktifan Perolehan SKS per Semester',
  MASA: 'Pedoman Pendidikan UNAIR · Batas Masa Studi Maksimal 14 Semester',
  MASA_ESTIMASI: 'Proyeksi Batas Masa Studi S1 · Maksimal 14 Semester',
};

const RULE_CATEGORY_MAP = {
  IPK: 'BATAS IPK MINIMUM',
  EVAL_4: 'EVALUASI STUDI I',
  EVAL_8: 'EVALUASI STUDI II',
  D: 'PROPORSI NILAI D',
  KRS: 'BATAS BEBAN KRS',
  PROGRES: 'TARGET 8 SEMESTER',
  LAJU_NOL: 'LAJU PEROLEHAN SKS',
  MASA: 'BATAS 14 SEMESTER',
  MASA_ESTIMASI: 'PROYEKSI BATAS STUDI',
};

function formatRuleBasis(kode) {
  return RULE_BASIS_MAP[kode] || 'Pedoman Pendidikan Universitas Airlangga';
}

let activeRenderSeq = 0;

async function apiGet(url, attempt = 0) {
  const seq = activeRenderSeq;
  const res = await fetch(url, { headers: { Accept: 'application/json' } });
  const raw = await res.text();
  if (seq !== activeRenderSeq) {
    const err = new Error('STALE_RENDER');
    err.isStale = true;
    throw err;
  }
  let data = null;
  try {
    data = raw ? JSON.parse(raw) : null;
  } catch (_) {
    if (attempt < 1) {
      await new Promise((r) => setTimeout(r, 350));
      return apiGet(url, attempt + 1);
    }
    throw new Error('Server sedang sibuk memuat data. Silakan muat ulang halaman.');
  }
  if (!res.ok) {
    if (res.status >= 500 && attempt < 1) {
      await new Promise((r) => setTimeout(r, 350));
      return apiGet(url, attempt + 1);
    }
    throw new Error((data && data.detail) || `Permintaan gagal (kode ${res.status}).`);
  }
  return data;
}

async function init() {
  try {
    state.meta = await apiGet('/api/meta');
    state.advisor = state.meta.si_advisors[0] || '';
    populateShell();
    bindGlobalEvents();
    render();
  } catch (err) {
    $('landingRoot').innerHTML = `<div class="content-wrap"><div class="error-box">Gagal memuat data AADSS lokal: ${esc(err.message)}</div></div>`;
  }
}

function populateShell() {
  const select = $('sidebarRoleSelect');
  select.innerHTML = '<option value="">Pilih peran</option>' +
    state.meta.roles.map((r) => `<option value="${esc(r.id)}">${esc(r.title)}</option>`).join('');

  $('statFaculties').textContent = state.meta.stats.total_faculties_unair;
  $('statProdiUnair').textContent = state.meta.stats.total_prodi_unair;
  $('statProdiFst').textContent = state.meta.stats.total_prodi_fst;
  $('statAdvisorsSi').textContent = state.meta.stats.advisors_si;
}

function bindGlobalEvents() {
  initChartTooltip();
  $('sidebarRoleSelect').addEventListener('change', (e) => chooseRole(e.target.value));
  $('periodSelect').addEventListener('change', (e) => {
    state.period = Number(e.target.value);
    state.plannedSks = null;
    state.mahasiswaPlanned = null;
    state.page = 1;
    render();
  });
  $('switchRoleBtn').addEventListener('click', () => chooseRole(''));
  $('backToLandingBtn').addEventListener('click', () => {
    state.viewMode = 'landing';
    window.scrollTo({ top: 0, behavior: 'smooth' });
    render();
  });
}

function enterApp(roleId = '') {
  state.viewMode = 'app';
  chooseRole(roleId);
  window.scrollTo({ top: 0 });
}

function chooseRole(roleId) {
  state.role = roleId;
  state.statusFilter = 'Semua';
  state.searchQuery = '';
  state.page = 1;
  state.plannedSks = null;
  state.noteToast = '';
  state.showAllCourses = false;
  $('sidebarRoleSelect').value = roleId;

  if (!roleId) {
    state.menu = '';
  } else {
    const def = state.meta.roles.find((r) => r.id === roleId);
    state.menu = def ? def.menus[0].id : '';
  }
  render({ scrollTop: true });
}

function stopHeroAmbient() {
  if (state.animRafId) {
    cancelAnimationFrame(state.animRafId);
    state.animRafId = null;
  }
}

/* Smooth offline ambient blue light-wave & subtle particle animation for Opening Page */
function startHeroAmbient() {
  stopHeroAmbient();
  const canvas = $('heroAmbientCanvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  let w = 0;
  let h = 0;

  const resize = () => {
    const rect = canvas.parentElement.getBoundingClientRect();
    w = canvas.width = Math.max(1, Math.floor(rect.width));
    h = canvas.height = Math.max(1, Math.floor(rect.height));
  };
  resize();
  window.addEventListener('resize', resize, { passive: true });

  const orbs = [
    { x: 0.22, y: 0.35, r: 0.42, vx: 0.00018, vy: 0.00011, color: 'rgba(28, 117, 188, 0.55)' },
    { x: 0.78, y: 0.28, r: 0.46, vx: -0.00015, vy: 0.00014, color: 'rgba(53, 155, 211, 0.48)' },
    { x: 0.55, y: 0.82, r: 0.38, vx: 0.00013, vy: -0.00012, color: 'rgba(92, 185, 238, 0.34)' },
  ];

  const particles = Array.from({ length: 34 }, (_, i) => ({
    x: ((i * 73) % 100) / 100,
    y: ((i * 41) % 100) / 100,
    s: 1.5 + (i % 3) * 0.9,
    vy: -0.00018 - (i % 4) * 0.00007,
    vx: ((i % 2 === 0 ? 1 : -1) * 0.00009),
    a: 0.16 + (i % 4) * 0.08,
  }));

  let t = 0;
  const draw = () => {
    t += 0.008;
    const base = ctx.createLinearGradient(0, 0, w, h);
    base.addColorStop(0, '#0d0b30');
    base.addColorStop(0.55, '#14336e');
    base.addColorStop(1, '#1c6ab2');
    ctx.fillStyle = base;
    ctx.fillRect(0, 0, w, h);

    // Moving luminous ambient light blobs
    for (const o of orbs) {
      o.x += o.vx;
      o.y += o.vy;
      if (o.x < 0.05 || o.x > 0.95) o.vx *= -1;
      if (o.y < 0.05 || o.y > 0.95) o.vy *= -1;
      const gx = o.x * w;
      const gy = o.y * h;
      const gr = o.r * Math.max(w, h);
      const grad = ctx.createRadialGradient(gx, gy, 0, gx, gy, gr);
      grad.addColorStop(0, o.color);
      grad.addColorStop(1, 'rgba(18, 15, 62, 0)');
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, w, h);
    }

    // Flowing translucent horizon ribbons
    ctx.lineWidth = 1.4;
    for (let layer = 0; layer < 3; layer++) {
      ctx.beginPath();
      const baseY = h * (0.58 + layer * 0.12);
      for (let x = 0; x <= w; x += 24) {
        const y = baseY + Math.sin(x * 0.0032 + t * (1 + layer * 0.3) + layer) * (20 + layer * 8);
        if (x === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.strokeStyle = `rgba(180, 228, 255, ${0.14 - layer * 0.03})`;
      ctx.stroke();
    }

    // Gentle rising light dots
    for (const p of particles) {
      p.y += p.vy;
      p.x += p.vx;
      if (p.y < -0.02) p.y = 1.02;
      if (p.x < 0) p.x = 1;
      if (p.x > 1) p.x = 0;
      ctx.fillStyle = `rgba(210, 238, 255, ${p.a})`;
      ctx.beginPath();
      ctx.arc(p.x * w, p.y * h, p.s, 0, Math.PI * 2);
      ctx.fill();
    }

    state.animRafId = requestAnimationFrame(draw);
  };
  state.animRafId = requestAnimationFrame(draw);
}

/* ==========================================================================
   Floating Interactive Chart Tooltip Engine
   ========================================================================== */

let tooltipEl = null;

function initChartTooltip() {
  if (tooltipEl) return;
  tooltipEl = document.createElement('div');
  tooltipEl.id = 'chartTooltip';
  tooltipEl.className = 'chart-tooltip';
  document.body.appendChild(tooltipEl);
}

function hideTooltip() {
  if (tooltipEl) tooltipEl.classList.remove('visible');
}

function positionTooltip(e) {
  if (!tooltipEl) return;
  const pad = 16;
  const tw = tooltipEl.offsetWidth || 220;
  const th = tooltipEl.offsetHeight || 90;
  let x = e.clientX + pad;
  let y = e.clientY - th / 2;
  if (x + tw > window.innerWidth - 12) x = e.clientX - tw - pad;
  if (y < 12) y = 12;
  if (y + th > window.innerHeight - 12) y = window.innerHeight - th - 12;
  tooltipEl.style.left = `${x}px`;
  tooltipEl.style.top = `${y}px`;
}

function bindInteractiveCharts(container) {
  initChartTooltip();
  hideTooltip();
  container.querySelectorAll('[data-tip-title]').forEach((el) => {
    el.addEventListener('mouseenter', (e) => {
      const title = el.dataset.tipTitle || '';
      const lines = (el.dataset.tipLines || '').split('||').filter(Boolean);
      const hint = el.dataset.tipHint || '';
      tooltipEl.innerHTML = `
        <div class="chart-tooltip-title">${esc(title)}</div>
        ${lines.map((ln) => {
          const [k, v] = ln.split('::');
          return `<div class="chart-tooltip-line"><span>${esc(k)}</span><strong>${esc(v || '')}</strong></div>`;
        }).join('')}
        ${hint ? `<div class="chart-tooltip-hint">${esc(hint)}</div>` : ''}
      `;
      tooltipEl.classList.add('visible');
      positionTooltip(e);
    });
    el.addEventListener('mousemove', positionTooltip);
    el.addEventListener('mouseleave', hideTooltip);
  });

  container.querySelectorAll('[data-pick-period]').forEach((el) => {
    el.addEventListener('click', () => {
      const p = Number(el.dataset.pickPeriod);
      if (p && p !== state.period) {
        state.period = p;
        state.plannedSks = null;
        state.mahasiswaPlanned = null;
        state.page = 1;
        hideTooltip();
        render();
      }
    });
  });
}

/* ==========================================================================
   OPENING PAGE RENDERER (v4 Linear-Inspired Midnight Navy + Motion System)
   ========================================================================== */

function wordBlurHtml(text, startIdx = 0, muted = false) {
  return text.split(' ').map((w, idx) =>
    `<span class="ln-word ${muted ? 'muted' : ''}" style="--i:${startIdx + idx}">${esc(w)}</span>`
  ).join('');
}

function landingStageContentHtml(tab, st) {
  if (tab === 'kps') {
    return {
      left: `
        <div class="ln-mini-kpis">
          <div class="ln-mini-kpi"><div class="ln-mini-kpi-label">Dosen Tetap SI</div><div class="ln-mini-kpi-val">${st.advisors_si}</div></div>
          <div class="ln-mini-kpi"><div class="ln-mini-kpi-label">Total Mahasiswa</div><div class="ln-mini-kpi-val">${st.students_si}</div></div>
          <div class="ln-mini-kpi"><div class="ln-mini-kpi-label">Prioritas Prodi</div><div class="ln-mini-kpi-val" style="color:#8fd1f5">21</div></div>
        </div>
        <div class="ln-mini-row hl">
          <div><strong style="color:#fff">Dr. Eva Hariyanti, S.Si., M.T.</strong><div style="font-size:11px;color:rgba(196,218,242,.7)">KPS · 8 mahasiswa bimbingan</div></div>
          <div style="font-size:12px;color:#8fd1f5;font-weight:700">2 Prioritas</div>
          <span class="risk-badge level-2">PRIORITAS</span>
        </div>
        <div class="ln-mini-row">
          <div><strong style="color:#fff">Dr. Indra Kharisma Raharjana, S.Kom., M.T.</strong><div style="font-size:11px;color:rgba(196,218,242,.7)">8 mahasiswa bimbingan</div></div>
          <div style="font-size:12px;color:#8fd1f5;font-weight:700">4 Perhatian</div>
          <span class="risk-badge level-1">PERHATIAN</span>
        </div>
        <div class="ln-mini-row">
          <div><strong style="color:#fff">Barry Nuqoba, S.Si., M.Kom., Ph.D.</strong><div style="font-size:11px;color:rgba(196,218,242,.7)">8 mahasiswa bimbingan</div></div>
          <div style="font-size:12px;color:#8fd1f5;font-weight:700">3 Aman</div>
          <span class="risk-badge level-0">TANPA PERINGATAN</span>
        </div>
      `,
      composerTag: 'KPS · S1 SISTEM INFORMASI',
      composerBadge: '15 DOSEN TETAP',
      composerBody: 'Distribusi risiko lintas 15 dosen tetap Sistem Informasi terpantau dalam satu matriks. Kasus Prioritas ditindaklanjuti bersama dosen wali sebelum verifikasi Evaluasi I.',
      composerMeta: '120 Mahasiswa · Sinkron dengan Notes Perwalian',
      ctaRole: 'Koordinator Program Studi',
      ctaText: 'Buka Dashboard KPS',
    };
  }
  if (tab === 'fakultas') {
    return {
      left: `
        <div class="ln-mini-kpis">
          <div class="ln-mini-kpi"><div class="ln-mini-kpi-label">Prodi S1 FST</div><div class="ln-mini-kpi-val">${st.total_prodi_fst}</div></div>
          <div class="ln-mini-kpi"><div class="ln-mini-kpi-label">Mahasiswa FST</div><div class="ln-mini-kpi-val">${st.students_fst}</div></div>
          <div class="ln-mini-kpi"><div class="ln-mini-kpi-label">Kasus Prioritas</div><div class="ln-mini-kpi-val" style="color:#8fd1f5">38</div></div>
        </div>
        <div class="ln-mini-row hl">
          <div><strong style="color:#fff">S1 Sistem Informasi</strong><div style="font-size:11px;color:rgba(196,218,242,.7)">15 dosen wali · 120 mahasiswa</div></div>
          <div style="font-size:12px;color:#8fd1f5;font-weight:700">21 Prio</div>
          <span class="risk-badge level-2">17,5%</span>
        </div>
        <div class="ln-mini-row">
          <div><strong style="color:#fff">S1 Teknik Lingkungan</strong><div style="font-size:11px;color:rgba(196,218,242,.7)">3 dosen wali · 27 mahasiswa</div></div>
          <div style="font-size:12px;color:#8fd1f5;font-weight:700">5 Prio</div>
          <span class="risk-badge level-2">18,5%</span>
        </div>
        <div class="ln-mini-row">
          <div><strong style="color:#fff">S1 Statistika &amp; S1 Biologi</strong><div style="font-size:11px;color:rgba(196,218,242,.7)">6 dosen wali · 60 mahasiswa</div></div>
          <div style="font-size:12px;color:#8fd1f5;font-weight:700">0 Prio</div>
          <span class="risk-badge level-0">0%</span>
        </div>
      `,
      composerTag: 'AKADEMIK FAKULTAS · FST UNAIR',
      composerBadge: 'VERIFIKASI EVALUASI I-III',
      composerBody: 'Seluruh 8 Program Studi S1 FST dipantau pada satu layar objektif tanpa memaparkan catatan personal mahasiswa. Fokus pada pemenuhan ambang 40/80/144 SKS.',
      composerMeta: '312 Mahasiswa · 36 Dosen Wali FST',
      ctaRole: 'Akademik Fakultas',
      ctaText: 'Buka Dashboard Fakultas',
    };
  }
  if (tab === 'universitas') {
    return {
      left: `
        <div class="ln-mini-kpis">
          <div class="ln-mini-kpi"><div class="ln-mini-kpi-label">Fakultas S1</div><div class="ln-mini-kpi-val">${st.total_faculties_unair}</div></div>
          <div class="ln-mini-kpi"><div class="ln-mini-kpi-label">Prodi S1 UNAIR</div><div class="ln-mini-kpi-val">${st.total_prodi_unair}</div></div>
          <div class="ln-mini-kpi"><div class="ln-mini-kpi-label">Total Terpantau</div><div class="ln-mini-kpi-val" style="color:#8fd1f5">${st.total_students_unair.toLocaleString('id-ID')}</div></div>
        </div>
        <div class="ln-mini-row hl">
          <div><strong style="color:#fff">Kampus C · MERR Mulyorejo</strong><div style="font-size:11px;color:rgba(196,218,242,.7)">7 Fakultas · FST, FF, FKM, FKH, FKp, FPK, FTMM</div></div>
          <div style="font-size:12px;color:#8fd1f5;font-weight:700">1.917 mhs</div>
          <span class="risk-badge level-2">8,6% PRIO</span>
        </div>
        <div class="ln-mini-row">
          <div><strong style="color:#fff">Kampus B · Dharmawangsa</strong><div style="font-size:11px;color:rgba(196,218,242,.7)">5 Fakultas · FEB, FH, FISIP, FIB, FPsi</div></div>
          <div style="font-size:12px;color:#8fd1f5;font-weight:700">2.505 mhs</div>
          <span class="risk-badge level-1">7,7% PRIO</span>
        </div>
        <div class="ln-mini-row">
          <div><strong style="color:#fff">Kampus A · Dharmawangsa</strong><div style="font-size:11px;color:rgba(196,218,242,.7)">2 Fakultas · FK, FKG</div></div>
          <div style="font-size:12px;color:#8fd1f5;font-weight:700">480 mhs</div>
          <span class="risk-badge level-1">8,3% PRIO</span>
        </div>
      `,
      composerTag: 'AKADEMIK UNIVERSITAS · ANONIM',
      composerBadge: 'KAMPUS A, B & C',
      composerBody: 'Rekap agregat 14 fakultas dan 40 prodi S1 UNAIR tersaji anonim untuk kebijakan retensi dan ketepatan waktu lulus tanpa membuka identitas mahasiswa.',
      composerMeta: '100% Agregat Anonim · 27 Prodi Prioritas',
      ctaRole: 'Akademik Universitas',
      ctaText: 'Buka Dashboard Universitas',
    };
  }
  return {
    left: `
      <div class="ln-mini-kpis">
        <div class="ln-mini-kpi"><div class="ln-mini-kpi-label">Mahasiswa Wali</div><div class="ln-mini-kpi-val">8</div></div>
        <div class="ln-mini-kpi"><div class="ln-mini-kpi-label">Perlu Perhatian</div><div class="ln-mini-kpi-val" style="color:#55b8eb">4</div></div>
        <div class="ln-mini-kpi"><div class="ln-mini-kpi-label">Prioritas</div><div class="ln-mini-kpi-val" style="color:#ffffff">2</div></div>
      </div>
      <div class="ln-mini-row hl">
        <div><strong style="color:#fff">Bima Saputra · 18724003</strong><div style="font-size:11px;color:rgba(196,218,242,.7)">IPK 1,49 · 37 SKS (&lt; 40 SKS Evaluasi I)</div></div>
        <div style="font-size:12px;color:#8fd1f5;font-weight:700">Maks 15 SKS</div>
        <span class="risk-badge level-2">PRIORITAS</span>
      </div>
      <div class="ln-mini-row">
        <div><strong style="color:#fff">Alya Rahma · 18724002</strong><div style="font-size:11px;color:rgba(196,218,242,.7)">IPK 2,49 · IPS menurun 2 semester</div></div>
        <div style="font-size:12px;color:#8fd1f5;font-weight:700">Maks 18 SKS</div>
        <span class="risk-badge level-1">PERHATIAN</span>
      </div>
      <div class="ln-mini-row">
        <div><strong style="color:#fff">Naufal Pratama · 18724001</strong><div style="font-size:11px;color:rgba(196,218,242,.7)">IPK 3,56 · 80 SKS · 0 nilai D</div></div>
        <div style="font-size:12px;color:#8fd1f5;font-weight:700">Maks 24 SKS</div>
        <span class="risk-badge level-0">TANPA PERINGATAN</span>
      </div>
    `,
    composerTag: 'NOTES PERWALIAN · EKSKLUSIF DOSEN WALI & KPS',
    composerBadge: 'BIMA SAPUTRA',
    composerBody: 'Ibu mahasiswa sempat dirawat di rumah sakit di kampung halaman sehingga beberapa kali pulang dan tertinggal praktikum. Disepakati kontrak belajar maksimal 15 SKS untuk mengejar Evaluasi I.',
    composerMeta: 'Tersimpan otomatis · Privasi terjaga di Dosen Wali & KPS',
    ctaRole: 'Dosen Wali',
    ctaText: 'Buka Dashboard Dosen Wali',
  };
}

function renderLandingPage() {
  const st = state.meta.stats;
  const roles = state.meta.roles;
  const kampusList = state.meta.unair_structure.kampus_list;
  const stage = landingStageContentHtml(state.landingStageTab, st);

  $('landingRoot').innerHTML = `
    <header class="landing-nav">
      <div class="landing-nav-inner">
        <a href="#top" class="landing-logo">
          <span class="landing-logo-mark">A</span>
          <span>AADSS Universitas Airlangga</span>
        </a>
        <nav class="landing-links" aria-label="Navigasi halaman pembuka">
          <a href="#tentang">Tentang</a>
          <a href="#teknologi">Di Balik Sistem</a>
          <a href="#peran">Alur Peran</a>
          <a href="#kampus">Cakupan Kampus</a>
        </nav>
        <div class="ln-nav-actions">
          <button type="button" class="ln-pill-primary" id="navEnterBtn">
            <span>Masuk Dashboard</span>
            <span>→</span>
          </button>
        </div>
      </div>
    </header>

    <section class="landing-hero" id="top">
      <canvas id="heroAmbientCanvas" aria-hidden="true"></canvas>
      <div class="ln-spotlight" id="heroSpotlight" style="left:62%;top:36%"></div>
      <div class="landing-hero-inner">
        <div class="ln-hero-kicker">Academic Advising Decision Support System · Universitas Airlangga</div>
        <h1 class="landing-headline">
          ${wordBlurHtml('Deteksi dini risiko akademik.', 0, false)}
          <br />
          ${wordBlurHtml('Perwalian lebih terarah.', 4, true)}
        </h1>

        <div class="ln-hero-subrow">
          <p class="landing-lead">
            Sistem pendukung keputusan perwalian berbasis aturan akademik Universitas Airlangga. Membantu Dosen Wali, KPS, Akademik Fakultas, hingga tingkat Universitas membaca tren KHS, batas SKS KRS, dan ambang Evaluasi Studi I-III sejak dini.
          </p>
          <button type="button" class="ln-inline-link" id="heroQuickRoleLink">
            <span>Langsung ke pemilihan peran</span>
            <span class="ln-arr">→</span>
          </button>
        </div>

        <div class="landing-cta-row">
          <button type="button" class="ln-pill-primary lg" id="heroStartBtn">
            <span>Mulai Simulasi Dashboard</span>
            <span>→</span>
          </button>
          <a href="#teknologi" class="ln-pill-secondary">Pelajari Mesin di Balik AADSS</a>
        </div>

        <!-- Linear-Style Emergent Interactive Product Stage -->
        <div class="ln-stage-wrap" id="heroStageWrap">
          <div class="ln-stage-backcard" aria-hidden="true"></div>
          <div class="ln-stage-casing" id="heroStageCasing">
            <div class="ln-stage-header">
              <div class="ln-stage-dots">
                <span class="ln-live-dot"></span>
                <span>Pratinjau Langsung · AADSS Genap 2025/2026</span>
              </div>
              <div class="ln-tab-list" id="lnStageTabs" role="tablist" aria-label="Pilih pratinjau jenjang">
                <span class="ln-tab-indicator" id="lnTabIndicator" aria-hidden="true"></span>
                <button type="button" class="ln-tab-btn ${state.landingStageTab === 'dosen' ? 'active' : ''}" data-stage-tab="dosen">Dosen Wali</button>
                <button type="button" class="ln-tab-btn ${state.landingStageTab === 'kps' ? 'active' : ''}" data-stage-tab="kps">KPS · 15 Dosen</button>
                <button type="button" class="ln-tab-btn ${state.landingStageTab === 'fakultas' ? 'active' : ''}" data-stage-tab="fakultas">Fakultas · 8 Prodi</button>
                <button type="button" class="ln-tab-btn ${state.landingStageTab === 'universitas' ? 'active' : ''}" data-stage-tab="universitas">Universitas · 14 Fak</button>
              </div>
            </div>

            <div class="ln-stage-grid" id="lnStageBody">
              <div class="ln-stage-left" id="lnStageLeft">${stage.left}</div>
              <div class="ln-stage-right">
                <div class="ln-composer" id="lnStageComposer">
                  <div class="ln-composer-head">
                    <span class="ln-fig-code" id="lnCompTag">${esc(stage.composerTag)}</span>
                    <span class="risk-badge level-1" id="lnCompBadge">${esc(stage.composerBadge)}</span>
                  </div>
                  <p class="ln-composer-body" id="lnCompBody">${esc(stage.composerBody)}<span class="ln-caret"></span></p>
                  <div class="ln-composer-foot">
                    <span id="lnCompMeta">${esc(stage.composerMeta)}</span>
                    <button type="button" class="ln-inline-link" id="lnCompEnter" data-stage-enter="${esc(stage.ctaRole)}" style="font-size:11.5px">
                      <span id="lnCompCta">${esc(stage.ctaText)}</span>
                      <span class="ln-arr">→</span>
                    </button>
                  </div>
                </div>
                <div style="display:flex;justify-content:space-between;align-items:center;font-size:11.5px;color:rgba(196,218,242,.65)">
                  <span>Klik tab di atas untuk melihat transisi antar jenjang</span>
                  <span style="color:#8fd1f5;font-weight:700">100% Offline · Lokal</span>
                </div>
              </div>
              <div class="ln-stage-fade" aria-hidden="true"></div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Chapter 02 · Positioning Statement & 3-Column Wireframe Benefit Grid -->
    <section class="ln-section reveal-on-scroll" id="tentang">
      <div class="ln-container">
        <div class="ln-kicker">01 · Mengapa AADSS Dibangun</div>
        <h2 class="ln-statement">
          Dirancang khusus untuk alur perwalian Universitas Airlangga.
          <span class="dim"> Mengubah tumpukan data KHS dan aturan evaluasi studi menjadi keputusan bimbingan yang cepat, objektif, dan manusiawi.</span>
        </h2>

        <div class="ln-benefit-grid">
          <div class="ln-benefit-col">
            <div class="ln-fig-code">FIG 01 · DETEKSI RISIKO STUDI</div>
            <div class="ln-wireframe-box">
              <svg width="200" height="110" viewBox="0 0 200 110" fill="none" aria-hidden="true">
                <rect x="20" y="72" width="32" height="28" rx="3" stroke="rgba(143,209,245,0.4)" stroke-width="1.2" />
                <rect x="64" y="48" width="32" height="52" rx="3" stroke="rgba(143,209,245,0.65)" stroke-width="1.2" fill="rgba(28,117,188,0.16)" />
                <rect x="108" y="28" width="32" height="72" rx="3" stroke="#55b8eb" stroke-width="1.4" fill="rgba(85,184,235,0.14)" />
                <rect x="152" y="14" width="32" height="86" rx="3" stroke="rgba(255,255,255,0.75)" stroke-width="1.4" fill="rgba(255,255,255,0.06)" />
                <line x1="12" y1="62" x2="190" y2="62" stroke="#55b8eb" stroke-dasharray="4 4" stroke-width="1" />
              </svg>
            </div>
            <div>
              <h3>Cegah Telat Lulus &amp; Risiko DO Sejak Dini</h3>
              <p>Membaca progres SKS, tren IPK, dan porsi nilai D tiap semester secara otomatis untuk menandai mahasiswa yang berisiko gagal Evaluasi I (40 SKS) atau Evaluasi II (80 SKS) sebelum terlambat.</p>
            </div>
          </div>

          <div class="ln-benefit-col">
            <div class="ln-fig-code">FIG 02 · REKAM KONSULTASI</div>
            <div class="ln-wireframe-box">
              <svg width="200" height="110" viewBox="0 0 200 110" fill="none" aria-hidden="true">
                <rect x="24" y="16" width="152" height="78" rx="8" stroke="rgba(143,209,245,0.55)" stroke-width="1.2" fill="rgba(28,117,188,0.12)" />
                <line x1="42" y1="38" x2="112" y2="38" stroke="#55b8eb" stroke-width="2" stroke-linecap="round" />
                <line x1="42" y1="54" x2="156" y2="54" stroke="rgba(255,255,255,0.55)" stroke-width="1.4" stroke-linecap="round" />
                <line x1="42" y1="68" x2="138" y2="68" stroke="rgba(255,255,255,0.3)" stroke-width="1.4" stroke-linecap="round" />
                <circle cx="154" cy="36" r="8" stroke="#8fd1f5" stroke-width="1.2" fill="rgba(85,184,235,0.2)" />
              </svg>
            </div>
            <div>
              <h3>Catatan Perwalian Lengkap &amp; Terjaga Privasinya</h3>
              <p>Dosen Wali dapat mencatat kendala nyata mahasiswa saat konsultasi (adaptasi kuliah, kesehatan, maupun kondisi keluarga) sekaligus menyusun kontrak belajar. Catatan ini hanya tampil bagi Dosen Wali dan Koordinator Prodi.</p>
            </div>
          </div>

          <div class="ln-benefit-col">
            <div class="ln-fig-code">FIG 03 · MONITORING BERJENJANG</div>
            <div class="ln-wireframe-box">
              <svg width="200" height="110" viewBox="0 0 200 110" fill="none" aria-hidden="true">
                <circle cx="100" cy="55" r="14" stroke="#ffffff" stroke-width="1.5" fill="rgba(28,117,188,0.35)" />
                <circle cx="42" cy="30" r="8" stroke="#55b8eb" stroke-width="1.2" />
                <circle cx="158" cy="30" r="8" stroke="#55b8eb" stroke-width="1.2" />
                <circle cx="42" cy="82" r="8" stroke="rgba(143,209,245,0.55)" stroke-width="1.2" />
                <circle cx="158" cy="82" r="8" stroke="rgba(143,209,245,0.55)" stroke-width="1.2" />
                <line x1="50" y1="34" x2="88" y2="49" stroke="rgba(143,209,245,0.45)" stroke-width="1.1" />
                <line x1="150" y1="34" x2="112" y2="49" stroke="rgba(143,209,245,0.45)" stroke-width="1.1" />
                <line x1="50" y1="78" x2="88" y2="61" stroke="rgba(143,209,245,0.45)" stroke-width="1.1" />
                <line x1="150" y1="78" x2="112" y2="61" stroke="rgba(143,209,245,0.45)" stroke-width="1.1" />
              </svg>
            </div>
            <div>
              <h3>Satu Peta Akademik dari Prodi hingga Universitas</h3>
              <p>Data bimbingan di tingkat mahasiswa terhubung langsung ke rekap 8 Prodi FST hingga gambaran besar 14 Fakultas di Kampus A, B, dan C secara anonim agar pimpinan kampus cepat mengambil langkah.</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Chapter 03 · Metodologi & Cara Kerja AADSS -->
    <section class="ln-section reveal-on-scroll" id="teknologi">
      <div class="ln-container">
        <div class="ln-heading-pair">
          <div>
            <div class="ln-kicker">02 · Metodologi &amp; Cara Kerja Sistem</div>
            <h2 class="ln-h2">Bagaimana data KHS diolah menjadi keputusan perwalian.</h2>
          </div>
          <div>
            <p class="ln-pair-lead">
              Setiap status peringatan di AADSS dihitung langsung dari aturan resmi Pedoman Pendidikan Universitas Airlangga. Dosen maupun mahasiswa dapat menelusuri alasan di balik sebuah status, indikator apa yang memicunya, serta langkah perbaikan paling realistis untuk semester berikutnya.
            </p>
            <button type="button" class="ln-inline-link" id="techOpenPedomanBtn">
              <span>Lihat rincian aturan batas SKS &amp; Evaluasi I-III</span>
              <span class="ln-arr">→</span>
            </button>
          </div>
        </div>

        <div class="ln-pipeline-wrap">
          <div class="ln-pipeline-track" aria-hidden="true">
            <div class="ln-pipeline-beam"></div>
          </div>
          <div class="ln-pipeline-grid">
            <div class="ln-pipe-step">
              <div class="ln-pipe-dot"></div>
              <div class="ln-fig-code">TAHAP 01 · PENGUMPULAN DATA</div>
              <h4>Menghimpun Riwayat KHS &amp; Profil Studi</h4>
              <p>Mengambil riwayat nilai tiap semester, akumulasi SKS lulus, beban mata kuliah bernilai D, dan pemetaan dosen wali hingga struktur 14 fakultas UNAIR sebagai dasar evaluasi awal.</p>
            </div>
            <div class="ln-pipe-step">
              <div class="ln-pipe-dot"></div>
              <div class="ln-fig-code">TAHAP 02 · EVALUASI ATURAN</div>
              <h4>Memeriksa Batas SKS &amp; Ambang Evaluasi</h4>
              <p>Menguji profil setiap mahasiswa terhadap aturan studi S1: batas SKS sesuai IPS terakhir (24, 20, 18, atau 15 SKS), syarat Evaluasi I dan II, batas nilai D maksimal 20%, dan proyeksi masa studi 14 semester.</p>
            </div>
            <div class="ln-pipe-step">
              <div class="ln-pipe-dot"></div>
              <div class="ln-fig-code">TAHAP 03 · KLASIFIKASI &amp; TINDAK LANJUT</div>
              <h4>Menentukan Prioritas &amp; Mencatat Bimbingan</h4>
              <p>Mengelompokkan mahasiswa ke status Prioritas, Perhatian, atau Tanpa Peringatan agar Dosen Wali fokus menjadwalkan konsultasi, mencatat kesepakatan kontrak belajar, dan menyetujui rencana KRS.</p>
            </div>
            <div class="ln-pipe-step">
              <div class="ln-pipe-dot"></div>
              <div class="ln-fig-code">TAHAP 04 · PELAPORAN BERJENJANG</div>
              <h4>Menyusun Ringkasan Prodi hingga Universitas</h4>
              <p>Merangkum hasil pemantauan ke grafik perbandingan interaktif bagi Koordinator Prodi dan Akademik Fakultas, lalu mengagregasinya secara anonim untuk kebijakan di tingkat Universitas.</p>
            </div>
          </div>
        </div>

        <div class="ln-spec-index">
          <div class="ln-spec-row"><span class="ln-spec-key">Mesin Keputusan Akademik</span><span class="ln-spec-val">Rule-Based Engine (Python · academic.py &amp; risk.py)</span></div>
          <div class="ln-spec-row"><span class="ln-spec-key">Layanan Backend &amp; API</span><span class="ln-spec-val">FastAPI + Uvicorn (REST JSON &amp; Ekspor CSV)</span></div>
          <div class="ln-spec-row"><span class="ln-spec-key">Validasi Integritas Data</span><span class="ln-spec-val">Otomatis lewat validate_data.py + 40 Unit Test</span></div>
          <div class="ln-spec-row"><span class="ln-spec-key">Mode Pengoperasian</span><span class="ln-spec-val">Hybrid Cloud (Vercel + Upstash Redis) &amp; Offline Lokal</span></div>
          <div class="ln-spec-row"><span class="ln-spec-key">Kontrol Privasi Catatan</span><span class="ln-spec-val">Notes hanya tampil di Dosen Wali &amp; KPS</span></div>
          <div class="ln-spec-row"><span class="ln-spec-key">Skala Cakupan Data</span><span class="ln-spec-val">${st.total_faculties_unair} Fakultas · ${st.total_prodi_unair} Prodi S1 · ${st.total_students_unair.toLocaleString('id-ID')} Mahasiswa</span></div>
        </div>
      </div>
    </section>

    <!-- Chapter 04 · Alur Berjenjang 5 Peran Interaktif -->
    <section class="ln-section reveal-on-scroll" id="peran">
      <div class="ln-container">
        <div class="ln-heading-pair">
          <div>
            <div class="ln-kicker">03 · Arsitektur 5 Jenjang Peran</div>
            <h2 class="ln-h2">Satu sistem, lima sudut pandang sesuai kewenangan.</h2>
          </div>
          <div>
            <p class="ln-pair-lead">
              Pilih peran mana pun di bawah ini untuk langsung menguji dashboard interaktifnya tanpa login. Setiap layar menyesuaikan data, grafik, dan pedoman ringkas secara otomatis.
            </p>
          </div>
        </div>

        <div class="ln-role-bento">
          ${roles.map((r, idx) => `
            <button type="button" class="ln-role-tile" data-landing-role="${esc(r.id)}">
              <div>
                <div class="ln-fig-code">PERAN 0${idx + 1}</div>
                <h3>${esc(r.title)}</h3>
                <p>${esc(r.short_desc)}</p>
              </div>
              <div class="ln-role-tile-foot">
                <span>Masuk Simulasi</span>
                <span class="ln-card-arrow" aria-hidden="true">→</span>
              </div>
            </button>
          `).join('')}
        </div>
      </div>
    </section>

    <!-- Chapter 05 · Frosted Blue Proof Interruption + Cakupan Kampus A, B, C -->
    <section class="ln-section reveal-on-scroll" id="kampus">
      <div class="ln-container">
        <div class="ln-kicker">04 · Dampak &amp; Cakupan Universitas Airlangga</div>
        <div class="ln-proof-pair">
          <div class="ln-proof-frosted">
            <div class="ln-fig-code" style="color:#1c75bc">DETEKSI DINI SEBELUM EVALUASI I</div>
            <blockquote>
              &ldquo;Mahasiswa yang tertinggal SKS karena kondisi keluarga atau kesulitan adaptasi bisa terdeteksi sejak semester 2 sampai 4, sebelum terlambat di titik Evaluasi I.&rdquo;
            </blockquote>
            <div style="display:flex;justify-content:space-between;align-items:center;font-size:12.5px;font-weight:700;color:#120f3e">
              <span>Evaluasi I (4 sem: 40 SKS) · Evaluasi II (8 sem: 80 SKS) · Batas 14 Semester</span>
            </div>
          </div>
          <div class="ln-proof-royal">
            <div class="ln-fig-code" style="color:rgba(255,255,255,0.8)">CAKUPAN AGREGAT S1 UNAIR</div>
            <div>
              <div class="ln-proof-big">${st.total_students_unair.toLocaleString('id-ID')}</div>
              <p style="margin:12px 0 0;font-size:14px;font-weight:600;color:rgba(255,255,255,0.92);line-height:1.55">
                Mahasiswa S1 terpantau di ${st.total_faculties_unair} Fakultas dan ${st.total_prodi_unair} Program Studi lintas Kampus A, B, dan C.
              </p>
            </div>
            <div style="font-size:12px;font-weight:700;color:#bfe7ff">
              ${st.total_prodi_fst} Prodi FST · ${st.advisors_si} Dosen Wali Sistem Informasi
            </div>
          </div>
        </div>

        <div class="ln-proof-inline">
          <div>
            Memantau <strong>${st.total_faculties_unair} Fakultas</strong>, <strong>${st.total_prodi_unair} Program Studi Sarjana</strong>, <strong>${st.total_prodi_fst} Prodi FST</strong>, dan <strong>${st.advisors_si} Dosen Wali Sistem Informasi</strong> dalam satu ekosistem terpadu.
          </div>
          <button type="button" class="ln-inline-link" data-landing-role="Akademik Universitas">
            <span>Buka peta Kampus A, B, C</span>
            <span class="ln-arr">→</span>
          </button>
        </div>

        <div class="ln-campus-strip">
          ${kampusList.map((k) => `
            <div class="ln-campus-card">
              <div class="ln-fig-code">${esc(k.kampus)} · ${k.fakultas.length} FAKULTAS</div>
              <h3 style="margin:8px 0 6px;font-size:16px;font-weight:800;color:#fff">${esc(k.fokus)}</h3>
              <p style="margin:0 0 12px;font-size:12.5px;color:rgba(196,218,242,.74)">${esc(k.lokasi)}</p>
              <div style="font-size:12px;font-weight:700;color:#8fd1f5">${k.fakultas.map((f) => esc(f.kode)).join(' · ')}</div>
            </div>
          `).join('')}
        </div>
      </div>
    </section>

    <!-- Chapter 06 · Monumental Closing & Directory Footer -->
    <section class="ln-closing reveal-on-scroll">
      <div class="ln-container">
        <h2 class="ln-monument">Perwalian akademik yang lebih dini.<br />Lebih manusiawi.</h2>
        <div class="ln-closing-actions">
          <button type="button" class="ln-pill-primary lg" id="footerStartBtn">
            <span>Mulai Simulasi Dashboard</span>
            <span>→</span>
          </button>
          <button type="button" class="ln-pill-secondary" id="footerPedomanBtn">
            <span>Lihat Pedoman &amp; Kriteria</span>
          </button>
        </div>
      </div>
    </section>

    <footer class="landing-footer">
      <div class="ln-container">
        <div class="ln-footer-grid">
          <div>
            <div class="landing-logo" style="margin-bottom:12px">
              <span class="landing-logo-mark">A</span>
              <span>AADSS Universitas Airlangga</span>
            </div>
            <p style="margin:0;font-size:12.5px;line-height:1.68;max-width:390px">
              Sistem pendukung keputusan perwalian akademik untuk Universitas Airlangga yang membantu mendeteksi dini risiko keterlambatan lulus, kegagalan Evaluasi Studi I-III, dan penumpukan nilai D sejak awal semester. AADSS menyatukan pemeriksaan batas SKS otomatis, pencatatan hasil konsultasi perwalian, serta pemantauan berjenjang dari mahasiswa hingga tingkat universitas.
            </p>
          </div>
          <div>
            <div class="ln-footer-title">Akses Peran</div>
            <ul class="ln-footer-list">
              ${roles.map((r) => `<li><button type="button" data-landing-role="${esc(r.id)}">${esc(r.title)}</button></li>`).join('')}
            </ul>
          </div>
          <div>
            <div class="ln-footer-title">Bagian Halaman</div>
            <ul class="ln-footer-list">
              <li><a href="#top">Ringkasan Utama</a></li>
              <li><a href="#tentang">Mengapa AADSS</a></li>
              <li><a href="#teknologi">Metodologi &amp; Cara Kerja</a></li>
              <li><a href="#peran">5 Jenjang Peran</a></li>
              <li><a href="#kampus">Kampus A, B, dan C</a></li>
            </ul>
          </div>
          <div>
            <div class="ln-footer-title">Kredit Mata Kuliah</div>
            <ul class="ln-footer-list">
              <li><strong style="color:#fff">Tugas Mata Kuliah Inovasi Sistem Informasi dan Teknologi</strong></li>
              <li>Program Studi S1 Sistem Informasi</li>
              <li>Fakultas Sains dan Teknologi</li>
              <li>Universitas Airlangga · Genap 2025/2026</li>
            </ul>
          </div>
        </div>
        <div class="ln-footer-bottom">
          <span>AADSS Universitas Airlangga · Simulasi Offline Berbasis Python &amp; FastAPI</span>
          <span>Data sintetis untuk keperluan demonstrasi akademik</span>
        </div>
      </div>
    </footer>
  `;

  // Wire navigation & CTA actions
  $('navEnterBtn').addEventListener('click', () => enterApp(''));
  $('heroStartBtn').addEventListener('click', () => enterApp(''));
  $('heroQuickRoleLink').addEventListener('click', () => enterApp(''));
  $('footerStartBtn').addEventListener('click', () => enterApp(''));
  $('techOpenPedomanBtn').addEventListener('click', () => {
    state.viewMode = 'app';
    chooseRole('Dosen Wali');
    state.menu = 'pedoman';
    render();
    window.scrollTo({ top: 0 });
  });
  $('footerPedomanBtn').addEventListener('click', () => {
    state.viewMode = 'app';
    chooseRole('Dosen Wali');
    state.menu = 'pedoman';
    render();
    window.scrollTo({ top: 0 });
  });
  $('landingRoot').querySelectorAll('[data-landing-role]').forEach((btn) => {
    btn.addEventListener('click', () => enterApp(btn.dataset.landingRole));
  });

  // Wire Linear Sliding Pill Indicator on Hero Product Stage
  const tabList = $('lnStageTabs');
  const indicator = $('lnTabIndicator');
  const syncIndicator = () => {
    const activeBtn = tabList?.querySelector('.ln-tab-btn.active');
    if (activeBtn && indicator) {
      tabList.style.setProperty('--ind-x', `${activeBtn.offsetLeft}px`);
      tabList.style.setProperty('--ind-w', `${activeBtn.offsetWidth}px`);
    }
  };
  requestAnimationFrame(syncIndicator);
  window.addEventListener('resize', syncIndicator, { passive: true });

  const wireComposerEnter = () => {
    const btn = $('lnCompEnter');
    if (btn) btn.onclick = () => enterApp(btn.dataset.stageEnter);
  };
  wireComposerEnter();

  tabList.querySelectorAll('.ln-tab-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      const nextTab = btn.dataset.stageTab;
      if (nextTab === state.landingStageTab) return;
      state.landingStageTab = nextTab;
      tabList.querySelectorAll('.ln-tab-btn').forEach((b) => b.classList.toggle('active', b === btn));
      syncIndicator();

      const nextData = landingStageContentHtml(nextTab, st);
      const leftEl = $('lnStageLeft');
      leftEl.style.opacity = '0.25';
      setTimeout(() => {
        leftEl.innerHTML = nextData.left;
        leftEl.style.opacity = '1';
        $('lnCompTag').textContent = nextData.composerTag;
        $('lnCompBadge').textContent = nextData.composerBadge;
        $('lnCompBody').innerHTML = `${esc(nextData.composerBody)}<span class="ln-caret"></span>`;
        $('lnCompMeta').textContent = nextData.composerMeta;
        $('lnCompCta').textContent = nextData.ctaText;
        $('lnCompEnter').dataset.stageEnter = nextData.ctaRole;
        wireComposerEnter();
      }, 130);
    });
  });

  // Cursor spotlight + subtle 3D stage tilt (Linear motion touch)
  const heroSec = $('top');
  const spotlight = $('heroSpotlight');
  const casing = $('heroStageCasing');
  if (heroSec && spotlight) {
    heroSec.addEventListener('mousemove', (e) => {
      const rect = heroSec.getBoundingClientRect();
      spotlight.style.left = `${e.clientX - rect.left}px`;
      spotlight.style.top = `${e.clientY - rect.top}px`;
      if (casing) {
        const cx = (e.clientX - rect.left) / rect.width - 0.5;
        const cy = (e.clientY - rect.top) / rect.height - 0.5;
        casing.style.transform = `rotateY(${(cx * 2.2).toFixed(2)}deg) rotateX(${(-cy * 1.4).toFixed(2)}deg)`;
      }
    }, { passive: true });
    heroSec.addEventListener('mouseleave', () => {
      if (casing) casing.style.transform = 'none';
    });
  }

  // IntersectionObserver for smooth scroll reveals (no invisible blank gaps)
  const reveals = $('landingRoot').querySelectorAll('.reveal-on-scroll');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (en.isIntersecting) {
          en.target.classList.add('is-visible');
          io.unobserve(en.target);
        }
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -40px 0px' });
    reveals.forEach((el) => io.observe(el));
  } else {
    reveals.forEach((el) => el.classList.add('is-visible'));
  }

  startHeroAmbient();
}

/* ==========================================================================
   MAIN ROUTER & TOPBAR
   ========================================================================== */

function renderTopbar() {
  const tabStrip = $('tabStrip');
  const switchBtn = $('switchRoleBtn');
  const periodWrap = $('periodWrap');

  if (!state.role) {
    tabStrip.innerHTML = `<div class="nav-tab active"><span>Pilih Peran</span></div>`;
    switchBtn.classList.add('hidden');
    periodWrap.classList.add('hidden');
    return;
  }

  const roleDef = state.meta.roles.find((r) => r.id === state.role);
  tabStrip.innerHTML = roleDef.menus.map((m) => `
    <button type="button" class="nav-tab ${state.menu === m.id ? 'active' : ''}" data-menu="${esc(m.id)}">
      <span class="tab-num">${esc(m.code)}</span>
      <span>${esc(m.label)}</span>
    </button>
  `).join('');

  tabStrip.querySelectorAll('.nav-tab').forEach((btn) => {
    btn.addEventListener('click', () => {
      state.menu = btn.dataset.menu;
      state.page = 1;
      state.noteToast = '';
      render({ scrollTop: true });
    });
  });

  switchBtn.classList.remove('hidden');
  periodWrap.classList.toggle('hidden', state.menu === 'cek_individu' || state.menu === 'pedoman');
  $('periodSelect').value = String(state.period);
}

async function render({ scrollTop = false } = {}) {
  const mySeq = ++activeRenderSeq;
  if (state.viewMode === 'landing') {
    $('landingRoot').classList.remove('hidden');
    $('appShell').classList.add('hidden');
    renderLandingPage();
    return;
  }

  stopHeroAmbient();
  $('landingRoot').classList.add('hidden');
  $('appShell').classList.remove('hidden');

  renderTopbar();
  const root = $('appRoot');
  if (!state.role) {
    renderRolePicker(root);
    if (scrollTop) window.scrollTo(0, 0);
    return;
  }

  // Preserve scroll position and focused search input on in-page updates (fixes scroll jump!)
  const savedY = window.scrollY;
  const activeEl = document.activeElement;
  const focusInfo = activeEl && (activeEl.id === 'rosterSearch' || activeEl.id === 'kpsSearch')
    ? { id: activeEl.id, start: activeEl.selectionStart, end: activeEl.selectionEnd }
    : null;

  const hasContent = root.children.length > 0 && !root.querySelector('.loading-box');
  if (hasContent && !scrollTop) {
    root.classList.add('is-refreshing');
  } else {
    root.innerHTML = `<div class="loading-box"><span class="field-kicker">Memuat data perwalian...</span></div>`;
  }

  try {
    if (state.menu === 'dashboard') await renderDosenWali(root);
    else if (state.menu === 'perwalian') await renderPerwalian(root);
    else if (state.menu === 'cek_individu') renderCekIndividu(root);
    else if (state.menu === 'kps') await renderKps(root);
    else if (state.menu === 'fakultas') await renderFakultas(root);
    else if (state.menu === 'universitas') await renderUniversitas(root);
    else if (state.menu === 'mahasiswa') await renderMahasiswa(root);
    else renderPedoman(root);
    if (mySeq !== activeRenderSeq) return;
    bindInteractiveCharts(root);
  } catch (err) {
    if (err && err.isStale) return;
    root.innerHTML = `<div class="error-box">Terjadi kesalahan: ${esc(err.message)}</div>`;
  } finally {
    if (mySeq === activeRenderSeq) root.classList.remove('is-refreshing');
  }

  if (scrollTop) {
    window.scrollTo(0, 0);
  } else {
    window.scrollTo(0, savedY);
    if (focusInfo) {
      const el = $(focusInfo.id);
      if (el) {
        try {
          el.focus({ preventScroll: true });
          if (typeof focusInfo.start === 'number') el.setSelectionRange(focusInfo.start, focusInfo.end);
        } catch (_) {}
      }
    }
  }
}

/* ==========================================================================
   Shared Dashboard Components (Clean Hero, Color-only Status, Offline SVG)
   ========================================================================== */

function heroHtml(eyebrow, title, subtitle) {
  return `
    <section class="hero-band">
      <div class="hero-eyebrow">${esc(eyebrow)}</div>
      <h2 class="hero-title">${esc(title)}</h2>
      <p class="hero-subtitle">${esc(subtitle)}</p>
    </section>
  `;
}

function kpiStripHtml(kpis, percent = false, totalLabel = 'TOTAL MAHASISWA') {
  const total = kpis.total || 0;
  const pct = (v) => (percent && total ? `${v.toLocaleString('id-ID')} (${Math.round((v / total) * 100)}%)` : `${v.toLocaleString('id-ID')}`);
  return `
    <div class="ruled-grid cols-4">
      <div class="ruled-cell kpi-cell accent-total">
        <div class="kpi-label"><span>${esc(totalLabel)}</span></div>
        <div class="kpi-value">${total.toLocaleString('id-ID')}</div>
        <div class="kpi-sub">Cakupan aktif periode ini</div>
      </div>
      <div class="ruled-cell kpi-cell accent-safe">
        <div class="kpi-label"><span>TANPA PERINGATAN</span></div>
        <div class="kpi-value">${pct(kpis.tanpa_peringatan)}</div>
        <div class="kpi-sub">Memenuhi seluruh aturan dasar</div>
      </div>
      <div class="ruled-cell kpi-cell accent-warn">
        <div class="kpi-label"><span>PERHATIAN</span></div>
        <div class="kpi-value">${pct(kpis.perhatian)}</div>
        <div class="kpi-sub">Perlu diskusi rencana studi</div>
      </div>
      <div class="ruled-cell kpi-cell accent-prio">
        <div class="kpi-label"><span>PRIORITAS</span></div>
        <div class="kpi-value">${pct(kpis.prioritas)}</div>
        <div class="kpi-sub">Wajib bimbingan &amp; evaluasi studi</div>
      </div>
    </div>
  `;
}

function riskDistributionHtml(kpis, activeStatus) {
  const total = Math.max(1, kpis.total || (kpis.prioritas + kpis.perhatian + kpis.tanpa_peringatan));
  const maxVal = Math.max(1, kpis.prioritas, kpis.perhatian, kpis.tanpa_peringatan);
  const items = [
    { key: 'Prioritas', label: 'Prioritas konsultasi', count: kpis.prioritas, level: 2 },
    { key: 'Perhatian', label: 'Perlu perhatian', count: kpis.perhatian, level: 1 },
    { key: 'Tanpa peringatan', label: 'Tanpa peringatan', count: kpis.tanpa_peringatan, level: 0 },
  ];
  return `
    <div class="ruled-grid cols-1">
      <div class="ruled-cell">
        <div class="cmp-chart-head">
          <div class="chart-legend" style="margin-bottom:0">
            <span class="legend-item"><span class="legend-swatch" style="background:#120f3e"></span>PRIORITAS</span>
            <span class="legend-item"><span class="legend-swatch" style="background:#1c75bc"></span>PERHATIAN</span>
            <span class="legend-item"><span class="legend-swatch" style="background:#55b8eb"></span>TANPA PERINGATAN</span>
          </div>
          ${activeStatus && activeStatus !== 'Semua' ? `<button type="button" class="pill-btn active" data-filter-status="${esc(activeStatus)}">Filter aktif: ${esc(activeStatus)} ×</button>` : ''}
        </div>
        ${items.map((it) => {
          const pct = Math.round((it.count / total) * 100);
          return `
            <div class="bar-row ${activeStatus === it.key ? 'selected' : ''}"
                 data-filter-status="${esc(it.key)}"
                 data-tip-title="${esc(it.label)}"
                 data-tip-lines="Jumlah Mahasiswa::${it.count} mhs||Proporsi::${pct}% dari ${total} mhs"
                 data-tip-hint="${activeStatus === it.key ? 'Klik lagi untuk reset filter' : 'Klik batang untuk memfilter daftar'}">
              <div class="field-kicker">${esc(it.label)}</div>
              <div class="bar-track">
                <div class="bar-fill level-${it.level}" style="width:${(it.count / maxVal) * 100}%"></div>
              </div>
              <div class="num-val" style="text-align:right;font-weight:700">${it.count} <span style="font-size:11px;color:var(--text-muted)">(${pct}%)</span></div>
            </div>
          `;
        }).join('')}
        <p class="section-caption" style="margin-top:10px">Sorot batang untuk rincian persentase, atau klik untuk memfilter daftar mahasiswa di bawah.</p>
      </div>
    </div>
  `;
}

function comparisonBarChartHtml(items, opts = {}) {
  const mode = state.chartMode || 'count';
  const maxTotal = Math.max(1, ...items.map((it) => it.total));
  const selectedKey = opts.selectedKey || '';
  const dataAttr = opts.dataAttr || 'data-pick-item';

  return `
    <div class="ruled-grid cols-1" style="margin-bottom:18px">
      <div class="ruled-cell">
        <div class="cmp-chart-head">
          <div class="chart-legend" style="margin-bottom:0">
            <span class="legend-item"><span class="legend-swatch" style="background:#120f3e"></span>PRIORITAS</span>
            <span class="legend-item"><span class="legend-swatch" style="background:#1c75bc"></span>PERHATIAN</span>
            <span class="legend-item"><span class="legend-swatch" style="background:#55b8eb"></span>TANPA PERINGATAN</span>
          </div>
          <div class="toolbar-group">
            <button type="button" class="pill-btn ${mode === 'count' ? 'active' : ''}" data-chart-mode="count">JUMLAH MHS</button>
            <button type="button" class="pill-btn ${mode === 'pct' ? 'active' : ''}" data-chart-mode="pct">PERSENTASE (%)</button>
          </div>
        </div>
        ${items.map((it) => {
          const denom = mode === 'pct' ? Math.max(1, it.total) : maxTotal;
          const wPrio = (it.prioritas / denom) * 100;
          const wWarn = (it.perhatian / denom) * 100;
          const wSafe = (it.tanpa_peringatan / denom) * 100;
          const pctPrio = it.total ? ((it.prioritas / it.total) * 100).toFixed(1) : '0.0';
          const pctWarn = it.total ? ((it.perhatian / it.total) * 100).toFixed(1) : '0.0';
          const pctSafe = it.total ? ((it.tanpa_peringatan / it.total) * 100).toFixed(1) : '0.0';
          const rightText = mode === 'pct' ? `${pctPrio}% Prio` : `${it.prioritas} / ${it.total.toLocaleString('id-ID')}`;
          return `
            <div class="cmp-row ${selectedKey === it.key ? 'selected' : ''}"
                 ${dataAttr}="${esc(it.key)}"
                 data-tip-title="${esc(it.label)}"
                 data-tip-lines="Total Mahasiswa::${it.total.toLocaleString('id-ID')} mhs||Prioritas::${it.prioritas} (${pctPrio}%)||Perhatian::${it.perhatian} (${pctWarn}%)||Tanpa Peringatan::${it.tanpa_peringatan} (${pctSafe}%)"
                 data-tip-hint="${opts.hint || 'Klik batang untuk memfilter cakupan ini'}">
              <div class="cmp-label">${esc(it.label)}</div>
              <div class="cmp-track">
                <div class="cmp-seg level-2" style="width:${wPrio}%"></div>
                <div class="cmp-seg level-1" style="width:${wWarn}%"></div>
                <div class="cmp-seg level-0" style="width:${wSafe}%"></div>
              </div>
              <div class="cmp-val">${rightText}</div>
            </div>
          `;
        }).join('')}
        <p class="section-caption" style="margin-top:10px">Sorot batang untuk rincian status, ganti mode Jumlah/Persentase, atau klik batang untuk memfilter.</p>
      </div>
    </div>
  `;
}

function stackedTrendSvg(trend) {
  const W = 520, H = 226, padL = 44, padR = 16, padT = 18, padB = 36;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  const maxY = Math.max(1, ...trend.map((t) => t.total));
  const barW = Math.min(54, plotW / trend.length * 0.54);
  const step = plotW / trend.length;

  const gridLines = [0, 0.25, 0.5, 0.75, 1].map((frac) => {
    const y = padT + plotH * (1 - frac);
    const val = Math.round(maxY * frac);
    return `
      <line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="#e7f0f8" stroke-width="1" />
      <text x="${padL - 8}" y="${y + 3}" text-anchor="end" font-size="10" font-weight="600" fill="#6c7991" font-family="Montserrat, sans-serif">${val}</text>
    `;
  }).join('');

  const bars = trend.map((t, idx) => {
    const cx = padL + step * idx + step / 2;
    const x = cx - barW / 2;
    const colX = padL + step * idx + 4;
    const colW = step - 8;
    const hSafe = (t.tanpa_peringatan / maxY) * plotH;
    const hWarn = (t.perhatian / maxY) * plotH;
    const hPrio = (t.prioritas / maxY) * plotH;
    const ySafe = padT + plotH - hSafe;
    const yWarn = ySafe - hWarn;
    const yPrio = yWarn - hPrio;
    const tot = Math.max(1, t.total);
    const isActive = Number(t.period) === Number(state.period);
    return `
      <g class="svg-period-col ${isActive ? 'active-period' : ''}"
         data-pick-period="${t.period}"
         data-tip-title="Awal Semester ${t.period}${isActive ? ' (Aktif)' : ''}"
         data-tip-lines="Total::${t.total.toLocaleString('id-ID')} mhs||Prioritas::${t.prioritas} (${Math.round((t.prioritas / tot) * 100)}%)||Perhatian::${t.perhatian} (${Math.round((t.perhatian / tot) * 100)}%)||Tanpa Peringatan::${t.tanpa_peringatan} (${Math.round((t.tanpa_peringatan / tot) * 100)}%)"
         data-tip-hint="${isActive ? 'Periode aktif saat ini' : 'Klik batang untuk pindah ke Awal Semester ' + t.period}">
        <rect class="svg-col-bg" x="${colX}" y="${padT - 6}" width="${colW}" height="${plotH + 34}" rx="4" />
        <rect x="${x}" y="${ySafe}" width="${barW}" height="${hSafe}" fill="#55b8eb" />
        <rect x="${x}" y="${yWarn}" width="${barW}" height="${hWarn}" fill="#1c75bc" />
        <rect x="${x}" y="${yPrio}" width="${barW}" height="${hPrio}" fill="#120f3e" />
        <text x="${cx}" y="${H - 12}" text-anchor="middle" font-size="10" font-weight="${isActive ? '800' : '700'}" fill="${isActive ? '#120f3e' : '#4e5972'}" font-family="Montserrat, sans-serif">SEM ${t.period}</text>
        <text x="${cx}" y="${Math.max(11, yPrio - 5)}" text-anchor="middle" font-size="10" font-weight="700" fill="#120f3e" font-family="Montserrat, sans-serif">${t.total.toLocaleString('id-ID')}</text>
      </g>
    `;
  }).join('');

  return `
    <div class="chart-legend" style="margin-bottom:8px">
      <span class="legend-item"><span class="legend-swatch" style="background:#120f3e"></span>PRIORITAS</span>
      <span class="legend-item"><span class="legend-swatch" style="background:#1c75bc"></span>PERHATIAN</span>
      <span class="legend-item"><span class="legend-swatch" style="background:#55b8eb"></span>TANPA PERINGATAN</span>
    </div>
    <svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}" role="img" aria-label="Tren status per periode">${gridLines}${bars}</svg>
    <p class="section-caption" style="margin-top:4px">Sorot batang untuk rincian, atau klik kolom semester untuk berpindah periode.</p>
  `;
}

function ipsIpkLineSvg(history) {
  if (!history || !history.length) return '<p class="section-caption">Belum ada riwayat KHS.</p>';
  const W = 540, H = 220, padL = 38, padR = 24, padT = 16, padB = 34;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  const xs = history.map((_, i) => history.length === 1 ? padL + plotW / 2 : padL + (plotW / (history.length - 1)) * i);
  const yOf = (val) => padT + plotH * (1 - Math.max(0, Math.min(4, val)) / 4);

  const grid = [0, 1, 2, 3, 4].map((v) => {
    const y = yOf(v);
    return `
      <line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="${v === 2 ? '#1c75bc' : '#e7f0f8'}" stroke-dasharray="${v === 2 ? '4 4' : ''}" stroke-width="1" />
      <text x="${padL - 8}" y="${y + 3}" text-anchor="end" font-size="10" font-weight="600" fill="#6c7991" font-family="Montserrat, sans-serif">${v.toFixed(1)}</text>
    `;
  }).join('');

  const ipsPts = history.map((h, i) => `${xs[i]},${yOf(h.ips)}`).join(' ');
  const ipkPts = history.map((h, i) => `${xs[i]},${yOf(h.ipk)}`).join(' ');
  const markers = history.map((h, i) => `
    <g data-tip-title="Riwayat KHS Semester ${h.semester}"
       data-tip-lines="IPK Kumulatif::${fmt2(h.ipk)}||IPS Semester::${fmt2(h.ips)}||SKS Lulus::${h.sks_lulus} SKS||SKS Nilai D::${h.sks_d} SKS">
      <circle class="svg-dot-hit" cx="${xs[i]}" cy="${yOf(h.ips)}" r="5" fill="#55b8eb" stroke="#ffffff" stroke-width="1.5" />
      <circle class="svg-dot-hit" cx="${xs[i]}" cy="${yOf(h.ipk)}" r="5" fill="#120f3e" stroke="#ffffff" stroke-width="1.5" />
      <text x="${xs[i]}" y="${H - 10}" text-anchor="middle" font-size="10" font-weight="700" fill="#4e5972" font-family="Montserrat, sans-serif">SEM ${h.semester}</text>
    </g>
  `).join('');

  return `
    <div class="chart-legend">
      <span class="legend-item"><span class="legend-swatch" style="background:#120f3e"></span>IPK KUMULATIF</span>
      <span class="legend-item"><span class="legend-swatch" style="background:#55b8eb"></span>IPS SEMESTER</span>
      <span class="legend-item"><span class="legend-swatch" style="border:1.5px dashed #1c75bc"></span>BATAS IPK 2.00</span>
    </div>
    <svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}" role="img" aria-label="Grafik IPS dan IPK">
      ${grid}
      <polyline fill="none" stroke="#55b8eb" stroke-width="2.4" points="${ipsPts}" />
      <polyline fill="none" stroke="#120f3e" stroke-width="2.6" points="${ipkPts}" />
      ${markers}
    </svg>
  `;
}

function alertFrequencyHtml(freq) {
  if (!freq || !freq.length) return '<p class="section-caption">Tidak ada peringatan pada periode ini.</p>';
  const maxVal = Math.max(1, ...freq.map((f) => f.mahasiswa));
  const totalAlerts = freq.reduce((acc, f) => acc + f.mahasiswa, 0) || 1;
  return freq.map((f) => `
    <div style="margin-bottom:12px;cursor:default"
         data-tip-title="${esc(f.peringatan)}"
         data-tip-lines="Mahasiswa Terdampak::${f.mahasiswa} mhs||Porsi dari Total Peringatan::${Math.round((f.mahasiswa / totalAlerts) * 100)}%">
      <div style="display:flex;justify-content:space-between;font-size:12.5px;font-weight:600;margin-bottom:4px">
        <span>${esc(f.peringatan)}</span>
        <strong class="num-val">${f.mahasiswa}</strong>
      </div>
      <div class="bar-track" style="height:13px">
        <div class="bar-fill level-1" style="width:${(f.mahasiswa / maxVal) * 100}%"></div>
      </div>
    </div>
  `).join('');
}

function renderAnalysisResultHtml(analysis) {
  const r = analysis.input;
  const pct = Math.min(100, Math.round((r.sks_lulus / 144) * 100));
  const cap = analysis.batas_sks;
  const overKrs = cap !== null && r.rencana_sks > cap;

  const krsBanner = cap === null
    ? `<div class="status-banner level-0"><div><strong>Awal semester 1 · Paket SKS awal</strong><div class="banner-sub">Batas SKS dari IPS mulai berlaku sejak semester 2.</div></div><span class="field-kicker">SEMESTER 1</span></div>`
    : overKrs
      ? `<div class="status-banner level-2"><div><strong>Rencana ${r.rencana_sks} SKS melebihi batas maksimum ${cap} SKS (+${r.rencana_sks - cap} SKS)</strong><div class="banner-sub">Kurangi beban rencana SKS lalu konsultasikan dengan dosen wali.</div></div><span class="field-kicker">MELEBIHI BATAS</span></div>`
      : `<div class="status-banner level-0"><div><strong>Rencana ${r.rencana_sks} SKS berada dalam batas maksimum ${cap} SKS</strong><div class="banner-sub">Sisa ruang kapasitas ${cap - r.rencana_sks} SKS. Persetujuan akhir tetap pada dosen wali.</div></div><span class="field-kicker">SESUAI BATAS</span></div>`;

  const alertsHtml = analysis.peringatan.length
    ? `<div class="alert-list">${analysis.peringatan.map((a) => `
        <div class="alert-card ${a.prioritas ? 'priority' : 'attention'}">
          <div class="alert-card-head">
            <span class="alert-title">${esc(a.judul)}</span>
            ${riskBadge(a.prioritas ? 2 : 1, a.prioritas ? 'Prioritas' : 'Perhatian')}
          </div>
          <p class="alert-meta">${esc(a.alasan)}</p>
          <p class="alert-rec"><strong>Rekomendasi:</strong> ${esc(a.rekomendasi)}</p>
          <div style="font-size:11.5px;font-weight:600;color:var(--text-muted);margin-top:8px">Dasar aturan: ${esc(formatRuleBasis(a.kode))}</div>
        </div>
      `).join('')}</div>`
    : `<div class="ruled-grid cols-1"><div class="ruled-cell"><p class="section-caption">Tidak ada kondisi peringatan akademik yang terpicu dari ringkasan KHS ini.</p></div></div>`;

  return `
    <div class="ruled-grid cols-4" style="margin-bottom:14px">
      <div class="ruled-cell kpi-cell accent-total">
        <div class="kpi-label"><span>IPS TERAKHIR</span></div>
        <div class="kpi-value">${fmt2(r.ips)}</div>
        <div class="kpi-sub">Semester selesai: ${r.semester_akan - 1}</div>
      </div>
      <div class="ruled-cell kpi-cell accent-warn">
        <div class="kpi-label"><span>IPK KUMULATIF</span></div>
        <div class="kpi-value">${fmt2(r.ipk)}</div>
        <div class="kpi-sub">SKS D: ${r.sks_d} SKS (${analysis.proporsi_d !== null ? (analysis.proporsi_d * 100).toFixed(1) + '%' : '0%'})</div>
      </div>
      <div class="ruled-cell kpi-cell accent-safe">
        <div class="kpi-label"><span>SKS LULUS</span></div>
        <div class="kpi-value">${r.sks_lulus}</div>
        <div class="kpi-sub">Sisa ${analysis.sisa_sks} SKS menuju 144</div>
      </div>
      <div class="ruled-cell kpi-cell accent-prio">
        <div class="kpi-label"><span>MAKSIMUM SKS</span></div>
        <div class="kpi-value">${cap !== null ? cap : '-'}</div>
        <div class="kpi-sub">Rencana KRS: ${r.rencana_sks} SKS</div>
      </div>
    </div>

    <div class="status-banner level-${analysis.tingkat}">
      <div>
        <strong>${esc(analysis.kategori)}</strong>
        <div class="banner-sub">Kategori ditentukan otomatis berdasarkan Pedoman Pendidikan Universitas Airlangga.</div>
      </div>
      ${riskBadge(analysis.tingkat)}
    </div>
    ${krsBanner}

    <div class="ruled-grid cols-1" style="margin-bottom:16px">
      <div class="ruled-cell">
        <div style="display:flex;justify-content:space-between;align-items:center">
          <span class="field-kicker">PROGRES PEMENUHAN 144 SKS</span>
          <strong class="num-val">${r.sks_lulus} / 144 SKS (${pct}%)</strong>
        </div>
        <div class="progress-track"><div class="progress-fill" style="width:${pct}%"></div></div>
        <p class="section-caption">
          <strong>Estimasi pemenuhan 144 SKS:</strong> ${analysis.estimasi_semester ? 'Akhir semester ' + analysis.estimasi_semester : 'Belum tersedia'}
          · Laju efektif ${fmt2(analysis.laju)} SKS/semester.
          Sisa kredit bila ${r.rencana_sks} SKS baru lulus: <strong>${Math.max(0, analysis.sisa_sks - r.rencana_sks)} SKS</strong>.
        </p>
      </div>
    </div>

    <div class="section-header">
      <div>
        <div class="section-eyebrow">ANALISIS ATURAN AKADEMIK</div>
        <h3 class="section-title">Alasan &amp; Saran Tindak Lanjut</h3>
      </div>
    </div>
    ${alertsHtml}
  `;
}

/* ==========================================================================
   View 00: Pilih Peran
   ========================================================================== */

function renderRolePicker(root) {
  const roles = state.meta.roles;
  const st = state.meta.stats;

  const cardHtml = (r) => `
    <article class="role-card">
      <div>
        <div class="role-eyebrow-plain">${esc(r.eyebrow)}</div>
        <h3 class="role-title">${esc(r.title)}</h3>
        <p class="role-desc">${esc(r.short_desc)}</p>
      </div>
      <button type="button" class="btn-primary" data-pick-role="${esc(r.id)}">
        <span>Masuk ${esc(r.title)}</span>
        <span>→</span>
      </button>
    </article>
  `;

  root.innerHTML = `
    ${heroHtml(
      'ACADEMIC ADVISING DECISION SUPPORT SYSTEM · UNIVERSITAS AIRLANGGA',
      'AADSS Universitas Airlangga',
      'Monitoring Perwalian, Catatan Kondisi Bimbingan, Batas SKS KRS, dan Evaluasi Studi Berjenjang dari Mahasiswa Wali hingga 14 Fakultas S1 Kampus A, B, dan C.'
    )}

    <div class="ruled-grid cols-4" style="margin-bottom:20px">
      <div class="ruled-cell kpi-cell accent-total">
        <div class="kpi-label"><span>FAKULTAS S1 UNAIR</span></div>
        <div class="kpi-value">${st.total_faculties_unair}</div>
        <div class="kpi-sub">${st.total_prodi_unair} Prodi S1 (${st.total_students_unair.toLocaleString('id-ID')} mhs)</div>
      </div>
      <div class="ruled-cell kpi-cell accent-safe">
        <div class="kpi-label"><span>PRODI S1 FST</span></div>
        <div class="kpi-value">${st.total_prodi_fst}</div>
        <div class="kpi-sub">${st.students_fst} mahasiswa · ${st.total_dosen_fst} dosen wali</div>
      </div>
      <div class="ruled-cell kpi-cell accent-warn">
        <div class="kpi-label"><span>DOSEN WALI SISTEM INFORMASI</span></div>
        <div class="kpi-value">${st.advisors_si}</div>
        <div class="kpi-sub">${st.students_si} mahasiswa wali (8 mhs/dosen)</div>
      </div>
      <div class="ruled-cell kpi-cell accent-prio">
        <div class="kpi-label"><span>PRODI PRIORITAS</span></div>
        <div class="kpi-value">${st.priority_prodi_unair}</div>
        <div class="kpi-sub">Terpantau di Akademik Universitas</div>
      </div>
    </div>

    <div class="section-header">
      <div>
        <div class="section-eyebrow">AKSES BERJENJANG</div>
        <h3 class="section-title">Pilih Peran Pengguna</h3>
      </div>
      <p class="section-caption">Tugas Mata Kuliah Inovasi Sistem Informasi dan Teknologi · Universitas Airlangga.</p>
    </div>

    <div class="role-grid-top">${roles.slice(0, 3).map(cardHtml).join('')}</div>
    <div class="role-grid-bottom">${roles.slice(3, 5).map(cardHtml).join('')}</div>

    <div class="disclaimer-box">
      <strong>Catatan Simulasi:</strong> Daftar 15 dosen tetap S1 Sistem Informasi UNAIR (KPS: Dr. Eva Hariyanti, S.Si., M.T.) serta struktur 8 Prodi S1 FST dan 14 Fakultas S1 Kampus A, B, C mengacu pada struktur resmi Universitas Airlangga, sedangkan data mahasiswa, nilai, dan catatan bimbingan bersifat sintetis untuk simulasi perwalian.
    </div>
  `;

  root.querySelectorAll('[data-pick-role]').forEach((btn) => {
    btn.addEventListener('click', () => chooseRole(btn.dataset.pickRole));
  });
}

/* ==========================================================================
   View 01: Dosen Wali Dashboard
   ========================================================================== */

async function renderDosenWali(root) {
  const params = new URLSearchParams({
    period: String(state.period),
    advisor: state.advisor,
    status: state.statusFilter,
    q: state.searchQuery,
  });
  const data = await apiGet(`/api/dosen-wali?${params}`);
  state.advisor = data.advisor;
  const ap = data.advising_progress || {};
  const exportUrl = `/api/export.csv?scope=dosen_wali&period=${state.period}&advisor=${encodeURIComponent(state.advisor)}&status=${encodeURIComponent(state.statusFilter)}&q=${encodeURIComponent(state.searchQuery)}`;

  root.innerHTML = `
    ${heroHtml(
      'S1 SISTEM INFORMASI · FST · UNIVERSITAS AIRLANGGA',
      'Dashboard Mahasiswa Wali',
      `Dosen Wali: ${data.advisor} · ${data.kpis.total} Mahasiswa Bimbingan · Awal semester ${state.period}`
    )}

    <div class="toolbar-bar" style="border-bottom:1px solid var(--border-rule);margin-bottom:16px">
      <div class="toolbar-group">
        <span class="field-kicker muted-label">DOSEN WALI AKTIF</span>
        <select id="advisorSelect" class="tech-select" style="min-width:300px">
          ${data.advisors.map((a) => `<option value="${esc(a)}" ${a === data.advisor ? 'selected' : ''}>${esc(a)}</option>`).join('')}
        </select>
      </div>
      <div class="toolbar-group">
        <span class="advising-badge approved">KRS DISETUJUI: ${ap['KRS Disetujui'] || 0}</span>
        <span class="advising-badge consulted">SUDAH KONSULTASI: ${ap['Sudah Konsultasi'] || 0}</span>
        <span class="advising-badge pending">BELUM KONSULTASI: ${ap['Belum Konsultasi'] || 0}</span>
        <a href="${exportUrl}" class="btn-secondary"><span>UNDUH CSV</span></a>
      </div>
    </div>

    ${kpiStripHtml(data.kpis, false, 'MAHASISWA WALI')}

    <div class="section-header">
      <div>
        <div class="section-eyebrow">DISTRIBUSI RISIKO</div>
        <h3 class="section-title">Sebaran Status Akademik Mahasiswa Wali</h3>
      </div>
    </div>
    ${riskDistributionHtml(data.kpis, state.statusFilter)}

    <div class="section-header">
      <div>
        <div class="section-eyebrow">DAFTAR MAHASISWA &amp; NOTES KONDISI</div>
        <h3 class="section-title">Mahasiswa Bimbingan (${data.filtered_total})</h3>
      </div>
      <p class="section-caption">Klik baris mahasiswa untuk membuka Perwalian, menambah Notes, dan menyetujui KRS.</p>
    </div>

    <div class="toolbar-bar">
      <div class="toolbar-group">
        ${['Semua', 'Prioritas', 'Perhatian', 'Tanpa peringatan'].map((s) => `
          <button type="button" class="pill-btn ${state.statusFilter === s ? 'active' : ''}" data-pill="${esc(s)}">${esc(s)}</button>
        `).join('')}
      </div>
      <input id="rosterSearch" class="tech-input search-input" type="search" placeholder="Cari nama, NIM, atau isi catatan" value="${esc(state.searchQuery)}" />
    </div>

    <div class="table-wrap">
      <table class="data-table">
        <thead>
          <tr>
            <th>Mahasiswa</th>
            <th>NIM</th>
            <th class="num">IPK</th>
            <th class="num">SKS</th>
            <th class="num">Maks</th>
            <th>Status Risiko</th>
            <th>Status Bimbingan</th>
            <th>Notes Kondisi Perwalian</th>
          </tr>
        </thead>
        <tbody>
          ${data.students.length ? data.students.map((s) => `
            <tr class="clickable" data-open-nim="${esc(s.nim)}">
              <td><strong>${esc(s.nama)}</strong></td>
              <td class="num-val">${esc(s.nim)}</td>
              <td class="num">${fmt2(s.ipk)}</td>
              <td class="num">${s.sks_lulus}</td>
              <td class="num">${s.batas_sks}</td>
              <td>${riskBadge(s.tingkat, s.status_singkat)}</td>
              <td>${advisingBadge(s.status_bimbingan)}</td>
              <td><div class="note-preview">${esc(s.catatan_perwalian)}</div></td>
            </tr>
          `).join('') : `<tr><td colspan="8" style="text-align:center;color:var(--text-muted);padding:24px">Tidak ada mahasiswa yang cocok dengan filter.</td></tr>`}
        </tbody>
      </table>
    </div>
  `;

  $('advisorSelect').addEventListener('change', (e) => { state.advisor = e.target.value; render(); });
  root.querySelectorAll('[data-filter-status]').forEach((row) => {
    row.addEventListener('click', () => {
      const k = row.dataset.filterStatus;
      state.statusFilter = state.statusFilter === k ? 'Semua' : k;
      render();
    });
  });
  root.querySelectorAll('[data-pill]').forEach((btn) => {
    btn.addEventListener('click', () => { state.statusFilter = btn.dataset.pill; render(); });
  });
  let timer;
  $('rosterSearch').addEventListener('input', (e) => {
    clearTimeout(timer);
    timer = setTimeout(() => { state.searchQuery = e.target.value; render(); }, 220);
  });
  root.querySelectorAll('[data-open-nim]').forEach((tr) => {
    tr.addEventListener('click', () => {
      state.selectedNim = tr.dataset.openNim;
      state.plannedSks = null;
      state.noteToast = '';
      state.menu = 'perwalian';
      render({ scrollTop: true });
    });
  });
}

/* ==========================================================================
   View 02: Perwalian Mahasiswa (Detail + Simulasi KRS + Notes Interaktif)
   ========================================================================== */

async function renderPerwalian(root) {
  const listUrl = state.role === 'Dosen Wali'
    ? `/api/dosen-wali?period=${state.period}&advisor=${encodeURIComponent(state.advisor)}`
    : `/api/kps?period=${state.period}`;
  const listData = await apiGet(listUrl);
  const pool = state.role === 'Dosen Wali' ? listData.students : listData.all_students;
  if (!pool.some((s) => s.nim === state.selectedNim) && pool.length) state.selectedNim = pool[0].nim;

  const qPlanned = state.plannedSks !== null ? `&planned_sks=${state.plannedSks}` : '';
  const detail = await apiGet(`/api/student/${encodeURIComponent(state.selectedNim)}?period=${state.period}${qPlanned}`);
  const canEditNote = state.role === 'Dosen Wali' || state.role === 'Koordinator Program Studi';

  root.innerHTML = `
    ${heroHtml(
      `${detail.student.prodi.toUpperCase()} · FST · UNIVERSITAS AIRLANGGA`,
      'Perwalian Mahasiswa',
      `${detail.student.nama} (${detail.student.nim}) · Dosen Wali: ${detail.student.dosen_wali} · Awal semester ${state.period}`
    )}

    <div class="toolbar-bar" style="border-bottom:1px solid var(--border-rule);margin-bottom:18px">
      <div class="toolbar-group">
        <span class="field-kicker muted-label">MAHASISWA</span>
        <select id="studentSelect" class="tech-select" style="min-width:300px">
          ${pool.map((s) => `<option value="${esc(s.nim)}" ${s.nim === detail.student.nim ? 'selected' : ''}>${esc(s.nama)} · ${esc(s.nim)} (${esc(s.status_singkat)})</option>`).join('')}
        </select>
      </div>
      <div class="toolbar-group">
        <span class="field-kicker muted-label">RENCANA TOTAL SKS KRS</span>
        <input id="plannedSksInput" class="tech-input num-val" type="number" min="0" max="60" value="${detail.planned_sks}" style="width:84px" />
        <button type="button" id="applyKrsBtn" class="btn-primary"><span>HITUNG KRS</span></button>
      </div>
    </div>

    <div class="section-header" style="margin-top:0">
      <div>
        <div class="section-eyebrow">CATATAN KONDISI &amp; TINDAK LANJUT</div>
        <h3 class="section-title">Notes Perwalian (${detail.notes_history.length})</h3>
      </div>
      <div>${advisingBadge(detail.student.status_bimbingan)}</div>
    </div>

    <div class="ruled-grid cols-2" style="margin-bottom:20px">
      <div class="ruled-cell">
        <div class="field-kicker muted-label" style="margin-bottom:10px">RIWAYAT CATATAN KONDISI MAHASISWA</div>
        <div class="notes-list">
          ${detail.notes_history.slice().reverse().map((n, idx) => `
            <div class="note-item ${idx === 0 ? 'latest' : ''}">
              <div class="note-meta">
                <span>${esc(n.author)}</span>
                <span>${esc(n.timestamp)}</span>
              </div>
              <p class="note-text">${esc(n.text)}</p>
            </div>
          `).join('')}
        </div>
      </div>

      <div class="ruled-cell inset">
        <div class="field-kicker muted-label" style="margin-bottom:10px">TAMBAH CATATAN &amp; STATUS BIMBINGAN</div>
        ${canEditNote ? `
          <form id="noteForm">
            <div class="field-group" style="margin-bottom:12px">
              <label for="statusBimbinganSelect">Status Tindak Lanjut Perwalian</label>
              <select id="statusBimbinganSelect" class="tech-select" style="width:100%">
                ${state.meta.advising_statuses.map((st) => `<option value="${esc(st)}" ${st === detail.student.status_bimbingan ? 'selected' : ''}>${esc(st)}</option>`).join('')}
              </select>
            </div>
            <div class="field-group" style="margin-bottom:12px">
              <label for="newNoteText">Catatan Hasil Konsultasi</label>
              <textarea id="newNoteText" class="tech-textarea" placeholder="Tulis hasil diskusi, kendala mahasiswa, atau rencana perbaikan nilai untuk semester ini..."></textarea>
            </div>
            <button type="submit" class="btn-primary" style="width:100%;height:38px;justify-content:center">
              <span>SIMPAN CATATAN &amp; PERBARUI STATUS</span>
            </button>
            ${state.noteToast ? `<div class="save-toast">${esc(state.noteToast)}</div>` : ''}
          </form>
        ` : `<p class="section-caption">Catatan perwalian dikelola oleh Dosen Wali.</p>`}
      </div>
    </div>

    ${renderAnalysisResultHtml(detail.analysis)}

    <div class="section-header">
      <div>
        <div class="section-eyebrow">RIWAYAT AKADEMIK</div>
        <h3 class="section-title">Riwayat KHS &amp; Tren Indeks Prestasi</h3>
      </div>
    </div>

    <div class="ruled-grid cols-2">
      <div class="ruled-cell">${ipsIpkLineSvg(detail.history)}</div>
      <div class="ruled-cell" style="padding:0">
        <table class="data-table">
          <thead>
            <tr><th>Sem</th><th class="num">IPS</th><th class="num">IPK</th><th class="num">SKS Ambil</th><th class="num">SKS Lulus</th><th class="num">SKS D</th></tr>
          </thead>
          <tbody>
            ${detail.history.map((h) => `
              <tr>
                <td>Sem ${h.semester}</td>
                <td class="num">${fmt2(h.ips)}</td>
                <td class="num">${fmt2(h.ipk)}</td>
                <td class="num">${h.sks_diambil}</td>
                <td class="num">${h.sks_lulus}</td>
                <td class="num">${h.sks_d}</td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      </div>
    </div>

    ${detail.courses.length ? `
      <div class="section-header">
        <div>
          <div class="section-eyebrow">TRANSKRIP SIMULASI</div>
          <h3 class="section-title">Pengambilan Mata Kuliah (${detail.courses.length} Entri)</h3>
        </div>
        <button type="button" id="toggleCoursesBtn" class="btn-secondary">
          <span>${state.showAllCourses ? 'SEMBUNYIKAN TRANSKRIP' : 'TAMPILKAN TRANSKRIP'}</span>
        </button>
      </div>
      ${state.showAllCourses ? `
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr><th>Sem</th><th>Kode</th><th>Mata Kuliah</th><th class="num">SKS</th><th class="num">Nilai</th><th>Berlaku</th></tr>
            </thead>
            <tbody>
              ${detail.courses.map((c) => `
                <tr>
                  <td>${c.semester}</td>
                  <td>${esc(c.kode)}</td>
                  <td>${esc(c.nama)}</td>
                  <td class="num">${c.sks}</td>
                  <td class="num"><strong>${esc(c.nilai)}</strong></td>
                  <td class="field-kicker">${c.berlaku ? 'YA' : 'DIGANTI'}</td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      ` : ''}
    ` : ''}
  `;

  $('studentSelect').addEventListener('change', (e) => {
    state.selectedNim = e.target.value; state.plannedSks = null; state.noteToast = ''; render();
  });
  const submitKrs = () => { state.plannedSks = Number($('plannedSksInput').value); render(); };
  $('applyKrsBtn').addEventListener('click', submitKrs);
  $('plannedSksInput').addEventListener('keydown', (e) => { if (e.key === 'Enter') submitKrs(); });

  const noteForm = $('noteForm');
  if (noteForm) {
    noteForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const note = $('newNoteText').value.trim();
      const status_bimbingan = $('statusBimbinganSelect').value;
      const author = state.role === 'Koordinator Program Studi' ? `KPS (${state.meta.si_meta.kps})` : detail.student.dosen_wali;
      const res = await fetch(`/api/student/${encodeURIComponent(detail.student.nim)}/note`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ note, status_bimbingan, author }),
      });
      if (res.ok) {
        state.noteToast = `Catatan & status "${status_bimbingan}" berhasil disimpan.`;
        render();
      } else {
        let errMsg = 'Gagal menyimpan catatan.';
        try { const err = JSON.parse(await res.text()); if (err && err.detail) errMsg = err.detail; } catch (_) {}
        state.noteToast = errMsg;
        render();
      }
    });
  }
  const toggleBtn = $('toggleCoursesBtn');
  if (toggleBtn) toggleBtn.addEventListener('click', () => { state.showAllCourses = !state.showAllCourses; render(); });
}

/* ==========================================================================
   View 03: Simulasi KRS (Khusus Portal Mahasiswa)
   ========================================================================== */

function renderCekIndividu(root) {
  const f = state.manualForm;
  const isSem1 = Number(f.semester_akan) === 1;

  root.innerHTML = `
    ${heroHtml(
      'PORTAL MAHASISWA · SIMULASI MANDIRI',
      'Simulasi KRS & Progres Studi',
      'Uji skenario IPS, IPK, SKS lulus, dan rencana SKS secara mandiri sebelum berkonsultasi dengan dosen wali.'
    )}

    <div class="ruled-grid cols-2">
      <div class="ruled-cell">
        <div class="section-eyebrow">INPUT SKENARIO KHS</div>
        <h3 class="section-title" style="margin-bottom:16px">Parameter Simulasi Mandiri</h3>
        <form id="cekIndividuForm">
          <div class="form-grid" style="margin-bottom:14px">
            <div class="field-group">
              <label for="fNama">Nama (Opsional)</label>
              <input id="fNama" class="tech-input" type="text" value="${esc(f.nama)}" placeholder="Contoh: Raka Pratama" />
            </div>
            <div class="field-group">
              <label for="fNim">NIM (Opsional)</label>
              <input id="fNim" class="tech-input num-val" type="text" value="${esc(f.nim)}" placeholder="Contoh: 18724099" />
            </div>
          </div>
          <div class="form-grid" style="margin-bottom:14px">
            <div class="field-group">
              <label for="fSemester">Semester yang Akan Ditempuh (1-30)</label>
              <input id="fSemester" class="tech-input num-val" type="number" min="1" max="30" value="${f.semester_akan}" />
            </div>
            <div class="field-group">
              <label for="fRencana">Total SKS Rencana KRS (0-60)</label>
              <input id="fRencana" class="tech-input num-val" type="number" min="0" max="60" value="${f.rencana_sks}" />
            </div>
          </div>
          <div class="form-grid" style="margin-bottom:14px">
            <div class="field-group">
              <label for="fIps">IPS Semester Terakhir (0.00-4.00)</label>
              <input id="fIps" class="tech-input num-val" type="number" step="0.01" min="0" max="4" value="${f.ips}" ${isSem1 ? 'disabled' : ''} />
            </div>
            <div class="field-group">
              <label for="fIpk">IPK Kumulatif (0.00-4.00)</label>
              <input id="fIpk" class="tech-input num-val" type="number" step="0.01" min="0" max="4" value="${f.ipk}" ${isSem1 ? 'disabled' : ''} />
            </div>
          </div>
          <div class="form-grid" style="margin-bottom:18px">
            <div class="field-group">
              <label for="fSksLulus">SKS Lulus Kumulatif</label>
              <input id="fSksLulus" class="tech-input num-val" type="number" min="0" max="720" value="${f.sks_lulus}" ${isSem1 ? 'disabled' : ''} />
            </div>
            <div class="field-group">
              <label for="fSksD">SKS Bernilai D</label>
              <input id="fSksD" class="tech-input num-val" type="number" min="0" max="720" value="${f.sks_d}" ${isSem1 ? 'disabled' : ''} />
            </div>
          </div>
          <div class="toolbar-group">
            <button type="submit" class="btn-primary"><span>HITUNG SIMULASI</span></button>
            <button type="button" id="presetPrioBtn" class="btn-secondary"><span>CONTOH PRIORITAS</span></button>
            <button type="button" id="presetWarnBtn" class="btn-secondary"><span>CONTOH PERHATIAN</span></button>
            <button type="button" id="presetSafeBtn" class="btn-secondary"><span>CONTOH AMAN</span></button>
          </div>
        </form>

        ${state.manualErrors ? `
          <div class="error-box">
            <strong>Validasi input gagal:</strong>
            <ul style="margin:6px 0 0 18px;padding:0">${state.manualErrors.map((e) => `<li>${esc(e)}</li>`).join('')}</ul>
          </div>
        ` : ''}
      </div>

      <div class="ruled-cell inset sim-result-wrap">
        <div class="section-eyebrow">HASIL SIMULASI</div>
        <h3 class="section-title" style="margin-bottom:16px">Estimasi Kapasitas KRS &amp; Status</h3>
        ${state.manualResult
          ? renderAnalysisResultHtml(state.manualResult)
          : `<p class="section-caption">Tekan <strong>Hitung Simulasi</strong> atau pilih salah satu tombol contoh skenario di sebelah kiri untuk menguji batas SKS, potensi peringatan evaluasi studi, dan estimasi semester pemenuhan 144 SKS.</p>`
        }
      </div>
    </div>
  `;

  $('fSemester').addEventListener('change', (e) => { state.manualForm.semester_akan = Number(e.target.value); renderCekIndividu(root); });
  $('presetPrioBtn').addEventListener('click', () => {
    state.manualForm = { semester_akan: 5, nama: 'Simulasi Evaluasi I', nim: '18724901', ips: 1.72, ipk: 1.85, sks_lulus: 34, sks_d: 10, rencana_sks: 20 };
    runManualAnalysis(root);
  });
  $('presetWarnBtn').addEventListener('click', () => {
    state.manualForm = { semester_akan: 5, nama: 'Simulasi Perhatian', nim: '18724903', ips: 2.45, ipk: 2.52, sks_lulus: 64, sks_d: 16, rencana_sks: 20 };
    runManualAnalysis(root);
  });
  $('presetSafeBtn').addEventListener('click', () => {
    state.manualForm = { semester_akan: 5, nama: 'Simulasi Normal', nim: '18724902', ips: 3.45, ipk: 3.38, sks_lulus: 78, sks_d: 0, rencana_sks: 22 };
    runManualAnalysis(root);
  });
  $('cekIndividuForm').addEventListener('submit', (e) => {
    e.preventDefault();
    state.manualForm = {
      semester_akan: Number($('fSemester').value),
      nama: $('fNama').value, nim: $('fNim').value,
      ips: Number($('fIps').value), ipk: Number($('fIpk').value),
      sks_lulus: Number($('fSksLulus').value), sks_d: Number($('fSksD').value),
      rencana_sks: Number($('fRencana').value),
    };
    runManualAnalysis(root);
  });
}

async function runManualAnalysis(root) {
  const res = await fetch('/api/cek-individu', {
    method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
    body: JSON.stringify(state.manualForm),
  });
  let data = null;
  try { data = JSON.parse(await res.text()); } catch (_) {}
  if (res.ok && data && data.valid) { state.manualResult = data.analysis; state.manualErrors = null; }
  else { state.manualResult = null; state.manualErrors = (data && data.errors) || [(data && data.detail) || 'Input tidak valid atau server sedang sibuk.']; }
  renderCekIndividu(root);
}

/* ==========================================================================
   View 04: Koordinator Program Studi (15 Dosen Tetap Asli S1 SI UNAIR)
   ========================================================================== */

async function renderKps(root) {
  const params = new URLSearchParams({
    period: String(state.period), advisor: state.kpsAdvisorFilter,
    status: state.statusFilter, q: state.searchQuery,
  });
  const data = await apiGet(`/api/kps?${params}`);
  const exportUrl = `/api/export.csv?scope=kps&period=${state.period}&advisor=${encodeURIComponent(state.kpsAdvisorFilter)}&status=${encodeURIComponent(state.statusFilter)}&q=${encodeURIComponent(state.searchQuery)}`;

  const totalPages = Math.max(1, Math.ceil(data.follow_up.length / state.pageSize));
  state.page = Math.min(state.page, totalPages);
  const start = (state.page - 1) * state.pageSize;
  const pageRows = data.follow_up.slice(start, start + state.pageSize);

  root.innerHTML = `
    ${heroHtml(
      'KOORDINATOR PROGRAM STUDI · S1 SISTEM INFORMASI UNAIR',
      'Monitoring Program Studi',
      `${data.prodi} · KPS: ${data.kps} · ${data.advisor_summary.length} Dosen Tetap · Awal semester ${state.period}`
    )}

    ${kpiStripHtml(data.kpis, true)}

    <div class="section-header">
      <div>
        <div class="section-eyebrow">MATRIKS 15 DOSEN TETAP S1 SISTEM INFORMASI UNAIR</div>
        <h3 class="section-title">Distribusi Status Bimbingan per Dosen Wali</h3>
      </div>
      <div class="toolbar-group">
        ${state.kpsAdvisorFilter !== 'Semua Dosen Wali' ? `<button type="button" id="clearKpsAdv" class="btn-secondary"><span>TAMPILKAN SEMUA DOSEN</span></button>` : ''}
        <a href="${exportUrl}" class="btn-secondary"><span>UNDUH REKAP CSV</span></a>
      </div>
    </div>

    <div class="table-wrap">
      <table class="data-table">
        <thead>
          <tr>
            <th>Dosen Wali (S1 Sistem Informasi UNAIR)</th>
            <th class="num">Bimbingan</th>
            <th class="num">Tanpa Peringatan</th>
            <th class="num">Perhatian</th>
            <th class="num">Prioritas</th>
            <th class="num">KRS Disetujui</th>
            <th>Proporsi Risiko</th>
          </tr>
        </thead>
        <tbody>
          ${data.advisor_summary.map((a) => {
            const t = Math.max(1, a.mahasiswa_wali);
            const active = state.kpsAdvisorFilter === a.dosen_wali;
            return `
              <tr class="clickable ${active ? 'active-row' : ''}" data-kps-adv="${esc(a.dosen_wali)}">
                <td><strong>${esc(a.dosen_wali)}</strong></td>
                <td class="num">${a.mahasiswa_wali}</td>
                <td class="num">${a.tanpa_peringatan}</td>
                <td class="num">${a.perhatian}</td>
                <td class="num"><strong>${a.prioritas}</strong></td>
                <td class="num">${a.sudah_disetujui} / ${a.mahasiswa_wali}</td>
                <td style="min-width:160px">
                  <div style="display:flex;height:14px;border-radius:3px;overflow:hidden"
                       data-tip-title="${esc(a.dosen_wali)}"
                       data-tip-lines="Prioritas::${a.prioritas} mhs||Perhatian::${a.perhatian} mhs||Tanpa Peringatan::${a.tanpa_peringatan} mhs||KRS Disetujui::${a.sudah_disetujui}/${a.mahasiswa_wali}"
                       data-tip-hint="Klik baris untuk memfilter daftar tindak lanjut">
                    <div style="width:${(a.prioritas / t) * 100}%;background:#120f3e"></div>
                    <div style="width:${(a.perhatian / t) * 100}%;background:#1c75bc"></div>
                    <div style="width:${(a.tanpa_peringatan / t) * 100}%;background:#55b8eb"></div>
                  </div>
                </td>
              </tr>
            `;
          }).join('')}
        </tbody>
      </table>
    </div>
    <p class="section-caption" style="margin-top:8px">Klik nama dosen wali pada tabel di atas untuk memfilter daftar tindak lanjut di bawah.</p>

    <div class="section-header">
      <div>
        <div class="section-eyebrow">TREN &amp; JENIS PERINGATAN</div>
        <h3 class="section-title">Perkembangan Status Angkatan Sistem Informasi</h3>
      </div>
    </div>

    <div class="ruled-grid cols-2">
      <div class="ruled-cell">
        <div class="field-kicker muted-label" style="margin-bottom:10px">TREN STATUS PER PERIODE (SEM 2-5)</div>
        ${stackedTrendSvg(data.trend)}
      </div>
      <div class="ruled-cell">
        <div class="field-kicker muted-label" style="margin-bottom:12px">JENIS PERINGATAN · AWAL SEMESTER ${state.period}</div>
        ${alertFrequencyHtml(data.alert_frequency)}
      </div>
    </div>

    <div class="section-header">
      <div>
        <div class="section-eyebrow">TINDAK LANJUT LINTAS DOSEN WALI</div>
        <h3 class="section-title">Daftar Tindak Lanjut (${data.follow_up.length}) ${state.kpsAdvisorFilter !== 'Semua Dosen Wali' ? '· ' + esc(state.kpsAdvisorFilter) : ''}</h3>
      </div>
      <p class="section-caption">Klik baris untuk membuka Perwalian &amp; membaca Notes lengkap.</p>
    </div>

    <div class="toolbar-bar">
      <div class="toolbar-group">
        ${['Semua', 'Prioritas', 'Perhatian', 'Tanpa peringatan'].map((s) => `
          <button type="button" class="pill-btn ${state.statusFilter === s ? 'active' : ''}" data-pill="${esc(s)}">${esc(s)}</button>
        `).join('')}
      </div>
      <input id="kpsSearch" class="tech-input search-input" type="search" placeholder="Cari mahasiswa, NIM, dosen, atau notes" value="${esc(state.searchQuery)}" />
    </div>

    <div class="table-wrap">
      <table class="data-table">
        <thead>
          <tr><th>Mahasiswa</th><th>NIM</th><th>Dosen Wali</th><th class="num">IPK</th><th>Status</th><th>Bimbingan</th><th>Notes Kondisi</th></tr>
        </thead>
        <tbody>
          ${pageRows.map((s) => `
            <tr class="clickable" data-open-nim="${esc(s.nim)}">
              <td><strong>${esc(s.nama)}</strong></td>
              <td class="num-val">${esc(s.nim)}</td>
              <td>${esc(s.dosen_wali)}</td>
              <td class="num">${fmt2(s.ipk)}</td>
              <td>${riskBadge(s.tingkat, s.status_singkat)}</td>
              <td>${advisingBadge(s.status_bimbingan)}</td>
              <td><div class="note-preview">${esc(s.catatan_perwalian)}</div></td>
            </tr>
          `).join('')}
        </tbody>
      </table>
    </div>
    <div class="pagination-bar">
      <span class="field-kicker muted-label">HALAMAN ${state.page} / ${totalPages} · MENAMPILKAN ${pageRows.length} DARI ${data.follow_up.length}</span>
      <div class="toolbar-group">
        <button type="button" class="btn-secondary" id="prevPage" ${state.page <= 1 ? 'disabled' : ''}>← SEBELUMNYA</button>
        <button type="button" class="btn-secondary" id="nextPage" ${state.page >= totalPages ? 'disabled' : ''}>BERIKUTNYA →</button>
      </div>
    </div>
  `;

  const clearBtn = $('clearKpsAdv');
  if (clearBtn) clearBtn.addEventListener('click', () => { state.kpsAdvisorFilter = 'Semua Dosen Wali'; state.page = 1; render(); });
  root.querySelectorAll('[data-kps-adv]').forEach((tr) => {
    tr.addEventListener('click', () => {
      state.kpsAdvisorFilter = state.kpsAdvisorFilter === tr.dataset.kpsAdv ? 'Semua Dosen Wali' : tr.dataset.kpsAdv;
      state.page = 1; render();
    });
  });
  root.querySelectorAll('[data-pill]').forEach((btn) => {
    btn.addEventListener('click', () => { state.statusFilter = btn.dataset.pill; state.page = 1; render(); });
  });
  let timer;
  $('kpsSearch').addEventListener('input', (e) => {
    clearTimeout(timer);
    timer = setTimeout(() => { state.searchQuery = e.target.value; state.page = 1; render(); }, 220);
  });
  root.querySelectorAll('[data-open-nim]').forEach((tr) => {
    tr.addEventListener('click', () => { state.selectedNim = tr.dataset.openNim; state.plannedSks = null; state.menu = 'perwalian'; render({ scrollTop: true }); });
  });
  $('prevPage').addEventListener('click', () => { state.page--; render(); });
  $('nextPage').addEventListener('click', () => { state.page++; render(); });
}

/* ==========================================================================
   View 05: Akademik Fakultas (8 Prodi S1 FST UNAIR)
   ========================================================================== */

async function renderFakultas(root) {
  const params = new URLSearchParams({
    period: String(state.period), prodi: state.prodiFilter,
    status: state.statusFilter, q: state.searchQuery,
  });
  const data = await apiGet(`/api/fakultas?${params}`);
  const exportUrl = `/api/export.csv?scope=fakultas&period=${state.period}&prodi=${encodeURIComponent(state.prodiFilter)}&status=${encodeURIComponent(state.statusFilter)}&q=${encodeURIComponent(state.searchQuery)}`;

  root.innerHTML = `
    ${heroHtml(
      'FAKULTAS SAINS DAN TEKNOLOGI (KAMPUS C) · UNIVERSITAS AIRLANGGA',
      'Monitoring Akademik Fakultas',
      `Seluruh 8 Program Studi S1 FST UNAIR (${data.integrity.total_students} mahasiswa · ${data.integrity.total_dosen} dosen wali) · Awal semester ${state.period}`
    )}

    <div class="toolbar-bar" style="border-bottom:1px solid var(--border-rule);margin-bottom:16px">
      <div class="toolbar-group">
        <span class="field-kicker muted-label">FILTER PROGRAM STUDI S1 FST</span>
        <select id="prodiSelect" class="tech-select" style="min-width:290px">
          ${data.prodi_options.map((p) => `<option value="${esc(p)}" ${p === data.selected_prodi ? 'selected' : ''}>${esc(p)}</option>`).join('')}
        </select>
      </div>
      <a href="${exportUrl}" class="btn-secondary"><span>UNDUH CSV FAKULTAS</span></a>
    </div>

    ${kpiStripHtml(data.kpis, true)}

    <div class="section-header">
      <div>
        <div class="section-eyebrow">8 PROGRAM STUDI S1 FST UNAIR</div>
        <h3 class="section-title">Perbandingan Distribusi Risiko Antar Program Studi</h3>
      </div>
      <p class="section-caption">Klik batang atau baris prodi untuk memfilter tren &amp; daftar evaluasi.</p>
    </div>

    ${comparisonBarChartHtml(
      data.prodi_summary.map((p) => ({
        key: p.prodi,
        label: p.prodi,
        total: p.mahasiswa,
        prioritas: p.prioritas,
        perhatian: p.perhatian,
        tanpa_peringatan: p.tanpa_peringatan,
      })),
      { selectedKey: state.prodiFilter, dataAttr: 'data-pick-prodi', hint: 'Klik batang untuk memfilter tren & evaluasi prodi ini' }
    )}

    <div class="table-wrap">
      <table class="data-table">
        <thead>
          <tr><th>Departemen</th><th>Program Studi S1</th><th class="num">Dosen</th><th class="num">Mhs</th><th class="num">Aman</th><th class="num">Perhatian</th><th class="num">Prioritas</th><th class="num">Rasio Prioritas</th></tr>
        </thead>
        <tbody>
          ${data.prodi_summary.map((p) => {
            const rasio = p.mahasiswa ? ((p.prioritas / p.mahasiswa) * 100).toFixed(1) : '0.0';
            return `
              <tr class="clickable ${state.prodiFilter === p.prodi ? 'active-row' : ''}" data-pick-prodi="${esc(p.prodi)}">
                <td>${esc(p.departemen)}</td>
                <td><strong>${esc(p.prodi)}</strong></td>
                <td class="num">${p.dosen_wali}</td>
                <td class="num">${p.mahasiswa}</td>
                <td class="num">${p.tanpa_peringatan}</td>
                <td class="num">${p.perhatian}</td>
                <td class="num"><strong>${p.prioritas}</strong></td>
                <td class="num">${p.prioritas > 0
                  ? `<span class="risk-badge level-2">${rasio}%</span>`
                  : `<span class="risk-badge level-0">0%</span>`
                }</td>
              </tr>
            `;
          }).join('')}
        </tbody>
      </table>
    </div>

    <div class="section-header">
      <div>
        <div class="section-eyebrow">TREN &amp; JENIS PERINGATAN FST</div>
        <h3 class="section-title">Analisis Lintas Periode</h3>
      </div>
    </div>

    <div class="ruled-grid cols-2">
      <div class="ruled-cell">
        <div class="field-kicker muted-label" style="margin-bottom:10px">TREN STATUS FAKULTAS (SEM 2-5)</div>
        ${stackedTrendSvg(data.trend)}
      </div>
      <div class="ruled-cell">
        <div class="field-kicker muted-label" style="margin-bottom:12px">JENIS PERINGATAN · AWAL SEMESTER ${state.period}</div>
        ${alertFrequencyHtml(data.alert_frequency)}
      </div>
    </div>

    <div class="section-header">
      <div>
        <div class="section-eyebrow">VERIFIKASI EVALUASI STUDI</div>
        <h3 class="section-title">Daftar Kasus Evaluasi I-III (${data.evaluation_cases.length})</h3>
      </div>
      <p class="section-caption">Menampilkan indikator evaluasi objektif tanpa catatan personal perwalian.</p>
    </div>

    <div class="table-wrap">
      <table class="data-table">
        <thead>
          <tr><th>Program Studi</th><th>NIM</th><th>Nama</th><th>Tahap</th><th class="num">SKS</th><th class="num">IPK</th><th>Indikator Evaluasi</th></tr>
        </thead>
        <tbody>
          ${data.evaluation_cases.length ? data.evaluation_cases.slice(0, 15).map((c) => `
            <tr>
              <td>${esc(c.prodi)}</td>
              <td class="num-val">${esc(c.nim)}</td>
              <td><strong>${esc(c.nama)}</strong></td>
              <td><span class="risk-badge level-2">${esc(c.tahap)}</span></td>
              <td class="num">${c.sks_lulus}</td>
              <td class="num">${fmt2(c.ipk)}</td>
              <td>Syarat minimal: ${esc(c.ketentuan)}</td>
            </tr>
          `).join('') : `<tr><td colspan="7" style="text-align:center;color:var(--text-muted);padding:20px">Tidak ada kasus evaluasi pada cakupan ini.</td></tr>`}
        </tbody>
      </table>
    </div>
  `;

  $('prodiSelect').addEventListener('change', (e) => { state.prodiFilter = e.target.value; render(); });
  root.querySelectorAll('[data-pick-prodi]').forEach((el) => {
    el.addEventListener('click', () => {
      state.prodiFilter = state.prodiFilter === el.dataset.pickProdi ? 'Semua Program Studi S1 FST (8 Prodi)' : el.dataset.pickProdi;
      render();
    });
  });
  root.querySelectorAll('[data-chart-mode]').forEach((btn) => {
    btn.addEventListener('click', () => { state.chartMode = btn.dataset.chartMode; render(); });
  });
}

/* ==========================================================================
   View 06: Akademik Universitas (Kampus A, B, C · 14 Fakultas S1 · 40 Prodi S1)
   ========================================================================== */

async function renderUniversitas(root) {
  const params = new URLSearchParams({
    period: String(state.period), campus: state.univCampus,
    faculty: state.univFaculty, only_priority: String(state.univOnlyPriority),
  });
  const data = await apiGet(`/api/universitas?${params}`);

  root.innerHTML = `
    ${heroHtml(
      'TINGKAT UNIVERSITAS AIRLANGGA · KAMPUS A, KAMPUS B & KAMPUS C (ANONIM)',
      'Monitoring Akademik Universitas',
      `Peta berjenjang 14 Fakultas S1 (40 Prodi S1) lintas Kampus A, B, dan C · Angka FST tersinkronisasi penuh dari Akademik Fakultas · Awal semester ${state.period}`
    )}

    <div class="section-header" style="margin-top:0">
      <div>
        <div class="section-eyebrow">SEBARAN PER KAMPUS UNAIR</div>
        <h3 class="section-title">Kampus A, Kampus B, dan Kampus C</h3>
      </div>
      <div class="toolbar-group">
        ${['Semua', 'Kampus A', 'Kampus B', 'Kampus C'].map((k) => `
          <button type="button" class="pill-btn ${state.univCampus === k ? 'active' : ''}" data-campus="${esc(k)}">${esc(k === 'Semua' ? 'Semua Kampus' : k)}</button>
        `).join('')}
      </div>
    </div>

    <div class="ruled-grid cols-3" style="margin-bottom:18px">
      ${data.campus_summary.map((c) => `
        <div class="ruled-cell clickable-card ${state.univCampus === c.kampus ? 'selected' : ''}" data-campus="${esc(c.kampus)}">
          <div class="kpi-label"><span>${esc(c.kampus)}</span><span>${c.jumlah_fakultas} FAK · ${c.jumlah_prodi} PRODI</span></div>
          <div class="kpi-value" style="margin:6px 0 4px">${c.mahasiswa.toLocaleString('id-ID')} <span style="font-size:13px;font-weight:600;color:var(--text-secondary)">mhs</span></div>
          <div class="kpi-sub" style="margin-bottom:12px">${esc(c.fokus)}</div>
          <div style="display:flex;justify-content:space-between;align-items:center">
            <span class="risk-badge level-2">${c.prioritas} PRIORITAS (${c.rasio_prioritas}%)</span>
            <span class="field-kicker muted-label">${c.prodi_prioritas}/${c.jumlah_prodi} PRODI</span>
          </div>
        </div>
      `).join('')}
    </div>

    ${kpiStripHtml(data.kpis, true, `CAKUPAN ${state.univFaculty !== 'Semua Fakultas' ? state.univFaculty : state.univCampus.toUpperCase()}`)}

    <div class="section-header">
      <div>
        <div class="section-eyebrow">REKAP FAKULTAS S1 (${data.faculty_table.length} FAKULTAS)</div>
        <h3 class="section-title">Perbandingan Status Antar Fakultas</h3>
      </div>
      <div class="toolbar-group">
        ${state.univFaculty !== 'Semua Fakultas' ? `<button type="button" id="clearUnivFac" class="btn-secondary"><span>RESET FILTER FAKULTAS</span></button>` : ''}
      </div>
    </div>

    ${comparisonBarChartHtml(
      data.faculty_table.map((f) => ({
        key: f.kode_fakultas,
        label: `${f.kode_fakultas} · ${f.fakultas.replace('Fakultas ', '')}`,
        total: f.mahasiswa,
        prioritas: f.prioritas,
        perhatian: f.perhatian,
        tanpa_peringatan: f.tanpa_peringatan,
      })),
      { selectedKey: state.univFaculty, dataAttr: 'data-pick-fac', hint: 'Klik batang untuk memfilter prodi di fakultas ini' }
    )}

    <div class="table-wrap">
      <table class="data-table">
        <thead>
          <tr><th>Kampus</th><th>Kode</th><th>Fakultas</th><th class="num">Prodi S1</th><th class="num">Prodi Prio</th><th class="num">Mahasiswa</th><th class="num">Aman</th><th class="num">Perhatian</th><th class="num">Prioritas</th><th class="num">Rasio Prio</th></tr>
        </thead>
        <tbody>
          ${data.faculty_table.map((f) => `
            <tr class="clickable ${state.univFaculty === f.kode_fakultas ? 'active-row' : ''}" data-pick-fac="${esc(f.kode_fakultas)}">
              <td class="field-kicker">${esc(f.kampus)}</td>
              <td><strong>${esc(f.kode_fakultas)}</strong></td>
              <td><strong>${esc(f.fakultas)}</strong></td>
              <td class="num">${f.jumlah_prodi}</td>
              <td class="num">${f.prodi_prioritas}</td>
              <td class="num">${f.mahasiswa.toLocaleString('id-ID')}</td>
              <td class="num">${f.tanpa_peringatan}</td>
              <td class="num">${f.perhatian}</td>
              <td class="num"><strong>${f.prioritas}</strong></td>
              <td class="num"><span class="risk-badge ${f.prioritas > 0 ? 'level-2' : 'level-0'}">${f.rasio_prioritas}%</span></td>
            </tr>
          `).join('')}
        </tbody>
      </table>
    </div>
    <p class="section-caption" style="margin-top:8px">Klik baris fakultas (misalnya FST, FEB, FISIP, atau FTMM) untuk melihat rincian prodi S1 di bawah.</p>

    <div class="section-header">
      <div>
        <div class="section-eyebrow">RINCIAN PROGRAM STUDI S1 (${data.prodi_table.length} PRODI)</div>
        <h3 class="section-title">Sebaran Prodi ${state.univFaculty !== 'Semua Fakultas' ? '· ' + esc(state.univFaculty) : ''}</h3>
      </div>
      <div class="toolbar-group">
        <button type="button" id="toggleOnlyPrio" class="pill-btn ${state.univOnlyPriority ? 'active' : ''}">
          ${state.univOnlyPriority ? 'HANYA PRODI PRIORITAS (AKTIF)' : 'FILTER HANYA PRODI PRIORITAS'}
        </button>
      </div>
    </div>

    <div class="table-wrap">
      <table class="data-table">
        <thead>
          <tr><th>Kampus</th><th>Fakultas</th><th>Program Studi S1</th><th class="num">Mahasiswa</th><th class="num">Aman</th><th class="num">Perhatian</th><th class="num">Prioritas</th><th>Status Prodi</th></tr>
        </thead>
        <tbody>
          ${data.prodi_table.map((p) => `
            <tr>
              <td class="field-kicker">${esc(p.kampus)}</td>
              <td><strong>${esc(p.kode_fakultas)}</strong></td>
              <td><strong>${esc(p.prodi)}</strong></td>
              <td class="num">${p.mahasiswa}</td>
              <td class="num">${p.tanpa_peringatan}</td>
              <td class="num">${p.perhatian}</td>
              <td class="num"><strong>${p.prioritas}</strong></td>
              <td>${p.prioritas > 0
                ? `<span class="risk-badge level-2">PRIORITAS (${p.proporsi_prioritas}%)</span>`
                : `<span class="risk-badge level-0">0 PRIORITAS</span>`
              }</td>
            </tr>
          `).join('')}
        </tbody>
      </table>
    </div>

    <div class="section-header">
      <div>
        <div class="section-eyebrow">TREN UNIVERSITAS</div>
        <h3 class="section-title">Perkembangan Status Lintas Periode (Sem 2-5)</h3>
      </div>
    </div>

    <div class="ruled-grid cols-1">
      <div class="ruled-cell">${stackedTrendSvg(data.trend)}</div>
    </div>
  `;

  root.querySelectorAll('[data-campus]').forEach((el) => {
    el.addEventListener('click', () => { state.univCampus = el.dataset.campus; state.univFaculty = 'Semua Fakultas'; render(); });
  });
  root.querySelectorAll('[data-pick-fac]').forEach((el) => {
    el.addEventListener('click', () => {
      state.univFaculty = state.univFaculty === el.dataset.pickFac ? 'Semua Fakultas' : el.dataset.pickFac;
      render();
    });
  });
  root.querySelectorAll('[data-chart-mode]').forEach((btn) => {
    btn.addEventListener('click', () => { state.chartMode = btn.dataset.chartMode; render(); });
  });
  const clearFac = $('clearUnivFac');
  if (clearFac) clearFac.addEventListener('click', () => { state.univFaculty = 'Semua Fakultas'; render(); });
  $('toggleOnlyPrio').addEventListener('click', () => { state.univOnlyPriority = !state.univOnlyPriority; render(); });
}

/* ==========================================================================
   View 07: Portal Mahasiswa (Studi Saya + Catatan Dosen Wali)
   ========================================================================== */

async function renderMahasiswa(root) {
  let detail = null, errMsg = '';
  if (state.mahasiswaNim) {
    try {
      const qPlanned = state.mahasiswaPlanned !== null ? `&planned_sks=${state.mahasiswaPlanned}` : '';
      detail = await apiGet(`/api/mahasiswa/${encodeURIComponent(state.mahasiswaNim)}?period=${state.period}${qPlanned}`);
    } catch (err) { errMsg = err.message; }
  }

  root.innerHTML = `
    ${heroHtml(
      'PORTAL MAHASISWA · STUDI SAYA',
      'Studi Saya',
      `Persiapan perwalian awal semester ${state.period} · KHS sampai semester ${state.period - 1}`
    )}

    <div class="ruled-grid cols-1" style="margin-bottom:18px">
      <div class="ruled-cell">
        <div style="display:flex;flex-wrap:wrap;gap:12px;align-items:flex-end;justify-content:space-between">
          <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:flex-end">
            <div class="field-group">
              <label for="mhsNimInput">NIM Mahasiswa</label>
              <input id="mhsNimInput" class="tech-input num-val" type="text" value="${esc(state.mahasiswaNim)}" placeholder="Contoh: 18724001" style="width:200px" />
            </div>
            <button type="button" id="mhsLookupBtn" class="btn-primary" style="height:38px"><span>BUKA STUDI SAYA</span></button>
          </div>
          ${detail ? `
            <div style="display:flex;gap:10px;align-items:flex-end">
              <div class="field-group">
                <label for="mhsPlannedInput">Simulasi Rencana SKS KRS</label>
                <input id="mhsPlannedInput" class="tech-input num-val" type="number" min="0" max="60" value="${detail.planned_sks}" style="width:120px" />
              </div>
              <button type="button" id="mhsSimBtn" class="btn-secondary" style="height:38px"><span>PERIKSA KRS</span></button>
            </div>
          ` : ''}
        </div>
        <div class="chip-list">
          <span class="field-kicker muted-label" style="align-self:center;margin-right:4px">CONTOH NIM:</span>
          ${state.meta.sample_nims.slice(0, 6).map((s) => `
            <button type="button" class="chip-btn" data-sample-nim="${esc(s.nim)}">${esc(s.nim)} · ${esc(s.nama.split(' ')[0])}</button>
          `).join('')}
        </div>
      </div>
    </div>

    ${errMsg ? `<div class="error-box">${esc(errMsg)}</div>` : ''}

    ${detail ? `
      <div class="ruled-grid cols-1" style="margin-bottom:16px">
        <div class="ruled-cell inset">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px">
            <div>
              <span class="field-kicker" style="color:var(--brand-royal)">DOSEN WALI AKTIF</span>
              <div style="font-size:15px;font-weight:800;color:var(--brand-navy);margin-top:3px">${esc(detail.student.dosen_wali)}</div>
            </div>
            <div style="display:flex;align-items:center;gap:10px">
              <span class="field-kicker muted-label">STATUS PERWALIAN KRS</span>
              ${advisingBadge(detail.student.status_bimbingan)}
            </div>
          </div>
        </div>
      </div>

      <div class="ruled-grid cols-3" style="margin-bottom:18px">
        ${detail.advising_steps.map((step, idx) => `
          <div class="ruled-cell">
            <div class="section-eyebrow">LANGKAH 0${idx + 1}</div>
            <p class="section-caption" style="color:var(--text-primary);margin-top:6px">${esc(step)}</p>
          </div>
        `).join('')}
      </div>

      ${renderAnalysisResultHtml(detail.analysis)}

      <div class="section-header">
        <div>
          <div class="section-eyebrow">RIWAYAT KHS PRIBADI</div>
          <h3 class="section-title">Perkembangan IPS &amp; IPK</h3>
        </div>
      </div>

      <div class="ruled-grid cols-2">
        <div class="ruled-cell">${ipsIpkLineSvg(detail.history)}</div>
        <div class="ruled-cell" style="padding:0">
          <table class="data-table">
            <thead>
              <tr><th>Sem</th><th class="num">IPS</th><th class="num">IPK</th><th class="num">SKS Ambil</th><th class="num">SKS Lulus</th><th class="num">SKS D</th></tr>
            </thead>
            <tbody>
              ${detail.history.map((h) => `
                <tr>
                  <td>Sem ${h.semester}</td>
                  <td class="num">${fmt2(h.ips)}</td>
                  <td class="num">${fmt2(h.ipk)}</td>
                  <td class="num">${h.sks_diambil}</td>
                  <td class="num">${h.sks_lulus}</td>
                  <td class="num">${h.sks_d}</td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      </div>
    ` : ''}
  `;

  const openNim = () => { state.mahasiswaNim = $('mhsNimInput').value.trim(); state.mahasiswaPlanned = null; render(); };
  $('mhsLookupBtn').addEventListener('click', openNim);
  $('mhsNimInput').addEventListener('keydown', (e) => { if (e.key === 'Enter') openNim(); });
  root.querySelectorAll('[data-sample-nim]').forEach((btn) => {
    btn.addEventListener('click', () => { state.mahasiswaNim = btn.dataset.sampleNim; state.mahasiswaPlanned = null; render(); });
  });
  const simBtn = $('mhsSimBtn');
  if (simBtn) simBtn.addEventListener('click', () => { state.mahasiswaPlanned = Number($('mhsPlannedInput').value); render(); });
}

/* ==========================================================================
   View 08: Pedoman Ringkas & Spesifik per Peran
   ========================================================================== */

function renderPedoman(root) {
  const ped = state.meta.pedoman;
  const focus = ped.role_focus[state.role] || ped.role_focus['Dosen Wali'];
  const prodisFst = state.meta.fst_structure.prodi_s1;
  const kampusList = state.meta.unair_structure.kampus_list;

  let roleScopeSection = '';
  if (state.role === 'Koordinator Program Studi') {
    roleScopeSection = `
      <div class="section-header">
        <div>
          <div class="section-eyebrow">CAKUPAN PERAN · S1 SISTEM INFORMASI UNAIR</div>
          <h3 class="section-title">15 Dosen Tetap S1 Sistem Informasi</h3>
        </div>
      </div>
      <div class="ruled-grid cols-3">
        ${state.meta.si_advisors.map((adv, idx) => `
          <div class="ruled-cell" style="padding:14px 16px">
            <div class="field-kicker muted-label">DOSEN ${String(idx + 1).padStart(2, '0')} ${idx === 0 ? '· KPS' : ''}</div>
            <div style="font-size:13px;font-weight:700;margin-top:4px">${esc(adv)}</div>
          </div>
        `).join('')}
      </div>
    `;
  } else if (state.role === 'Akademik Fakultas') {
    roleScopeSection = `
      <div class="section-header">
        <div>
          <div class="section-eyebrow">CAKUPAN PERAN · FAKULTAS SAINS DAN TEKNOLOGI</div>
          <h3 class="section-title">8 Program Studi S1 FST UNAIR</h3>
        </div>
      </div>
      <div class="table-wrap">
        <table class="data-table">
          <thead>
            <tr><th>Departemen</th><th>Program Studi S1</th><th class="num">Dosen Wali</th><th class="num">Mahasiswa</th></tr>
          </thead>
          <tbody>
            ${prodisFst.map((p) => `
              <tr>
                <td>${esc(p.departemen)}</td>
                <td><strong>${esc(p.prodi)}</strong></td>
                <td class="num">${p.jumlah_dosen_wali}</td>
                <td class="num">${p.jumlah_mahasiswa}</td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      </div>
    `;
  } else if (state.role === 'Akademik Universitas') {
    roleScopeSection = `
      <div class="section-header">
        <div>
          <div class="section-eyebrow">CAKUPAN PERAN · UNIVERSITAS AIRLANGGA</div>
          <h3 class="section-title">Peta 14 Fakultas S1 (Kampus A, B, dan C)</h3>
        </div>
      </div>
      <div class="ruled-grid cols-3">
        ${kampusList.map((k) => `
          <div class="ruled-cell">
            <div class="section-eyebrow">${esc(k.kampus)} · ${k.fakultas.length} FAKULTAS</div>
            <p class="section-caption" style="margin:4px 0 12px">${esc(k.lokasi)}</p>
            <div class="chip-list">
              ${k.fakultas.map((f) => `<span class="risk-badge level-1">${esc(f.kode)} · ${f.prodi_s1.length} Prodi</span>`).join('')}
            </div>
          </div>
        `).join('')}
      </div>
    `;
  }

  root.innerHTML = `
    ${heroHtml(`PEDOMAN RINGKAS · ${state.role.toUpperCase()}`, focus.judul, focus.ringkasan)}

    <div class="ruled-grid cols-1" style="margin-bottom:20px">
      <div class="ruled-cell inset">
        <div class="section-eyebrow">RUANG LINGKUP &amp; TANGGUNG JAWAB PERAN</div>
        <ul class="bullet-list">${focus.tanggung_jawab.map((item) => `<li>${esc(item)}</li>`).join('')}</ul>
      </div>
    </div>

    <div class="section-header">
      <div>
        <div class="section-eyebrow">${(state.role === 'Dosen Wali' || state.role === 'Koordinator Program Studi') ? 'PENENTUAN STATUS &amp; CONTOH NOTES' : 'PENENTUAN STATUS AKADEMIK'}</div>
        <h3 class="section-title">Kriteria Prioritas, Perhatian, dan Tanpa Peringatan</h3>
      </div>
    </div>

    <div class="ruled-grid cols-3">
      ${ped.risk_criteria.map((c) => `
        <div class="ruled-cell">
          <div style="margin-bottom:10px">${riskBadge(c.level, c.singkat)}</div>
          <h4 style="margin:0 0 8px;font-size:15px;font-weight:700;color:var(--brand-navy)">${esc(c.status)}</h4>
          <p class="section-caption" style="color:var(--text-primary);margin-bottom:10px"><strong>Alasan:</strong> ${esc(c.kriteria)}</p>
          <p class="section-caption" style="margin-bottom:12px"><strong>Tindakan:</strong> ${esc(c.tindakan)}</p>
          ${(state.role === 'Dosen Wali' || state.role === 'Koordinator Program Studi') ? `
            <div class="note-item" style="margin-top:8px">
              <div class="note-meta"><span>CONTOH NOTES PERWALIAN</span></div>
              <p class="note-text" style="font-size:12px">${esc(c.contoh_notes)}</p>
            </div>
          ` : ''}
        </div>
      `).join('')}
    </div>

    <div class="section-header">
      <div>
        <div class="section-eyebrow">ATURAN UTAMA</div>
        <h3 class="section-title">Batas SKS KRS &amp; Evaluasi Studi I-III</h3>
      </div>
    </div>

    <div class="ruled-grid cols-2">
      <div class="ruled-cell" style="padding:0">
        <table class="data-table">
          <thead><tr><th>Rentang IPS Semester Sebelumnya</th><th class="num">Maksimum SKS</th></tr></thead>
          <tbody>
            ${ped.krs_table.map((row) => `<tr><td>${esc(row.ips)}</td><td class="num"><strong>${row.sks} SKS</strong></td></tr>`).join('')}
          </tbody>
        </table>
      </div>
      <div class="ruled-cell" style="padding:0">
        <table class="data-table">
          <thead><tr><th>Tahap Evaluasi Studi</th><th>Ketentuan Minimum</th></tr></thead>
          <tbody>
            ${ped.evaluasi_rules.map((ev) => `<tr><td><strong>${esc(ev.tahap)}</strong></td><td>${esc(ev.syarat)}</td></tr>`).join('')}
          </tbody>
        </table>
      </div>
    </div>

    <div class="section-header">
      <div>
        <div class="section-eyebrow">JENIS PERINGATAN YANG DIPANTAU</div>
        <h3 class="section-title">Daftar Indikator Tren &amp; Peringatan</h3>
      </div>
    </div>

    <div class="ruled-grid cols-3">
      ${Object.entries(ped.alert_labels).map(([code, label]) => `
        <div class="ruled-cell" style="padding:14px 16px">
          <div class="field-kicker" style="color:var(--brand-royal)">${esc(RULE_CATEGORY_MAP[code] || code)}</div>
          <div style="font-size:13px;font-weight:600;margin-top:4px">${esc(label)}</div>
        </div>
      `).join('')}
    </div>

    ${roleScopeSection}
  `;
}

init();
