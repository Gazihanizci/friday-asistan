import random
from backend.core.logger import logger

# List of mock proactive messages
MOCK_NOTIFICATIONS = [
    {"title": "E-posta Bildirimi", "message": "Proje yöneticisinden yeni bir e-posta aldınız: 'Haftalık Rapor Revizyonu'", "level": "info"},
    {"title": "Hatırlatıcı", "message": "15 dakika sonra planlanan geliştirici toplantısı başlıyor.", "level": "info"},
    {"title": "Sistem Sağlığı", "message": "Geliştirici yerel sunucusu (npm run dev) başarıyla ayakta.", "level": "success"},
    {"title": "Haber Başlığı", "message": "Yapay Zeka teknolojilerinde bugün: Yerel LLM'lerin performansı %20 arttı.", "level": "info"}
]

async def run_proactive_check():
    """
    Arka planda e-posta veya genel bildirimleri simüle eder.
    Rastgele aralıklarla (basitçe simüle etmek için) bildirim yayınlar.
    """
    from backend.websocket.connection_manager import ws_manager
    
    # 15% chance to push a random notification every interval to simulate actual events
    if random.random() < 0.15:
        notification = random.choice(MOCK_NOTIFICATIONS)
        logger.info(f"Proaktif Ajan Bildirimi: {notification['title']} - {notification['message']}")
        
        await ws_manager.broadcast({
            "type": "notification",
            "data": {
                "title": notification["title"],
                "message": notification["message"],
                "level": notification["level"]
            }
        })

def register_proactive_agents():
    from backend.background.scheduler import background_scheduler
    # Runs checks every 10 seconds
    background_scheduler.register_agent(
        name="Proaktif Bildirim Ajanı",
        interval_seconds=10,
        callback=run_proactive_check
    )
