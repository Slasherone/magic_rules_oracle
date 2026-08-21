/* ═══════════════════════════════════════════════════
   MTG Rules Oracle — Safe Markdown Renderer
   Subset: **bold**, *italic*, `code`, lists,
   headings, blockquotes, horizontal rules.
   All HTML is escaped BEFORE conversion — XSS-safe.
   ═══════════════════════════════════════════════════ */

const MD = {

    esc(str) {
        const d = document.createElement('div');
        d.textContent = str;
        return d.innerHTML;
    },

    render(text) {
        if (text == null || text === '') return '';
        const lines = this.esc(String(text)).replace(/\r\n?/g, '\n').split('\n');
        return this._blocks(lines);
    },

    /* ── Inline transforms (input already escaped) ── */

    _inline(text) {
        const codes = [];
        text = text.replace(/`([^`\n]+)`/g, (_, code) => {
            codes.push(code);
            return `\u0000${codes.length - 1}\u0000`;
        });
        text = text.replace(/\*\*([^*\n]+)\*\*/g, '<strong>$1</strong>');
        text = text.replace(/(^|[\s(])\*([^*\n]+)\*(?=[\s).,;:!?]|$)/g, '$1<em>$2</em>');
        text = text.replace(/(^|[\s(])_([^_\n]+)_(?=[\s).,;:!?]|$)/g, '$1<em>$2</em>');
        text = text.replace(/\u0000(\d+)\u0000/g, (_, i) => `<code>${codes[+i]}</code>`);
        return text;
    },

    /* ── Block transforms ── */

    _blocks(lines) {
        const out = [];
        let list = null;
        let para = [];
        let quote = [];

        const flushPara = () => {
            if (para.length) {
                out.push(`<p>${this._inline(para.join('<br>'))}</p>`);
                para = [];
            }
        };

        const closeList = () => {
            if (list) {
                out.push(`</${list}>`);
                list = null;
            }
        };

        const flushQuote = () => {
            if (quote.length) {
                const items = quote.map(t => `<p>${this._inline(t)}</p>`).join('');
                out.push(`<blockquote>${items}</blockquote>`);
                quote = [];
            }
        };

        const flushAll = () => {
            flushPara();
            flushQuote();
            closeList();
        };

        for (const raw of lines) {
            const trimmed = raw.trim();

            if (!trimmed) {
                flushAll();
                continue;
            }

            let m;

            if (/^(-{3,}|\*{3,}|_{3,})$/.test(trimmed)) {
                flushAll();
                out.push('<hr>');
                continue;
            }

            m = trimmed.match(/^(#{1,6})\s+(.+)$/);
            if (m) {
                flushAll();
                const level = Math.min(m[1].length + 2, 6);
                out.push(`<h${level}>${this._inline(m[2])}</h${level}>`);
                continue;
            }

            m = trimmed.match(/^[-*+]\s+(.+)$/);
            if (m) {
                flushPara();
                flushQuote();
                if (list !== 'ul') {
                    closeList();
                    out.push('<ul>');
                    list = 'ul';
                }
                out.push(`<li>${this._inline(m[1])}</li>`);
                continue;
            }

            m = trimmed.match(/^\d+[.)]\s+(.+)$/);
            if (m) {
                flushPara();
                flushQuote();
                if (list !== 'ol') {
                    closeList();
                    out.push('<ol>');
                    list = 'ol';
                }
                out.push(`<li>${this._inline(m[1])}</li>`);
                continue;
            }

            m = trimmed.match(/^(?:&gt;|>)\s?(.*)$/);
            if (m) {
                flushPara();
                closeList();
                quote.push(m[1] || '\u00a0');
                continue;
            }

            flushQuote();
            closeList();
            para.push(trimmed);
        }

        flushAll();
        return out.join('');
    },
};
