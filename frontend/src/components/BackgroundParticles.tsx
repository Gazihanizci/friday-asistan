import { useEffect, useRef } from 'react';

export default function BackgroundParticles() {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let animationFrameId: number;
    let width = (canvas.width = window.innerWidth);
    let height = (canvas.height = window.innerHeight);

    const handleResize = () => {
      width = canvas.width = window.innerWidth;
      height = canvas.height = window.innerHeight;
    };

    window.addEventListener('resize', handleResize);

    // Particle class
    class Particle {
      x: number;
      y: number;
      size: number;
      speedX: number;
      speedY: number;
      opacity: number;
      pulseSpeed: number;
      pulseDir: number;

      constructor() {
        this.x = Math.random() * width;
        this.y = Math.random() * height;
        this.size = Math.random() * 2 + 0.5;
        this.speedX = (Math.random() - 0.5) * 0.4;
        this.speedY = (Math.random() - 0.5) * 0.4;
        this.opacity = Math.random() * 0.5 + 0.1;
        this.pulseSpeed = Math.random() * 0.01 + 0.005;
        this.pulseDir = Math.random() > 0.5 ? 1 : -1;
      }

      update() {
        this.x += this.speedX;
        this.y += this.speedY;

        // Boundaries
        if (this.x < 0 || this.x > width) this.speedX *= -1;
        if (this.y < 0 || this.y > height) this.speedY *= -1;

        // Pulse opacity
        this.opacity += this.pulseSpeed * this.pulseDir;
        if (this.opacity > 0.6 || this.opacity < 0.1) {
          this.pulseDir *= -1;
        }
      }

      draw(context: CanvasRenderingContext2D) {
        context.beginPath();
        context.arc(this.x, this.y, this.size, 0, Math.PI * 2);
        context.fillStyle = `rgba(0, 240, 255, ${this.opacity})`;
        context.fill();
      }
    }

    // Grid lines definition
    const particles: Particle[] = Array.from({ length: 40 }, () => new Particle());

    const drawGrid = () => {
      if (!ctx) return;
      ctx.strokeStyle = 'rgba(0, 240, 255, 0.02)';
      ctx.lineWidth = 1;

      const gridSize = 60;
      
      // Draw vertical lines
      for (let x = 0; x < width; x += gridSize) {
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, height);
        ctx.stroke();
      }

      // Draw horizontal lines
      for (let y = 0; y < height; y += gridSize) {
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(width, y);
        ctx.stroke();
      }

      // Draw HUD corner scope markers
      ctx.strokeStyle = 'rgba(0, 240, 255, 0.15)';
      ctx.lineWidth = 1.5;
      
      const len = 15;
      const pad = 24;
      
      // Top Left Crosshair
      ctx.beginPath();
      ctx.moveTo(pad, pad); ctx.lineTo(pad + len, pad);
      ctx.moveTo(pad, pad); ctx.lineTo(pad, pad + len);
      ctx.stroke();

      // Top Right Crosshair
      ctx.beginPath();
      ctx.moveTo(width - pad, pad); ctx.lineTo(width - pad - len, pad);
      ctx.moveTo(width - pad, pad); ctx.lineTo(width - pad, pad + len);
      ctx.stroke();

      // Bottom Left Crosshair
      ctx.beginPath();
      ctx.moveTo(pad, height - pad); ctx.lineTo(pad + len, height - pad);
      ctx.moveTo(pad, height - pad); ctx.lineTo(pad, height - pad - len);
      ctx.stroke();

      // Bottom Right Crosshair
      ctx.beginPath();
      ctx.moveTo(width - pad, height - pad); ctx.lineTo(width - pad - len, height - pad);
      ctx.moveTo(width - pad, height - pad); ctx.lineTo(width - pad, height - pad - len);
      ctx.stroke();

      // Radar Concentric Circles in Center of Screen (background overlay)
      ctx.strokeStyle = 'rgba(0, 240, 255, 0.03)';
      ctx.beginPath();
      ctx.arc(width / 2, height / 2, 250, 0, Math.PI * 2);
      ctx.arc(width / 2, height / 2, 450, 0, Math.PI * 2);
      ctx.stroke();
    };

    const drawBackgroundRings = (time: number) => {
      if (!ctx) return;
      const centerX = width / 2;
      const centerY = height / 2;

      ctx.save();
      ctx.translate(centerX, centerY);

      // Ring 1: Huge outer spinning dashboard ring (clockwise)
      ctx.rotate(time * 0.00003);
      ctx.strokeStyle = 'rgba(0, 240, 255, 0.025)';
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.arc(0, 0, 360, 0, Math.PI * 2);
      ctx.stroke();

      // Outer dashed segments
      ctx.strokeStyle = 'rgba(0, 240, 255, 0.02)';
      ctx.setLineDash([40, 100, 20, 40]);
      ctx.beginPath();
      ctx.arc(0, 0, 370, 0, Math.PI * 2);
      ctx.stroke();

      // Ring 2: Medium purple counter-spinning ring
      ctx.rotate(-time * 0.00006);
      ctx.strokeStyle = 'rgba(157, 0, 255, 0.02)';
      ctx.setLineDash([12, 24, 6, 12]);
      ctx.beginPath();
      ctx.arc(0, 0, 280, 0, Math.PI * 2);
      ctx.stroke();

      // Radar radial degree lines (radial lines)
      ctx.strokeStyle = 'rgba(0, 240, 255, 0.008)';
      ctx.setLineDash([4, 16]);
      ctx.beginPath();
      for (let i = 0; i < 12; i++) {
        const angle = (i * Math.PI) / 6;
        ctx.moveTo(Math.cos(angle) * 80, Math.sin(angle) * 80);
        ctx.lineTo(Math.cos(angle) * 260, Math.sin(angle) * 260);
      }
      ctx.stroke();

      // Ring 3: Inner fine tick ring (clockwise)
      ctx.rotate(time * 0.00008);
      ctx.strokeStyle = 'rgba(0, 240, 255, 0.025)';
      ctx.setLineDash([2, 8]);
      ctx.beginPath();
      ctx.arc(0, 0, 160, 0, Math.PI * 2);
      ctx.stroke();

      ctx.restore();
      ctx.setLineDash([]);
    };

    const drawScanline = (time: number) => {
      if (!ctx) return;
      const scanY = (time * 0.05) % height;
      
      const grad = ctx.createLinearGradient(0, scanY - 50, 0, scanY + 50);
      grad.addColorStop(0, 'rgba(0, 240, 255, 0)');
      grad.addColorStop(0.5, 'rgba(0, 240, 255, 0.035)');
      grad.addColorStop(1, 'rgba(0, 240, 255, 0)');
      
      ctx.fillStyle = grad;
      ctx.fillRect(0, scanY - 50, width, 100);
    };

    const render = (time: number) => {
      ctx.clearRect(0, 0, width, height);

      // Background mesh grid & scope markers
      drawGrid();

      // Draw background rotating HUD rings
      drawBackgroundRings(time);
      
      // Draw scanline
      drawScanline(time);

      // Draw and update particles
      particles.forEach((particle) => {
        particle.update();
        particle.draw(ctx);
      });

      // Draw HUD status / Coordinate tickers
      ctx.fillStyle = 'rgba(0, 240, 255, 0.25)';
      ctx.font = '8px "Share Tech Mono", monospace';
      
      // Top Left HUD Info
      ctx.fillText('SYS_LOC: 0x48A1-FE', 26, 48);
      ctx.fillText(`SEQ_ID: ${(Math.floor(time / 120) % 9999).toString().padStart(4, '0')}`, 26, 60);

      // Bottom Left Info
      ctx.fillText('STARK EXPO 2010 // PROTOCOL_F.R.I.D.A.Y', 26, height - 26);
      ctx.fillText('SECURE_CORE_LINK: AUTHENTICATED', 26, height - 16);

      // Bottom Right Info
      ctx.fillText(`LAT_DYN: ${(37.7749 + Math.sin(time / 10000) * 0.01).toFixed(4)}°N`, width - 180, height - 26);
      ctx.fillText(`LNG_DYN: ${(122.4194 + Math.cos(time / 12000) * 0.01).toFixed(4)}°W`, width - 180, height - 16);

      // Top Right Info
      ctx.fillText('AI_STATE: OPERATIONAL // STANDBY', width - 180, 48);
      ctx.fillText('HUD_REFRESH_RATE: 60Hz', width - 180, 60);

      animationFrameId = requestAnimationFrame(render);
    };

    animationFrameId = requestAnimationFrame(render);

    return () => {
      window.removeEventListener('resize', handleResize);
      cancelAnimationFrame(animationFrameId);
    };
  }, []);

  return (
    <canvas
      ref={canvasRef}
      style={{
        position: 'absolute',
        top: 0,
        left: 0,
        width: '100%',
        height: '100%',
        zIndex: 0,
        pointerEvents: 'none',
      }}
    />
  );
}
