import { useState } from 'react';
import './App.css';

const API_URL = 'http://localhost:8000/api/v1';

function App() {
  const [activeTab, setActiveTab] = useState<'ingest' | 'search'>('ingest');
  const [url, setUrl] = useState('');
  const [isIngesting, setIsIngesting] = useState(false);
  const [ingestStatus, setIngestStatus] = useState('');

  const [query, setQuery] = useState('');
  const [messages, setMessages] = useState<Array<{ role: 'user' | 'bot', text: string, sources?: any[] }>>([]);
  const [isSearching, setIsSearching] = useState(false);

  // Ingest Handler
  const handleIngest = async () => {
    if (!url) return;
    setIsIngesting(true);
    setIngestStatus('Starting ingestion...');
    try {
      const res = await fetch(`${API_URL}/ingest`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url, type: 'url' }) // Default type
      });
      const data = await res.json();
      setIngestStatus(data.message || 'Ingestion started in background.');
    } catch (e: any) {
      setIngestStatus('Error: ' + e.message);
    } finally {
      setIsIngesting(false);
    }
  };

  // Search Handler
  const handleSearch = async () => {
    if (!query) return;
    const userQ = query;
    setQuery('');
    setMessages(prev => [...prev, { role: 'user', text: userQ }]);

    setIsSearching(true);
    try {
      const res = await fetch(`${API_URL}/search`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: userQ })
      });
      const data = await res.json();
      setMessages(prev => [...prev, { role: 'bot', text: data.answer, sources: data.sources }]);
    } catch (e) {
      setMessages(prev => [...prev, { role: 'bot', text: 'Error searching.' }]);
    } finally {
      setIsSearching(false);
    }
  };

  return (
    <div className="container">
      <header>
        <h1>SearchFlow.ai Dashboard</h1>
        <div className="tabs">
          <div
            className={`tab ${activeTab === 'ingest' ? 'active' : ''}`}
            onClick={() => setActiveTab('ingest')}
          >
            Content Ingestion
          </div>
          <div
            className={`tab ${activeTab === 'search' ? 'active' : ''}`}
            onClick={() => setActiveTab('search')}
          >
            Search Playground
          </div>
        </div>
      </header>

      <main>
        {activeTab === 'ingest' && (
          <div className="card">
            <h2>Add Content</h2>
            <p style={{ marginBottom: '20px', color: '#64748b' }}>
              Enter a website URL to crawl and index.
            </p>
            <div className="input-group">
              <input
                type="url"
                placeholder="https://example.com"
                value={url}
                onChange={e => setUrl(e.target.value)}
              />
              <button onClick={handleIngest} disabled={isIngesting}>
                {isIngesting ? 'Ingesting...' : 'Start Ingestion'}
              </button>
            </div>
            {ingestStatus && <div className="status">{ingestStatus}</div>}
          </div>
        )}

        {activeTab === 'search' && (
          <div className="card">
            <h2>Test Your Search</h2>
            <div className="chat-box">
              <div className="messages">
                {messages.length === 0 && <div style={{ color: '#94a3b8', textAlign: 'center', marginTop: '40px' }}>Ask a question...</div>}
                {messages.map((m, i) => (
                  <div key={i} className={`message ${m.role}`}>
                    <div>{m.text}</div>
                    {m.sources && m.sources.length > 0 && (
                      <div style={{ fontSize: '12px', marginTop: '8px', opacity: 0.9 }}>
                        <strong>Sources:</strong>
                        {m.sources.map((s: any, idx) => (
                          <div key={idx}>- <a href={s.url} target="_blank" style={{ color: 'inherit' }}>{s.title}</a></div>
                        ))}
                      </div>
                    )}
                  </div>
                ))}
                {isSearching && <div className="message bot">Thinking...</div>}
              </div>
              <div className="input-group" style={{ padding: '16px', borderTop: '1px solid #e2e8f0', marginBottom: 0 }}>
                <input
                  value={query}
                  onChange={e => setQuery(e.target.value)}
                  onKeyDown={e => e.key === 'Enter' && handleSearch()}
                  placeholder="Ask something..."
                />
                <button onClick={handleSearch} disabled={isSearching}>Send</button>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
