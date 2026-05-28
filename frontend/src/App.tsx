import { useEffect, useState, useRef } from 'react';
import { 
  ShieldAlert, Database, Play, Sliders, Send, RefreshCw, 
  Globe, FileCode, Mic, MicOff, Settings, X, Cpu, Layers
} from 'lucide-react';
import { useStore } from './store/useStore';
import { socketService } from './websocket/socketService';

// Custom HUD Components
import BackgroundParticles from './components/BackgroundParticles';
import GlassPanel from './components/GlassPanel';
import CyberButton from './components/CyberButton';
import HolographicClock from './components/HolographicClock';
import VoiceWaveform from './components/VoiceWaveform';
import AICore from './components/AICore';
import SystemTelemetry from './widgets/SystemTelemetry';
import LiveLogs from './widgets/LiveLogs';
import NotificationCenter from './widgets/NotificationCenter';
import ActiveTools from './widgets/ActiveTools';

export default function App() {
  const { 
    isConnected, isVoiceActive, messages, 
    pendingConfirmation, activeScreen, setIsVoiceActive, setActiveScreen 
  } = useStore();

  const [inputVal, setInputVal] = useState('');
  const [dbMemory, setDbMemory] = useState<any[]>([]);
  const [dbHistory, setDbHistory] = useState<any[]>([]);
  const [loadingHistory, setLoadingHistory] = useState(false);
  const [loadingMemory, setLoadingMemory] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const renderNavTab = (screenName: string, icon: React.ReactNode, label: string) => {
    const isActive = activeScreen === screenName;
    const color = isActive ? 'var(--primary)' : 'var(--secondary)';
    const glowColor = isActive ? 'rgba(0, 240, 255, 0.4)' : 'rgba(157, 0, 255, 0.2)';
    
    return (
      <div 
        onClick={() => setActiveScreen(screenName)}
        style={{ 
          display: 'flex', 
          flexDirection: 'column', 
          alignItems: 'center', 
          gap: '4px',
          cursor: 'pointer',
          userSelect: 'none'
        }}
      >
        <div 
          className="nav-ring-btn"
          style={{
            position: 'relative',
            width: '46px',
            height: '46px',
            borderRadius: '50%',
            border: `1.5px solid ${isActive ? color : 'rgba(255,255,255,0.15)'}`,
            boxShadow: isActive ? `0 0 12px ${glowColor}, inset 0 0 8px ${glowColor}` : 'none',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            background: 'rgba(5, 10, 20, 0.65)',
            transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)'
          }}
          onMouseEnter={(e) => {
            const el = e.currentTarget;
            el.style.transform = 'scale(1.08)';
            el.style.borderColor = color;
            el.style.boxShadow = `0 0 16px ${glowColor}, inset 0 0 10px ${glowColor}`;
            const svg = el.querySelector('.nav-btn-svg') as HTMLElement;
            if (svg) svg.style.animationDuration = '3s';
          }}
          onMouseLeave={(e) => {
            const el = e.currentTarget;
            el.style.transform = 'scale(1)';
            el.style.borderColor = isActive ? color : 'rgba(255,255,255,0.15)';
            el.style.boxShadow = isActive ? `0 0 12px ${glowColor}, inset 0 0 8px ${glowColor}` : 'none';
            const svg = el.querySelector('.nav-btn-svg') as HTMLElement;
            if (svg) svg.style.animationDuration = isActive ? '8s' : '18s';
          }}
        >
          <svg 
            className="nav-btn-svg"
            width="46" 
            height="46" 
            style={{ 
              position: 'absolute', 
              animation: isActive ? 'spin-clockwise 8s linear infinite' : 'spin-clockwise 18s linear infinite',
              pointerEvents: 'none',
              transition: 'animation-duration 0.3s'
            }}
          >
            <circle 
              cx="23" 
              cy="23" 
              r="20" 
              fill="none" 
              stroke={color} 
              strokeWidth="1" 
              strokeDasharray={isActive ? "8 6 4 6" : "3 12"} 
              opacity={isActive ? 0.9 : 0.4} 
            />
          </svg>
          <div style={{ color: isActive ? '#fff' : 'var(--text-muted)', display: 'flex', alignItems: 'center', justifyContent: 'center', transition: 'color 0.2s' }}>
            {icon}
          </div>
        </div>
        <span 
          style={{ 
            fontSize: '0.55rem', 
            fontFamily: 'var(--font-mono)', 
            color: isActive ? '#fff' : 'var(--text-muted)',
            fontWeight: 'bold',
            letterSpacing: '1px',
            textTransform: 'uppercase',
            transition: 'color 0.2s'
          }}
        >
          {label}
        </span>
      </div>
    );
  };

  // Connect to WS on mount
  useEffect(() => {
    socketService.connect();
    return () => {
      socketService.disconnect();
    };
  }, []);

  // Auto-scroll chat
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Load history and memory when active screen changes
  useEffect(() => {
    if (activeScreen === 'memory') {
      fetchMemory();
    }
    fetchHistory();
  }, [activeScreen]);

  const fetchMemory = async () => {
    setLoadingMemory(true);
    try {
      const res = await fetch('http://127.0.0.1:8000/api/memory');
      const data = await res.json();
      setDbMemory(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoadingMemory(false);
    }
  };

  const fetchHistory = async () => {
    setLoadingHistory(true);
    try {
      const res = await fetch('http://127.0.0.1:8000/api/history');
      const data = await res.json();
      setDbHistory(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoadingHistory(false);
    }
  };

  const handleSend = () => {
    if (!inputVal.trim()) return;
    socketService.sendCommand(inputVal);
    setInputVal('');
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') handleSend();
  };

  const handleVoiceToggle = () => {
    const nextState = !isVoiceActive;
    setIsVoiceActive(nextState);
    if (nextState) {
      // Simulate speaking a command after 3 seconds
      setTimeout(() => {
        const mockVoiceCommands = [
          "sesi 40 yap",
          "google.com aç",
          "çalışma ortamımı hazırla",
          "dizin listele: ."
        ];
        const randomCmd = mockVoiceCommands[Math.floor(Math.random() * mockVoiceCommands.length)];
        socketService.sendCommand(randomCmd);
        setIsVoiceActive(false);
      }, 3000);
    }
  };

  return (
    <div 
      className="app-container"
      style={{
        position: 'relative',
        width: '100vw',
        height: '100vh',
        background: '#04060a',
        overflow: 'hidden',
        display: 'flex',
        flexDirection: 'column',
        color: '#e2e8f0',
        padding: '16px',
        boxSizing: 'border-box',
      }}
    >
      {/* 0. HUD Coordinates and Scanline */}
      <div className="global-scanner-line" />
      
      <div className="hud-coordinates-header">
        <span>01</span><span>02</span><span>03</span><span>04</span><span>05</span>
        <span>06</span><span>07</span><span>08</span><span>09</span><span>10</span>
        <span>11</span><span>12</span><span>13</span><span>14</span><span>15</span>
        <span>16</span><span>17</span><span>18</span><span>19</span><span>20</span>
        <span>21</span><span>22</span><span>23</span><span>24</span><span>25</span>
        <span>26</span><span>27</span><span>28</span><span>29</span><span>30</span>
      </div>

      {/* 1. Animated Holographic Grid/Particles Background */}
      <BackgroundParticles />

      {/* 2. Global Top Panel */}
      <header
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          borderBottom: '1px solid rgba(0, 240, 255, 0.15)',
          background: 'rgba(5, 10, 20, 0.65)',
          backdropFilter: 'blur(8px)',
          padding: '12px 24px',
          borderRadius: '12px',
          boxShadow: '0 4px 20px rgba(0,0,0,0.5)',
          zIndex: 10,
          marginBottom: '16px',
        }}
      >
        {/* Logo / AI Status */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div 
            style={{ 
              fontWeight: 900, 
              fontSize: '1.4rem', 
              letterSpacing: '3px',
              background: 'linear-gradient(90deg, #fff, var(--primary))',
              WebkitBackgroundClip: 'text',
              backgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
              textShadow: '0 0 10px rgba(0, 240, 255, 0.3)',
            }}
          >
            FRIDAY
          </div>
          <div className="status-badge" style={{ padding: '4px 12px', fontSize: '0.7rem' }}>
            <div className={`status-dot ${isConnected ? 'online' : ''}`}></div>
            <span style={{ fontFamily: 'var(--font-mono)' }}>
              {isConnected ? 'SYS_LINK: ACTIVE' : 'SYS_LINK: DISCONNECTED'}
            </span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.7rem', color: 'var(--text-muted)' }}>
            {isVoiceActive ? (
              <span className="hud-blinker" style={{ color: 'var(--accent)', fontWeight: 'bold', display: 'flex', alignItems: 'center', gap: '4px' }}>
                <Mic size={12} /> MIC_OPEN
              </span>
            ) : (
              <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                <MicOff size={12} /> MIC_MUTED
              </span>
            )}
          </div>
        </div>

        {/* Global Navigation Tabs (Floating Panels selectors) */}
        <div style={{ display: 'flex', gap: '14px', alignItems: 'center' }}>
          {renderNavTab('dashboard', <Cpu size={14} />, 'CORE')}
          {renderNavTab('memory', <Database size={14} />, 'MEMORY')}
          {renderNavTab('tools', <Sliders size={14} />, 'SCHEMAS')}
          {renderNavTab('projects', <Play size={14} />, 'FLOWS')}
          {renderNavTab('ai', <Settings size={14} />, 'CONFIG')}
        </div>

        {/* Holographic Realtime Clock */}
        <HolographicClock />
      </header>

      {/* 3. Main Workspace Grid Layout */}
      <div
        style={{
          flexGrow: 1,
          display: 'grid',
          gridTemplateColumns: '300px 1fr 320px',
          gridTemplateRows: '1fr 200px',
          gap: '16px',
          height: 'calc(100% - 110px)',
          overflow: 'hidden',
          zIndex: 5,
        }}
      >
        {/* LEFT COLUMN: System Telemetry and Active Tools */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px', gridRow: 'span 2', overflow: 'hidden' }}>
          {/* Telemetry widget */}
          <GlassPanel title="TELEMETRY_DASHBOARD" cornerTag="SYS_01" style={{ flexGrow: 1 }}>
            <SystemTelemetry />
          </GlassPanel>

          {/* Active Tools widget */}
          <GlassPanel title="ACTIVE_RESOURCES" cornerTag="RES_02" style={{ height: '310px' }}>
            <ActiveTools />
          </GlassPanel>
        </div>

        {/* CENTER COLUMN: Rotating Core, Voice Waveform, and Chat UI */}
        <div 
          style={{ 
            display: 'flex', 
            flexDirection: 'column', 
            gap: '16px', 
            overflow: 'hidden',
            position: 'relative'
          }}
        >
          {/* Main Core Display */}
          <div
            className="glass-panel"
            style={{
              flexGrow: 1,
              background: 'rgba(5, 10, 20, 0.45)',
              backdropFilter: 'blur(16px)',
              border: '1px solid rgba(0, 240, 255, 0.15)',
              borderRadius: '12px',
              padding: '20px',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
              overflow: 'hidden',
              position: 'relative',
              boxShadow: '0 8px 32px 0 rgba(0, 0, 0, 0.6)',
            }}
          >
            {/* Corner styling */}
            <div className="cyber-corner top-left" />
            <div className="cyber-corner top-right" />
            <div className="cyber-corner bottom-left" />
            <div className="cyber-corner bottom-right" />

            {/* Rotating core section with orbiting SVGs */}
            <div style={{ display: 'flex', flexGrow: 1, alignItems: 'center', justifyContent: 'center', position: 'relative' }}>
              {/* Left Orbit Ring Decoration */}
              <div 
                style={{ 
                  position: 'absolute', 
                  left: '12px', 
                  top: '50%', 
                  transform: 'translateY(-50%)', 
                  pointerEvents: 'none',
                  opacity: 0.3
                }}
              >
                <svg width="76" height="76" viewBox="0 0 100 100">
                  <circle cx="50" cy="50" r="46" fill="none" stroke="var(--primary)" strokeWidth="1" strokeDasharray="6 14" className="spin" style={{ animationDuration: '9s' }} />
                  <circle cx="50" cy="50" r="38" fill="none" stroke="var(--primary)" strokeWidth="1.5" strokeDasharray="30 15 10 15" className="spin" style={{ animationDirection: 'reverse', animationDuration: '6s' }} />
                  <circle cx="50" cy="50" r="14" fill="none" stroke="var(--primary)" strokeWidth="1.5" strokeDasharray="4 4" />
                </svg>
              </div>

              <AICore />

              {/* Right Orbit Ring Decoration */}
              <div 
                style={{ 
                  position: 'absolute', 
                  right: '12px', 
                  top: '50%', 
                  transform: 'translateY(-50%)', 
                  pointerEvents: 'none',
                  opacity: 0.3
                }}
              >
                <svg width="76" height="76" viewBox="0 0 100 100">
                  <circle cx="50" cy="50" r="46" fill="none" stroke="var(--secondary)" strokeWidth="1" strokeDasharray="35 15" className="spin" style={{ animationDuration: '14s' }} />
                  <circle cx="50" cy="50" r="36" fill="none" stroke="var(--secondary)" strokeWidth="1.5" strokeDasharray="8 8" className="spin" style={{ animationDirection: 'reverse', animationDuration: '7s' }} />
                  <circle cx="50" cy="50" r="16" fill="none" stroke="var(--secondary)" strokeWidth="1" />
                </svg>
              </div>
            </div>

            {/* Bottom HUD Dot Ticker (instead of Stark Industries text) */}
            <div 
              style={{ 
                display: 'flex',
                justifyContent: 'center',
                gap: '6px',
                marginTop: '4px',
                pointerEvents: 'none'
              }}
            >
              {[...Array(12)].map((_, i) => (
                <span 
                  key={i} 
                  className={i % 3 === 0 ? "hud-blinker" : ""}
                  style={{ 
                    width: '4px', 
                    height: '4px', 
                    borderRadius: '50%', 
                    background: i % 2 === 0 ? 'var(--primary)' : 'var(--secondary)', 
                    opacity: i % 3 === 0 ? 0.8 : 0.3 
                  }} 
                />
              ))}
            </div>

            {/* Interactive Voice Waveform / Listening State */}
            <div style={{ margin: '10px 0' }}>
              <VoiceWaveform />
            </div>

            {/* Chat Messages Scrolling Area (overlay style) */}
            <div 
              style={{ 
                height: '130px', 
                overflowY: 'auto',
                border: '1px solid rgba(0, 240, 255, 0.08)',
                borderRadius: '8px',
                background: 'rgba(0, 0, 0, 0.3)',
                padding: '10px',
                display: 'flex',
                flexDirection: 'column',
                gap: '8px',
                marginBottom: '10px'
              }}
            >
              {messages.map((msg, idx) => (
                <div key={idx} style={{ fontSize: '0.8rem', lineHeight: '1.4' }}>
                  <span style={{ 
                    fontWeight: 'bold', 
                    color: msg.role === 'user' ? 'var(--primary)' : 'var(--secondary)',
                    fontFamily: 'var(--font-mono)',
                    marginRight: '8px'
                  }}>
                    {msg.role === 'user' ? 'USER:' : 'FRIDAY:'}
                  </span>
                  <span style={{ color: '#fff' }}>{msg.content}</span>
                  {msg.result && (
                    <div style={{ 
                      fontSize: '0.75rem', 
                      marginTop: '6px', 
                      padding: '6px 10px', 
                      background: 'rgba(0,0,0,0.4)', 
                      borderRadius: '6px', 
                      borderLeft: '2px solid var(--primary)',
                      fontFamily: 'var(--font-mono)' 
                    }}>
                      <div style={{ color: 'var(--primary)', fontWeight: 'bold', marginBottom: '2px' }}>SYS_EXEC_OUTPUT:</div>
                      <pre style={{ overflowX: 'auto', whiteSpace: 'pre-wrap', margin: 0 }}>
                        {JSON.stringify(msg.result.result || msg.result, null, 2)}
                      </pre>
                    </div>
                  )}
                </div>
              ))}
              <div ref={messagesEndRef} />
            </div>

            {/* Command text input area */}
            <div 
              style={{ 
                display: 'flex', 
                gap: '10px', 
                alignItems: 'center', 
                background: 'rgba(5, 8, 15, 0.7)',
                padding: '10px',
                border: '1px solid rgba(0, 240, 255, 0.15)',
                borderRadius: '8px'
              }}
            >
              <button 
                className={`voice-btn ${isVoiceActive ? 'active' : ''}`}
                onClick={handleVoiceToggle}
                style={{
                  background: isVoiceActive ? 'rgba(255,0,85,0.1)' : 'rgba(255, 255, 255, 0.03)',
                  border: isVoiceActive ? '1px solid var(--accent)' : '1px solid rgba(0,240,255,0.2)',
                  color: isVoiceActive ? 'var(--accent)' : 'var(--text-muted)',
                  borderRadius: '6px',
                  width: '38px',
                  height: '38px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  cursor: 'pointer',
                  transition: 'all 0.2s',
                  boxShadow: isVoiceActive ? '0 0 10px var(--accent-glow)' : 'none'
                }}
              >
                <Mic size={18} />
              </button>

              <input 
                type="text" 
                className="chat-input"
                placeholder="FRIDAY terminaline komut girin..."
                value={inputVal}
                onChange={(e) => setInputVal(e.target.value)}
                onKeyDown={handleKeyPress}
                style={{
                  flexGrow: 1,
                  background: 'transparent',
                  border: 'none',
                  outline: 'none',
                  color: '#fff',
                  fontSize: '0.85rem',
                  fontFamily: 'var(--font-sans)',
                }}
              />

              <button 
                className="send-btn" 
                onClick={handleSend}
                style={{
                  background: 'linear-gradient(135deg, var(--primary), var(--secondary))',
                  border: 'none',
                  borderRadius: '6px',
                  width: '38px',
                  height: '38px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: 'white',
                  cursor: 'pointer',
                  boxShadow: 'var(--neon-shadow)'
                }}
              >
                <Send size={16} />
              </button>
            </div>
          </div>
        </div>

        {/* RIGHT COLUMN: Reminders/Intel and Command History */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px', gridRow: 'span 2', overflow: 'hidden' }}>
          {/* Notification / Reminders panel */}
          <GlassPanel title="INTELLIGENCE_CENTER" cornerTag="INT_03" style={{ flexGrow: 1 }}>
            <NotificationCenter />
          </GlassPanel>

          {/* SQLite Command History panel */}
          <GlassPanel 
            title="COMMAND_HISTORY" 
            cornerTag="DB_04" 
            style={{ height: '310px' }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
              <span style={{ fontSize: '0.65rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>LOCAL_DB_STREAM</span>
              <RefreshCw 
                size={12} 
                className={loadingHistory ? 'spin' : ''} 
                style={{ cursor: 'pointer', color: 'var(--primary)' }} 
                onClick={fetchHistory} 
              />
            </div>
            <div style={{ overflowY: 'auto', flexGrow: 1, display: 'flex', flexDirection: 'column', gap: '8px' }}>
              {dbHistory.length === 0 ? (
                <div style={{ color: 'var(--text-muted)', fontStyle: 'italic', fontSize: '0.75rem' }}>İşlem kaydı bulunamadı.</div>
              ) : (
                dbHistory.map((item, idx) => (
                  <div 
                    key={idx} 
                    style={{ 
                      padding: '6px 10px', 
                      background: 'rgba(255,255,255,0.01)', 
                      border: '1px solid rgba(0, 240, 255, 0.05)', 
                      borderRadius: '6px', 
                      fontSize: '0.75rem',
                      fontFamily: 'var(--font-mono)'
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '2px' }}>
                      <span style={{ fontWeight: 'bold', color: 'rgba(255,255,255,0.85)' }}>{item.command_text}</span>
                      <span style={{ 
                        fontSize: '0.65rem', 
                        color: item.status === 'success' ? 'var(--success)' : item.status === 'failed' ? 'var(--danger)' : 'var(--warning)',
                        fontWeight: 'bold'
                      }}>
                        {item.status.toUpperCase()}
                      </span>
                    </div>
                    <div style={{ color: 'var(--text-muted)', fontSize: '0.65rem', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                      {item.response_text || 'Yanıt bekleniyor...'}
                    </div>
                  </div>
                ))
              )}
            </div>
          </GlassPanel>
        </div>

        {/* BOTTOM PANEL: Live logs / Execution Console */}
        <div style={{ gridColumn: 'span 1' }}>
          <GlassPanel title="LIVE_EXECUTION_CONSOLE" cornerTag="LOG_05" style={{ height: '100%' }}>
            <LiveLogs />
          </GlassPanel>
        </div>
      </div>

      {/* 4. Overlay Floating Glass Windows for Sub-screens */}
      {activeScreen !== 'dashboard' && (
        <div
          style={{
            position: 'fixed',
            top: '110px',
            left: '332px',
            right: '352px',
            bottom: '32px',
            background: 'rgba(4, 6, 12, 0.85)',
            backdropFilter: 'blur(20px)',
            border: '2px solid rgba(0, 240, 255, 0.3)',
            borderRadius: '16px',
            boxShadow: '0 0 40px rgba(0, 240, 255, 0.2)',
            zIndex: 90,
            display: 'flex',
            flexDirection: 'column',
            overflow: 'hidden',
            animation: 'slide-up 0.3s cubic-bezier(0.19, 1, 0.22, 1)'
          }}
        >
          {/* Floating window header */}
          <div
            style={{
              padding: '16px 24px',
              borderBottom: '1px solid rgba(0, 240, 255, 0.2)',
              background: 'rgba(0, 240, 255, 0.03)',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <span className="hud-node-dot" style={{ width: '8px', height: '8px', borderRadius: '50%', background: 'var(--secondary)' }} />
              <span 
                style={{ 
                  fontWeight: 'bold', 
                  fontSize: '0.9rem', 
                  letterSpacing: '2px', 
                  color: 'white',
                  textTransform: 'uppercase',
                  fontFamily: 'var(--font-mono)'
                }}
              >
                SYS_WINDOW // {activeScreen}
              </span>
            </div>
            <button
              onClick={() => setActiveScreen('dashboard')}
              style={{
                background: 'rgba(255, 255, 255, 0.05)',
                border: '1px solid rgba(255, 255, 255, 0.15)',
                borderRadius: '6px',
                width: '32px',
                height: '32px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: 'white',
                cursor: 'pointer',
                transition: 'all 0.2s'
              }}
            >
              <X size={16} />
            </button>
          </div>

          {/* Floating window body */}
          <div style={{ flexGrow: 1, padding: '24px', overflowY: 'auto' }}>
            
            {activeScreen === 'memory' && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <div>
                    <h2 style={{ fontSize: '1.2rem', color: 'white', margin: 0 }}>SQLite Hafıza Deposu (Memory Records)</h2>
                    <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', margin: '4px 0 0 0' }}>
                      Asistanın uzun vadeli hafızasında saklanan kullanıcı tercihleri ve bilgileri.
                    </p>
                  </div>
                  <CyberButton onClick={fetchMemory}>
                    <RefreshCw size={14} className={loadingMemory ? 'spin' : ''} /> Veritabanını Güncelle
                  </CyberButton>
                </div>

                {loadingMemory ? (
                  <div style={{ textAlign: 'center', padding: '40px', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
                    HAFIZA VERİLERİ YÜKLENİYOR...
                  </div>
                ) : (
                  <div 
                    style={{ 
                      display: 'grid', 
                      gridTemplateColumns: 'repeat(auto-fill, minmax(240px, 1fr))', 
                      gap: '16px' 
                    }}
                  >
                    {dbMemory.map((item, idx) => (
                      <div 
                        key={idx} 
                        style={{ 
                          padding: '16px', 
                          background: 'rgba(0,0,0,0.3)', 
                          border: '1px solid rgba(0, 240, 255, 0.1)', 
                          borderRadius: '12px',
                          display: 'flex',
                          flexDirection: 'column',
                          gap: '8px'
                        }}
                      >
                        <div style={{ fontFamily: 'var(--font-mono)', color: 'var(--primary)', fontWeight: 'bold', fontSize: '0.85rem' }}>{item.key}</div>
                        <div style={{ fontSize: '0.9rem', color: '#fff' }}>{item.value}</div>
                        <div style={{ alignSelf: 'flex-start', fontSize: '0.65rem', padding: '3px 8px', borderRadius: '10px', background: 'rgba(255,255,255,0.05)', color: 'var(--text-muted)' }}>{item.category.toUpperCase()}</div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {activeScreen === 'tools' && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
                <div>
                  <h2 style={{ fontSize: '1.2rem', color: 'white', margin: 0 }}>JSON Eylem Şemaları (Tool Schemas)</h2>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', margin: '4px 0 0 0' }}>
                    FRIDAY'in gerçekleştirebileceği sistem eylemlerinin girdi parametre yapıları.
                  </p>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
                  <div style={{ padding: '16px', border: '1px solid rgba(0,240,255,0.1)', borderRadius: '12px', background: 'rgba(0,0,0,0.3)' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                      <span style={{ fontWeight: 'bold', color: 'var(--primary)', fontFamily: 'var(--font-mono)' }}>browser_open</span>
                      <span style={{ fontSize: '0.65rem', padding: '2px 8px', borderRadius: '4px', background: 'rgba(0,240,255,0.1)', color: 'var(--primary)' }}>LOW_PERM</span>
                    </div>
                    <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', margin: '0 0 8px 0' }}>Tarayıcıda sayfa açar.</p>
                    <pre style={{ margin: 0, background: 'rgba(0,0,0,0.5)', padding: '10px', borderRadius: '8px', fontSize: '0.75rem', fontFamily: 'var(--font-mono)', color: '#8ec07c' }}>
{`{
  "url": { 
    "type": "string", 
    "description": "Sayfa adresi" 
  }
}`}
                    </pre>
                  </div>

                  <div style={{ padding: '16px', border: '1px solid rgba(0,240,255,0.1)', borderRadius: '12px', background: 'rgba(0,0,0,0.3)' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                      <span style={{ fontWeight: 'bold', color: 'var(--primary)', fontFamily: 'var(--font-mono)' }}>volume_set</span>
                      <span style={{ fontSize: '0.65rem', padding: '2px 8px', borderRadius: '4px', background: 'rgba(0,240,255,0.1)', color: 'var(--primary)' }}>LOW_PERM</span>
                    </div>
                    <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', margin: '0 0 8px 0' }}>Sistem ses düzeyini ayarlar.</p>
                    <pre style={{ margin: 0, background: 'rgba(0,0,0,0.5)', padding: '10px', borderRadius: '8px', fontSize: '0.75rem', fontFamily: 'var(--font-mono)', color: '#8ec07c' }}>
{`{
  "level": { 
    "type": "integer", 
    "description": "Ses seviyesi (0-100)" 
  }
}`}
                    </pre>
                  </div>

                  <div style={{ padding: '16px', border: '1px solid rgba(0,240,255,0.1)', borderRadius: '12px', background: 'rgba(0,0,0,0.3)' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                      <span style={{ fontWeight: 'bold', color: 'var(--secondary)', fontFamily: 'var(--font-mono)' }}>file_operation</span>
                      <span style={{ fontSize: '0.65rem', padding: '2px 8px', borderRadius: '4px', background: 'rgba(157,0,255,0.1)', color: 'var(--secondary)' }}>MEDIUM_PERM</span>
                    </div>
                    <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', margin: '0 0 8px 0' }}>Dosya sistemini yönetir.</p>
                    <pre style={{ margin: 0, background: 'rgba(0,0,0,0.5)', padding: '10px', borderRadius: '8px', fontSize: '0.75rem', fontFamily: 'var(--font-mono)', color: '#8ec07c' }}>
{`{
  "action": { "type": "string", "enum": ["read", "write", "list"] },
  "path": { "type": "string" },
  "content": { "type": "string" }
}`}
                    </pre>
                  </div>

                  <div style={{ padding: '16px', border: '1px solid rgba(0,240,255,0.1)', borderRadius: '12px', background: 'rgba(0,0,0,0.3)' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                      <span style={{ fontWeight: 'bold', color: 'var(--accent)', fontFamily: 'var(--font-mono)' }}>system_command</span>
                      <span style={{ fontSize: '0.65rem', padding: '2px 8px', borderRadius: '4px', background: 'rgba(255,0,85,0.1)', color: 'var(--accent)' }}>HIGH_PERM</span>
                    </div>
                    <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', margin: '0 0 8px 0' }}>İşletim sisteminde terminal komutu çalıştırır.</p>
                    <pre style={{ margin: 0, background: 'rgba(0,0,0,0.5)', padding: '10px', borderRadius: '8px', fontSize: '0.75rem', fontFamily: 'var(--font-mono)', color: '#8ec07c' }}>
{`{
  "command": { 
    "type": "string" 
  }
}`}
                    </pre>
                  </div>
                </div>
              </div>
            )}

            {activeScreen === 'projects' && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
                <div>
                  <h2 style={{ fontSize: '1.2rem', color: 'white', margin: 0 }}>Çok Adımlı İş Akışları (Automation Workflows)</h2>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', margin: '4px 0 0 0' }}>
                    FRIDAY'in komut zincirleri oluşturarak çalıştırdığı kayıtlı otomasyon senaryoları.
                  </p>
                </div>

                <div 
                  style={{ 
                    padding: '24px', 
                    border: '1px solid rgba(0,240,255,0.2)', 
                    borderRadius: '16px', 
                    background: 'rgba(0,0,0,0.4)' 
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
                    <h3 style={{ margin: 0, color: 'white' }}>Çalışma Ortamı Hazırlama (Workspace Setup)</h3>
                    <span style={{ fontSize: '0.75rem', background: 'var(--success)', color: '#000', padding: '2px 8px', borderRadius: '4px', fontWeight: 'bold' }}>HAZIR</span>
                  </div>
                  
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', marginBottom: '24px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                      <div style={{ width: '24px', height: '24px', borderRadius: '50%', background: 'rgba(0,240,255,0.1)', border: '1px solid var(--primary)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.8rem', color: 'var(--primary)', fontWeight: 'bold' }}>1</div>
                      <span>Tarayıcıda GitHub.com sayfasını aç (<strong style={{ fontFamily: 'var(--font-mono)' }}>browser_open</strong>)</span>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                      <div style={{ width: '24px', height: '24px', borderRadius: '50%', background: 'rgba(0,240,255,0.1)', border: '1px solid var(--primary)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.8rem', color: 'var(--primary)', fontWeight: 'bold' }}>2</div>
                      <span>Sistem ses seviyesini %40 yap (<strong style={{ fontFamily: 'var(--font-mono)' }}>volume_set</strong>)</span>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                      <div style={{ width: '24px', height: '24px', borderRadius: '50%', background: 'rgba(0,240,255,0.1)', border: '1px solid var(--primary)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.8rem', color: 'var(--primary)', fontWeight: 'bold' }}>3</div>
                      <span>Sistem kaynak telemetrisini test et (<strong style={{ fontFamily: 'var(--font-mono)' }}>system_info</strong>)</span>
                    </div>
                  </div>

                  <CyberButton 
                    variant="cyan"
                    onClick={() => {
                      socketService.sendCommand("çalışma ortamımı hazırla");
                      setActiveScreen('dashboard');
                    }}
                  >
                    <Play size={16} /> Otomasyon Zincirini Başlat
                  </CyberButton>
                </div>
              </div>
            )}

            {activeScreen === 'ai' && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
                <div>
                  <h2 style={{ fontSize: '1.2rem', color: 'white', margin: 0 }}>Yapay Zeka Modeli & Ajan Parametreleri</h2>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', margin: '4px 0 0 0' }}>
                    FRIDAY'in akıllı niyet tespiti ve işlem doğrulama ayarları.
                  </p>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
                  <div style={{ padding: '20px', background: 'rgba(0,0,0,0.3)', border: '1px solid rgba(0,240,255,0.1)', borderRadius: '12px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--primary)', marginBottom: '8px' }}>
                      <Globe size={18} />
                      <h4 style={{ margin: 0, fontSize: '0.95rem' }}>AI Sağlayıcı (Provider)</h4>
                    </div>
                    <div style={{ fontSize: '1.3rem', fontWeight: 'bold', fontFamily: 'var(--font-mono)', color: 'white' }}>OLLAMA (Yerel API)</div>
                    <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '6px' }}>
                      Sistem komutları yerel olarak barındırılan Ollama API'si ile analiz edilir.
                    </p>
                  </div>

                  <div style={{ padding: '20px', background: 'rgba(0,0,0,0.3)', border: '1px solid rgba(0,240,255,0.1)', borderRadius: '12px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--primary)', marginBottom: '8px' }}>
                      <FileCode size={18} />
                      <h4 style={{ margin: 0, fontSize: '0.95rem' }}>AI Model</h4>
                    </div>
                    <div style={{ fontSize: '1.3rem', fontWeight: 'bold', fontFamily: 'var(--font-mono)', color: 'white' }}>qwen2.5-coder:7b</div>
                    <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '6px' }}>
                      Güvenli kod yazma ve sistem otomasyonları için eğitilmiş dil modeli.
                    </p>
                  </div>

                  <div style={{ padding: '20px', background: 'rgba(0,0,0,0.3)', border: '1px solid rgba(0,240,255,0.1)', borderRadius: '12px', gridColumn: 'span 2' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--secondary)', marginBottom: '12px' }}>
                      <Layers size={18} />
                      <h4 style={{ margin: 0, fontSize: '0.95rem' }}>Ajan Katmanı Ayarları (Agent Config)</h4>
                    </div>
                    <ul style={{ margin: 0, paddingLeft: '20px', fontSize: '0.85rem', display: 'flex', flexDirection: 'column', gap: '8px', color: 'var(--text-muted)' }}>
                      <li>İzin Verilen Maksimum Yetki: <strong style={{ color: 'var(--primary)' }}>HIGH</strong> (Terminal komutları çalıştırma yetkisi aktif)</li>
                      <li>Sandbox Yalıtımı: <strong style={{ color: 'var(--success)' }}>ETKİN</strong></li>
                      <li>Kritik Onay Seviyesi: <strong style={{ color: 'var(--success)' }}>HIGH ve MEDIUM Eylemler</strong></li>
                    </ul>
                  </div>
                </div>
              </div>
            )}

          </div>
        </div>
      )}

      {/* 5. Security Confirmation Overlay Modal */}
      {pendingConfirmation && (
        <div className="conf-overlay" style={{ zIndex: 200 }}>
          <div className="conf-modal glass-panel" style={{ border: '2px solid var(--accent)', boxShadow: '0 0 35px var(--accent-glow)' }}>
            <div className="conf-header" style={{ color: 'var(--accent)', display: 'flex', alignItems: 'center', gap: '10px' }}>
              <ShieldAlert size={26} className="hud-blinker" />
              <span>GÜVENLİK YETKİLENDİRMESİ GEREKİYOR</span>
            </div>
            <div className="conf-body" style={{ marginTop: '10px' }}>
              <p style={{ margin: 0, fontSize: '0.9rem', color: '#fff' }}>
                FRIDAY sistemi etkileyebilecek kritik bir eylem gerçekleştirmek istiyor:
              </p>
              <div className="conf-details" style={{ margin: '14px 0', border: '1px solid rgba(255,51,102,0.3)' }}>
                {pendingConfirmation.details}
              </div>
              <p style={{ margin: 0, fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                * Bu eylem yüksek veya orta düzey güvenlik yetkileri (HIGH/MEDIUM) gerektirmektedir.
              </p>
            </div>
            <div className="conf-actions" style={{ marginTop: '16px' }}>
              <CyberButton 
                variant="accent"
                onClick={() => socketService.sendConfirmationResponse(pendingConfirmation.id, false)}
              >
                REDDET / İPTAL ET
              </CyberButton>
              <CyberButton 
                variant="success"
                onClick={() => socketService.sendConfirmationResponse(pendingConfirmation.id, true)}
              >
                İŞLEME İZİN VER
              </CyberButton>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
