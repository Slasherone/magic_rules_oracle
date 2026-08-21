/* ═══════════════════════════════════════════════════
   MTG Rules Oracle — App Controller
   ═══════════════════════════════════════════════════ */

const App = {
    history: [],

    init() {
        this.el('sendBtn').addEventListener('click', () => this.submit());
        this.el('questionInput').addEventListener('keydown', e => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.submit();
            }
        });
        this.el('clearBtn').addEventListener('click', () => this.clearChat());
        this.el('sidebarToggle').addEventListener('click', () => this.toggleSidebar());
        this.el('sidebarBackdrop').addEventListener('click', () => this.closeSidebar());

        document.addEventListener('keydown', e => {
            if (e.key === 'Escape') this.closeSidebar();
        });

        this.load();
    },

    el(id) {
        return document.getElementById(id);
    },

    /* ── Initialization ── */

    async load() {
        try {
            const [health, suggested] = await Promise.all([
                API.health(),
                API.suggested(),
            ]);

            UI.renderSidebarQuestions(suggested.questions);

            if (health.vectorstore_ready) {
                UI.showWelcome(suggested.questions);
            } else {
                UI.hideWelcome();
                UI.addErrorMessage(
                    'Vector store não encontrado. Execute a ingestão do PDF primeiro.'
                );
            }
        } catch {
            UI.addErrorMessage('Não foi possível conectar ao backend. Verifique se o servidor está rodando.');
        }
    },

    /* ── Ask ── */

    async ask(question) {
        UI.hideWelcome();
        UI.addUserMessage(question);
        UI.setInputEnabled(false);
        UI.clearInput();
        UI.showLoading();

        try {
            const data = await API.ask(question);
            UI.hideLoading();
            UI.addAssistantMessage(data.answer, data.is_refusal, data.sources);
            this.history.push({ role: 'user', content: question });
            this.history.push({ role: 'assistant', content: data.answer });
        } catch (err) {
            UI.hideLoading();
            const msg = err.name === 'AbortError'
                ? 'A requisição demorou muito. Tente novamente.'
                : 'Erro ao processar pergunta. Tente novamente.';
            UI.addErrorMessage(msg);
        }

        UI.setInputEnabled(true);
        UI.focusInput();
    },

    /* ── Submit ── */

    submit() {
        const input = this.el('questionInput');
        const q = input.value.trim();
        if (!q) return;
        this.ask(q);
    },

    /* ── Clear Chat ── */

    clearChat() {
        this.history = [];
        this.el('messages').innerHTML = '';
        const suggested = this.el('sidebarQuestions');
        const questions = Array.from(suggested.children).map(b => b.textContent);
        if (questions.length) {
            UI.showWelcome(questions);
        }
    },

    /* ── Sidebar ── */

    toggleSidebar() {
        const sidebar = this.el('sidebar');
        const backdrop = this.el('sidebarBackdrop');
        const isOpen = sidebar.classList.toggle('open');
        backdrop.classList.toggle('visible', isOpen);
        document.body.style.overflow = isOpen ? 'hidden' : '';
    },

    closeSidebar() {
        this.el('sidebar').classList.remove('open');
        this.el('sidebarBackdrop').classList.remove('visible');
        document.body.style.overflow = '';
    },
};

document.addEventListener('DOMContentLoaded', () => App.init());
