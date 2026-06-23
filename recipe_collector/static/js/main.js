// ── DARK MODE ─────────────────────────────────
const darkToggle = document.getElementById('darkToggle');
const savedTheme = localStorage.getItem('theme') || 'light';
document.documentElement.setAttribute('data-theme', savedTheme);
if (darkToggle) {
  darkToggle.querySelector('i').className = savedTheme === 'dark' ? 'fas fa-sun' : 'fas fa-moon';
  darkToggle.addEventListener('click', () => {
    const cur = document.documentElement.getAttribute('data-theme');
    const next = cur === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    localStorage.setItem('theme', next);
    darkToggle.querySelector('i').className = next === 'dark' ? 'fas fa-sun' : 'fas fa-moon';
  });
}

// ── SIDEBAR TOGGLE (mobile) ────────────────────
const menuToggle = document.getElementById('menuToggle');
const sidebar = document.getElementById('sidebar');
if (menuToggle && sidebar) {
  menuToggle.addEventListener('click', () => sidebar.classList.toggle('open'));
  document.addEventListener('click', e => {
    if (!sidebar.contains(e.target) && !menuToggle.contains(e.target)) {
      sidebar.classList.remove('open');
    }
  });
}

// ── TOAST ─────────────────────────────────────
function showToast(message, type = 'success') {
  const icons = { success: 'fa-circle-check', error: 'fa-circle-xmark', info: 'fa-circle-info' };
  const container = document.getElementById('toastContainer');
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerHTML = `<i class="fas ${icons[type]}"></i><span>${message}</span>`;
  container.appendChild(toast);
  setTimeout(() => { toast.style.opacity = '0'; toast.style.transform = 'translateX(30px)'; toast.style.transition = '0.3s'; setTimeout(() => toast.remove(), 300); }, 3000);
}

// ── BACK TO TOP ────────────────────────────────
const backToTop = document.getElementById('backToTop');
if (backToTop) {
  window.addEventListener('scroll', () => {
    backToTop.classList.toggle('show', window.scrollY > 300);
  });
  backToTop.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
}

// ── SEARCH SUGGESTIONS ─────────────────────────
const globalSearch = document.getElementById('globalSearch');
const searchSuggestions = document.getElementById('searchSuggestions');
let searchTimeout;
if (globalSearch && searchSuggestions) {
  globalSearch.addEventListener('input', e => {
    clearTimeout(searchTimeout);
    const q = e.target.value.trim();
    if (q.length < 2) { searchSuggestions.classList.remove('show'); return; }
    searchTimeout = setTimeout(async () => {
      try {
        const res = await fetch(`/api/search/suggestions?q=${encodeURIComponent(q)}`);
        const data = await res.json();
        if (data.length === 0) { searchSuggestions.classList.remove('show'); return; }
        searchSuggestions.innerHTML = data.map(r =>
          `<div class="suggestion-item" onclick="window.location='/recipes?q=${encodeURIComponent(r.title)}'">
            <i class="fas fa-utensils"></i>
            <span>${r.title}</span>
            <small style="color:var(--text-muted);margin-left:auto">${r.category} · ${r.cook_time}m</small>
          </div>`
        ).join('');
        searchSuggestions.classList.add('show');
      } catch {}
    }, 300);
  });

  globalSearch.addEventListener('keydown', e => {
    if (e.key === 'Enter') {
      searchSuggestions.classList.remove('show');
      window.location = `/recipes?q=${encodeURIComponent(globalSearch.value)}`;
    }
  });

  document.addEventListener('click', e => {
    if (!globalSearch.contains(e.target) && !searchSuggestions.contains(e.target)) {
      searchSuggestions.classList.remove('show');
    }
  });
}

// ── FAVORITE / SAVE TOGGLE ─────────────────────
document.querySelectorAll('.card-fav-btn').forEach(btn => {
  btn.addEventListener('click', async e => {
    e.preventDefault(); e.stopPropagation();
    const id = btn.dataset.id;
    try {
      const res = await fetch(`/api/favorite/${id}`, { method: 'POST' });
      const data = await res.json();
      btn.classList.toggle('active', data.action === 'added');
      showToast(data.action === 'added' ? 'Added to favorites!' : 'Removed from favorites', data.action === 'added' ? 'success' : 'info');
    } catch { showToast('Something went wrong', 'error'); }
  });
});

document.querySelectorAll('.card-save-btn').forEach(btn => {
  btn.addEventListener('click', async e => {
    e.preventDefault(); e.stopPropagation();
    const id = btn.dataset.id;
    try {
      const res = await fetch(`/api/save/${id}`, { method: 'POST' });
      const data = await res.json();
      btn.classList.toggle('active', data.action === 'added');
      showToast(data.action === 'added' ? 'Recipe saved!' : 'Removed from saved', data.action === 'added' ? 'success' : 'info');
    } catch { showToast('Something went wrong', 'error'); }
  });
});

// ── RANDOM RECIPE ──────────────────────────────
async function goRandom() {
  try {
    const res = await fetch('/api/random-recipe');
    const data = await res.json();
    if (data.id) window.location = `/recipe/${data.id}`;
  } catch {}
}

// ── QUICK SEARCH ───────────────────────────────
function quickSearch() {
  const cat = document.getElementById('qsCat')?.value || '';
  const cuis = document.getElementById('qsCuisine')?.value || '';
  const time = document.getElementById('qsTime')?.value || '';
  const params = new URLSearchParams();
  if (cat) params.set('category', cat);
  if (cuis) params.set('cuisine', cuis);
  if (time) params.set('cook_time', time);
  window.location = `/recipes?${params.toString()}`;
}

// ── PRINT RECIPE ───────────────────────────────
function printRecipe() { window.print(); }

