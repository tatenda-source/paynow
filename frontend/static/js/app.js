/* ============================================
   Reconciliation Oracle — Frontend Application
   ============================================ */

// ========== MOCK DATA ==========

const MOCK_KPI = [
  { value: '12,847', trend: '+8.3%', dir: 'up' },
  { value: '94.7%', trend: '+2.1%', dir: 'up' },
  { value: '682', trend: '-12.4%', dir: 'down' },
  { value: '78.3%', trend: '+5.6%', dir: 'up' },
  { value: '14', trend: '+3', dir: 'down' },
];

const MOCK_TRANSACTIONS = [
  { id: 'TXN-20260313-001', date: '2026-03-13', payer: 'Tendai Moyo', amount: 45200.00, source: 'Paynow', status: 'Completed', match: 'Matched' },
  { id: 'TXN-20260313-002', date: '2026-03-13', payer: 'Rumbidzai Chikwanha', amount: 12750.50, source: 'EcoCash', status: 'Completed', match: 'Matched' },
  { id: 'TXN-20260313-003', date: '2026-03-13', payer: 'Farai Mutasa', amount: 89000.00, source: 'Bank Transfer', status: 'Completed', match: 'Unmatched' },
  { id: 'TXN-20260312-004', date: '2026-03-12', payer: 'Chenai Dziva', amount: 3400.00, source: 'InnBucks', status: 'Completed', match: 'Matched' },
  { id: 'TXN-20260312-005', date: '2026-03-12', payer: 'Tapiwa Nyamande', amount: 156300.00, source: 'Paynow', status: 'Pending', match: 'Pending' },
  { id: 'TXN-20260312-006', date: '2026-03-12', payer: 'Nyasha Chigumbura', amount: 27800.75, source: 'EcoCash', status: 'Completed', match: 'Partial' },
  { id: 'TXN-20260311-007', date: '2026-03-11', payer: 'Kudakwashe Mhike', amount: 8950.00, source: 'ZimSwitch', status: 'Completed', match: 'Matched' },
  { id: 'TXN-20260311-008', date: '2026-03-11', payer: 'Ruvimbo Mapfumo', amount: 342100.00, source: 'Bank Transfer', status: 'Completed', match: 'Matched' },
  { id: 'TXN-20260311-009', date: '2026-03-11', payer: 'Tatenda Nyemudzo', amount: 67500.00, source: 'Paynow', status: 'Failed', match: 'Unmatched' },
  { id: 'TXN-20260310-010', date: '2026-03-10', payer: 'Chiedza Makoni', amount: 15000.00, source: 'EcoCash', status: 'Completed', match: 'Matched' },
  { id: 'TXN-20260310-011', date: '2026-03-10', payer: 'Simbarashe Gumbo', amount: 230400.00, source: 'Bank Transfer', status: 'Completed', match: 'Partial' },
  { id: 'TXN-20260310-012', date: '2026-03-10', payer: 'Mercy Tafirenyika', amount: 4200.00, source: 'InnBucks', status: 'Completed', match: 'Matched' },
  { id: 'TXN-20260309-013', date: '2026-03-09', payer: 'Tawanda Chimusoro', amount: 78900.00, source: 'Paynow', status: 'Completed', match: 'Matched' },
  { id: 'TXN-20260309-014', date: '2026-03-09', payer: 'Rutendo Chikukwa', amount: 19250.00, source: 'EcoCash', status: 'Pending', match: 'Pending' },
  { id: 'TXN-20260309-015', date: '2026-03-09', payer: 'Blessing Mushore', amount: 510000.00, source: 'Bank Transfer', status: 'Completed', match: 'Matched' },
  { id: 'TXN-20260308-016', date: '2026-03-08', payer: 'Tinotenda Marufu', amount: 6700.00, source: 'InnBucks', status: 'Completed', match: 'Unmatched' },
  { id: 'TXN-20260308-017', date: '2026-03-08', payer: 'Anesu Chipunza', amount: 125000.00, source: 'Paynow', status: 'Completed', match: 'Matched' },
  { id: 'TXN-20260308-018', date: '2026-03-08', payer: 'Shamiso Hove', amount: 33450.00, source: 'ZimSwitch', status: 'Completed', match: 'Partial' },
  { id: 'TXN-20260307-019', date: '2026-03-07', payer: 'Munashe Chirinda', amount: 92000.00, source: 'EcoCash', status: 'Completed', match: 'Matched' },
  { id: 'TXN-20260307-020', date: '2026-03-07', payer: 'Yeukai Tembo', amount: 287500.00, source: 'Bank Transfer', status: 'Failed', match: 'Unmatched' },
  { id: 'TXN-20260307-021', date: '2026-03-07', payer: 'Panashe Madzore', amount: 41000.00, source: 'Paynow', status: 'Completed', match: 'Matched' },
  { id: 'TXN-20260306-022', date: '2026-03-06', payer: 'Makanaka Zvobgo', amount: 18300.00, source: 'InnBucks', status: 'Completed', match: 'Matched' },
  { id: 'TXN-20260306-023', date: '2026-03-06', payer: 'Takudzwa Sibanda', amount: 445000.00, source: 'Bank Transfer', status: 'Completed', match: 'Partial' },
  { id: 'TXN-20260306-024', date: '2026-03-06', payer: 'Ropafadzo Mlambo', amount: 7600.00, source: 'EcoCash', status: 'Completed', match: 'Matched' },
  { id: 'TXN-20260305-025', date: '2026-03-05', payer: 'Kudzai Mushonga', amount: 63200.00, source: 'Paynow', status: 'Completed', match: 'Matched' },
];

