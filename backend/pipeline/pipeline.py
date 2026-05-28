from typing import Dict, Any
from backend.core.logger import logger
from backend.core.config import settings
from backend.pipeline.preprocess import preprocess_text
from backend.ai import ai_provider
from backend.tools import tool_registry
from backend.security.dangerous_commands import check_dangerous_command
from backend.security.permissions import check_permission
from backend.security.confirmation_layer import confirmation_manager
from backend.database.database_manager import db_manager

class CommandPipeline:
    async def process_command(self, raw_command: str) -> Dict[str, Any]:
        """
        Gelen ham komutu boru hattından geçirerek çalıştırır ve sonucu döner.
        """
        logger.info(f"Komut işleme başladı: '{raw_command}'")
        
        # 1. Ön İşleme (Preprocessing)
        command_text = preprocess_text(raw_command)
        if not command_text:
            return {"success": False, "error": "Boş komut.", "response_text": "Lütfen bir komut girin."}

        # Veritabanına bekleyen (pending) olarak ekle
        db_record = db_manager.add_command_history(command_text=command_text, status="pending")
        command_id = db_record.id if db_record else None

        # 2. AI Analizi (Intent & Entity Extraction)
        tools_schema = tool_registry.get_schemas()
        analysis = await ai_provider.analyze_command(command_text, tools_schema)
        intent = analysis.get("intent", "chat")
        matched_tool_name = analysis.get("matched_tool")
        parameters = analysis.get("parameters", {})
        explanation = analysis.get("explanation", "")

        # Veritabanı kaydını güncelle
        if command_id:
            db_manager.update_command_status(command_id=command_id, status="executing", response_text=explanation)

        logger.info(f"Analiz Sonucu - Niyet: {intent}, Araç: {matched_tool_name}, Parametreler: {parameters}")

        # 3. Özel Durum: İş Akışı / Orkestrasyon (workspace_setup)
        if intent == "workspace_setup":
            try:
                from backend.orchestration.executor import workflow_executor
                db_manager.update_command_status(command_id=command_id, status="executing", response_text="Çalışma ortamı iş akışı başlatılıyor...")
                
                # Execute workspace setup workflow
                result = await workflow_executor.execute_workflow_by_trigger("çalışma ortamımı hazırla")
                
                status = "success" if result.get("success") else "failed"
                response_text = result.get("message", "İş akışı tamamlandı.")
                
                if command_id:
                    db_manager.update_command_status(command_id=command_id, status=status, response_text=response_text)
                
                return {
                    "success": result.get("success", False),
                    "intent": intent,
                    "response_text": response_text,
                    "workflow_results": result
                }
            except Exception as e:
                logger.error(f"Orkestrasyon tetiklenirken hata oluştu: {e}")
                err_msg = f"İş akışı çalıştırılırken hata: {e}"
                if command_id:
                    db_manager.update_command_status(command_id=command_id, status="failed", response_text=err_msg)
                return {"success": False, "intent": intent, "response_text": err_msg}

        # 4. Araç Eşleştirme ve Güvenlik Denetimi
        if matched_tool_name:
            tool = tool_registry.get_tool(matched_tool_name)
            if tool:
                # A. Yetki Seviyesi Kontrolü (Permission Level)
                if not check_permission(tool.permission_level):
                    err_msg = f"Güvenlik Engeli: '{tool.name}' aracını çalıştırmak için yetkiniz yetersiz. Gerekli: {tool.permission_level}"
                    if command_id:
                        db_manager.update_command_status(command_id=command_id, status="security_blocked", response_text=err_msg)
                    return {"success": False, "intent": intent, "response_text": err_msg}

                # B. Tehlikeli Komut Kontrolü (Sistem Komutları İçin)
                if tool.name == "system_command":
                    cmd_to_run = parameters.get("command", "")
                    is_dangerous, reason = check_dangerous_command(cmd_to_run)
                    if is_dangerous:
                        err_msg = f"Güvenlik Engeli: Tehlikeli komut algılandı! ({reason})"
                        logger.warning(err_msg)
                        if command_id:
                            db_manager.update_command_status(command_id=command_id, status="security_blocked", response_text=err_msg)
                        return {"success": False, "intent": intent, "response_text": err_msg}

                # C. Kullanıcı Onay Katmanı (Confirmation Layer)
                # HIGH seviyeli araçlar veya konfigürasyonda zorunlu tutulmuşsa onay iste
                requires_conf = (tool.permission_level == "HIGH") or (settings.require_confirmation and tool.permission_level == "MEDIUM")
                if requires_conf:
                    logger.info(f"Onay katmanı tetikleniyor: {tool.name}")
                    details = f"Araç: {tool.name}\nParametreler: {parameters}\nAçıklama: {explanation}"
                    approved = await confirmation_manager.request_confirmation(tool.name, details)
                    if not approved:
                        err_msg = "İşlem kullanıcı tarafından onaylanmadı veya zaman aşımına uğradı."
                        if command_id:
                            db_manager.update_command_status(command_id=command_id, status="security_blocked", response_text=err_msg)
                        return {"success": False, "intent": intent, "response_text": err_msg}

                # D. Aracı Çalıştır
                logger.info(f"Araç çalıştırılıyor: {tool.name}")
                result = await tool.execute(**parameters)
                
                status = "success" if result.get("success") else "failed"
                response_text = result.get("message") or result.get("error") or "Araç yürütüldü."
                
                if command_id:
                    db_manager.update_command_status(command_id=command_id, status=status, response_text=response_text)
                
                return {
                    "success": result.get("success", False),
                    "intent": intent,
                    "matched_tool": matched_tool_name,
                    "response_text": response_text,
                    "result": result
                }
            else:
                err_msg = f"Araç kayıt defterinde bulunamadı: {matched_tool_name}"
                if command_id:
                    db_manager.update_command_status(command_id=command_id, status="failed", response_text=err_msg)
                return {"success": False, "intent": intent, "response_text": err_msg}

        # 5. Eşleşen Araç Yoksa Sohbet Moduna Geç (Chat)
        chat_response = await ai_provider.generate(command_text)
        if command_id:
            db_manager.update_command_status(command_id=command_id, status="success", response_text=chat_response)
        
        return {
            "success": True,
            "intent": "chat",
            "response_text": chat_response
        }

command_pipeline = CommandPipeline()
