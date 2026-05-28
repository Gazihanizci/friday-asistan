import json
from sqlalchemy.orm import Session
from backend.database.session import engine, Base, SessionLocal
from backend.database.models import CommandHistory, MemoryRecord, WorkflowRule
from backend.core.logger import logger

class DatabaseManager:
    def __init__(self):
        self.engine = engine

    def init_db(self):
        try:
            logger.info("Veritabanı tabloları oluşturuluyor...")
            Base.metadata.create_all(bind=self.engine)
            logger.info("Veritabanı tabloları başarıyla oluşturuldu.")
            self.seed_defaults()
        except Exception as e:
            logger.critical(f"Veritabanı ilklendirilirken hata: {e}")

    def seed_defaults(self):
        db = SessionLocal()
        try:
            # Seed default workflows if empty
            if db.query(WorkflowRule).count() == 0:
                logger.info("Varsayılan iş akışları (WorkflowRules) veritabanına ekleniyor...")
                workspace_workflow = WorkflowRule(
                    name="Çalışma Ortamı Hazırlama",
                    trigger_text="çalışma ortamımı hazırla",
                    steps_json=json.dumps([
                        {"action": "browser_open", "url": "https://github.com", "description": "GitHub web sitesini aç"},
                        {"action": "volume_set", "level": 40, "description": "Ses seviyesini %40 olarak ayarla"},
                        {"action": "system_info", "description": "Sistem durumunu kontrol et"}
                    ]),
                    is_active=True
                )
                db.add(workspace_workflow)

            # Seed default memory items if empty
            if db.query(MemoryRecord).filter(MemoryRecord.category == "long_term").count() == 0:
                logger.info("Varsayılan uzun vadeli hafıza kayıtları ekleniyor...")
                db.add(MemoryRecord(
                    key="user_name",
                    value="Kullanıcı",
                    category="long_term",
                    meta_data=json.dumps({"description": "Kullanıcının hitap ismi"})
                ))
                db.add(MemoryRecord(
                    key="favorite_browser",
                    value="Chrome",
                    category="long_term",
                    meta_data=json.dumps({"description": "Tercih edilen internet tarayıcısı"})
                ))
                db.add(MemoryRecord(
                    key="system_volume_preference",
                    value="30",
                    category="long_term",
                    meta_data=json.dumps({"description": "Varsayılan ses seviyesi tercihi"})
                ))

            db.commit()
            logger.info("Veritabanı tohumlaması (seeding) tamamlandı.")
        except Exception as e:
            db.rollback()
            logger.error(f"Veritabanı tohumlama sırasında hata: {e}")
        finally:
            db.close()

    def add_command_history(self, command_text: str, intent: str = None, status: str = "pending", response_text: str = None) -> CommandHistory:
        db = SessionLocal()
        try:
            record = CommandHistory(
                command_text=command_text,
                intent=intent,
                status=status,
                response_text=response_text
            )
            db.add(record)
            db.commit()
            db.refresh(record)
            return record
        except Exception as e:
            db.rollback()
            logger.error(f"Komut geçmişi eklenirken hata: {e}")
            return None
        finally:
            db.close()

    def update_command_status(self, command_id: int, status: str, response_text: str = None):
        db = SessionLocal()
        try:
            record = db.query(CommandHistory).filter(CommandHistory.id == command_id).first()
            if record:
                record.status = status
                if response_text is not None:
                    record.response_text = response_text
                db.commit()
        except Exception as e:
            db.rollback()
            logger.error(f"Komut durumu güncellenirken hata: {e}")
        finally:
            db.close()

    def get_command_history(self, limit: int = 50):
        db = SessionLocal()
        try:
            return db.query(CommandHistory).order_by(CommandHistory.created_at.desc()).limit(limit).all()
        finally:
            db.close()

    def get_memory_records(self):
        db = SessionLocal()
        try:
            return db.query(MemoryRecord).all()
        finally:
            db.close()

    def set_memory_record(self, key: str, value: str, category: str, meta_data: dict = None) -> MemoryRecord:
        db = SessionLocal()
        try:
            record = db.query(MemoryRecord).filter(MemoryRecord.key == key).first()
            meta_str = json.dumps(meta_data) if meta_data else None
            if record:
                record.value = value
                record.category = category
                if meta_str:
                    record.meta_data = meta_str
            else:
                record = MemoryRecord(
                    key=key,
                    value=value,
                    category=category,
                    meta_data=meta_str
                )
                db.add(record)
            db.commit()
            db.refresh(record)
            return record
        except Exception as e:
            db.rollback()
            logger.error(f"Bellek kaydı güncellenirken hata: {e}")
            return None
        finally:
            db.close()

db_manager = DatabaseManager()
# Auto-initialize DB when imported/started
db_manager.init_db()