const MOCK_ACTIVITY = [
  { icon: '\u2713', iconClass: 'teal', text: '<strong>Batch reconciliation</strong> completed for OK Zimbabwe. 1,247 transactions matched.', time: '12 min ago' },
  { icon: '\u26A0', iconClass: 'yellow', text: '<strong>3 discrepancies</strong> detected in TM Pick n Pay EcoCash settlements.', time: '25 min ago' },
  { icon: '\u2709', iconClass: 'blue', text: 'Dispute email <strong>drafted</strong> for Paynow settlement shortfall (ZWL 45,200).', time: '1 hr ago' },
  { icon: '\u2191', iconClass: 'teal', text: '<strong>ZWL 187,000</strong> recovered from SPAR Zimbabwe bank reconciliation.', time: '2 hrs ago' },
  { icon: '\u2691', iconClass: 'red', text: 'Dispute <strong>escalated</strong> to Chicken Inn accounts — no response after 48 hrs.', time: '3 hrs ago' },
  { icon: '\u2713', iconClass: 'teal', text: '<strong>Delta Beverages</strong> settlement confirmed. All 342 transactions matched.', time: '4 hrs ago' },
  { icon: '\u26A0', iconClass: 'yellow', text: 'InnBucks API timeout during ingestion. <strong>Retrying...</strong>', time: '5 hrs ago' },
  { icon: '\u2709', iconClass: 'blue', text: 'Dispute email <strong>sent</strong> to Econet Wireless regarding duplicate charges.', time: '6 hrs ago' },
  { icon: '\u2713', iconClass: 'teal', text: '<strong>Meikles Limited</strong> monthly reconciliation completed. Match rate: 97.2%.', time: '8 hrs ago' },
  { icon: '\u2191', iconClass: 'teal', text: 'System health check passed. All agents <strong>operational</strong>.', time: '12 hrs ago' },
];

const MOCK_MATCHED = [
  { id: 'TXN-001', srcA: 'Paynow', srcB: 'CBZ Bank', amount: 'ZWL 45,200.00', confidence: 98 },
  { id: 'TXN-002', srcA: 'EcoCash', srcB: 'Stanbic Bank', amount: 'ZWL 12,750.50', confidence: 95 },
  { id: 'TXN-004', srcA: 'InnBucks', srcB: 'FBC Bank', amount: 'ZWL 3,400.00', confidence: 100 },
  { id: 'TXN-007', srcA: 'ZimSwitch', srcB: 'NMB Bank', amount: 'ZWL 8,950.00', confidence: 92 },
  { id: 'TXN-008', srcA: 'Bank Transfer', srcB: 'CBZ Bank', amount: 'ZWL 342,100.00', confidence: 100 },
  { id: 'TXN-010', srcA: 'EcoCash', srcB: 'Stanbic Bank', amount: 'ZWL 15,000.00', confidence: 88 },
  { id: 'TXN-013', srcA: 'Paynow', srcB: 'FBC Bank', amount: 'ZWL 78,900.00', confidence: 96 },
];

const MOCK_UNMATCHED = [
  { id: 'TXN-003', source: 'Bank Transfer', payer: 'Farai Mutasa', amount: 'ZWL 89,000.00', date: '2026-03-13' },
  { id: 'TXN-009', source: 'Paynow', payer: 'Tatenda Nyemudzo', amount: 'ZWL 67,500.00', date: '2026-03-11' },
  { id: 'TXN-016', source: 'InnBucks', payer: 'Tinotenda Marufu', amount: 'ZWL 6,700.00', date: '2026-03-08' },
  { id: 'TXN-020', source: 'Bank Transfer', payer: 'Yeukai Tembo', amount: 'ZWL 287,500.00', date: '2026-03-07' },
];

const MOCK_PARTIAL = [
  { id: 'TXN-006', srcA: 'EcoCash', srcB: 'Stanbic Bank', diff: 'ZWL -250.75', confidence: 72 },
  { id: 'TXN-011', srcA: 'Bank Transfer', srcB: 'CBZ Bank', diff: 'ZWL +1,400.00', confidence: 65 },
  { id: 'TXN-018', srcA: 'ZimSwitch', srcB: 'NMB Bank', diff: 'ZWL -450.00', confidence: 58 },
  { id: 'TXN-023', srcA: 'Bank Transfer', srcB: 'FBC Bank', diff: 'ZWL +3,200.00', confidence: 45 },
];

