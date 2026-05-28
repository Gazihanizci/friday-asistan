import { useStore } from '../store/useStore';
import type { Message } from '../store/useStore';

class WebSocketService {
  private socket: WebSocket | null = null;
  private url: string = 'ws://127.0.0.1:8000/ws';
  private reconnectInterval: number = 3000;
  private shouldReconnect: boolean = true;

  public connect() {
    this.shouldReconnect = true;
    logger("WebSocket bağlantısı kuruluyor: " + this.url);
    
    try {
      this.socket = new WebSocket(this.url);

      this.socket.onopen = () => {
        useStore.getState().setIsConnected(true);
        useStore.getState().addLog("[Sistem] WebSocket bağlantısı başarıyla kuruldu.");
      };

      this.socket.onclose = () => {
        useStore.getState().setIsConnected(false);
        useStore.getState().addLog("[Sistem] WebSocket bağlantısı kesildi.");
        
        if (this.shouldReconnect) {
          setTimeout(() => this.connect(), this.reconnectInterval);
        }
      };

      this.socket.onerror = (error) => {
        useStore.getState().addLog("[Sistem] WebSocket bağlantı hatası oluştu.");
        console.error("WS error:", error);
      };

      this.socket.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          this.handleIncomingMessage(data);
        } catch (e) {
          console.error("Failed to parse socket message:", e);
        }
      };
    } catch (e) {
      console.error("WS connection attempt failed:", e);
      setTimeout(() => this.connect(), this.reconnectInterval);
    }
  }

  public disconnect() {
    this.shouldReconnect = false;
    if (this.socket) {
      this.socket.close();
      this.socket = null;
    }
  }

  public sendCommand(text: string) {
    if (this.socket && this.socket.readyState === WebSocket.OPEN) {
      const payload = {
        type: 'command',
        text: text
      };
      this.socket.send(JSON.stringify(payload));
      
      // Add user message to state store
      const userMsg: Message = {
        role: 'user',
        content: text,
        timestamp: new Date().toLocaleTimeString()
      };
      useStore.getState().addMessage(userMsg);
      useStore.getState().addLog(`[Komut Gönderildi] ${text}`);
    } else {
      useStore.getState().addLog("[Hata] Sunucu bağlantısı yok. Komut gönderilemedi.");
    }
  }

  public sendConfirmationResponse(id: string, approved: boolean) {
    if (this.socket && this.socket.readyState === WebSocket.OPEN) {
      const payload = {
        type: 'confirmation_response',
        id: id,
        approved: approved
      };
      this.socket.send(JSON.stringify(payload));
      
      useStore.getState().setPendingConfirmation(null);
      useStore.getState().addLog(`[Güvenlik Onayı] Kullanıcı işlemi ${approved ? 'ONAYLADI' : 'REDDETTİ'}.`);
    }
  }

  private handleIncomingMessage(data: any) {
    const store = useStore.getState();
    
    switch (data.type) {
      case 'telemetry':
        store.setSystemStats({
          cpu: data.cpu,
          memory: data.memory,
          disk: data.disk || 0
        });
        break;

      case 'log_entry':
        store.addLog(data.log);
        break;

      case 'confirmation_request':
        store.setPendingConfirmation({
          id: data.id,
          action: data.action,
          details: data.details
        });
        store.addLog(`[Güvenlik Uyarısı] Onay gerektiren işlem: ${data.action}`);
        break;

      case 'command_result':
        const result = data.result;
        const assistantMsg: Message = {
          role: 'assistant',
          content: result.response_text || 'Komut tamamlandı.',
          timestamp: new Date().toLocaleTimeString(),
          status: result.success ? 'success' : 'failed',
          result: result
        };
        store.addMessage(assistantMsg);
        break;

      default:
        console.warn("Unknown message type from server:", data.type);
    }
  }
}

function logger(msg: string) {
  console.log(`[WS-Service] ${msg}`);
}

export const socketService = new WebSocketService();
