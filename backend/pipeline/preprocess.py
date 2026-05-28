import re

def preprocess_text(text: str) -> str:
    """
    Gelen metni temizler, gereksiz boşlukları atar ve
    standartlaştırma işlemleri uygular.
    """
    if not text:
        return ""
    
    # Trim leading/trailing whitespace
    text = text.strip()
    
    # Replace multiple spaces with a single space
    text = re.sub(r"\s+", " ", text)
    
    return text