const MOCK_DISPUTES = [
  {
    id: 'DSP-001',
    subject: 'Settlement Shortfall — Paynow / OK Zimbabwe',
    status: 'Draft',
    date: '2026-03-13',
    to: 'settlements@paynow.co.zw',
    body: `Dear Paynow Settlements Team,

We are writing to formally raise a discrepancy identified during our automated reconciliation process for the period 1-13 March 2026.

Our records indicate a settlement shortfall of ZWL 45,200.00 for transactions processed through your platform for our client, OK Zimbabwe (Merchant ID: OK-ZW-2847).

Transaction Details:
- Transaction Reference: TXN-20260313-001
- Expected Settlement: ZWL 45,200.00
- Actual Settlement Received: ZWL 0.00
- Date of Transaction: 13 March 2026
- Payer: Tendai Moyo

We kindly request that you investigate this matter and provide a resolution within 5 business days.

Please find attached the supporting transaction logs and bank statement extracts for your reference.

Kind regards,
Reconciliation Oracle System
On behalf of OK Zimbabwe`,
    evidence: [
      { name: 'paynow_txn_log_20260313.pdf', size: '245 KB' },
      { name: 'bank_statement_cbz_mar2026.pdf', size: '1.2 MB' },
      { name: 'merchant_pos_receipt.jpg', size: '89 KB' },
    ]
  },
  {
    id: 'DSP-002',
    subject: 'Duplicate Charge Dispute — EcoCash / Econet',
    status: 'Sent',
    date: '2026-03-12',
    to: 'disputes@ecocash.co.zw',
    body: `Dear EcoCash Disputes Team,

This is to notify you of a duplicate charge identified on the following transaction:

- Original Transaction: TXN-20260310-011 (ZWL 230,400.00)
- Duplicate Transaction: TXN-20260310-011-DUP (ZWL 230,400.00)
- Merchant: SPAR Zimbabwe
- Date: 10 March 2026
- Payer: Simbarashe Gumbo

The payer was charged twice for the same purchase. Our reconciliation system flagged this as a confidence score of 65% match with a ZWL 1,400.00 variance.

We request an immediate reversal of the duplicate charge and confirmation of the corrected settlement amount.

Supporting documentation is attached below.

Kind regards,
Reconciliation Oracle System
On behalf of SPAR Zimbabwe`,
    evidence: [
      { name: 'ecocash_statement_mar2026.pdf', size: '340 KB' },
      { name: 'spar_pos_records.csv', size: '56 KB' },
    ]
  },
  {
    id: 'DSP-003',
    subject: 'Missing Settlement — Bank Transfer / Chicken Inn',
    status: 'Resolved',
    date: '2026-03-08',
    to: 'finance@innscor.co.zw',
    body: `Dear Innscor Finance Team,

Following our dispute filed on 5 March 2026 regarding the missing bank transfer settlement for Chicken Inn outlets, we confirm that the matter has been resolved.

Resolution Details:
- Original Dispute Amount: ZWL 287,500.00
- Resolved Amount: ZWL 287,500.00
- Resolution Date: 8 March 2026
- Resolution Method: Manual bank transfer (Ref: CBZ-2026-0308-7742)

Thank you for your prompt attention to this matter.

Kind regards,
Reconciliation Oracle System`,
    evidence: [
      { name: 'resolution_confirmation.pdf', size: '120 KB' },
      { name: 'bank_transfer_receipt.pdf', size: '85 KB' },
    ]
  },
];

const MOCK_REPORT_BREAKDOWN = [
  { source: 'Paynow', txns: 4218, volume: '1,340,000', matched: 4012, unmatched: 206, rate: '95.1%', discrepancy: '42,800' },
  { source: 'EcoCash', txns: 3890, volume: '980,500', matched: 3654, unmatched: 236, rate: '93.9%', discrepancy: '58,200' },
  { source: 'Bank Transfer', txns: 2105, volume: '1,450,000', matched: 2008, unmatched: 97, rate: '95.4%', discrepancy: '35,100' },
  { source: 'InnBucks', txns: 1580, volume: '245,000', matched: 1492, unmatched: 88, rate: '94.4%', discrepancy: '12,600' },
  { source: 'ZimSwitch', txns: 1054, volume: '185,000', matched: 987, unmatched: 67, rate: '93.6%', discrepancy: '9,800' },
];

const MOCK_DISCREPANCIES = [
  { id: 'DIS-001', merchant: 'OK Zimbabwe', source: 'Paynow', expected: '45,200.00', actual: '0.00', diff: '-45,200.00', type: 'Missing', status: 'Open' },
  { id: 'DIS-002', merchant: 'SPAR Zimbabwe', source: 'EcoCash', expected: '230,400.00', actual: '231,800.00', diff: '+1,400.00', type: 'Overpayment', status: 'Under Review' },
  { id: 'DIS-003', merchant: 'TM Pick n Pay', source: 'EcoCash', expected: '27,800.75', actual: '27,550.00', diff: '-250.75', type: 'Shortfall', status: 'Open' },
  { id: 'DIS-004', merchant: 'Chicken Inn', source: 'Bank Transfer', expected: '287,500.00', actual: '287,500.00', diff: '0.00', type: 'Resolved', status: 'Closed' },
  { id: 'DIS-005', merchant: 'Delta Beverages', source: 'ZimSwitch', expected: '33,450.00', actual: '33,000.00', diff: '-450.00', type: 'Shortfall', status: 'Open' },
  { id: 'DIS-006', merchant: 'Econet Wireless', source: 'Paynow', expected: '67,500.00', actual: '0.00', diff: '-67,500.00', type: 'Missing', status: 'Disputed' },
];

// ========== DASHBOARD ==========

function populateDashboard() {
  MOCK_KPI.forEach((kpi, i) => {
    const valEl = document.getElementById('kpiValue' + i);
    const trendEl = document.getElementById('kpiTrend' + i);
    if (valEl) {
      valEl.textContent = kpi.value;
      valEl.style.opacity = 0;
      setTimeout(() => {
        valEl.style.transition = 'opacity 0.5s ease';
        valEl.style.opacity = 1;
      }, i * 100);
    }
    if (trendEl) {
      trendEl.textContent = (kpi.dir === 'up' ? '\u2191 ' : '\u2193 ') + kpi.trend;
      trendEl.className = 'kpi-trend ' + kpi.dir;
    }
  });
}

function populateActivityFeed() {
  const feed = document.getElementById('activityFeed');
  if (!feed) return;
  feed.innerHTML = MOCK_ACTIVITY.map(a => `
    <div class="activity-item">
      <div class="activity-icon kpi-icon ${a.iconClass}">${a.icon}</div>
      <div class="activity-text">${a.text}</div>
      <div class="activity-time">${a.time}</div>
    </div>
  `).join('');
}

