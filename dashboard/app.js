/* ============================================
   AORR Dashboard — Real-Time Application Logic
   ============================================ */

const WS_URL = `ws://${location.hostname || 'localhost'}:8765`;

// ---- Process Colors ----
const COLORS = {
  P1: '#ef4444', P2: '#10b981', P3: '#3b82f6', P4: '#f59e0b', P5: '#a855f7',
  P6: '#ec4899', P7: '#14b8a6', P8: '#f97316', P9: '#8b5cf6', P10: '#06b6d4',
};

// ---- State ----
let ws = null;
let processes = [];
let ganttBlocks = [];
let quantumLog = [];
let rrClassicData = null;
let contextSwitches = 0;
let currentRound = 0;
let quantumChart = null;
let compareChart = null;
let isFinished = false;

// ---- DOM Elements ----
const $ = id => document.getElementById(id);

// ---- WebSocket Connection ----
function connectWS() {
  updateStatus('connecting');
  ws = new WebSocket(WS_URL);

  ws.onopen = () => {
    updateStatus('connected');
    addLog('system', 'Connected to AORR server');
  };

  ws.onclose = () => {
    updateStatus('disconnected');
    addLog('system', 'Disconnected. Reconnecting in 3s...');
    setTimeout(connectWS, 3000);
  };

  ws.onerror = () => updateStatus('disconnected');

  ws.onmessage = (msg) => {
    try {
      const data = JSON.parse(msg.data);
      handleEvent(data);
    } catch (e) {
      console.warn('Invalid message:', msg.data);
    }
  };
}

function updateStatus(state) {
  const badge = $('statusBadge');
  const text = badge.querySelector('.status-text');
  badge.className = 'status-badge ' + state;
  const labels = { connecting: 'Connecting...', connected: 'Live', disconnected: 'Offline' };
  text.textContent = labels[state] || state;
}

// ---- Event Handler ----
function handleEvent(data) {
  const type = data.event;
  if (type === 'RESTART') {
    resetDashboard();
    return;
  }
  addLog(type, formatLog(data));

  switch (type) {
    case 'INIT': handleInit(data); break;
    case 'RR_CLASSIC': handleRRClassic(data); break;
    case 'ROUND': handleRound(data); break;
    case 'EXEC': handleExec(data); break;
    case 'DONE': handleDone(data); break;
    case 'SUMMARY': handleSummary(data); break;
  }
}

function handleInit(data) {
  processes = data.processes.map(p => ({
    ...p, remaining: p.burst, ct: 0, tat: 0, wt: 0, status: 'waiting'
  }));
  renderTable();
  addLog('INIT', `Mode: ${data.mode} | ${processes.length} processes loaded`);
}

function handleRRClassic(data) {
  rrClassicData = data;
}

function handleRound(data) {
  currentRound = data.round;
  $('valRound').textContent = data.round;
  $('valQuantum').textContent = data.quantum;
  quantumLog.push({ round: data.round, quantum: data.quantum, bonus: data.bonus, time: data.time });
  flashCard('cardRound');
  flashCard('cardQuantum');
  updateQuantumChart();
}

function handleExec(data) {
  contextSwitches++;
  $('valCS').textContent = contextSwitches;
  ganttBlocks.push({ name: data.name, start: data.start, end: data.end, exec: data.exec, round: data.round });

  // Update process
  const proc = processes.find(p => p.name === data.name);
  if (proc) {
    proc.remaining = data.remaining;
    proc.status = data.remaining > 0 ? 'running' : 'done';
    // Reset others to waiting
    processes.forEach(p => { if (p.name !== data.name && p.status === 'running') p.status = 'waiting'; });
  }
  renderTable();
  drawGantt();
}

function handleDone(data) {
  const proc = processes.find(p => p.name === data.name);
  if (proc) {
    proc.ct = data.ct;
    proc.tat = data.tat;
    proc.wt = data.wt;
    proc.remaining = 0;
    proc.status = 'done';
  }
  renderTable();
}

function handleSummary(data) {
  isFinished = true;
  $('valAWT').textContent = data.awt.toFixed(2);
  $('valATT').textContent = data.att.toFixed(2);
  $('valTotal').textContent = data.total_time;
  $('valCS').textContent = data.context_switches;
  $('valRound').textContent = data.rounds;
  flashCard('cardAWT'); flashCard('cardATT'); flashCard('cardTotal');

  // Reset all to done
  processes.forEach(p => p.status = 'done');
  renderTable();
  updateCompareChart(data);
}

