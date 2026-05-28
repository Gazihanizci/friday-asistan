import { useEffect, useState } from 'react';

export default function HolographicClock() {
  const [time, setTime] = useState(new Date());
  const [uptime, setUptime] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => setTime(new Date()), 1000);
    const uptimeTimer = setInterval(() => setUptime((prev) => prev + 1), 1000);
    
    return () => {
      clearInterval(timer);
      clearInterval(uptimeTimer);
    };
  }, []);

  const formatUptime = (seconds: number) => {
    const h = Math.floor(seconds / 3600).toString().padStart(2, '0');
    const m = Math.floor((seconds % 3600) / 60).toString().padStart(2, '0');
    const s = (seconds % 60).toString().padStart(2, '0');
    return `${h}:${m}:${s}`;
  };

  const dayNames = ['PAZAR', 'PAZARTESİ', 'SALI', 'ÇARŞAMBA', 'PERŞEMBE', 'CUMA', 'CUMARTESİ'];
  const monthNames = [
    'OCAK', 'ŞUBAT', 'MART', 'NİSAN', 'MAYIS', 'HAZİRAN',
    'TEMMUZ', 'AĞUSTOS', 'EYLÜL', 'EKİM', 'KASIM', 'ARALIK'
  ];

  const hh = time.getHours().toString().padStart(2, '0');
  const mm = time.getMinutes().toString().padStart(2, '0');
  const ss = time.getSeconds().toString().padStart(2, '0');
  
  const dayStr = dayNames[time.getDay()];
  const dateStr = `${time.getDate()} ${monthNames[time.getMonth()]} ${time.getFullYear()}`;

  return (
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        gap: '20px',
        padding: '0 8px',
        fontFamily: 'var(--font-mono)',
      }}
    >
      {/* Location / Status Widget */}
      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'flex-end',
          borderRight: '1px solid rgba(0, 240, 255, 0.2)',
          paddingRight: '12px',
        }}
      >
        <span style={{ fontSize: '0.8rem', fontWeight: 800, color: 'var(--primary)', textShadow: '0 0 8px rgba(0, 240, 255, 0.5)' }}>
          ISTANBUL // TR
        </span>
        <span style={{ fontSize: '0.6rem', color: 'var(--text-muted)', letterSpacing: '1px' }}>
          GRID: 41.0082° N, 28.9784° E
        </span>
      </div>

      {/* Date Widget */}
      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'flex-end',
          borderRight: '1px solid rgba(0, 240, 255, 0.2)',
          paddingRight: '12px',
        }}
      >
        <span style={{ fontSize: '0.8rem', fontWeight: 800, color: '#fff' }}>
          {dateStr}
        </span>
        <span style={{ fontSize: '0.6rem', color: 'var(--text-muted)', letterSpacing: '2px' }}>
          {dayStr}
        </span>
      </div>

      {/* Clock Widget */}
      <div style={{ display: 'flex', alignItems: 'baseline', gap: '2px' }}>
        <span style={{ fontSize: '1.4rem', fontWeight: 900, color: '#fff', textShadow: '0 0 10px rgba(0, 240, 255, 0.6)' }}>
          {hh}:{mm}
        </span>
        <span 
          style={{ 
            fontSize: '0.85rem', 
            fontWeight: 500, 
            color: 'var(--primary)', 
            opacity: 0.8,
            animation: 'pulse-glow 1s infinite alternate' 
          }}
        >
          :{ss}
        </span>
      </div>

      {/* Uptime and System status */}
      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          fontSize: '0.65rem',
          color: 'var(--text-muted)',
          borderLeft: '1px solid rgba(0, 240, 255, 0.2)',
          paddingLeft: '12px',
          gap: '2px',
        }}
      >
        <div>
          UPTIME: <span style={{ color: 'var(--success)' }}>{formatUptime(uptime)}</span>
        </div>
        <div>
          HUD_VER: <span style={{ color: 'var(--primary)' }}>3.5.0-STARK</span>
        </div>
      </div>
    </div>
  );
}
