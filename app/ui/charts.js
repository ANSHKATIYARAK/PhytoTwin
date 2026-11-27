/* PhytoTwin Mission Control offline Chart.js controllers */

let growthChart = null;
let radarChart = null;
let rootZoneChart = null;

function initCharts() {
  if (typeof Chart === 'undefined') {
    console.error('Local Chart.js library not found.');
    return;
  }

  Chart.defaults.color = '#94a3b8';
  Chart.defaults.borderColor = '#25324b';
  Chart.defaults.font.size = 11;

  const ctxGrowth = document.getElementById('growthChart').getContext('2d');
  growthChart = new Chart(ctxGrowth, {
    type: 'line',
    data: {
      labels: [],
      datasets: [
        {
          label: 'Logistic Expected PSA (cm²)',
          data: [],
          borderColor: '#6366f1',
          borderDash: [5, 4],
          tension: 0.3,
          pointRadius: 2,
          fill: false,
        },
        {
          label: 'Observed / Kalman PSA (cm²)',
          data: [],
          borderColor: '#10b981',
          backgroundColor: 'rgba(16, 185, 129, 0.12)',
          tension: 0.3,
          pointRadius: 3,
          fill: true,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      animation: false,
      plugins: { legend: { position: 'top' } },
      scales: {
        y: { beginAtZero: true, title: { display: true, text: 'PSA (cm²)' } },
      },
    },
  });

  const ctxRadar = document.getElementById('radarChart').getContext('2d');
  radarChart = new Chart(ctxRadar, {
    type: 'radar',
    data: {
      labels: ['CWSI Heat', 'PSII Drop', 'Low-VPD Lock', 'CO₂ Spike', 'Inner/Outer Skew'],
      datasets: [
        {
          label: 'Stress Vector [0..1]',
          data: [0, 0, 0, 0, 0],
          backgroundColor: 'rgba(6, 182, 212, 0.22)',
          borderColor: '#22d3ee',
          pointBackgroundColor: '#22d3ee',
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      animation: false,
      scales: {
        r: {
          min: 0,
          max: 1,
          ticks: { stepSize: 0.25, backdropColor: 'transparent' },
          grid: { color: '#25324b' },
          angleLines: { color: '#25324b' },
        },
      },
      plugins: { legend: { display: false } },
    },
  });

  const ctxRoot = document.getElementById('rootZoneChart').getContext('2d');
  rootZoneChart = new Chart(ctxRoot, {
    type: 'line',
    data: {
      labels: [],
      datasets: [
        {
          label: 'Raw EC Probe (mS/cm)',
          data: [],
          borderColor: '#f43f5e',
          tension: 0.2,
          pointRadius: 1.5,
          fill: false,
        },
        {
          label: 'Kalman Soft-Sensor EC (mS/cm)',
          data: [],
          borderColor: '#10b981',
          borderDash: [6, 4],
          borderWidth: 2.5,
          tension: 0.2,
          pointRadius: 1.5,
          fill: false,
        },
        {
          label: 'DO (mg/L)',
          data: [],
          borderColor: '#38bdf8',
          tension: 0.2,
          pointRadius: 1.2,
          fill: false,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      animation: false,
      plugins: { legend: { position: 'top' } },
      scales: {
        x: { ticks: { maxTicksLimit: 8 } },
        y: { beginAtZero: true },
      },
    },
  });
}

function updateCharts(state) {
  if (!growthChart || !radarChart || !rootZoneChart) return;
  const t = state.telemetry || {};
  const cv = state.cv || {};
  const dx = state.diagnostics || {};
  const history = state.growth_history || [];

  // 1. Update Panel 1 Phenology Growth Curve
  growthChart.data.labels = history.map((h) => `Day ${h.day}`);
  growthChart.data.datasets[0].data = history.map((h) => h.psa_expected_cm2);
  growthChart.data.datasets[1].data = history.map((h) => h.psa_observed_cm2);
  growthChart.update();

  // 2. Update Panel 2 Physiological Stress Vector Radar (computed directly from real signals!)
  const cwsiNorm = Math.min(1, Math.max(0, (t.cwsi || 0) / 0.8));
  const psiiStress = Math.min(1, Math.max(0, (0.83 - (t.fv_fm || 0.8)) / 0.25));
  const vpdLock = Math.min(1, Math.max(0, (1.1 - (t.vpd_kpa || 0.9)) / 0.85));
  const co2Norm = Math.min(1, Math.max(0, ((t.co2_ppm || 450) - 400) / 1200));
  const innerSkew = Math.min(
    1,
    Math.max(0, ((cv.inner_stress_idx || 0) / Math.max(cv.outer_stress_idx || 0.05, 0.05) - 1.0) / 2.0)
  );
  radarChart.data.datasets[0].data = [
    Number(cwsiNorm.toFixed(3)),
    Number(psiiStress.toFixed(3)),
    Number(vpdLock.toFixed(3)),
    Number(co2Norm.toFixed(3)),
    Number(innerSkew.toFixed(3)),
  ];
  radarChart.update();

  // 3. Update Panel 3 Root-Zone EC vs Kalman Soft-Sensor Trace
  const label = new Date(t.timestamp || Date.now()).toLocaleTimeString();
  rootZoneChart.data.labels.push(label);
  rootZoneChart.data.datasets[0].data.push(t.ec_ms_cm ?? null);
  rootZoneChart.data.datasets[1].data.push(dx.ec_soft_estimate ?? t.ec_ms_cm ?? null);
  rootZoneChart.data.datasets[2].data.push(t.do_mg_l ?? null);
  if (rootZoneChart.data.labels.length > 40) {
    rootZoneChart.data.labels.shift();
    rootZoneChart.data.datasets.forEach((ds) => ds.data.shift());
  }
  rootZoneChart.update();
}
