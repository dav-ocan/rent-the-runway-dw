const page = document.body.dataset.page;
const feedback = document.querySelector('#feedback');
const form = document.querySelector('#filters');
const params = new URLSearchParams(location.search);
let controller;
const filterKeys = ['start','end','modality','comparison','designer','style','size','category','plan','city','state','center','inventory_status','time_grain'];
const number = new Intl.NumberFormat('es-EC', {maximumFractionDigits: 0});
const money = new Intl.NumberFormat('en-US', {style: 'currency', currency: 'USD', minimumFractionDigits: 2, maximumFractionDigits: 2});
const node = (tag, className, text) => { const el = document.createElement(tag); if (className) el.className = className; if (text !== undefined) el.textContent = text; return el; };

function activeParams() {
  const p = new URLSearchParams();
  for (const key of filterKeys) { const value = form?.elements[key]?.value; if (value) p.set(key, value); }
  return p;
}
function syncNav() { for (const link of document.querySelectorAll('[data-nav]')) { const url = new URL(link.getAttribute('href'), location.origin); url.search = activeParams().toString(); link.href = url.toString(); } }
function message(value) { if (feedback) feedback.textContent = value; }
async function fetchJSON(url) {
  const response = await fetch(url, {signal: controller.signal});
  if (!response.ok) { const body = await response.json().catch(() => ({})); throw new Error(body.detail || 'No se pudieron obtener los datos.'); }
  return response.json();
}

