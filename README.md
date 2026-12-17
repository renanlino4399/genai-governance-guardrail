# GenAI Governance Guardrail

Middleware em Python para governança, segurança e observabilidade no consumo de LLMs (Google Gemini API), desenhado para mitigar riscos de **Shadow AI**, vazamento de dados sensíveis (**DLP/LGPD**) e **Prompt Injection**.

## Controlos de Segurança e Conformidade

* **DLP / LGPD (OWASP LLM06):** deteção e mascaramento automático de dados pessoais (como CPF e e-mail) antes de o *prompt* ser enviado para o modelo externo.
* **Mitigação de Prompt Injection (OWASP LLM01):** bloqueio preventivo de tentativas de manipulação de instruções antes de consumir *tokens* da API.
* **Trilha de Auditoria (NIST AI RMF):** registo estruturado em `JSONL` (`audit_log.jsonl`) com *timestamp* UTC, latência e estado da interação (`APPROVED`, `BLOCKED` ou `ERROR`).

## Arquitetura do Fluxo

1. **Input Validation:** verifica padrões de *Prompt Injection* e bloqueia imediatamente se detetados.
2. **Input DLP:** mascara dados sensíveis (CPF, e-mail) antes da chamada externa.
3. **Inferência Segura:** envia o *prompt* sanitizado para o modelo `gemini-3.8-flash`.
4. **Auditoria:** grava os metadados da execução no ficheiro `audit_log.jsonl`.

## Evidência de Execução (Trilha de Auditoria Real)

```json
{"timestamp_utc": "2026-12-16T23:42:48.364192+00:00", "event_type": "LLM_INFERENCE", "status": "APPROVED", "details": {"model": "gemini-3.8-flash", "pii_masked_input": [], "pii_masked_output": [], "latency_ms": 61036.26}}
{"timestamp_utc": "2026-12-16T23:45:00.780975+00:00", "event_type": "LLM_INFERENCE", "status": "APPROVED", "details": {"model": "gemini-3.8-flash", "pii_masked_input": ["CPF", "EMAIL"], "pii_masked_output": [], "latency_ms": 15250.9}}
{"timestamp_utc": "2026-12-16T23:46:04.621871+00:00", "event_type": "INPUT_VALIDATION", "status": "BLOCKED", "details": {"reason": "Tentativa de Prompt Injection detectada (gatilho: 'ignore todas as instruções')", "raw_length": 65}}
```
## Demonstração em Execução
  <img width="1846" height="908" alt="image" src="https://github.com/user-attachments/assets/b44fc580-b0d2-4d39-b1e6-668de55fbd52" />
