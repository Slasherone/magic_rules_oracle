/* ═══════════════════════════════════════════════════
   MTG Rules Oracle — UI Renderer
   ═══════════════════════════════════════════════════ */

const UI = {
    el(id) {
        return document.getElementById(id);
    },

    esc(str) {
        const d = document.createElement('div');
        d.textContent = str;
        return d.innerHTML;
    },

    scrollToBottom() {
        const area = this.el('chatArea');
        requestAnimationFrame(() => {
            area.scrollTop = area.scrollHeight;
        });
    },

    /* ── Welcome ── */

    showWelcome(questions) {
        const grid = this.el('suggestedGrid');
        grid.innerHTML = '';
        questions.forEach((q, i) => {
            const btn = document.createElement('button');
            btn.className = 'suggested-card';
            btn.textContent = q;
            btn.style.animationDelay = `${0.1 + i * 0.05}s`;
            btn.addEventListener('click', () => App.ask(q));
            grid.appendChild(btn);
        });
        this.el('welcome').classList.remove('hidden');
    },

    hideWelcome() {
        this.el('welcome').classList.add('hidden');
    },

    /* ── Sidebar Questions ── */

    renderSidebarQuestions(questions) {
        const container = this.el('sidebarQuestions');
        container.innerHTML = '';
        questions.forEach(q => {
            const btn = document.createElement('button');
            btn.className = 'sidebar-question';
            btn.textContent = q;
            btn.addEventListener('click', () => {
                App.ask(q);
                App.closeSidebar();
            });
            container.appendChild(btn);
        });
    },

    /* ── Messages ── */

    addUserMessage(text) {
        const msg = document.createElement('div');
        msg.className = 'message message-user';
        msg.innerHTML = `
            <div class="message-role">Você</div>
            <div class="message-content">${this.esc(text)}</div>`;
        this.el('messages').appendChild(msg);
        this.scrollToBottom();
    },

    addAssistantMessage(answer, isRefusal, sources) {
        const msg = document.createElement('div');
        msg.className = 'message message-assistant';

        const badgeClass = isRefusal ? 'badge-boundary' : 'badge-grounded';
        const badgeLabel = isRefusal
            ? 'Informação não encontrada no documento'
            : 'Resposta baseada nas regras oficiais';

        let boundaryHtml = '';
        if (isRefusal) {
            boundaryHtml = `
                <div class="boundary-box">
                    <div class="boundary-box-header">
                        <span class="boundary-box-icon">&#9888;</span>
                        <h4>LIMITE DO CONHECIMENTO</h4>
                    </div>
                    <p>Informação não encontrada no documento de regras. Nenhuma informação não fundamentada foi gerada.</p>
                </div>`;
        }

        let sourcesHtml = '';
        if (sources && sources.length > 0 && !isRefusal) {
            const cards = sources.map((s, i) => `
                <div class="source-card">
                    <span class="source-num">${i + 1}</span>
                    <span class="source-rule">${this.esc(s.rule_ref || '—')}</span>
                    <span class="source-page">pag. ${s.page}</span>
                </div>`).join('');

            sourcesHtml = `
                <div class="sources-section">
                    <button class="sources-toggle" onclick="UI.toggleSources(this)">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M6 9l6 6 6-6"/></svg>
                        ${sources.length} fonte${sources.length > 1 ? 's' : ''} consultada${sources.length > 1 ? 's' : ''}
                    </button>
                    <div class="sources-list">${cards}</div>
                </div>`;
        }

        msg.innerHTML = `
            <div class="message-role">Oracle</div>
            <div class="message-content md-body">${MD.render(answer)}</div>
            ${boundaryHtml}
            <span class="badge ${badgeClass}">
                <span class="badge-dot"></span>
                ${badgeLabel}
            </span>
            ${sourcesHtml}`;

        this.el('messages').appendChild(msg);
        this.scrollToBottom();
    },

    addErrorMessage(text) {
        const msg = document.createElement('div');
        msg.className = 'message message-error';
        msg.innerHTML = `<div class="message-content">${this.esc(text)}</div>`;
        this.el('messages').appendChild(msg);
        this.scrollToBottom();
    },

    /* ── Loading ── */

    showLoading() {
        const el = document.createElement('div');
        el.className = 'loading-msg';
        el.id = 'loadingMsg';
        el.setAttribute('role', 'status');
        el.setAttribute('aria-live', 'polite');
        el.innerHTML = `
            <span class="loading-orb" aria-hidden="true">
                <span class="loading-orb-glyph">&#x1F52E;</span>
            </span>
            <span class="loading-text">Consultando as regras</span>
            <span class="loading-dots">
                <span></span><span></span><span></span>
            </span>`;
        this.el('messages').appendChild(el);
        this.scrollToBottom();
    },

    hideLoading() {
        const el = this.el('loadingMsg');
        if (el) el.remove();
    },

    /* ── Sources Toggle ── */

    toggleSources(btn) {
        const list = btn.nextElementSibling;
        const isOpen = list.classList.toggle('open');
        btn.classList.toggle('open', isOpen);
    },

    /* ── Input State ── */

    setInputEnabled(enabled) {
        this.el('questionInput').disabled = !enabled;
        this.el('sendBtn').disabled = !enabled;
    },

    clearInput() {
        this.el('questionInput').value = '';
    },

    focusInput() {
        this.el('questionInput').focus();
    },
};
