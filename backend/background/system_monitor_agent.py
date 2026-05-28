import asyncio
import random
from typing import Callable, List
from backend.core.logger import logger

# Try importing psutil for real telemetry, fallback to mock if unavailable
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False
    logger.warning("psutil kütüphanesi yüklü değil, CPU/RAM telemetry verileri simüle edilecek.")

class SystemMonitorAgent:
    def __init__(self):
        self._running = False
        self._listeners: List[Callable[[dict], None]] = []

    def add_listener(self, callback: Callable[[dict], None]):
        self._listeners.append(callback)

    def remove_listener(self, callback: Callable[[dict], None]):
        if callback in self._listeners:
            self._listeners.remove(callback)

    def start(self):
        if not self._running:
            self._running = True
            asyncio.create_task(self._loop())
            logger.info("SystemMonitorAgent arka plan görevi başlatıldı.")

    def stop(self):
        self._running = False
        logger.info("SystemMonitorAgent arka plan görevi durduruldu.")

    async def _loop(self):
        while self._running:
            try:
                if PSUTIL_AVAILABLE:
                    cpu = psutil.cpu_percent()
                    memory = psutil.virtual_memory().percent
                    disk = psutil.disk_usage('/').percent
                else:
                    cpu = round(random.uniform(5.0, 30.0), 1)
                    memory = round(random.uniform(40.0, 60.0), 1)
                    disk = 52.4
                
                data = {
                    "type": "telemetry",
                    "cpu": cpu,
                    "memory": memory,
                    "disk": disk
                }
                
                # Notify listeners (e.g. WebSocket manager)
                for listener in self._listeners:
                    try:
                        listener(data)
                    except Exception:
                        pass
                        
            except Exception as e:
                logger.error(f"Sistem monitör döngüsünde hata: {e}")
                
            await asyncio.sleep(2.0)

system_monitor_agent = SystemMonitorAgent()

def register_system_monitor():
    from backend.websocket.connection_manager import ws_manager
    
    def ws_listener(data: dict):
        try:
            loop = asyncio.get_running_loop()
            if loop.is_running():
                loop.create_task(ws_manager.broadcast(data))
        except RuntimeError:
            pass

    system_monitor_agent.add_listener(ws_listener)
    system_monitor_agent.start()
    logger.info("register_system_monitor tamamlandı.")