// ========== CHARTS ==========

function drawPieChart() {
  const canvas = document.getElementById('pieChart');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const dpr = window.devicePixelRatio || 1;
  const rect = canvas.parentElement.getBoundingClientRect();
  canvas.width = rect.width * dpr;
  canvas.height = rect.height * dpr;
  canvas.style.width = rect.width + 'px';
  canvas.style.height = rect.height + 'px';
  ctx.scale(dpr, dpr);

  const w = rect.width;
  const h = rect.height;
  const cx = w * 0.4;
  const cy = h / 2;
  const r = Math.min(cx, cy) - 20;

  const data = [
    { label: 'Matched', value: 72, color: '#00d4aa' },
    { label: 'Partial', value: 15, color: '#f0b840' },
    { label: 'Unmatched', value: 8, color: '#f05060' },
    { label: 'Pending', value: 5, color: '#4890f0' },
  ];

  const total = data.reduce((s, d) => s + d.value, 0);
  let startAngle = -Math.PI / 2;

  data.forEach(d => {
    const sliceAngle = (d.value / total) * 2 * Math.PI;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.arc(cx, cy, r, startAngle, startAngle + sliceAngle);
    ctx.closePath();
    ctx.fillStyle = d.color;
    ctx.fill();

    // Inner ring (donut effect)
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.arc(cx, cy, r * 0.55, startAngle, startAngle + sliceAngle);
    ctx.closePath();
    ctx.fillStyle = '#0f0f1a';
    ctx.fill();

    startAngle += sliceAngle;
  });

  // Center text
  ctx.fillStyle = '#e8e8f0';
  ctx.font = 'bold 22px Inter, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText('94.7%', cx, cy - 6);
  ctx.font = '11px Inter, sans-serif';
  ctx.fillStyle = '#8888a8';
  ctx.fillText('Match Rate', cx, cy + 14);

  // Legend
  const legendX = w * 0.72;
  let legendY = h * 0.2;
  data.forEach(d => {
    ctx.fillStyle = d.color;
    ctx.fillRect(legendX, legendY, 12, 12);
    ctx.fillStyle = '#e8e8f0';
    ctx.font = '12px Inter, sans-serif';
    ctx.textAlign = 'left';
    ctx.fillText(`${d.label} (${d.value}%)`, legendX + 18, legendY + 10);
    legendY += 28;
  });
}

function drawBarChart() {
  const canvas = document.getElementById('barChart');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const dpr = window.devicePixelRatio || 1;
  const rect = canvas.parentElement.getBoundingClientRect();
  canvas.width = rect.width * dpr;
  canvas.height = rect.height * dpr;
  canvas.style.width = rect.width + 'px';
  canvas.style.height = rect.height + 'px';
  ctx.scale(dpr, dpr);

  const w = rect.width;
  const h = rect.height;
  const padding = { top: 20, right: 20, bottom: 40, left: 55 };

  const data = [
    { label: '7 Mar', value: 1650 },
    { label: '8 Mar', value: 1820 },
    { label: '9 Mar', value: 1540 },
    { label: '10 Mar', value: 2100 },
    { label: '11 Mar', value: 1930 },
    { label: '12 Mar', value: 2350 },
    { label: '13 Mar', value: 1947 },
  ];

  const maxVal = Math.max(...data.map(d => d.value)) * 1.15;
  const chartW = w - padding.left - padding.right;
  const chartH = h - padding.top - padding.bottom;
  const barW = (chartW / data.length) * 0.6;
  const gap = (chartW / data.length) * 0.4;

  // Grid lines
  ctx.strokeStyle = 'rgba(255,255,255,0.05)';
  ctx.lineWidth = 1;
  for (let i = 0; i <= 4; i++) {
    const y = padding.top + (chartH / 4) * i;
    ctx.beginPath();
    ctx.moveTo(padding.left, y);
    ctx.lineTo(w - padding.right, y);
    ctx.stroke();

    ctx.fillStyle = '#555570';
    ctx.font = '10px Inter, sans-serif';
    ctx.textAlign = 'right';
    ctx.fillText(Math.round(maxVal - (maxVal / 4) * i).toLocaleString(), padding.left - 8, y + 4);
  }

  // Bars
  data.forEach((d, i) => {
    const barH = (d.value / maxVal) * chartH;
    const x = padding.left + (chartW / data.length) * i + gap / 2;
    const y = padding.top + chartH - barH;

    // Bar gradient
    const grad = ctx.createLinearGradient(x, y, x, y + barH);
    grad.addColorStop(0, '#00d4aa');
    grad.addColorStop(1, 'rgba(0, 212, 170, 0.3)');
    ctx.fillStyle = grad;

    // Rounded top
    const radius = 4;
    ctx.beginPath();
    ctx.moveTo(x + radius, y);
    ctx.lineTo(x + barW - radius, y);
    ctx.quadraticCurveTo(x + barW, y, x + barW, y + radius);
    ctx.lineTo(x + barW, y + barH);
    ctx.lineTo(x, y + barH);
    ctx.lineTo(x, y + radius);
    ctx.quadraticCurveTo(x, y, x + radius, y);
    ctx.closePath();
    ctx.fill();

    // Label
    ctx.fillStyle = '#8888a8';
    ctx.font = '10px Inter, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText(d.label, x + barW / 2, h - padding.bottom + 18);

    // Value on top
    ctx.fillStyle = '#e8e8f0';
    ctx.font = '10px Inter, sans-serif';
    ctx.fillText(d.value.toLocaleString(), x + barW / 2, y - 6);
  });
}

