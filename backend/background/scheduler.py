import asyncio
import time
from typing import List, Dict, Any, Callable
from backend.core.logger import logger

class BackgroundScheduler:
    def __init__(self):
        self._tasks: List[Dict[str, Any]] = []
        self._running = False

    def add_job(self, name: str, interval_seconds: int, func: Callable[[], Any]):
        """
        Periyodik çalışacak bir fonksiyon ekler.
        """
        self._tasks.append({
            "name": name,
            "interval": interval_seconds,
            "func": func,
            "last_run": 0
        })
        logger.info(f"Zamanlanmış iş eklendi: '{name}' (Aralık: {interval_seconds} sn)")

    def register_agent(self, name: str, interval_seconds: int, callback: Callable[[], Any]):
        """
        Alias for add_job to register proactive background agents.
        """
        self.add_job(name, interval_seconds, callback)

    def start(self):
        if not self._running:
            self._running = True
            asyncio.create_task(self._loop())
            logger.info("Arka plan zamanlayıcı (Scheduler) başlatıldı.")

    def stop(self):
        self._running = False
        logger.info("Arka plan zamanlayıcı durduruldu.")

    async def _loop(self):
        while self._running:
            current_time = time.time()
            for task in self._tasks:
                if current_time - task["last_run"] >= task["interval"]:
                    task["last_run"] = current_time
                    logger.debug(f"Zamanlanmış iş tetikleniyor: '{task['name']}'")
                    try:
                        if asyncio.iscoroutinefunction(task["func"]):
                            asyncio.create_task(task["func"]())
                        else:
                            task["func"]()
                    except Exception as e:
                        logger.error(f"Zamanlanmış iş '{task['name']}' yürütülürken hata: {e}")
            
            await asyncio.sleep(1.0)

scheduler = BackgroundScheduler()
background_scheduler = scheduler
