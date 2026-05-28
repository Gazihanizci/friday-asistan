import asyncio
import uuid
from typing import Dict, Callable, Any, Optional
from backend.core.logger import logger

class ConfirmationManager:
    def __init__(self):
        # Maps confirmation_id to asyncio.Future (for future-based flow)
        self._pending: Dict[str, asyncio.Future] = {}
        # Maps confirmation_id to Callable[[bool], Awaitable[Any]] (for callback-based flow)
        self._callbacks: Dict[str, Callable] = {}
        # Callback to send websocket message to frontend, set by websocket manager
        self.send_callback: Optional[Callable[[str, dict], Any]] = None

    def request_confirmation(
        self, 
        action_name: str, 
        details: str, 
        resume_callback: Optional[Callable] = None
    ) -> Any:
        """
        Kullanıcıdan bir işlem için onay ister.
        resume_callback varsa (callback-based), asenkron olarak kaydeder ve hemen ID'yi döner.
        resume_callback yoksa (future-based), bir coroutine döner ve çağrıcı tarafından await edilmelidir.
        """
        confirmation_id = str(uuid.uuid4())

        if resume_callback is not None:
            # Callback-based flow: return confirmation_id immediately, run websocket send in task
            self._callbacks[confirmation_id] = resume_callback
            logger.info(f"Onay bekleniyor (ID: {confirmation_id}) [Callback-based]: {action_name} - {details}")

            if self.send_callback:
                try:
                    # send_callback might be a coroutine function, so schedule it in the loop
                    loop = asyncio.get_running_loop()
                    if loop.is_running():
                        loop.create_task(self.send_callback(confirmation_id, {
                            "type": "confirmation_request",
                            "id": confirmation_id,
                            "action": action_name,
                            "details": details
                        }))
                except Exception as e:
                    logger.error(f"Onay isteği gönderilirken hata: {e}")
            else:
                logger.warning("Websocket onay callback kayıtlı değil.")

            return confirmation_id

        else:
            # Future-based flow: return a coroutine that blocks/waits for resolution
            async def _async_flow():
                future = asyncio.get_running_loop().create_future()
                self._pending[confirmation_id] = future

                logger.info(f"Onay bekleniyor (ID: {confirmation_id}) [Future-based]: {action_name} - {details}")

                if self.send_callback:
                    try:
                        await self.send_callback(confirmation_id, {
                            "type": "confirmation_request",
                            "id": confirmation_id,
                            "action": action_name,
                            "details": details
                        })
                    except Exception as e:
                        logger.error(f"Onay isteği gönderilirken hata: {e}")
                        self._pending.pop(confirmation_id, None)
                        return False
                else:
                    logger.warning("Websocket onay callback kayıtlı değil, otomatik reddediliyor.")
                    self._pending.pop(confirmation_id, None)
                    return False

                try:
                    approved = await asyncio.wait_for(future, timeout=30.0)
                    logger.info(f"Onay sonucu alındı (ID: {confirmation_id}): {approved}")
                    return approved
                except asyncio.TimeoutError:
                    logger.warning(f"Onay isteği zaman aşımına uğradı (ID: {confirmation_id})")
                    return False
                finally:
                    self._pending.pop(confirmation_id, None)

            return _async_flow()

    def resolve_confirmation(self, confirmation_id: str, approved: bool) -> Any:
        """
        Frontend'den gelen onay cevabını işler.
        Callback-based akışta bir coroutine döner (böylece await edilebilir).
        Future-based akışta geleceği senkron olarak çözer.
        """
        if confirmation_id in self._callbacks:
            # Callback-based resolution: return an awaitable coroutine
            async def _async_resolve():
                callback = self._callbacks.pop(confirmation_id, None)
                if callback:
                    try:
                        res_packet = await callback(approved)
                        return True, res_packet
                    except Exception as e:
                        logger.error(f"Onay callback yürütülürken hata: {e}")
                        return False, str(e)
                return False, "Callback bulunamadı veya daha önce çalıştırıldı."
            return _async_resolve()

        elif confirmation_id in self._pending:
            # Future-based resolution: resolve synchronously
            future = self._pending[confirmation_id]
            if not future.done():
                future.set_result(approved)
                logger.info(f"Onay çözüldü (ID: {confirmation_id}): {'ONAYLANDI' if approved else 'REDDEDİLDİ'}")
            return None

        else:
            logger.warning(f"Bilinmeyen veya süresi geçmiş onay ID'si: {confirmation_id}")
            async def _dummy_resolve():
                return False, "Bilinmeyen veya süresi geçmiş onay ID'si"
            return _dummy_resolve()

confirmation_manager = ConfirmationManager()
confirmation_layer = confirmation_manager