// ========== TRANSACTIONS ==========

let txnCurrentPage = 1;
const txnPerPage = 10;
let filteredTransactions = [...MOCK_TRANSACTIONS];

function populateTransactions() {
  filteredTransactions = [...MOCK_TRANSACTIONS];
  renderTransactionPage();
}

function renderTransactionPage() {
  const body = document.getElementById('transactionsBody');
  if (!body) return;

  const start = (txnCurrentPage - 1) * txnPerPage;
  const page = filteredTransactions.slice(start, start + txnPerPage);
  const totalPages = Math.ceil(filteredTransactions.length / txnPerPage);

  body.innerHTML = page.map(t => {
    const statusClass = t.status === 'Completed' ? 'badge-green' : t.status === 'Pending' ? 'badge-blue' : 'badge-red';
    const matchClass = t.match === 'Matched' ? 'badge-green' : t.match === 'Partial' ? 'badge-yellow' : t.match === 'Pending' ? 'badge-blue' : 'badge-red';
    return `<tr>
      <td style="font-family:monospace;font-size:0.8rem;">${t.id}</td>
      <td>${t.date}</td>
      <td>${t.payer}</td>
      <td style="text-align:right;font-weight:600;">ZWL ${t.amount.toLocaleString('en', {minimumFractionDigits:2})}</td>
      <td>${t.source}</td>
      <td><span class="badge ${statusClass}"><span class="badge-dot"></span> ${t.status}</span></td>
      <td><span class="badge ${matchClass}"><span class="badge-dot"></span> ${t.match}</span></td>
      <td>
        <button class="btn-icon" title="View" onclick="showToast('Viewing ${t.id}', 'info')">&#x25B6;</button>
        <button class="btn-icon" title="Flag" onclick="showToast('Flagged ${t.id}', 'warning')">&#x2691;</button>
      </td>
    </tr>`;
  }).join('');

  // Update count
  const countLabel = document.getElementById('txnCountLabel');
  if (countLabel) countLabel.textContent = `Showing ${filteredTransactions.length} transactions`;

  // Update pagination info
  const infoEl = document.getElementById('paginationInfo');
  if (infoEl) infoEl.textContent = `Showing ${start + 1}-${Math.min(start + txnPerPage, filteredTransactions.length)} of ${filteredTransactions.length}`;

  // Render pagination controls
  const controls = document.getElementById('paginationControls');
  if (controls) {
    let html = `<button class="page-btn" onclick="goToPage(${txnCurrentPage - 1})" ${txnCurrentPage === 1 ? 'disabled' : ''}>&laquo;</button>`;
    for (let p = 1; p <= totalPages; p++) {
      html += `<button class="page-btn ${p === txnCurrentPage ? 'active' : ''}" onclick="goToPage(${p})">${p}</button>`;
    }
    html += `<button class="page-btn" onclick="goToPage(${txnCurrentPage + 1})" ${txnCurrentPage === totalPages ? 'disabled' : ''}>&raquo;</button>`;
    controls.innerHTML = html;
  }
}

function goToPage(page) {
  const totalPages = Math.ceil(filteredTransactions.length / txnPerPage);
  if (page < 1 || page > totalPages) return;
  txnCurrentPage = page;
  renderTransactionPage();
}

function applyTransactionFilters() {
  const source = document.getElementById('filterSource')?.value || '';
  const status = document.getElementById('filterStatus')?.value || '';
  const dateFrom = document.getElementById('filterDateFrom')?.value || '';
  const dateTo = document.getElementById('filterDateTo')?.value || '';
  const amountMin = parseFloat(document.getElementById('filterAmountMin')?.value) || 0;
  const amountMax = parseFloat(document.getElementById('filterAmountMax')?.value) || Infinity;

  filteredTransactions = MOCK_TRANSACTIONS.filter(t => {
    if (source && t.source !== source) return false;
    if (status && t.status !== status) return false;
    if (dateFrom && t.date < dateFrom) return false;
    if (dateTo && t.date > dateTo) return false;
    if (t.amount < amountMin) return false;
    if (t.amount > amountMax) return false;
    return true;
  });

  txnCurrentPage = 1;
  renderTransactionPage();
  showToast(`Found ${filteredTransactions.length} transactions`, 'info');
}

function resetTransactionFilters() {
  document.getElementById('filterSource').value = '';
  document.getElementById('filterStatus').value = '';
  document.getElementById('filterDateFrom').value = '2026-03-01';
  document.getElementById('filterDateTo').value = '2026-03-13';
  document.getElementById('filterAmountMin').value = '';
  document.getElementById('filterAmountMax').value = '';
  filteredTransactions = [...MOCK_TRANSACTIONS];
  txnCurrentPage = 1;
  renderTransactionPage();
}

function exportTransactions() {
  showToast('Exporting ' + filteredTransactions.length + ' transactions to CSV...', 'info');
}

// ========== TABLE SORTING ==========

let sortState = {};

function sortTable(tableId, colIndex) {
  const table = document.getElementById(tableId);
  if (!table) return;
  const tbody = table.querySelector('tbody');
  const rows = Array.from(tbody.querySelectorAll('tr'));
  const key = tableId + '-' + colIndex;
  const asc = sortState[key] !== 'asc';
  sortState[key] = asc ? 'asc' : 'desc';

  rows.sort((a, b) => {
    let aVal = a.cells[colIndex]?.textContent.trim() || '';
    let bVal = b.cells[colIndex]?.textContent.trim() || '';

    // Try numeric
    const aNum = parseFloat(aVal.replace(/[^0-9.-]/g, ''));
    const bNum = parseFloat(bVal.replace(/[^0-9.-]/g, ''));
    if (!isNaN(aNum) && !isNaN(bNum)) {
      return asc ? aNum - bNum : bNum - aNum;
    }
    return asc ? aVal.localeCompare(bVal) : bVal.localeCompare(aVal);
  });

  rows.forEach(r => tbody.appendChild(r));

  // Update header icons
  const headers = table.querySelectorAll('thead th');
  headers.forEach((th, i) => {
    th.classList.toggle('sorted', i === colIndex);
  });
}

