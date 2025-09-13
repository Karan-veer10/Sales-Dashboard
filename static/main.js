
async function fetchJson(url){
  const res = await fetch(url);
  return res.json();
}

let lineChart, barChart, pieChart;

async function loadAndRender(start, end){
  const params = new URLSearchParams();
  if(start) params.set("start", start);
  if(end) params.set("end", end);

  const [overTime, topProducts, byRegion] = await Promise.all([
    fetchJson('/api/sales_over_time?' + params.toString()),
    fetchJson('/api/top_products'),
    fetchJson('/api/sales_by_region')
  ]);

  // Line chart (monthly revenue)
  const labels = overTime.map(r => r.month);
  const dataLine = overTime.map(r => r.revenue);

  if(lineChart) lineChart.destroy();
  const ctx1 = document.getElementById('chartLine').getContext('2d');
  lineChart = new Chart(ctx1, {
    type: 'line',
    data: {
      labels,
      datasets: [{ label: 'Revenue', data: dataLine, fill:true }]
    },
    options: { responsive:true }
  });

  // Bar chart (top products)
  const prodLabels = topProducts.map(r => r.product);
  const prodData = topProducts.map(r => r.revenue);
  if(barChart) barChart.destroy();
  const ctx2 = document.getElementById('chartBar').getContext('2d');
  barChart = new Chart(ctx2, {
    type: 'bar',
    data: { labels: prodLabels, datasets:[{label:'Revenue', data:prodData}] },
    options: { indexAxis:'y', responsive:true }
  });

  // Pie chart (by region)
  const regLabels = byRegion.map(r => r.region);
  const regData = byRegion.map(r => r.revenue);
  if(pieChart) pieChart.destroy();
  const ctx3 = document.getElementById('chartPie').getContext('2d');
  pieChart = new Chart(ctx3, {
    type: 'pie',
    data: { labels: regLabels, datasets:[{data:regData}] },
    options: { responsive:true }
  });
}

document.getElementById('apply').addEventListener('click', ()=>{
  const s = document.getElementById('start').value;
  const e = document.getElementById('end').value;
  loadAndRender(s || null, e || null);
});
document.getElementById('reset').addEventListener('click', ()=>{
  document.getElementById('start').value = '';
  document.getElementById('end').value = '';
  loadAndRender(null, null);
});

// initial load
loadAndRender();
