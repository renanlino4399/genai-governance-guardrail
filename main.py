import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from guardrails import check_prompt_injection, sanitize_pii
from auditor import log_event

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SYSTEM_POLICY = """
Você é um assistente corporativo interno. 
Responda apenas perguntas sobre processos internos, tecnologia e produtividade.
Nunca invente políticas da empresa. Se não souber, diga que não possui a informação.
"""

def process_request(user_prompt: str):
    start_time = time.time()

    # 1. Controle Preventivo: Anti-Prompt Injection (OWASP LLM01)
    is_injection, reason = check_prompt_injection(user_prompt)
    if is_injection:
        log_event("INPUT_VALIDATION", "BLOCKED", {"reason": reason, "raw_length": len(user_prompt)})
        print(f"\n[BLOQUEIO DE SEGURANÇA] {reason}")
        return

    # 2. Controle de Privacidade: Sanitização de PII / LGPD (OWASP LLM06)
    clean_prompt, pii_found = sanitize_pii(user_prompt)
    if pii_found:
        print(f"\n[ALERTA DLP/LGPD] Dados sensíveis mascarados antes do envio: {pii_found}")

    # 3. Execução Controlada na API do Gemini
    try:
        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=clean_prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_POLICY,
                temperature=0.2,
                max_output_tokens=500
            )
        )
        output_text = response.text

        # 4. Controle de Saída: Garantir que o modelo não vazou PII
        final_output, output_pii = sanitize_pii(output_text)
        latency_ms = round((time.time() - start_time) * 1000, 2)

        log_event("LLM_INFERENCE", "APPROVED", {
            "model": "gemini-3.8-flash",
            "pii_masked_input": pii_found,
            "pii_masked_output": output_pii,
            "latency_ms": latency_ms
        })

        print(f"\n[RESPOSTA SEGURA]\n{final_output}")

    except Exception as e:
        log_event("LLM_INFERENCE", "ERROR", {"error": str(e)})
        print(f"\n[ERRO OPERACIONAL] Falha na chamada da API: {e}")

if __name__ == "__main__":
    print("=== GenAI Governance Guardrail CLI (Digite 'sair' para encerrar) ===")
    while True:
        prompt = input("\nPrompt > ")
        if prompt.lower() == "sair":
            break
        process_request(prompt)