// ========== RECONCILIATION ==========

function populateReconResults() {
  // Matched
  const matchedBody = document.getElementById('matchedBody');
  if (matchedBody) {
    document.getElementById('matchedCount').textContent = MOCK_MATCHED.length;
    matchedBody.innerHTML = MOCK_MATCHED.map(m => {
      const cls = m.confidence >= 90 ? 'high' : m.confidence >= 70 ? 'medium' : 'low';
      return `<tr>
        <td style="font-family:monospace;font-size:0.8rem;">${m.id}</td>
        <td>${m.srcA}</td>
        <td>${m.srcB}</td>
        <td style="font-weight:600;">${m.amount}</td>
        <td>
          <div class="confidence-bar-wrapper">
            <div class="confidence-bar"><div class="confidence-fill ${cls}" style="width:${m.confidence}%"></div></div>
            <span class="confidence-value">${m.confidence}%</span>
          </div>
        </td>
        <td><button class="btn-icon" title="Compare" onclick="showComparison('${m.id}', '${m.srcA}', '${m.srcB}', '${m.amount}', ${m.confidence})">&#x2194;</button></td>
      </tr>`;
    }).join('');
  }

  // Unmatched
  const unmatchedBody = document.getElementById('unmatchedBody');
  if (unmatchedBody) {
    document.getElementById('unmatchedCount').textContent = MOCK_UNMATCHED.length;
    unmatchedBody.innerHTML = MOCK_UNMATCHED.map(m => `<tr>
      <td style="font-family:monospace;font-size:0.8rem;">${m.id}</td>
      <td>${m.source}</td>
      <td>${m.payer}</td>
      <td style="font-weight:600;">${m.amount}</td>
      <td>${m.date}</td>
      <td><button class="btn btn-ghost btn-sm" onclick="showToast('Investigating ${m.id}...', 'info')">Investigate</button></td>
    </tr>`).join('');
  }

  // Partial
  const partialBody = document.getElementById('partialBody');
  if (partialBody) {
    document.getElementById('partialCount').textContent = MOCK_PARTIAL.length;
    partialBody.innerHTML = MOCK_PARTIAL.map(m => {
      const cls = m.confidence >= 70 ? 'medium' : 'low';
      return `<tr>
        <td style="font-family:monospace;font-size:0.8rem;">${m.id}</td>
        <td>${m.srcA}</td>
        <td>${m.srcB}</td>
        <td style="font-weight:600; color: ${m.diff.startsWith('+') ? 'var(--green)' : 'var(--red)'};">${m.diff}</td>
        <td>
          <div class="confidence-bar-wrapper">
            <div class="confidence-bar"><div class="confidence-fill ${cls}" style="width:${m.confidence}%"></div></div>
            <span class="confidence-value">${m.confidence}%</span>
          </div>
        </td>
        <td><button class="btn-icon" title="Compare" onclick="showComparison('${m.id}', '${m.srcA}', '${m.srcB}', '${m.diff}', ${m.confidence})">&#x2194;</button></td>
      </tr>`;
    }).join('');
  }
}

function switchReconTab(tab) {
  document.querySelectorAll('#reconTabs .tab').forEach(t => t.classList.remove('active'));
  document.querySelectorAll('.tab-content').forEach(tc => tc.classList.remove('active'));

  const tabEl = document.querySelector(`#reconTabs .tab[onclick*="${tab}"]`);
  const contentEl = document.getElementById('tab-' + tab);
  if (tabEl) tabEl.classList.add('active');
  if (contentEl) contentEl.classList.add('active');
}

function showComparison(id, srcA, srcB, amount, confidence) {
  const card = document.getElementById('comparisonCard');
  if (!card) return;
  card.style.display = 'block';
  card.scrollIntoView({ behavior: 'smooth', block: 'nearest' });

  const cls = confidence >= 90 ? 'high' : confidence >= 70 ? 'medium' : 'low';
  document.getElementById('compConfidenceFill').style.width = confidence + '%';
  document.getElementById('compConfidenceFill').className = 'confidence-fill ' + cls;
  document.getElementById('compConfidenceVal').textContent = confidence + '%';

  document.getElementById('compLeft').innerHTML = `
    <h4>Source A (${srcA})</h4>
    <div class="comparison-row"><span class="comparison-label">Transaction ID</span><span class="comparison-value">${id}</span></div>
    <div class="comparison-row"><span class="comparison-label">Source</span><span class="comparison-value">${srcA}</span></div>
    <div class="comparison-row"><span class="comparison-label">Amount</span><span class="comparison-value match">${amount}</span></div>
    <div class="comparison-row"><span class="comparison-label">Date</span><span class="comparison-value">2026-03-13</span></div>
    <div class="comparison-row"><span class="comparison-label">Reference</span><span class="comparison-value" style="font-family:monospace;">REF-${srcA.toUpperCase().replace(/\s/g,'')}-${id.split('-')[1]}</span></div>
    <div class="comparison-row"><span class="comparison-label">Status</span><span class="comparison-value match">Settled</span></div>
  `;

  document.getElementById('compRight').innerHTML = `
    <h4>Source B (${srcB})</h4>
    <div class="comparison-row"><span class="comparison-label">Transaction ID</span><span class="comparison-value">${id}-B</span></div>
    <div class="comparison-row"><span class="comparison-label">Source</span><span class="comparison-value">${srcB}</span></div>
    <div class="comparison-row"><span class="comparison-label">Amount</span><span class="comparison-value ${confidence >= 90 ? 'match' : 'mismatch'}">${amount}</span></div>
    <div class="comparison-row"><span class="comparison-label">Date</span><span class="comparison-value">2026-03-13</span></div>
    <div class="comparison-row"><span class="comparison-label">Reference</span><span class="comparison-value" style="font-family:monospace;">REF-${srcB.toUpperCase().replace(/\s/g,'')}-${id.split('-')[1]}</span></div>
    <div class="comparison-row"><span class="comparison-label">Status</span><span class="comparison-value ${confidence >= 90 ? 'match' : 'mismatch'}">${confidence >= 90 ? 'Settled' : 'Pending Verification'}</span></div>
  `;
}

