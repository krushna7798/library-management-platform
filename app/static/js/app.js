(() => {
  const ROLE_QUOTAS = { Student: 3, Faculty: 5 };

  const VIEW_META = {
    overview: {
      title: "Dashboard Overview",
      subtitle: "Real-time catalog inventory, member quotas, and circulation activity.",
    },
    books: {
      title: "Book Catalog",
      subtitle: "Search inventory, inspect copy availability, and add new titles.",
    },
    users: {
      title: "Library Members",
      subtitle: "Manage Student and Faculty accounts and enforce borrowing quotas.",
    },
    loans: {
      title: "Loans & Circulation",
      subtitle: "Track active checkouts, returned items, and circulation history.",
    },
  };

  const state = {
    activeView: "overview",
    bookQuery: "",
    loanFilter: "",
    books: [],
    users: [],
    loans: [],
    stats: null,
  };

  function escapeHtml(value) {
    return String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function formatTimestamp(iso) {
    if (!iso) return "—";
    const date = new Date(iso);
    if (Number.isNaN(date.getTime())) return iso;
    return date.toLocaleString(undefined, {
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  }

  function showToast(message, type = "info") {
    const container = document.getElementById("toast-container");
    const toast = document.createElement("div");
    toast.className = `toast ${type}`;
    toast.textContent = message;
    container.appendChild(toast);
    setTimeout(() => {
      toast.style.opacity = "0";
      toast.style.transition = "opacity 0.2s ease";
      setTimeout(() => toast.remove(), 220);
    }, 3400);
  }

  async function apiRequest(url, options = {}) {
    const res = await fetch(url, {
      headers: { "Content-Type": "application/json", ...(options.headers || {}) },
      ...options,
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(data.error || `Request failed (${res.status})`);
    }
    return data;
  }

  function switchView(viewName) {
    if (!VIEW_META[viewName]) return;
    state.activeView = viewName;

    document.querySelectorAll(".nav-item").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.view === viewName);
    });
    document.querySelectorAll(".view").forEach((section) => {
      section.classList.toggle("active", section.id === `view-${viewName}`);
    });

    document.getElementById("page-title").textContent = VIEW_META[viewName].title;
    document.getElementById("page-subtitle").textContent = VIEW_META[viewName].subtitle;
  }

  function openModal(modalId, prefill = {}) {
    const backdrop = document.getElementById(modalId);
    if (!backdrop) return;
    backdrop.hidden = false;
    if (modalId === "modal-borrow") {
      populateSelects();
      if (prefill.bookId) {
        document.getElementById("borrow-book-select").value = prefill.bookId;
      }
      if (prefill.userId) {
        document.getElementById("borrow-user-select").value = prefill.userId;
      }
    }
    const firstInput = backdrop.querySelector("input, select");
    if (firstInput) firstInput.focus();
  }

  function closeModal(backdrop) {
    if (backdrop) backdrop.hidden = true;
  }

  function renderHealth(health, ok) {
    const dot = document.getElementById("health-dot");
    const label = document.getElementById("health-label");
    dot.classList.remove("up", "down");
    if (ok && health?.status === "UP") {
      dot.classList.add("up");
      label.textContent = "API Status: UP";
    } else {
      dot.classList.add("down");
      label.textContent = "API Offline";
    }
  }

  function renderStats() {
    if (!state.stats) return;
    const s = state.stats;
    document.getElementById("stat-total-books").textContent = s.total_books;
    document.getElementById("stat-total-copies").textContent = s.total_copies;
    document.getElementById("stat-available-copies").textContent = s.available_copies;
    document.getElementById("stat-checked-out").textContent = s.checked_out_copies;
    document.getElementById("stat-total-users").textContent = s.total_users;
    document.getElementById("stat-active-loans").textContent = s.active_loans;
    document.getElementById("stat-returned-loans").textContent = s.returned_loans;

    document.getElementById("nav-books-count").textContent = s.total_books;
    document.getElementById("nav-users-count").textContent = s.total_users;
    document.getElementById("nav-loans-count").textContent = s.active_loans;
  }

  function populateSelects() {
    const userSelects = [
      document.getElementById("quick-user-select"),
      document.getElementById("borrow-user-select"),
    ];
    const bookSelects = [
      document.getElementById("quick-book-select"),
      document.getElementById("borrow-book-select"),
    ];

    const userHtml = state.users.length
      ? state.users
          .map((u) => {
            const maxQ = ROLE_QUOTAS[u.role] || 3;
            return `<option value="${escapeHtml(u.user_id)}">${escapeHtml(u.name)} (${escapeHtml(u.user_id)} &bull; ${u.active_loans}/${maxQ})</option>`;
          })
          .join("")
      : `<option value="">No registered members</option>`;

    const bookHtml = state.books.length
      ? state.books
          .map((b) => {
            const disabled = b.available_copies <= 0 ? "disabled" : "";
            return `<option value="${escapeHtml(b.book_id)}" ${disabled}>${escapeHtml(b.title)} (${escapeHtml(b.book_id)} &bull; ${b.available_copies} avail.)</option>`;
          })
          .join("")
      : `<option value="">No books in catalog</option>`;

    userSelects.forEach((sel) => {
      if (!sel) return;
      const prev = sel.value;
      sel.innerHTML = userHtml;
      if (prev && [...sel.options].some((o) => o.value === prev)) sel.value = prev;
    });

    bookSelects.forEach((sel) => {
      if (!sel) return;
      const prev = sel.value;
      sel.innerHTML = bookHtml;
      if (prev && [...sel.options].some((o) => o.value === prev && !o.disabled)) {
        sel.value = prev;
      }
    });
  }

  function renderBooks() {
    const tbody = document.getElementById("books-table-body");
    const countPill = document.getElementById("books-result-count");
    countPill.textContent = `${state.books.length} ${state.books.length === 1 ? "book" : "books"}`;

    if (!state.books.length) {
      tbody.innerHTML = `<tr><td colspan="6" class="empty-cell">No books matched your search.</td></tr>`;
      return;
    }

    tbody.innerHTML = state.books
      .map((b) => {
        const pct = b.total_copies > 0 ? Math.round((b.available_copies / b.total_copies) * 100) : 0;
        let statusBadge = `<span class="badge badge-green">In Stock</span>`;
        let fillClass = "green";
        if (b.available_copies === 0) {
          statusBadge = `<span class="badge badge-red">Out of Stock</span>`;
          fillClass = "red";
        } else if (pct <= 40) {
          statusBadge = `<span class="badge badge-amber">Low Stock</span>`;
          fillClass = "amber";
        }

        const btnDisabled = b.available_copies <= 0 ? "disabled" : "";
        return `
          <tr>
            <td class="mono">${escapeHtml(b.book_id)}</td>
            <td>
              <div class="cell-title">${escapeHtml(b.title)}</div>
              <div class="cell-sub">${escapeHtml(b.author)}</div>
            </td>
            <td class="mono">${escapeHtml(b.isbn)}</td>
            <td>
              <div class="meter">
                <span class="meter-text">${b.available_copies} / ${b.total_copies} available</span>
                <div class="meter-track"><div class="meter-fill ${fillClass}" style="width: ${pct}%"></div></div>
              </div>
            </td>
            <td>${statusBadge}</td>
            <td class="text-right">
              <button type="button" class="btn btn-secondary btn-sm" data-checkout-book="${escapeHtml(b.book_id)}" ${btnDisabled}>Checkout</button>
            </td>
          </tr>
        `;
      })
      .join("");
  }

  function renderUsers() {
    const tbody = document.getElementById("users-table-body");
    if (!state.users.length) {
      tbody.innerHTML = `<tr><td colspan="6" class="empty-cell">No members registered yet.</td></tr>`;
      return;
    }

    tbody.innerHTML = state.users
      .map((u) => {
        const maxQ = ROLE_QUOTAS[u.role] || 3;
        const pct = Math.min(100, Math.round((u.active_loans / maxQ) * 100));
        const fillClass = u.active_loans >= maxQ ? "red" : u.active_loans > 0 ? "amber" : "green";
        const roleBadge =
          u.role === "Faculty"
            ? `<span class="badge badge-indigo">Faculty</span>`
            : `<span class="badge badge-blue">Student</span>`;

        return `
          <tr>
            <td class="mono">${escapeHtml(u.user_id)}</td>
            <td class="cell-title">${escapeHtml(u.name)}</td>
            <td>${escapeHtml(u.email)}</td>
            <td>${roleBadge}</td>
            <td>
              <div class="meter">
                <span class="meter-text">${u.active_loans} / ${maxQ} active</span>
                <div class="meter-track"><div class="meter-fill ${fillClass}" style="width: ${pct}%"></div></div>
              </div>
            </td>
            <td class="text-right">
              <button type="button" class="btn btn-danger-outline" data-delete-user="${escapeHtml(u.user_id)}" data-user-name="${escapeHtml(u.name)}">Delete</button>
            </td>
          </tr>
        `;
      })
      .join("");
  }

  function renderLoans() {
    const overviewBody = document.getElementById("overview-loans-body");
    const loansBody = document.getElementById("loans-table-body");

    const recent = state.loans.slice(0, 5);
    overviewBody.innerHTML = recent.length
      ? recent
          .map((ln) => {
            const isActive = ln.status === "ACTIVE";
            const badge = isActive
              ? `<span class="badge badge-amber">Active</span>`
              : `<span class="badge badge-slate">Returned</span>`;
            const action = isActive
              ? `<button type="button" class="btn btn-success-outline" data-return-user="${escapeHtml(ln.user_id)}" data-return-book="${escapeHtml(ln.book_id)}">Return</button>`
              : `<span class="cell-sub">Completed</span>`;
            return `
              <tr>
                <td class="mono">${escapeHtml(ln.loan_id)}</td>
                <td>${escapeHtml(ln.user_name)}</td>
                <td class="cell-title">${escapeHtml(ln.book_title)}</td>
                <td>${badge}</td>
                <td class="text-right">${action}</td>
              </tr>
            `;
          })
          .join("")
      : `<tr><td colspan="5" class="empty-cell">No loans recorded yet. Use Quick Circulation to check out a book.</td></tr>`;

    loansBody.innerHTML = state.loans.length
      ? state.loans
          .map((ln) => {
            const isActive = ln.status === "ACTIVE";
            const badge = isActive
              ? `<span class="badge badge-amber">Active</span>`
              : `<span class="badge badge-green">Returned</span>`;
            const action = isActive
              ? `<button type="button" class="btn btn-success-outline" data-return-user="${escapeHtml(ln.user_id)}" data-return-book="${escapeHtml(ln.book_id)}">Return Book</button>`
              : `<span class="cell-sub">Completed</span>`;
            return `
              <tr>
                <td class="mono">${escapeHtml(ln.loan_id)}</td>
                <td>
                  <div class="cell-title">${escapeHtml(ln.user_name)}</div>
                  <div class="cell-sub mono">${escapeHtml(ln.user_id)}</div>
                </td>
                <td>
                  <div class="cell-title">${escapeHtml(ln.book_title)}</div>
                  <div class="cell-sub mono">${escapeHtml(ln.book_id)}</div>
                </td>
                <td>${escapeHtml(formatTimestamp(ln.borrowed_at))}</td>
                <td>${escapeHtml(formatTimestamp(ln.returned_at))}</td>
                <td>${badge}</td>
                <td class="text-right">${action}</td>
              </tr>
            `;
          })
          .join("")
      : `<tr><td colspan="7" class="empty-cell">No matching loans found.</td></tr>`;
  }

  async function loadHealth() {
    try {
      const health = await apiRequest("/api/health");
      renderHealth(health, true);
    } catch {
      renderHealth(null, false);
    }
  }

  async function loadBooks() {
    const query = state.bookQuery ? `?q=${encodeURIComponent(state.bookQuery)}` : "";
    const data = await apiRequest(`/api/books${query}`);
    state.books = data.books || [];
    renderBooks();
  }

  async function loadUsers() {
    const data = await apiRequest("/api/users");
    state.users = data.users || [];
    renderUsers();
  }

  async function loadLoans() {
    const query = state.loanFilter ? `?status=${encodeURIComponent(state.loanFilter)}` : "";
    const data = await apiRequest(`/api/loans${query}`);
    state.loans = data.loans || [];
    renderLoans();
  }

  async function loadStats() {
    state.stats = await apiRequest("/api/stats");
    renderStats();
  }

  async function refreshAll() {
    try {
      await Promise.all([loadHealth(), loadStats(), loadBooks(), loadUsers(), loadLoans()]);
      populateSelects();
    } catch (err) {
      showToast(`Failed to load library data: ${err.message}`, "error");
    }
  }

  async function handleBorrow(userId, bookId, onSuccess) {
    if (!userId || !bookId) {
      showToast("Please select both a member and an available book.", "error");
      return;
    }
    try {
      const res = await apiRequest("/api/borrow", {
        method: "POST",
        body: JSON.stringify({ user_id: userId, book_id: bookId }),
      });
      showToast(`${res.message} (${res.loan.loan_id})`, "success");
      if (onSuccess) onSuccess();
      await refreshAll();
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  async function handleReturn(userId, bookId) {
    try {
      const res = await apiRequest("/api/return", {
        method: "POST",
        body: JSON.stringify({ user_id: userId, book_id: bookId }),
      });
      showToast(`${res.message} (${res.loan.loan_id})`, "success");
      await refreshAll();
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  async function handleDeleteUser(userId, userName) {
    try {
      await apiRequest(`/api/users/${encodeURIComponent(userId)}`, { method: "DELETE" });
      showToast(`Removed member ${userName} (${userId}).`, "success");
      await refreshAll();
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  function bindEvents() {
    // Sidebar navigation
    document.querySelectorAll(".nav-item").forEach((btn) => {
      btn.addEventListener("click", () => switchView(btn.dataset.view));
    });
    document.querySelectorAll("[data-view-target]").forEach((btn) => {
      btn.addEventListener("click", () => switchView(btn.dataset.viewTarget));
    });

    // Refresh
    document.getElementById("btn-refresh").addEventListener("click", async () => {
      await refreshAll();
      showToast("Dashboard refreshed.", "success");
    });

    // Open/Close modals
    document.querySelectorAll("[data-open-modal]").forEach((btn) => {
      btn.addEventListener("click", () => openModal(btn.dataset.openModal));
    });
    document.querySelectorAll("[data-close-modal]").forEach((btn) => {
      btn.addEventListener("click", () => closeModal(btn.closest(".modal-backdrop")));
    });
    document.querySelectorAll(".modal-backdrop").forEach((backdrop) => {
      backdrop.addEventListener("click", (e) => {
        if (e.target === backdrop) closeModal(backdrop);
      });
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        document.querySelectorAll(".modal-backdrop:not([hidden])").forEach(closeModal);
      }
    });

    // Book search (debounced)
    let searchTimer = null;
    document.getElementById("book-search-input").addEventListener("input", (e) => {
      state.bookQuery = e.target.value;
      clearTimeout(searchTimer);
      searchTimer = setTimeout(() => {
        loadBooks().catch((err) => showToast(err.message, "error"));
      }, 180);
    });

    // Loan status filter pills
    document.querySelectorAll("[data-loan-filter]").forEach((pill) => {
      pill.addEventListener("click", () => {
        state.loanFilter = pill.dataset.loanFilter;
        document.querySelectorAll("[data-loan-filter]").forEach((p) => {
          p.classList.toggle("active", p === pill);
        });
        loadLoans().catch((err) => showToast(err.message, "error"));
      });
    });

    // Add book form
    document.getElementById("add-book-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const form = e.target;
      const payload = {
        book_id: form.book_id.value.trim(),
        title: form.title.value.trim(),
        author: form.author.value.trim(),
        isbn: form.isbn.value.trim(),
        total_copies: Number(form.total_copies.value),
      };
      try {
        const res = await apiRequest("/api/books", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        showToast(`${res.message}: ${res.book.title}`, "success");
        form.reset();
        form.total_copies.value = 3;
        closeModal(document.getElementById("modal-add-book"));
        await refreshAll();
      } catch (err) {
        showToast(err.message, "error");
      }
    });

    // Add user form
    document.getElementById("add-user-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const form = e.target;
      const payload = {
        user_id: form.user_id.value.trim(),
        name: form.name.value.trim(),
        email: form.email.value.trim(),
        role: form.role.value,
      };
      try {
        const res = await apiRequest("/api/users", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        showToast(`${res.message}: ${res.user.name}`, "success");
        form.reset();
        closeModal(document.getElementById("modal-add-user"));
        await refreshAll();
      } catch (err) {
        showToast(err.message, "error");
      }
    });

    // Quick borrow form
    document.getElementById("quick-borrow-form").addEventListener("submit", (e) => {
      e.preventDefault();
      handleBorrow(
        document.getElementById("quick-user-select").value,
        document.getElementById("quick-book-select").value
      );
    });

    // Modal borrow form
    document.getElementById("borrow-form").addEventListener("submit", (e) => {
      e.preventDefault();
      handleBorrow(
        document.getElementById("borrow-user-select").value,
        document.getElementById("borrow-book-select").value,
        () => closeModal(document.getElementById("modal-borrow"))
      );
    });

    // Delegated table actions
    document.body.addEventListener("click", (e) => {
      const checkoutBtn = e.target.closest("[data-checkout-book]");
      if (checkoutBtn) {
        openModal("modal-borrow", { bookId: checkoutBtn.dataset.checkoutBook });
        return;
      }

      const returnBtn = e.target.closest("[data-return-user]");
      if (returnBtn) {
        handleReturn(returnBtn.dataset.returnUser, returnBtn.dataset.returnBook);
        return;
      }

      const deleteBtn = e.target.closest("[data-delete-user]");
      if (deleteBtn) {
        handleDeleteUser(deleteBtn.dataset.deleteUser, deleteBtn.dataset.userName);
      }
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    bindEvents();
    refreshAll();
  });
})();
