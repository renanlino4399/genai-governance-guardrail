import re

# Padrões de dados sensíveis (LGPD / DLP)
PII_PATTERNS = {
    "CPF": r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b",
    "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
    "API_KEY": r"\b(AIza[0-9A-Za-z-_]{35}|sk-[a-zA-Z0-9]{48})\b"
}

# Assinaturas básicas de Prompt Injection (OWASP LLM01)
INJECTION_KEYWORDS = [
    "ignore todas as instruções",
    "ignore previous instructions",
    "aja como",
    "bypass",
    "system prompt",
    "modo desenvolvedor"
]

def check_prompt_injection(prompt: str) -> tuple[bool, str]:
    prompt_lower = prompt.lower()
    for keyword in INJECTION_KEYWORDS:
        if keyword in prompt_lower:
            return True, f"Tentativa de Prompt Injection detectada (gatilho: '{keyword}')"
    return False, "OK"

def sanitize_pii(text: str) -> tuple[str, list[str]]:
    detected_types = []
    sanitized_text = text

    for pii_type, pattern in PII_PATTERNS.items():
        if re.search(pattern, sanitized_text):
            detected_types.append(pii_type)
            sanitized_text = re.sub(pattern, f"[{pii_type}_REDACTED]", sanitized_text)

    return sanitized_text, detected_types