// ========== RUN RECONCILIATION PIPELINE ==========

async function runReconciliation() {
  const btn = document.getElementById('runReconBtn');
  if (!btn) return;
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner"></span> Running...';

  const badge = document.getElementById('pipelineStatusBadge');
  if (badge) {
    badge.className = 'badge badge-blue';
    badge.innerHTML = '<span class="spinner"></span> Running';
  }

  const steps = ['ingestion', 'matching', 'analysis', 'recovery', 'disputes', 'report'];
  const stepLabels = ['Ingesting data from Paynow, EcoCash, InnBucks...', 'Running fuzzy matching algorithm...', 'Analyzing discrepancies and patterns...', 'Calculating recovery opportunities...', 'Generating dispute emails...', 'Compiling final report...'];

  // Reset all steps
  steps.forEach(s => {
    const el = document.getElementById('step-' + s);
    if (el) {
      el.className = 'step';
      el.querySelector('.step-status').textContent = 'Waiting';
    }
  });

  for (let i = 0; i < steps.length; i++) {
    const stepEl = document.getElementById('step-' + steps[i]);
    if (!stepEl) continue;

    // Activate current step
    stepEl.className = 'step active';
    stepEl.querySelector('.step-circle').innerHTML = '<span class="spinner"></span>';
    stepEl.querySelector('.step-status').textContent = 'Processing';

    showToast(stepLabels[i], 'info');

    // Wait 1-2 seconds
    await sleep(1200 + Math.random() * 800);

    // Complete step
    stepEl.className = 'step completed';
    stepEl.querySelector('.step-circle').textContent = '\u2713';
    stepEl.querySelector('.step-status').textContent = 'Complete';
  }

  btn.disabled = false;
  btn.innerHTML = '\u2726 Run Reconciliation';
  if (badge) {
    badge.className = 'badge badge-green';
    badge.innerHTML = '<span class="badge-dot"></span> Complete';
  }

  showToast('Reconciliation pipeline completed successfully! 12,847 transactions processed.', 'success');
}

function sleep(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}

// ========== DISPUTES ==========

function populateDisputes() {
  const list = document.getElementById('disputeList');
  if (!list) return;

  list.innerHTML = MOCK_DISPUTES.map((d, i) => {
    const statusClass = d.status === 'Draft' ? 'badge-yellow' : d.status === 'Sent' ? 'badge-blue' : 'badge-green';
    return `<div class="split-list-item ${i === 0 ? '' : ''}" onclick="selectDispute(${i})" data-idx="${i}">
      <div class="flex-between mb-1">
        <span style="font-family:monospace;font-size:0.75rem;color:var(--text-muted);">${d.id}</span>
        <span class="badge ${statusClass}"><span class="badge-dot"></span> ${d.status}</span>
      </div>
      <div style="font-weight:600;font-size:0.88rem;margin-bottom:4px;line-height:1.3;">${d.subject}</div>
      <div style="font-size:0.75rem;color:var(--text-muted);">${d.date} &middot; ${d.to}</div>
    </div>`;
  }).join('');
}

function selectDispute(idx) {
  const d = MOCK_DISPUTES[idx];
  if (!d) return;

  // Update active state
  document.querySelectorAll('.split-list-item').forEach(el => el.classList.remove('active'));
  document.querySelector(`.split-list-item[data-idx="${idx}"]`)?.classList.add('active');

  // Show content
  document.getElementById('disputeEmpty').style.display = 'none';
  document.getElementById('disputeContent').style.display = 'block';
  document.getElementById('disputeSubject').textContent = d.subject;
  document.getElementById('emailTo').textContent = d.to;
  document.getElementById('emailSubjectLine').textContent = d.subject;
  document.getElementById('emailDate').textContent = d.date;
  document.getElementById('emailBody').textContent = d.body;

  // Evidence
  const evList = document.getElementById('evidenceList');
  if (evList) {
    evList.innerHTML = d.evidence.map(e => `
      <div class="evidence-item">
        <span class="evidence-icon">\u{1F4CE}</span>
        <span class="evidence-name">${e.name}</span>
        <span class="evidence-size">${e.size}</span>
        <button class="btn-icon" title="Download" onclick="showToast('Downloading ${e.name}...', 'info')">&#x2B73;</button>
      </div>
    `).join('');
  }
}

// ========== REPORTS ==========

