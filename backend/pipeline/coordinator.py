import asyncio
from typing import Dict, Any, Callable, Awaitable
from backend.pipeline.preprocess import preprocess_text
from backend.pipeline.intent_detector import intent_detector
from backend.pipeline.entity_extractor import entity_extractor
from backend.pipeline.tool_matcher import tool_matcher
from backend.pipeline.response_builder import response_builder
from backend.pipeline.planner_bridge import planner_bridge
from backend.security.permissions import validate_tool_permission
from backend.security.dangerous_commands import check_dangerous_command
from backend.security.confirmation_layer import confirmation_layer
from backend.database.database_manager import db_manager
from backend.core.logger import logger

class CommandPipelineCoordinator:
    async def process_command(
        self, 
        command_text: str, 
        status_callback: Callable[[Dict[str, Any]], Awaitable[None]]
    ) -> Dict[str, Any]:
        """
        Gelen ham komutu boru hattından geçirerek işler ve sonucu döner.
        """
        logger.info(f"Komut işleme başladı: '{command_text}'")
        
        # Add to database history as pending
        history_record = db_manager.add_command_history(command_text=command_text, status="executing")
        command_id = history_record.id if history_record else None

        # 1. Preprocessing
        cleaned_text = preprocess_text(command_text)
        
        # 2. Intent Detection
        intent, confidence = intent_detector.detect_intent(cleaned_text)
        if history_record and command_id:
            db_manager.update_command_status(command_id=command_id, status="executing", response_text=f"Intent: {intent}")

        # 3. Task Planning (if workflow)
        if intent == "workflow_trigger":
            await status_callback({
                "type": "workflow_start",
                "message": "İş akışı planlanıyor..."
            })
            
            # Run workflow graph
            result = await planner_bridge.run_planned_workflow(cleaned_text, status_callback)
            
            if result and result.get("success", False):
                resp = "İş akışı başarıyla tamamlandı."
                if command_id:
                    db_manager.update_command_status(command_id=command_id, status="success", response_text=resp)
                return {"type": "response", "message": resp, "intent": intent}
            else:
                err_msg = result.get("message", "İş akışı sırasında hata.") if result else "Plan oluşturulamadı."
                if command_id:
                    db_manager.update_command_status(command_id=command_id, status="failed", response_text=err_msg)
                return {"type": "response", "message": f"Hata: {err_msg}", "intent": intent}

        # 4. Entity Extraction
        entities = entity_extractor.extract_entities(cleaned_text, intent)

        if intent == "unknown":
            resp = response_builder.build_unknown_response(command_text)
            if command_id:
                db_manager.update_command_status(command_id=command_id, status="failed", response_text=resp)
            return {"type": "response", "message": resp, "intent": intent}

        # 5. Tool Matching
        tool = tool_matcher.match_tool(intent)
        if not tool:
            resp = f"Hata: Niyet '{intent}' için uygun araç bulunamadı."
            if command_id:
                db_manager.update_command_status(command_id=command_id, status="failed", response_text=resp)
            return {"type": "response", "message": resp, "intent": intent}

        # 6. Security Layer: Dangerous commands check on parameters
        if "command" in entities:
            is_dangerous, danger_msg = check_dangerous_command(entities["command"])
            if is_dangerous:
                resp = response_builder.build_security_block_response(danger_msg)
                logger.warning(f"Kritik Güvenlik Engeli: {danger_msg}")
                if command_id:
                    db_manager.update_command_status(command_id=command_id, status="security_blocked", response_text=resp)
                return {"type": "response", "message": resp, "intent": intent}

        # 7. Security Layer: Permissions check
        allowed, perm_msg = validate_tool_permission(tool.name, tool.permission_level)
        if not allowed:
            resp = response_builder.build_security_block_response(perm_msg)
            if command_id:
                db_manager.update_command_status(command_id=command_id, status="security_blocked", response_text=resp)
            return {"type": "response", "message": resp, "intent": intent}

        # 8. Execution with confirmation check
        # High permission tools will require confirmation if global setting is true
        from backend.core.config import settings
        if tool.permission_level == "HIGH" and settings.require_confirmation:
            # Action callback to run the actual tool after confirmation
            async def resume_execution(confirmed: bool) -> Dict[str, Any]:
                if not confirmed:
                    if command_id:
                        db_manager.update_command_status(command_id=command_id, status="failed", response_text="Kullanıcı işlemi reddetti.")
                    return {"type": "response", "message": "İşlem kullanıcı tarafından reddedildi.", "intent": intent}
                
                # Execute tool
                tool_res = await tool.execute(**entities)
                resp_text = response_builder.build_response(intent, tool_res)
                if command_id:
                    db_manager.update_command_status(
                        command_id=command_id, 
                        status="success" if tool_res.get("success", False) else "failed",
                        response_text=resp_text
                    )
                return {"type": "response", "message": resp_text, "intent": intent, "data": tool_res.get("data")}

            # Create confirmation request
            details = f"'{tool.name}' aracı çalıştırılmak üzere. Parametreler: {entities}"
            tx_id = confirmation_layer.request_confirmation(
                action_name=tool.name,
                details=details,
                resume_callback=resume_execution
            )
            
            # Inform websocket client that approval is pending
            return {
                "type": "awaiting_confirmation",
                "transaction_id": tx_id,
                "message": f"Bu işlem yüksek yetki (HIGH) gerektiriyor. Onaylıyor musunuz?",
                "details": details,
                "intent": intent
            }

        # Normal execution (LOW / MEDIUM and confirmation not required)
        try:
            tool_res = await tool.execute(**entities)
            resp_text = response_builder.build_response(intent, tool_res)
            
            if command_id:
                db_manager.update_command_status(
                    command_id=command_id, 
                    status="success" if tool_res.get("success", False) else "failed",
                    response_text=resp_text
                )
                
            return {
                "type": "response",
                "message": resp_text,
                "intent": intent,
                "data": tool_res.get("data")
            }
        except Exception as e:
            err_msg = f"Araç çalıştırılırken beklenmeyen hata: {str(e)}"
            logger.error(err_msg)
            if command_id:
                db_manager.update_command_status(command_id=command_id, status="failed", response_text=err_msg)
            return {"type": "response", "message": err_msg, "intent": intent}

pipeline_coordinator = CommandPipelineCoordinator()
