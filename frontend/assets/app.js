const API = (path) => `${window.location.origin}/api${path}`;

const state = {
  departments: [],
  products: [],
  cart: {}, // productId -> {qty, product}
  pickups: [],
};

function euro(n) { return (Math.round(n * 100) / 100).toFixed(2) + ' €'; }

async function fetchJSON(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error('Erreur ' + res.status);
  return res.json();
}

async function init() {
  state.departments = await fetchJSON(API('/departments'));
  fillDepartments();
  document.getElementById('btnRefresh').addEventListener('click', refresh);
  document.getElementById('btnOrder').addEventListener('click', submitOrder);
  document.getElementById('pickupDate').valueAsDate = new Date();
  loadCart();
  await refresh();
}

function fillDepartments() {
  const sel = document.getElementById('dept');
  sel.innerHTML = '<option value="">Occitanie (tous)</option>' + state.departments.map(d => `<option value="${d.name}">${d.code} — ${d.name}</option>`).join('');
  // Préselection: Gard par défaut
  sel.value = 'Gard';
}

async function refresh() {
  const dept = document.getElementById('dept').value;
  const city = document.getElementById('city').value.trim();
  const q = document.getElementById('q').value.trim();
  const params = new URLSearchParams();
  if (dept) params.set('department', dept);
  if (city) params.set('city', city);
  if (q) params.set('q', q);
  state.products = await fetchJSON(API('/products?' + params.toString()));
  renderCatalog();
  await refreshPickups();
}

async function refreshPickups() {
  const dept = document.getElementById('dept').value;
  const city = document.getElementById('city').value.trim();
  const params = new URLSearchParams();
  if (dept) params.set('department', dept);
  if (city) params.set('city', city);
  state.pickups = await fetchJSON(API('/pickup-points?' + params.toString()));
  const sel = document.getElementById('pickup');
  sel.innerHTML = state.pickups.map(p => `<option value="${p.id}">${p.city} · ${p.name} (${weekday(p.weekday)} ${p.start_time}-${p.end_time})</option>`).join('');
}

function weekday(i) {
  const fr = ['Lun','Mar','Mer','Jeu','Ven','Sam','Dim'];
  return fr[i % 7];
}

function renderCatalog() {
  const el = document.getElementById('catalog');
  if (!state.products.length) {
    el.innerHTML = '<p>Aucun produit trouvé. Essayez un autre filtre.</p>';
    return;
  }
  el.innerHTML = state.products.map(p => {
    const badge = `<span class="badge">${p.city} · ${p.producer_name}</span>`;
    return `<article class="card">
      ${badge}
      <h3>${escapeHtml(p.name)}</h3>
      <small>${escapeHtml(p.category)} — ${escapeHtml(p.unit)}</small>
      <p>${escapeHtml(p.description || '')}</p>
      <div class="price">${euro(p.price)}</div>
      <button onclick="addToCart(${p.id})">Ajouter</button>
    </article>`;
  }).join('');
}

function addToCart(id) {
  const p = state.products.find(x => x.id === id);
  if (!p) return;
  state.cart[id] = state.cart[id] || { qty: 0, product: p };
  state.cart[id].qty += 1;
  saveCart();
  renderCart();
}

function changeQty(id, qty) {
  if (!state.cart[id]) return;
  state.cart[id].qty = Math.max(0, qty);
  if (state.cart[id].qty === 0) delete state.cart[id];
  saveCart();
  renderCart();
}

function renderCart() {
  const el = document.getElementById('cartItems');
  const entries = Object.values(state.cart);
  if (!entries.length) { el.innerHTML = '<p>Votre panier est vide.</p>'; updateTotal(); return; }
  el.innerHTML = entries.map(({qty, product}) => {
    return `<div class="cart-item">
      <div>
        <div><strong>${escapeHtml(product.name)}</strong></div>
        <small>${escapeHtml(product.unit)} · ${euro(product.price)}</small>
      </div>
      <div>
        <input type="number" min="0" step="1" value="${qty}" oninput="changeQty(${product.id}, parseFloat(this.value)||0)">
      </div>
    </div>`;
  }).join('');
  updateTotal();
}

function updateTotal() {
  const total = Object.values(state.cart).reduce((s, {qty, product}) => s + qty * product.price, 0);
  document.getElementById('total').textContent = euro(total);
}

function saveCart() { localStorage.setItem('occiamap_cart', JSON.stringify(state.cart)); }
function loadCart() {
  try { state.cart = JSON.parse(localStorage.getItem('occiamap_cart') || '{}'); }
  catch { state.cart = {}; }
  renderCart();
}

async function submitOrder() {
  const entries = Object.values(state.cart);
  if (!entries.length) { alert('Votre panier est vide.'); return; }
  const pickup_point_id = parseInt(document.getElementById('pickup').value);
  const pickup_date = document.getElementById('pickupDate').value;
  const customer_name = document.getElementById('custName').value.trim();
  const customer_email = document.getElementById('custEmail').value.trim();
  if (!pickup_point_id || !pickup_date || !customer_name || !customer_email) {
    alert('Merci de compléter vos informations et le point de retrait.');
    return;
  }
  const items = entries.map(({qty, product}) => ({ product_id: product.id, quantity: qty }));
  try {
    const res = await fetch(API('/orders'), {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify({ customer_name, customer_email, pickup_point_id, pickup_date, items })
    });
    if (!res.ok) {
      const j = await res.json().catch(()=>({detail:'Erreur réseau'}));
      throw new Error(j.detail || 'Erreur');
    }
    const order = await res.json();
    localStorage.removeItem('occiamap_cart');
    state.cart = {};
    renderCart();
    alert('Commande créée ! Numéro: ' + order.id + '\nMontant: ' + euro(order.total));
  } catch (e) {
    alert('Échec de commande : ' + e.message);
  }
}

function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#039;'}[m]));
}

window.addEventListener('DOMContentLoaded', init);
