const API_URL = "http://127.0.0.1:8000/api/books/";
const API_ROOT = "http://127.0.0.1:8000/api/";
const form = document.querySelector("#filter-form");
const grid = document.querySelector("#book-grid");
const status = document.querySelector("#catalog-status");
const resultCount = document.querySelector("#result-count");
let requestId = 0;
let nextPage = null;
let registerMode = false;
let books = [];
let favoriteByBook = new Map();

function renderBooks(books) {
  if (!books.length) {
    grid.innerHTML = `
      <div class="empty-state">
        <h3>Katalogu po pret historitë e para.</h3>
        <p>Nuk u gjetën libra me këto filtra.</p>
      </div>`;
    return;
  }

  grid.innerHTML = books.map((book, index) => {
    const categories = (book.categories || []).map((category) => category.name).join(" · ");
    const coverClass = `cover-${book.slug || "default"}`;
    const cover = book.cover
      ? `<img src="${escapeHtml(book.cover)}" alt="Kapaku i librit ${escapeHtml(book.title)}" />`
      : `<div class="illustrated-cover ${coverClass}"><span class="cover-shape shape-one"></span><span class="cover-shape shape-two"></span><span class="cover-symbol">${coverSymbol(book.slug)}</span><span class="book-cover-title">${escapeHtml(book.title)}</span></div>`;
    return `
      <article class="book-card" style="animation-delay: ${index * 60}ms">
        <div class="book-cover">${cover}</div>
        <div class="book-info">
          <h3 class="book-title">${escapeHtml(book.title)}</h3>
          <p class="book-author">${escapeHtml(book.author?.name || "Autor i panjohur")}</p>
          <div class="book-meta"><span>${escapeHtml(book.format)}</span>${categories ? `<span>· ${escapeHtml(categories)}</span>` : ""}</div>
          <div class="book-actions"><button class="save-button" data-book-id="${book.id}" type="button">+ Ruaj</button><button class="favorite-button ${favoriteByBook.has(String(book.id)) ? "is-favorite" : ""}" data-book-id="${book.id}" type="button" aria-label="${favoriteByBook.has(String(book.id)) ? "Hiq nga të preferuarat" : "Shto te të preferuarat"}" aria-pressed="${favoriteByBook.has(String(book.id))}">&#9829;</button></div>
        </div>
      </article>`;
  }).join("");
}

function coverSymbol(slug) {
  return ({
    "princi-i-vogel": "✦",
    "zakone-atomike": "◒",
    "dhoma-e-zotit": "◌",
    kozmos: "✧",
  })[slug] || "✦";
}

function escapeHtml(value) {
  return String(value).replace(/[&<>'"]/g, (character) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;"
  })[character]);
}

async function loadBooks(url = null, append = false) {
  const currentRequest = ++requestId;
  const params = new URLSearchParams();
  const search = document.querySelector("#search").value.trim();
  const format = document.querySelector("#format").value;
  const featured = document.querySelector("#featured").checked;
  const category = document.querySelector("#category").value;
  const language = document.querySelector("#language").value;
  if (search) params.set("search", search);
  if (format) params.set("format", format);
  if (featured) params.set("featured", "true");
  if (category) params.set("category", category);
  if (language) params.set("language", language);

  status.textContent = "Duke kërkuar në katalog...";
  try {
    const response = await fetch(url || `${API_URL}?${params}`);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();
    if (currentRequest !== requestId) return;
    await loadFavorites();
    resultCount.textContent = `${data.count} ${data.count === 1 ? "libër" : "libra"}`;
    status.textContent = "";
    books = append ? [...books, ...(data.results || [])] : (data.results || []);
    nextPage = data.next;
    document.querySelector("#load-more").hidden = !nextPage;
    renderBooks(books);
    grid.querySelectorAll(".save-button").forEach((button) => button.addEventListener("click", saveBook));
    grid.querySelectorAll(".favorite-button").forEach((button) => button.addEventListener("click", toggleFavorite));
  } catch (error) {
    if (currentRequest !== requestId) return;
    resultCount.textContent = "Pa lidhje";
    status.textContent = "API nuk është e arritshme. Kontrollo që Django të jetë ndezur në portin 8000.";
    grid.innerHTML = "";
  }
}

async function loadFavorites() {
  favoriteByBook = new Map();
  if (!token()) return;
  const items = await loadAllPages(`${API_ROOT}favorites/`);
  if (items) items.forEach((item) => favoriteByBook.set(String(item.book), item));
}