// ---- Table Rendering ----
function renderTable() {
  const tbody = $('processTableBody');
  tbody.innerHTML = processes.map(p => {
    const cls = p.status;
    const statusClass = p.status;
    const statusLabel = p.status.charAt(0).toUpperCase() + p.status.slice(1);
    return `<tr class="${cls}">
      <td style="color:${COLORS[p.name]||'#fff'};font-weight:600">${p.name}</td>
      <td>${p.arrival}</td><td>${p.burst}</td>
      <td>${p.remaining}</td>
      <td>${p.ct || '—'}</td><td>${p.tat || '—'}</td><td>${p.wt || (p.wt===0&&p.status==='done'?'0':'—')}</td>
      <td><span class="status-pill ${statusClass}">${statusLabel}</span></td>
    </tr>`;
  }).join('');
}

// ---- Gantt Chart (Canvas) ----
function drawGantt() {
  const canvas = $('ganttCanvas');
  const container = $('ganttContainer');
  const ctx = canvas.getContext('2d');

  const names = processes.map(p => p.name);
  const rowH = 32;
  const topPad = 40;
  const leftPad = 55;
  const rightPad = 20;
  const maxTime = ganttBlocks.length > 0 ? Math.max(...ganttBlocks.map(b => b.end)) : 1;
  const minCanvasW = container.clientWidth;
  const canvasW = Math.max(minCanvasW, leftPad + maxTime * 10 + rightPad);
  const canvasH = topPad + names.length * rowH + 30;
  const dpr = window.devicePixelRatio || 1;

  canvas.width = canvasW * dpr;
  canvas.height = canvasH * dpr;
  canvas.style.width = canvasW + 'px';
  canvas.style.height = canvasH + 'px';
  ctx.scale(dpr, dpr);

  // Clear
  ctx.clearRect(0, 0, canvasW, canvasH);

  const plotW = canvasW - leftPad - rightPad;
  const scale = plotW / Math.max(maxTime, 1);

  // Grid
  ctx.strokeStyle = 'rgba(99,102,241,0.08)';
  ctx.lineWidth = 1;
  const step = maxTime <= 20 ? 1 : maxTime <= 50 ? 2 : 5;
  for (let t = 0; t <= maxTime; t += step) {
    const x = leftPad + t * scale;
    ctx.beginPath(); ctx.moveTo(x, topPad - 5); ctx.lineTo(x, canvasH - 20); ctx.stroke();
    ctx.fillStyle = '#64748b'; ctx.font = '10px Inter';
    ctx.textAlign = 'center'; ctx.fillText(t, x, canvasH - 6);
  }

  // Row labels
  ctx.textAlign = 'right'; ctx.textBaseline = 'middle';
  names.forEach((name, i) => {
    const y = topPad + i * rowH + rowH / 2;
    ctx.fillStyle = COLORS[name] || '#94a3b8';
    ctx.font = '600 12px Inter';
    ctx.fillText(name, leftPad - 10, y);
  });

  // Blocks
  ganttBlocks.forEach(block => {
    const row = names.indexOf(block.name);
    if (row < 0) return;
    const x = leftPad + block.start * scale;
    const w = block.exec * scale;
    const y = topPad + row * rowH + 4;
    const h = rowH - 8;
    const color = COLORS[block.name] || '#6366f1';

    // Shadow
    ctx.shadowColor = color + '40';
    ctx.shadowBlur = 6;
    ctx.fillStyle = color;
    roundRect(ctx, x, y, w, h, 4);
    ctx.fill();
    ctx.shadowBlur = 0;

    // Border
    ctx.strokeStyle = color + 'CC';
    ctx.lineWidth = 1;
    roundRect(ctx, x, y, w, h, 4);
    ctx.stroke();

    // Text
    if (w > 18) {
      ctx.fillStyle = '#fff';
      ctx.font = '600 9px JetBrains Mono';
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(block.exec, x + w / 2, y + h / 2);
    }
  });

  // Title
  ctx.fillStyle = '#94a3b8'; ctx.font = '600 11px Inter';
  ctx.textAlign = 'left'; ctx.textBaseline = 'top';
  ctx.fillText('Time (ms) →', leftPad, canvasH - 20);
}

function roundRect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.lineTo(x + w - r, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + r);
  ctx.lineTo(x + w, y + h - r);
  ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  ctx.lineTo(x + r, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - r);
  ctx.lineTo(x, y + r);
  ctx.quadraticCurveTo(x, y, x + r, y);
  ctx.closePath();
}

