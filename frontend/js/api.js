/* ═══════════════════════════════════════════════════
   MTG Rules Oracle — API Client
   ═══════════════════════════════════════════════════ */

const API = {
    TIMEOUT: 120_000,

    async _fetch(url, options = {}) {
        const controller = new AbortController();
        const timer = setTimeout(() => controller.abort(), options.timeout || this.TIMEOUT);

        try {
            const res = await fetch(url, { ...options, signal: controller.signal });
            if (!res.ok) {
                const text = await res.text().catch(() => '');
                throw new Error(`HTTP ${res.status}: ${text || res.statusText}`);
            }
            return await res.json();
        } finally {
            clearTimeout(timer);
        }
    },

    async health() {
        return this._fetch('/api/health', { timeout: 5000 });
    },

    async suggested() {
        return this._fetch('/api/suggested', { timeout: 5000 });
    },

    async ask(question) {
        return this._fetch('/api/ask', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question }),
        });
    },
};