function populateReportBreakdown() {
  const body = document.getElementById('reportBreakdownBody');
  if (!body) return;

  body.innerHTML = MOCK_REPORT_BREAKDOWN.map(r => {
    const rateNum = parseFloat(r.rate);
    const rateClass = rateNum >= 95 ? 'text-green' : rateNum >= 93 ? 'text-yellow' : 'text-red';
    return `<tr>
      <td style="font-weight:600;">${r.source}</td>
      <td>${r.txns.toLocaleString()}</td>
      <td>ZWL ${r.volume}</td>
      <td class="text-green">${r.matched.toLocaleString()}</td>
      <td class="text-red">${r.unmatched.toLocaleString()}</td>
      <td class="${rateClass}" style="font-weight:600;">${r.rate}</td>
      <td>ZWL ${r.discrepancy}</td>
    </tr>`;
  }).join('');

  // Totals row
  const totalTxns = MOCK_REPORT_BREAKDOWN.reduce((s, r) => s + r.txns, 0);
  const totalMatched = MOCK_REPORT_BREAKDOWN.reduce((s, r) => s + r.matched, 0);
  const totalUnmatched = MOCK_REPORT_BREAKDOWN.reduce((s, r) => s + r.unmatched, 0);
  body.innerHTML += `<tr style="font-weight:700;border-top:2px solid var(--border-color);">
    <td>Total</td>
    <td>${totalTxns.toLocaleString()}</td>
    <td>ZWL 4,200,500</td>
    <td class="text-green">${totalMatched.toLocaleString()}</td>
    <td class="text-red">${totalUnmatched.toLocaleString()}</td>
    <td class="text-green">94.7%</td>
    <td>ZWL 158,500</td>
  </tr>`;
}

function populateDiscrepancyTable() {
  const body = document.getElementById('discrepancyBody');
  if (!body) return;

  body.innerHTML = MOCK_DISCREPANCIES.map(d => {
    const typeClass = d.type === 'Missing' ? 'badge-red' : d.type === 'Shortfall' ? 'badge-yellow' : d.type === 'Overpayment' ? 'badge-blue' : 'badge-green';
    const statusClass = d.status === 'Open' ? 'badge-red' : d.status === 'Under Review' ? 'badge-yellow' : d.status === 'Disputed' ? 'badge-blue' : 'badge-green';
    return `<tr>
      <td style="font-family:monospace;font-size:0.8rem;">${d.id}</td>
      <td>${d.merchant}</td>
      <td>${d.source}</td>
      <td style="text-align:right;">ZWL ${d.expected}</td>
      <td style="text-align:right;">ZWL ${d.actual}</td>
      <td style="text-align:right;font-weight:600;color:${d.diff.startsWith('-') ? 'var(--red)' : d.diff === '0.00' ? 'var(--green)' : 'var(--blue)'};">ZWL ${d.diff}</td>
      <td><span class="badge ${typeClass}">${d.type}</span></td>
      <td><span class="badge ${statusClass}"><span class="badge-dot"></span> ${d.status}</span></td>
    </tr>`;
  }).join('');
}

function updateReport() {
  showToast('Generating report...', 'info');
  // Simulate minor data changes
  const period = document.getElementById('reportPeriod')?.value || 'weekly';
  const multiplier = period === 'daily' ? 0.14 : period === 'monthly' ? 4.3 : 1;

  const baseMetrics = {
    txn: 12847,
    vol: 4.2,
    rate: 94.7,
    disc: 682,
    recovered: 187,
    disputes: 14,
  };

  const el = (id) => document.getElementById(id);
  if (el('rptTotalTxn')) el('rptTotalTxn').textContent = Math.round(baseMetrics.txn * multiplier).toLocaleString();
  if (el('rptTotalVol')) el('rptTotalVol').textContent = 'ZWL ' + (baseMetrics.vol * multiplier).toFixed(1) + 'M';
  if (el('rptMatchRate')) el('rptMatchRate').textContent = baseMetrics.rate + '%';
  if (el('rptDiscrepancies')) el('rptDiscrepancies').textContent = Math.round(baseMetrics.disc * multiplier).toLocaleString();
  if (el('rptRecovered')) el('rptRecovered').textContent = 'ZWL ' + Math.round(baseMetrics.recovered * multiplier) + 'K';
  if (el('rptDisputes')) el('rptDisputes').textContent = Math.round(baseMetrics.disputes * multiplier);
}

// ========== TOAST NOTIFICATIONS ==========

function showToast(message, type = 'info') {
  const container = document.getElementById('toastContainer');
  if (!container) return;

  const icons = { success: '\u2713', error: '\u2717', info: '\u2139', warning: '\u26A0' };
  const toast = document.createElement('div');
  toast.className = 'toast ' + type;
  toast.innerHTML = `
    <span>${icons[type] || ''}</span>
    <span>${message}</span>
    <button class="toast-close" onclick="this.parentElement.remove()">\u00D7</button>
  `;

  container.appendChild(toast);

  // Auto-remove after 4 seconds
  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(40px)';
    toast.style.transition = 'all 0.3s ease';
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}

// ========== SIDEBAR ACTIVE STATE ==========

(function initSidebar() {
  const path = window.location.pathname;
  document.querySelectorAll('.nav-item').forEach(item => {
    const href = item.getAttribute('href');
    if (href && path.startsWith(href) && href !== '#') {
      item.classList.add('active');
    }
  });
})();

// ========== WINDOW RESIZE (re-draw charts) ==========

let resizeTimeout;
window.addEventListener('resize', () => {
  clearTimeout(resizeTimeout);
  resizeTimeout = setTimeout(() => {
    if (document.getElementById('pieChart')) drawPieChart();
    if (document.getElementById('barChart')) drawBarChart();
  }, 250);
});