// ---- Quantum Timeline Chart ----
function updateQuantumChart() {
  const ctx = $('quantumChart');
  const labels = quantumLog.map(q => `R${q.round}`);
  const qData = quantumLog.map(q => q.quantum);
  const bData = quantumLog.map(q => q.quantum + q.bonus);

  if (quantumChart) quantumChart.destroy();

  quantumChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Quantum',
          data: qData,
          borderColor: '#6366f1',
          backgroundColor: 'rgba(99,102,241,0.1)',
          borderWidth: 2, pointRadius: 4, tension: 0.3, fill: true,
        },
        {
          label: 'Quantum + Bonus',
          data: bData,
          borderColor: '#00d4ff',
          borderDash: [5, 3],
          borderWidth: 2, pointRadius: 3, tension: 0.3,
        },
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { labels: { color: '#94a3b8', font: { size: 11 } } },
      },
      scales: {
        x: { ticks: { color: '#64748b', font: { size: 10 } }, grid: { color: 'rgba(99,102,241,0.06)' } },
        y: { ticks: { color: '#64748b' }, grid: { color: 'rgba(99,102,241,0.06)' }, suggestedMin: 0, suggestedMax: 12 },
      }
    }
  });
}

// ---- AORR vs RR Comparison Chart ----
function updateCompareChart(aorrData) {
  if (!rrClassicData) return;
  const ctx = $('compareChart');
  if (compareChart) compareChart.destroy();

  const labels = ['AWT (ms)', 'ATT (ms)', 'Total Time (ms)', 'Context Switches'];
  const aorrVals = [aorrData.awt, aorrData.att, aorrData.total_time, aorrData.context_switches];
  const rrVals = [rrClassicData.awt, rrClassicData.att, rrClassicData.total_time, rrClassicData.context_switches];

  compareChart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [
        { label: 'AORR (Dinamis)', data: aorrVals, backgroundColor: 'rgba(99,102,241,0.7)', borderColor: '#6366f1', borderWidth: 1, borderRadius: 6 },
        { label: 'RR Klasik (Q=4)', data: rrVals, backgroundColor: 'rgba(239,68,68,0.5)', borderColor: '#ef4444', borderWidth: 1, borderRadius: 6 },
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { labels: { color: '#94a3b8', font: { size: 11 } } },
      },
      scales: {
        x: { ticks: { color: '#64748b', font: { size: 10 } }, grid: { color: 'rgba(99,102,241,0.06)' } },
        y: { ticks: { color: '#64748b' }, grid: { color: 'rgba(99,102,241,0.06)' }, beginAtZero: true },
      }
    }
  });
}

// ---- Log ----
function addLog(type, message) {
  const container = $('logContainer');
  const line = document.createElement('div');
  line.className = `log-line event-${type}`;
  const time = new Date().toLocaleTimeString();
  line.textContent = `[${time}] [${type}] ${message}`;
  container.appendChild(line);
  container.scrollTop = container.scrollHeight;
  // Limit lines
  while (container.children.length > 200) container.removeChild(container.firstChild);
}

function formatLog(data) {
  switch (data.event) {
    case 'INIT': return `${data.processes?.length || 0} processes | Mode: ${data.mode}`;
    case 'ROUND': return `Round ${data.round}: Q=${data.quantum} Bonus=${data.bonus} T=${data.time}`;
    case 'EXEC': return `${data.name}: exec=${data.exec} (${data.start}→${data.end}) rem=${data.remaining}`;
    case 'DONE': return `${data.name} DONE — CT=${data.ct} TAT=${data.tat} WT=${data.wt}`;
    case 'SUMMARY': return `AWT=${data.awt} ATT=${data.att} Total=${data.total_time} CS=${data.context_switches}`;
    case 'RR_CLASSIC': return `RR Klasik: AWT=${data.awt} ATT=${data.att}`;
    default: return JSON.stringify(data);
  }
}

// ---- Helpers ----
function flashCard(id) {
  const el = $(id);
  el.classList.remove('highlight');
  void el.offsetWidth; // Force reflow
  el.classList.add('highlight');
}

function resetDashboard() {
  processes = []; ganttBlocks = []; quantumLog = []; rrClassicData = null;
  contextSwitches = 0; currentRound = 0; isFinished = false;
  $('processTableBody').innerHTML = '';
  $('logContainer').innerHTML = '';
  $('valAWT').textContent = '—'; $('valATT').textContent = '—';
  $('valTotal').textContent = '—'; $('valCS').textContent = '0';
  $('valRound').textContent = '0'; $('valQuantum').textContent = '—';
  if (quantumChart) { quantumChart.destroy(); quantumChart = null; }
  if (compareChart) { compareChart.destroy(); compareChart = null; }
  drawGantt();
  addLog('system', 'Dashboard reset');
}

// ---- Init ----
$('btnRestart').addEventListener('click', () => {
  if (ws && ws.readyState === WebSocket.OPEN) {
    ws.send(JSON.stringify({ action: 'restart' }));
  }
});

window.addEventListener('resize', () => { if (ganttBlocks.length > 0) drawGantt(); });

// Start
drawGantt();
connectWS();