async function toggleFavorite(event) {
  if (!token()) return openAuth();
  const button = event.currentTarget;
  const bookId = String(button.dataset.bookId);
  const favorite = favoriteByBook.get(bookId);
  button.disabled = true;
  const response = favorite
    ? await authenticatedFetch(`${API_ROOT}favorites/${favorite.id}/`, { method: "DELETE" })
    : await authenticatedFetch(`${API_ROOT}favorites/`, { method: "POST", body: JSON.stringify({ book: bookId }) });
  if (response.ok) {
    if (favorite) favoriteByBook.delete(bookId);
    else favoriteByBook.set(bookId, await response.json());
    button.classList.toggle("is-favorite", !favorite);
    button.setAttribute("aria-pressed", String(!favorite));
    button.setAttribute("aria-label", !favorite ? "Hiq nga të preferuarat" : "Shto te të preferuarat");
  }
  button.disabled = false;
}

async function loadCategories() {
  const response = await fetch(`${API_ROOT}categories/`);
  if (!response.ok) return;
  const data = await response.json();
  document.querySelector("#category").innerHTML += (data.results || data).map((item) => `<option value="${escapeHtml(item.slug)}">${escapeHtml(item.name)}</option>`).join("");
}

function token() { return localStorage.getItem("librari_access"); }
function authHeaders() { return { "Content-Type": "application/json", Authorization: `Bearer ${token()}` }; }

