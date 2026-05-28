import { useStore } from '../store/useStore';

export default function VoiceWaveform() {
  const { isVoiceActive } = useStore();

  const barsCount = 28;
  const bars = Array.from({ length: barsCount });

  return (
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        gap: '4px',
        height: '40px',
        width: '100%',
        maxWidth: '320px',
        margin: '0 auto',
        padding: '10px',
        position: 'relative',
      }}
    >
      {bars.map((_, idx) => {
        // Create an organic wave shape by scaling based on distance to center
        const centerOffset = Math.abs(idx - barsCount / 2) / (barsCount / 2);
        const waveScale = 1 - centerOffset; // 1 at center, 0 at edges
        
        const animationDelay = `${idx * 0.05}s`;
        const minHeight = 4;
        const maxHeight = 32;

        return (
          <div
            key={idx}
            className="hud-waveform-bar"
            style={{
              width: '4px',
              height: isVoiceActive ? `${maxHeight * waveScale}px` : `${minHeight}px`,
              background: isVoiceActive 
                ? 'linear-gradient(to top, var(--primary), var(--secondary))' 
                : 'rgba(0, 240, 255, 0.2)',
              borderRadius: '2px',
              transition: 'all 0.3s cubic-bezier(0.19, 1, 0.22, 1)',
              boxShadow: isVoiceActive ? '0 0 8px rgba(0, 240, 255, 0.4)' : 'none',
              animation: isVoiceActive 
                ? `cyber-waveform-pulse 0.8s ease-in-out infinite alternate` 
                : 'none',
              animationDelay: animationDelay,
            }}
          />
        );
      })}
    </div>
  );
}