const labels = {revenue: 'Ingresos netos', orders: 'Pedidos', customers: 'Clientes con pedidos', garments: 'Prendas solicitadas', available: 'Unidades disponibles', availability_rate: 'Disponibilidad', inventory_total: 'Unidades totales', reserved: 'Reservadas', transit: 'En tránsito', cleaning: 'En limpieza', sold: 'Vendidas', retired: 'Retiradas', average_ticket: 'Ticket promedio', returning: 'Clientes recurrentes', new_customers: 'Primer pedido observado', frequency: 'Pedidos por cliente'};
if (document.body.dataset.mode === 'warehouse') { labels.revenue='Cobros completados'; labels.assigned='Líneas asignadas'; labels.cancelled='Líneas canceladas'; labels.backup='Tallas de respaldo'; labels.assignment_rate='Tasa de asignación'; labels.cancellation_rate='Tasa de cancelación'; }
const metricSets = {overview: ['revenue','orders','customers','garments','available','average_ticket'], commercial: ['revenue','orders','garments','average_ticket'], customers: ['customers','returning','new_customers','frequency','orders'], inventory: ['inventory_total','available','availability_rate','reserved','transit','cleaning','sold','retired']};
if (document.body.dataset.mode === 'warehouse') { metricSets.overview.push('assigned'); metricSets.commercial.push('assigned','cancelled','backup','assignment_rate','cancellation_rate'); }
function metrics(result, metadata) {
  const target = document.querySelector('#metrics'); target.replaceChildren();
  for (const key of metricSets[page]) {
    const value = result.metrics[key]; const card = node('div','metric');
    card.append(node('div','name',labels[key]), node('strong','', value === null ? 'N/A' : ['revenue','average_ticket'].includes(key) ? money.format(value) : ['availability_rate','assignment_rate','cancellation_rate'].includes(key) ? `${value.toFixed(1)}%` : key === 'frequency' ? value.toFixed(2) : number.format(value)));
    let note = metadata.inventory_as_of ? `Captura: ${metadata.inventory_as_of}` : 'Fecha de captura no disponible';
    if (key === 'availability_rate') note += document.body.dataset.mode === 'warehouse' ? ' · sobre inventario operativo filtrado' : ' · sobre las unidades filtradas';
    if (Object.hasOwn(result.comparison,key)) { const change = result.comparison[key]; note = !result.current_period_covered ? 'Período fuera de cobertura' : result.incompatible.includes(key) ? 'Filtro de producto incompatible' : change === null ? 'Sin comparación disponible' : `${change >= 0 ? '+' : ''}${change.toFixed(1)}% frente al período comparado`; }
    card.append(node('small','',note));
    const dataset = ['revenue','average_ticket'].includes(key) ? 'payments' : ['customers','returning','new_customers','frequency'].includes(key) ? 'customers' : ['garments'].includes(key) ? 'lines' : ['available','availability_rate','inventory_total','reserved','transit','cleaning','sold','retired'].includes(key) ? 'inventory' : 'orders';
    if (!result.incompatible.includes(key) && !['returning','new_customers','frequency','assigned','cancelled','backup','assignment_rate','cancellation_rate'].includes(key)) { const link=node('a','metric-link','Explorar datos'); const query=activeParams(); query.set('dataset',dataset); const statuses=document.body.dataset.mode==='warehouse'?{available:'disponible',reserved:'reservada',transit:'en_transito',cleaning:'limpieza',sold:'vendida',retired:'retirada'}:{available:'Disponible',reserved:'Reservada',transit:'En tránsito',cleaning:'Limpieza',sold:'Vendida',retired:'Retirada'}; if(statuses[key]) query.set('inventory_status',statuses[key]); link.href=`/explorer?${query}`; card.append(link); }
    target.append(card);
  }
  document.querySelector('#period-note').textContent = `Período comparado: ${result.previous_period.start} a ${result.previous_period.end}${result.previous_period.covered ? '' : ' (fuera de la cobertura completa; variación N/A)'}. Inventario: captura independiente de fecha, modalidad, plan y ubicación.`;
  document.querySelector('#scope-note').textContent = result.incompatible.length ? 'Cobros o ingresos y ticket no disponibles con filtros de producto: no existe una asignación válida de pagos por prenda.' : '';
}
function bars(title, items, valueKey='value', currency=false, clickable=false, dimension=null) {
  const chart = node('article','chart'); chart.append(node('h3','',title)); const list = node('div','bars');
  if (!items.length) list.append(node('p','','Sin datos para esta selección.'));
  if (clickable && items.length && window.Plotly) {
    const graph=node('div','plot'); chart.append(graph);
    requestAnimationFrame(()=>{ Plotly.newPlot(graph,[{x:items.map(i=>i.label),y:items.map(i=>i[valueKey]),type:'scatter',mode:'lines+markers',line:{color:'#781e2d',width:2},marker:{size:6},hovertemplate:'%{x}: %{y:,.2f}<extra></extra>'}],{paper_bgcolor:'transparent',plot_bgcolor:'transparent',margin:{l:60,r:10,t:20,b:55},height:290,font:{family:'Arial',color:'#191919'},xaxis:{automargin:true,type:'category'},yaxis:{automargin:true,gridcolor:'#ded9d0',rangemode:'tozero',...(items.every(i=>i[valueKey]===0)?{range:[0,1]}:{})}},{responsive:true,displayModeBar:false}).then(()=>graph.on('plotly_click',event=>drillPeriod(String(event.points[0].x)))); });
    const details=node('details','chart-data'); details.append(node('summary','','Ver datos y explorar con teclado')); details.append(list); chart.append(details);
  }
  const max = Math.max(1,...items.map(item => Math.abs(item[valueKey])));
  for (const item of items) {
    const row = node('div','bar-row'); const label = node(clickable || dimension ? 'button' : 'span',clickable || dimension ? 'bar-label bar-button' : 'bar-label', item.label);
    if (clickable) { label.type='button'; label.title='Explorar período'; label.addEventListener('click', () => drillPeriod(item.label)); }
    if (dimension) { label.type='button'; label.title=`Filtrar por ${item.label}`; label.addEventListener('click',()=>{ const option=[...form.elements[dimension].options].find(o=>o.textContent===item.label); if(option){form.elements[dimension].value=option.value;update();} }); }
    const track=node('div','bar-track'); const fill=node('div','bar-fill'); fill.style.width=`${Math.abs(item[valueKey])/max*100}%`; track.append(fill);
    row.append(label,track,node('span','bar-value',currency ? money.format(item[valueKey]) : number.format(item[valueKey]))); list.append(row);
  }
  if (!chart.contains(list)) chart.append(list); return chart;
}
function drillPeriod(value) {
  const grain=form.elements.time_grain.value; let start,end;
  if(grain==='year') { start=`${value}-01-01`;end=`${value}-12-31`;form.elements.time_grain.value='quarter'; }
  else if(grain==='quarter') { const [year,q]=value.split('-Q').map(Number); const first=(q-1)*3+1,last=first+2; start=`${year}-${String(first).padStart(2,'0')}-01`;end=`${year}-${String(last).padStart(2,'0')}-${new Date(year,last,0).getDate()}`;form.elements.time_grain.value='month'; }
  else if(grain==='month') { const [year,month]=value.split('-').map(Number);start=`${value}-01`;end=`${value}-${String(new Date(year,month,0).getDate()).padStart(2,'0')}`;form.elements.time_grain.value='day'; }
  else { start=value;end=value; }
  form.elements.start.value = start < form.elements.start.value ? form.elements.start.value : start;
  form.elements.end.value = end > form.elements.end.value ? form.elements.end.value : end;
  update();
}
function renderCharts(result) {
  const target=document.querySelector('#charts'); target.replaceChildren();
  const charts = {
    overview: [['Pedidos por período',result.monthly,'orders',false,true],['Pedidos por modalidad',result.modalities],['Diseñadores más solicitados',result.designers,'value',false,false,'designer'],['Estilos más solicitados',result.styles,'value',false,false,'style'],['Estado del inventario',result.inventory_states]],
    commercial: [['Pedidos por período',result.monthly,'orders',false,true],['Diseñadores más solicitados',result.designers,'value',false,false,'designer'],['Estilos más solicitados',result.styles,'value',false,false,'style'],['Modalidad de pedido',result.modalities],['Pagos y reembolsos completados (USD)',result.payment_summary,'value',true]],
    customers: [['Clientes por período',result.monthly,'customers',false,true],['Primer pedido observado por período',result.monthly,'first_observed',false,true],['Clientes ya observados por período',result.monthly,'previously_observed',false,true],['Clientes frecuentes',result.top_customers],['Segmentos por frecuencia',result.frequency_segments],['Pedidos por plan',result.plans],['Pedidos por ciudad',result.locations],['Pedidos por estado',result.states]],
    inventory: [['Estado del inventario',result.inventory_states],['Unidades por centro',result.inventory_centers],['Unidades por talla',result.inventory_sizes],['Estilos disponibles',result.inventory_styles],['Diseñadores disponibles',result.inventory_designers]]
  };
  if (page==='commercial' && result.incompatible.includes('revenue')) charts[page]=charts[page].filter(item=>!item[0].startsWith('Pagos y reembolsos'));
  if (document.body.dataset.mode==='warehouse' && page==='commercial') charts[page]=charts[page].map(item=>item[0].startsWith('Pagos y reembolsos') ? ['Cobros completados (USD)',...item.slice(1)] : item);
  if (document.body.dataset.mode==='warehouse' && page==='commercial') { charts[page].push(['Categorías (pueden solaparse)',result.categories,'value',false,false,'category']); charts[page].push(['Tallas solicitadas',result.sizes,'value',false,false,'size']); }
  if (['overview','commercial'].includes(page) && !result.incompatible.includes('revenue')) charts[page].unshift([document.body.dataset.mode==='warehouse' ? 'Cobros completados por período' : 'Ingresos por período',result.monthly,'revenue',true,true]);
  for (const args of charts[page]) target.append(bars(...args));
}
let explorerPage=1, sort='id', direction='asc', total=0, timer, selectedColumns=null, availableColumns=[];
function explorerParams() { const p=activeParams(); p.set('dataset',document.querySelector('#dataset').value); const search=document.querySelector('#search').value; if(search) p.set('search',search); if(selectedColumns) p.set('columns',selectedColumns.join(',')); return p; }
async function renderExplorer() {
  const p=explorerParams(); p.set('page',explorerPage); p.set('sort',sort); p.set('direction',direction);
  const response=await fetchJSON(`/api/v1/explorer?${p}`); const result=response.data; total=result.total;
  availableColumns=result.available_columns;
  const picker=document.querySelector('#columns'); picker.replaceChildren();
  for(const col of availableColumns) { const label=node('label','column-choice'); const box=node('input'); box.type='checkbox'; box.checked=(selectedColumns || availableColumns).includes(col); box.addEventListener('change',()=>{ const checked=[...picker.querySelectorAll('input:checked')].map(el=>el.value); if(!checked.length){box.checked=true;return;} selectedColumns=checked; explorerPage=1; update(); }); box.value=col; label.append(box,document.createTextNode(col)); picker.append(label); }
  const head=document.querySelector('#table-head'); const body=document.querySelector('#table-body'); head.replaceChildren(); body.replaceChildren();
  const tr=node('tr'); for(const col of result.columns) { const th=node('th'); const btn=node('button','',col + (sort===col ? direction==='asc' ? ' ↑' : ' ↓' : '')); btn.type='button'; btn.addEventListener('click',()=>{ direction=sort===col && direction==='asc'?'desc':'asc'; sort=col; explorerPage=1; update(); }); th.append(btn); tr.append(th); } head.append(tr);
  for(const record of result.rows) { const row=node('tr'); for(const col of result.columns) row.append(node('td','',String(record[col] ?? '—'))); body.append(row); }
  document.querySelector('#page-info').textContent=`Página ${explorerPage} · ${number.format(total)} resultados`;
  document.querySelector('#prev').disabled=explorerPage===1; document.querySelector('#next').disabled=explorerPage*20>=total;
  document.querySelector('#export').href=`/api/v1/explorer/export?${explorerParams()}`;
  const outside = response.meta.coverage_start && (form.elements.start.value < response.meta.coverage_start || form.elements.end.value > response.meta.data_as_of);
  message(outside && document.querySelector('#dataset').value!=='inventory' ? 'El período excede la cobertura: los resultados pueden estar incompletos.' : total ? '' : 'No hay resultados con estos filtros. Puedes restablecerlos.');
}
async function update() {
  controller?.abort(); controller=new AbortController(); syncNav(); const p=page==='explorer' ? explorerParams() : activeParams(); history.replaceState(null,'',`${location.pathname}?${p}`); message('Cargando información…');
  try { if(page==='explorer') await renderExplorer(); else { const result=await fetchJSON(`/api/v1/${page}?${p}`); metrics(result.data,result.meta); renderCharts(result.data); message(!result.data.current_period_covered && page!=='inventory' ? 'El período seleccionado está fuera de la cobertura de datos; los indicadores temporales no están disponibles.' : result.data.metrics.orders===0 && page!=='inventory' ? 'No hay pedidos en el período seleccionado.' : ''); } }
  catch(error) { if(error.name!=='AbortError') { message(`${error.message} Revisa los filtros o vuelve a intentarlo.`); if(page==='explorer'){document.querySelector('#table-head').replaceChildren();document.querySelector('#table-body').replaceChildren();document.querySelector('#page-info').textContent='';document.querySelector('#export').removeAttribute('href');} else {document.querySelector('#metrics').replaceChildren();document.querySelector('#charts').replaceChildren();} } }
}
async function init() {
  if (!form) return;
  try { const res=await fetch('/api/v1/filters'); if(!res.ok) throw new Error('La fuente de datos no está disponible.'); const data=await res.json(); for(const key of ['start','end']) if(data.data[key]) { form.elements[key].defaultValue=data.data[key]; if(!params.has(key)) form.elements[key].value=data.data[key]; } for(const [key,choices] of Object.entries(data.data.dimensions)) { for(const item of choices) { const option=node('option','',typeof item==='string'?item:item.label); option.value=typeof item==='string'?item:item.value; form.elements[key].append(option); } } }
  catch(error) { message(error.message); return; }
  for(const key of filterKeys) if(params.has(key) && form.elements[key]) form.elements[key].value=params.get(key);
  form.addEventListener('submit',e=>{ e.preventDefault(); explorerPage=1; update(); });
  form.elements.time_grain?.addEventListener('change',()=>update());
  document.querySelector('#reset').addEventListener('click',()=>{ HTMLFormElement.prototype.reset.call(form); explorerPage=1; update(); });
  if(page==='explorer') { const dataset=document.querySelector('#dataset'); if(params.has('dataset') && [...dataset.options].some(o=>o.value===params.get('dataset'))) dataset.value=params.get('dataset'); if(params.has('search')) document.querySelector('#search').value=params.get('search'); if(params.has('columns')) selectedColumns=params.get('columns').split(','); dataset.addEventListener('change',()=>{explorerPage=1;sort='id';selectedColumns=null;update();}); document.querySelector('#search').addEventListener('input',()=>{clearTimeout(timer);timer=setTimeout(()=>{explorerPage=1;update();},300);}); document.querySelector('#prev').addEventListener('click',()=>{explorerPage--;update();}); document.querySelector('#next').addEventListener('click',()=>{explorerPage++;update();}); }
  update();
}
if(form) init(); else { for (const link of document.querySelectorAll('[data-nav]')) { const url=new URL(link.getAttribute('href'),location.origin); url.search=params.toString(); link.href=url.toString(); } const status=document.querySelector('#source-status'); fetch('/api/v1/data-status').then(r=>{if(!r.ok)throw Error();return r.json();}).then(r=>status.textContent=`${r.data.source} · corte ${r.meta.data_as_of}`).catch(()=>status.textContent='Fuente no disponible'); }
