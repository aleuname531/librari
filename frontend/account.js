const API_ROOT = "/api/";

function token() {
  return localStorage.getItem("librari_access");
}

function authHeaders() {
  return { "Content-Type": "application/json", Authorization: `Bearer ${token()}` };
}

function escapeHtml(value) {
  return String(value).replace(/[&<>'"]/g, (character) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;"
  })[character]);
}

async function refreshAccessToken() {
  const refresh = localStorage.getItem("librari_refresh");
  if (!refresh) return false;
  const response = await fetch(`${API_ROOT}auth/token/refresh/`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ refresh }),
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
  return fetch(url, { ...requestOptions, headers: { ...authHeaders(), ...(options.headers || {}) } });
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

function clearSession() {
  localStorage.clear();
  window.location.href = "./";
}

function bookCard(book, progress = null, libraryId = null) {
  const percent = progress ? Number(progress.progress_percent) : 0;
  return `<article class="book-card"><div class="book-cover"><span class="book-cover-title">${escapeHtml(book.title)}</span></div><div class="book-info"><h2 class="book-title">${escapeHtml(book.title)}</h2><p class="book-author">${escapeHtml(book.author?.name || "Autor i panjohur")}</p>${progress ? `<div class="progress-meta"><span>${percent}% e përfunduar</span><span>Faqja/sekonda ${progress.position}</span></div><div class="progress-bar" role="progressbar" aria-valuenow="${percent}" aria-valuemin="0" aria-valuemax="100"><span style="width:${percent}%"></span></div>` : ""}${libraryId ? `<label class="progress-editor">Progresi <input class="progress-input" data-book-id="${book.id}" type="range" min="0" max="100" step="1" value="${percent}" /><button class="progress-save" data-book-id="${book.id}" type="button">Ruaj progresin</button></label><button class="remove-book" data-library-id="${libraryId}" type="button">Hiq nga biblioteka</button>` : ""}</div></article>`;
}

function favoriteCard(item) {
  return `<article class="book-card"><div class="book-cover"><span class="book-cover-title">${escapeHtml(item.book_detail.title)}</span></div><div class="book-info"><h2 class="book-title">${escapeHtml(item.book_detail.title)}</h2><p class="book-author">${escapeHtml(item.book_detail.author?.name || "Autor i panjohur")}</p><button class="remove-favorite" data-favorite-id="${item.id}" type="button">Hiq nga të preferuarat</button></div></article>`;
}

async function saveProgress(event) {
  const bookId = event.currentTarget.dataset.bookId;
  const input = document.querySelector(`.progress-input[data-book-id="${bookId}"]`);
  const response = await authenticatedFetch(`${API_ROOT}progress/`, { method: "POST", body: JSON.stringify({ book: bookId, progress_percent: input.value, position: 0 }) });
  event.currentTarget.textContent = response.ok ? "U ruajt" : "Provo përsëri";
  if (response.ok) await loadPage();
}

async function removeBook(event) {
  if (!window.confirm("Ta heqim këtë libër nga biblioteka?")) return;
  const button = event.currentTarget;
  const response = await authenticatedFetch(`${API_ROOT}my-library/${button.dataset.libraryId}/`, { method: "DELETE" });
  if (response.ok) await loadPage();
}

async function removeFavorite(event) {
  const button = event.currentTarget;
  const response = await authenticatedFetch(`${API_ROOT}favorites/${button.dataset.favoriteId}/`, { method: "DELETE" });
  if (response.ok) await loadPage();
}

async function loadPage() {
  const page = document.body.dataset.page;
  const status = document.querySelector(`#${page}-status`);
  const grid = document.querySelector(`#${page}-grid`);
  if (!token()) {
    status.textContent = "Hyr për të parë këtë hapësirë personale.";
    grid.innerHTML = "";
    return;
  }
  const endpoint = page === "library" ? "my-library" : page === "reading" ? "progress" : "favorites";
  const items = await loadAllPages(`${API_ROOT}${endpoint}/`);
  if (items === null) return clearSession();
  if (page === "library") {
    const progressItems = await loadAllPages(`${API_ROOT}progress/`) || [];
    const progressByBook = new Map(progressItems.map((item) => [String(item.book), item]));
    status.textContent = items.length ? `${items.length} libra të ruajtur.` : "Biblioteka jote është bosh.";
    grid.innerHTML = items.map((item) => bookCard(item.book_detail, progressByBook.get(String(item.book)), item.id)).join("");
  } else if (page === "reading") {
    const unfinished = items.filter((item) => Number(item.progress_percent) < 100);
    status.textContent = unfinished.length ? `${unfinished.length} libra në vazhdim.` : "Nuk ke libra të lënë përgjysmë.";
    grid.innerHTML = unfinished.map((item) => bookCard(item.book_detail, item)).join("");
  } else {
    status.textContent = items.length ? `${items.length} ${items.length === 1 ? "i preferuari" : "të preferuara"}.` : "Nuk ke ende libra të preferuar.";
    grid.innerHTML = items.map((item) => favoriteCard(item)).join("");
  }
  document.querySelectorAll(".progress-save").forEach((button) => button.addEventListener("click", saveProgress));
  document.querySelectorAll(".remove-book").forEach((button) => button.addEventListener("click", removeBook));
  document.querySelectorAll(".remove-favorite").forEach((button) => button.addEventListener("click", removeFavorite));
}

document.querySelector("#profile-button").addEventListener("click", async () => {
  if (!token()) return window.location.href = "./";
  const refresh = localStorage.getItem("librari_refresh");
  if (refresh) await authenticatedFetch(`${API_ROOT}auth/logout/`, { method: "POST", body: JSON.stringify({ refresh }) });
  clearSession();
});
document.querySelector("#profile-label").textContent = token() ? "Dil" : "Hyr";
loadPage();
