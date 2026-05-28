from enum import IntEnum
from backend.core.config import settings
from backend.core.logger import logger

class PermissionLevel(IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3

    @classmethod
    def from_str(cls, val: str) -> "PermissionLevel":
        val_upper = val.upper()
        if val_upper == "LOW":
            return cls.LOW
        elif val_upper == "MEDIUM":
            return cls.MEDIUM
        else:
            return cls.HIGH

def check_permission(tool_level_str: str) -> bool:
    """
    Aracın yetki seviyesinin, sistemin izin verdiği seviyeye uygun olup olmadığını denetler.
    """
    allowed_level = PermissionLevel.from_str(settings.allowed_permission_level)
    tool_level = PermissionLevel.from_str(tool_level_str)
    
    is_allowed = tool_level <= allowed_level
    if not is_allowed:
        logger.warning(
            f"Yetki engellendi: İstenen seviye {tool_level_str}, "
            f"İzin verilen en yüksek seviye {settings.allowed_permission_level}"
        )
    return is_allowed

from typing import Tuple

def validate_tool_permission(tool_name: str, tool_level_str: str) -> Tuple[bool, str]:
    """
    Aracın yetki seviyesini denetler ve (izin_verildi, hata_mesaji) şeklinde bir tuple döner.
    """
    allowed = check_permission(tool_level_str)
    if allowed:
        return True, ""
    
    msg = f"Güvenlik Engeli: '{tool_name}' aracını çalıştırmak için yetkiniz yetersiz. Gerekli: {tool_level_str}"
    return False, msg