// ── SHARE RECIPE ───────────────────────────────
async function shareRecipe(title) {
  if (navigator.share) {
    try { await navigator.share({ title, url: window.location.href }); return; } catch {}
  }
  navigator.clipboard.writeText(window.location.href);
  showToast('Link copied to clipboard!', 'info');
}

// ── GENERATE SHOPPING LIST FROM RECIPE ─────────
async function generateShoppingList(recipeId) {
  try {
    const res = await fetch(`/api/generate-shopping-list/${recipeId}`, { method: 'POST' });
    const data = await res.json();
    showToast(`Added ${data.added} ingredients to shopping list!`, 'success');
  } catch { showToast('Error generating list', 'error'); }
}

// ── SHOPPING LIST ──────────────────────────────
async function toggleShop(id, el) {
  try {
    await fetch(`/api/shopping/toggle/${id}`, { method: 'POST' });
    const item = el.closest('.shopping-item');
    item.classList.toggle('completed');
    el.classList.toggle('checked');
    el.innerHTML = el.classList.contains('checked') ? '<i class="fas fa-check"></i>' : '';
  } catch { showToast('Error updating item', 'error'); }
}

async function deleteShopItem(id, el) {
  try {
    await fetch(`/api/shopping/delete/${id}`, { method: 'DELETE' });
    el.closest('.shopping-item').remove();
    showToast('Item removed', 'info');
  } catch { showToast('Error deleting item', 'error'); }
}

async function addShopItem() {
  const input = document.getElementById('shopItemInput');
  const qtyInput = document.getElementById('shopQtyInput');
  const item = input?.value.trim();
  const qty = qtyInput?.value.trim();
  if (!item) { showToast('Please enter an item', 'error'); return; }
  try {
    const res = await fetch('/api/shopping/add', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ item, quantity: qty })
    });
    const data = await res.json();
    showToast('Item added!', 'success');
    const list = document.getElementById('shoppingListContainer');
    if (list) {
      const div = document.createElement('div');
      div.className = 'shopping-item';
      div.innerHTML = `
        <div class="shop-checkbox" onclick="toggleShop(${data.id}, this)"></div>
        <span class="item-name">${item}</span>
        <span class="item-qty">${qty}</span>
        <i class="fas fa-trash shop-delete" onclick="deleteShopItem(${data.id}, this)"></i>
      `;
      list.prepend(div);
    }
    input.value = ''; if (qtyInput) qtyInput.value = '';
  } catch { showToast('Error adding item', 'error'); }
}

// ── MEAL PLANNER ───────────────────────────────
let plannerModal = { day: '', mealType: '', weekStart: '' };

function openPlannerModal(day, mealType, weekStart) {
  plannerModal = { day, mealType, weekStart };
  const modal = document.getElementById('plannerModal');
  if (modal) {
    document.getElementById('modalTitle').textContent = `${mealType} – ${day}`;
    modal.classList.add('show');
  }
}

function closePlannerModal() {
  const modal = document.getElementById('plannerModal');
  if (modal) modal.classList.remove('show');
}

async function saveMealPlan() {
  const recipeId = document.getElementById('plannerRecipeSelect')?.value;
  try {
    await fetch('/api/meal-plan', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ...plannerModal, recipe_id: recipeId || null })
    });
    showToast('Meal plan updated!', 'success');
    closePlannerModal();
    setTimeout(() => location.reload(), 600);
  } catch { showToast('Error saving plan', 'error'); }
}

// ── DETAIL PAGE FAV/SAVE ───────────────────────
async function toggleDetailFav(id) {
  const btn = document.getElementById('detailFavBtn');
  try {
    const res = await fetch(`/api/favorite/${id}`, { method: 'POST' });
    const data = await res.json();
    btn.classList.toggle('active', data.action === 'added');
    btn.querySelector('span').textContent = data.action === 'added' ? 'Favorited' : 'Favorite';
    showToast(data.action === 'added' ? 'Added to favorites!' : 'Removed from favorites', data.action === 'added' ? 'success' : 'info');
  } catch { showToast('Error', 'error'); }
}

async function toggleDetailSave(id) {
  const btn = document.getElementById('detailSaveBtn');
  try {
    const res = await fetch(`/api/save/${id}`, { method: 'POST' });
    const data = await res.json();
    btn.classList.toggle('active', data.action === 'added');
    btn.querySelector('span').textContent = data.action === 'added' ? 'Saved' : 'Save';
    showToast(data.action === 'added' ? 'Recipe saved!' : 'Removed from saved', data.action === 'added' ? 'success' : 'info');
  } catch { showToast('Error', 'error'); }
}

// ── PAGE LOADER ────────────────────────────────
const loader = document.getElementById('pageLoader');
window.addEventListener('load', () => { if (loader) loader.style.display = 'none'; });
document.querySelectorAll('a[href]').forEach(a => {
  if (a.href.startsWith(window.location.origin) && !a.href.includes('#') && !a.dataset.noLoader) {
    a.addEventListener('click', () => { if (loader) loader.style.display = 'flex'; });
  }
});

// ── STAR RATING DISPLAY ────────────────────────
document.querySelectorAll('.star-display').forEach(el => {
  const rating = parseFloat(el.dataset.rating) || 0;
  const full = Math.floor(rating);
  const half = rating - full >= 0.5;
  let html = '';
  for (let i = 0; i < full; i++) html += '<i class="fas fa-star"></i>';
  if (half) html += '<i class="fas fa-star-half-stroke"></i>';
  const empty = 5 - full - (half ? 1 : 0);
  for (let i = 0; i < empty; i++) html += '<i class="far fa-star"></i>';
  el.innerHTML = html;
});
