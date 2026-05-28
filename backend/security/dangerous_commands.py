import re
from typing import Tuple

DANGEROUS_PATTERNS = [
    (r"\brm\s+-rf\b", "rm -rf (Tüm dosyaları zorla silme)"),
    (r"\bformat\b", "format (Sürücü biçimlendirme)"),
    (r"\bshutdown\b", "shutdown (Sistemi kapatma/yeniden başlatma)"),
    (r"\bdel\s+/f\b", "del /f (Dosyaları zorla silme)"),
    (r"\brd\s+/s\b", "rd /s (Dizinleri alt dizinlerle silme)"),
    (r"\bmkfs\b", "mkfs (Dosya sistemi oluşturma)"),
    (r"\bdd\b", "dd (Düşük seviyeli veri kopyalama/disk silme)"),
    (r"\bkillall\b", "killall (Tüm süreçleri sonlandırma)"),
    (r"\binit\s+0\b", "init 0 (Sistemi kapatma)"),
    (r"\breboot\b", "reboot (Sistemi yeniden başlatma)"),
    (r"\bpoweroff\b", "poweroff (Sistemi kapatma)"),
]

def check_dangerous_command(command: str) -> Tuple[bool, str]:
    """
    Komutun tehlikeli olup olmadığını kontrol eder.
    Tehlikeli ise (True, Tehlike Nedeni), değilse (False, "") döner.
    """
    cmd_lower = command.lower()
    for pattern, desc in DANGEROUS_PATTERNS:
        if re.search(pattern, cmd_lower):
            return True, desc
    return False, ""