async function refreshAccessToken() {
  const refresh = localStorage.getItem("librari_refresh");
  if (!refresh) return false;
  const response = await fetch(`${API_ROOT}auth/token/refresh/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh }),
  });
  if (!response.ok) return false;
  const data = await response.json();
  localStorage.setItem("librari_access", data.access);
  if (data.refresh) localStorage.setItem("librari_refresh", data.refresh);
  return true;
}

async function authenticatedFetch(url, options = {}) {
  const requestOptions = { ...options, headers: { ...authHeaders(), ...(options.headers || {}) } };
  let response = await fetch(url, requestOptions);
  if (response.status !== 401 || !(await refreshAccessToken())) return response;
  response = await fetch(url, { ...requestOptions, headers: { ...authHeaders(), ...(options.headers || {}) } });
  return response;
}

async function loadAllPages(url) {
  const items = [];
  let nextUrl = url;
  while (nextUrl) {
    const response = await authenticatedFetch(nextUrl);
    if (!response.ok) return null;
    const data = await response.json();
    items.push(...(data.results || data));
    nextUrl = data.next;
  }
  return items;
}

function renderBookSummary(item, progress = null, editable = false, removable = false) {
  const book = item.book_detail;
  const percent = progress ? Number(progress.progress_percent) : null;
  return `<article class="book-card">
    <div class="book-cover"><span class="book-cover-title">${escapeHtml(book.title)}</span></div>
    <div class="book-info">
      <h3 class="book-title">${escapeHtml(book.title)}</h3>
      <p class="book-author">${escapeHtml(book.author?.name || "Autor i panjohur")}</p>
      ${progress ? `<div class="progress-meta"><span>${percent}% e përfunduar</span><span>Faqja/sekonda ${progress.position}</span></div><div class="progress-bar" role="progressbar" aria-valuenow="${percent}" aria-valuemin="0" aria-valuemax="100"><span style="width:${percent}%"></span></div>` : ""}
      ${editable ? `<label class="progress-editor">Progresi <input class="progress-input" data-book-id="${item.book_detail.id}" type="range" min="0" max="100" step="1" value="${percent || 0}" /><button class="progress-save" data-book-id="${item.book_detail.id}" type="button">Ruaj progresin</button></label>` : ""}
      ${removable ? `<button class="remove-book" data-library-id="${item.id}" type="button">Hiq nga biblioteka</button>` : ""}
    </div>
  </article>`;
}

async function saveBook(event) {
  if (!token()) return openAuth();
  const button = event.currentTarget;
  button.disabled = true;
  button.textContent = "Duke ruajtur...";
  const response = await authenticatedFetch(`${API_ROOT}my-library/`, { method: "POST", body: JSON.stringify({ book: button.dataset.bookId }) });
  if (response.ok) {
    button.textContent = "✓ Ruajtur";
    window.location.href = "./library.html";
  } else {
    button.disabled = false;
    button.textContent = response.status === 400 ? "Tashmë i ruajtur" : "Nuk u ruajt";
  }
}

async function saveProgress(event) {
  const bookId = event.currentTarget.dataset.bookId;
  const input = document.querySelector(`.progress-input[data-book-id="${bookId}"]`);
  const response = await authenticatedFetch(`${API_ROOT}progress/`, {
    method: "POST",
    body: JSON.stringify({ book: bookId, progress_percent: input.value, position: 0 }),
  });
  if (response.ok) await loadReadingProgress();
  event.currentTarget.textContent = response.ok ? "U ruajt" : "Provo përsëri";
}

async function removeBook(event) {
  const button = event.currentTarget;
  if (!window.confirm("Ta heqim këtë libër nga biblioteka?")) return;
  button.disabled = true;
  const response = await authenticatedFetch(`${API_ROOT}my-library/${button.dataset.libraryId}/`, { method: "DELETE" });
  if (response.ok) await loadLibrary();
  button.disabled = false;
  button.textContent = response.ok ? "U hoq" : "Provo përsëri";
}

async function loadLibrary() {
  if (!token()) return;
  const items = await loadAllPages(`${API_ROOT}my-library/`);
  if (items === null) {
    localStorage.removeItem("librari_access");
    localStorage.removeItem("librari_refresh");
    updateProfile();
    return;
  }
  const progressItems = await loadAllPages(`${API_ROOT}progress/`) || [];
  const progressByBook = new Map(progressItems.map((item) => [String(item.book), item]));
  document.querySelector("#library-status").textContent = items.length ? `${items.length} ${items.length === 1 ? "libër i ruajtur" : "libra të ruajtur"}.` : "Biblioteka jote është bosh.";
  document.querySelector("#library-grid").innerHTML = items.map((item) => renderBookSummary(item, progressByBook.get(String(item.book_detail.id)), true, true)).join("");
  document.querySelectorAll(".progress-save").forEach((button) => button.addEventListener("click", saveProgress));
  document.querySelectorAll(".remove-book").forEach((button) => button.addEventListener("click", removeBook));
  await loadReadingProgress();
}

async function loadReadingProgress() {
  const grid = document.querySelector("#reading-grid");
  const readingStatus = document.querySelector("#reading-status");
  if (!token()) {
    grid.innerHTML = "";
    readingStatus.textContent = "Hyr për të parë librat e lënë përgjysmë.";
    return;
  }
  const items = await loadAllPages(`${API_ROOT}progress/`);
  if (items === null) return;
  const unfinished = items.filter((item) => Number(item.progress_percent) < 100);
  readingStatus.textContent = unfinished.length ? `${unfinished.length} ${unfinished.length === 1 ? "libër në vazhdim" : "libra në vazhdim"}.` : "Nuk ke libra të lënë përgjysmë.";
  grid.innerHTML = unfinished.map((item) => renderBookSummary(item, item)).join("");
}

function openAuth() { document.querySelector("#auth-dialog").showModal(); }
function updateAuthMode() {
  document.querySelectorAll(".register-only").forEach((element) => { element.hidden = !registerMode; });
  document.querySelector("#auth-title").textContent = registerMode ? "Krijo llogari" : "Hyr në Librari";
  document.querySelector("#auth-submit").textContent = registerMode ? "Regjistrohu" : "Hyr";
  document.querySelector("#auth-switch").innerHTML = registerMode ? "Ke llogari? <button type=\"button\" id=\"toggle-auth\">Hyr</button>" : "Nuk ke llogari? <button type=\"button\" id=\"toggle-auth\">Regjistrohu</button>";
  document.querySelector("#toggle-auth").addEventListener("click", () => { registerMode = !registerMode; updateAuthMode(); });
}

async function submitAuth(event) {
  event.preventDefault();
  const username = document.querySelector("#auth-username").value;
  const password = document.querySelector("#auth-password").value;
  const endpoint = registerMode ? "auth/register/" : "auth/token/";
  const body = registerMode ? { username, email: document.querySelector("#auth-email").value, password } : { username, password };
  const response = await fetch(`${API_ROOT}${endpoint}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const data = await response.json();
  if (!response.ok) return (document.querySelector("#auth-message").textContent = Object.values(data).flat().join(" "));
  if (registerMode) { registerMode = false; updateAuthMode(); return (document.querySelector("#auth-message").textContent = "Llogaria u krijua. Tani hyr me të dhënat e tua."); }
  localStorage.setItem("librari_access", data.access); localStorage.setItem("librari_refresh", data.refresh);
  document.querySelector("#auth-dialog").close(); updateProfile(); window.location.href = "./library.html";
}

async function logout() {
  const refresh = localStorage.getItem("librari_refresh");
  if (refresh && token()) await authenticatedFetch(`${API_ROOT}auth/logout/`, { method: "POST", body: JSON.stringify({ refresh }) });
  localStorage.clear();
  updateProfile();
}

function updateProfile() { document.querySelector("#profile-label").textContent = token() ? "Dil" : "Hyr"; }

let searchTimer;
form.addEventListener("submit", (event) => { event.preventDefault(); loadBooks(); });
document.querySelector("#search").addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(loadBooks, 280);
});
document.querySelector("#format").addEventListener("change", loadBooks);
document.querySelector("#featured").addEventListener("change", loadBooks);
document.querySelector("#category").addEventListener("change", loadBooks);
document.querySelector("#language").addEventListener("change", loadBooks);
document.querySelector("#load-more").addEventListener("click", () => loadBooks(nextPage, true));
document.querySelector("#profile-button").addEventListener("click", () => { if (token()) logout(); else openAuth(); });
document.querySelector("#close-auth").addEventListener("click", () => document.querySelector("#auth-dialog").close());
document.querySelector("#auth-form").addEventListener("submit", submitAuth);
document.querySelector("#toggle-auth").addEventListener("click", () => { registerMode = true; updateAuthMode(); });
loadCategories();
updateProfile();
loadBooks();
