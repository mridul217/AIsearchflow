import './style.css?inline' // Vite to inject styles inline

class SearchFlowWidget {
    private shadow: ShadowRoot;
    private isOpen = false;
    private container: HTMLElement | null = null;
    private messagesContainer: HTMLElement | null = null;
    private input: HTMLInputElement | null = null;

    constructor() {
        // Create Host
        const host = document.createElement('div');
        host.id = 'searchflow-widget-host';
        document.body.appendChild(host);

        // Create Shadow DOM
        this.shadow = host.attachShadow({ mode: 'open' });

        // Initialize
        this.init();
    }

    private init() {
        // Inject Styles (Vite handles css?inline)
        // Note: In manual vite setup, we might need to physically fetch styles or use style loader.
        // For simplicity, we assume vite injects it or we add a style tag.
        // If import doesn't work as expected in raw TS without plugins, we'd add <style>.

        // Render
        this.shadow.innerHTML = `
            <style>
               @import url('https://rsms.me/inter/inter.css');
               /* We will inject CSS here or via import */
            </style>
            <button class="sf-widget-launcher" aria-label="Open Search">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path>
                </svg>
            </button>
            <div class="sf-widget-container">
                <div class="sf-header">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <circle cx="12" cy="12" r="10"></circle>
                        <path d="M12 16v-4M12 8h.01"></path>
                    </svg>
                    <span>AI Search Assistant</span>
                </div>
                <div class="sf-messages">
                    <div class="sf-message bot">
                         Hello! How can I help you regarding our documentation?
                    </div>
                </div>
                <div class="sf-input-area">
                    <input type="text" class="sf-input" placeholder="Ask a question..." />
                </div>
            </div>
        `;

        // Load Styles manually if inline import fails in this setup (fallback)
        const styleSheet = document.createElement('style');
        // We will need the actual CSS content here if not using vite's ?inline magic properly in code
        // For the sake of this file, we trust Vite's ?inline or we can paste text.
        // Let's assume vite handles it. 
        // EDIT: For `import style from './style.css?inline'`, `style` is a string.

        // Re-injecting style correctly:
        import('./style.css?inline').then((module) => {
            styleSheet.textContent = module.default;
            this.shadow.appendChild(styleSheet);
        });

        // Elements
        this.container = this.shadow.querySelector('.sf-widget-container');
        this.messagesContainer = this.shadow.querySelector('.sf-messages');
        this.input = this.shadow.querySelector('.sf-input');
        const launcher = this.shadow.querySelector('.sf-widget-launcher');

        // Listeners
        launcher?.addEventListener('click', () => this.toggle());
        this.input?.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.handleSubmit();
        });
    }

    private toggle() {
        this.isOpen = !this.isOpen;
        this.container?.classList.toggle('open', this.isOpen);
        if (this.isOpen) this.input?.focus();
    }

    private async handleSubmit() {
        if (!this.input || !this.input.value.trim()) return;

        const query = this.input.value.trim();
        this.input.value = '';

        // Add User Message
        this.addMessage(query, 'user');

        // Loading State
        const loadingId = this.addMessage('Thinking...', 'bot', true);

        try {
            const response = await fetch('http://localhost:8000/api/v1/search', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query })
            });

            const data = await response.json();

            // Remove Loading
            this.removeMessage(loadingId);

            // Add Bot Response
            this.addMessage(data.answer, 'bot', false, data.sources);

        } catch (e) {
            this.removeMessage(loadingId);
            this.addMessage("Sorry, something went wrong.", 'bot');
        }
    }

    private addMessage(text: string, type: 'user' | 'bot', isLoading = false, sources: any[] = []) {
        if (!this.messagesContainer) return;

        const div = document.createElement('div');
        div.className = `sf-message ${type}`;
        div.id = `msg-${Date.now()}`;

        if (isLoading) {
            div.innerHTML = `<span class="typing-dot" style="animation-delay:0s"></span><span class="typing-dot" style="animation-delay:0.2s"></span><span class="typing-dot" style="animation-delay:0.4s"></span>`;
        } else {
            // Basic Markdown render (very simple)
            let html = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
            div.innerHTML = html;

            if (sources && sources.length > 0) {
                const sourcesDiv = document.createElement('div');
                sourcesDiv.className = 'sources-list';
                sourcesDiv.innerHTML = '<strong>Sources:</strong>';
                sources.forEach(s => {
                    const a = document.createElement('a');
                    a.className = 'source-item';
                    a.href = s.url;
                    a.target = '_blank';
                    a.innerText = `${s.title}`;
                    sourcesDiv.appendChild(a);
                });
                div.appendChild(sourcesDiv);
            }
        }

        this.messagesContainer.appendChild(div);
        this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
        return div.id;
    }

    private removeMessage(id?: string) {
        if (!id) return;
        const el = this.shadow.getElementById(id);
        el?.remove();
    }
}

// Auto-init
new SearchFlowWidget();
