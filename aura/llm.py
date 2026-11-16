"""Chave, chamada ao modelo com tolerancia a cota e calculo de custo."""

import os, time


def obter_chave(nome: str) -> str:
    """Le um segredo dos Secrets do Colab; fora do Colab, do ambiente ou do .env."""
    try:
        from google.colab import userdata
        return userdata.get(nome)
    except ImportError:
        pass
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    valor = os.getenv(nome)
    if not valor:
        raise RuntimeError(f"Defina {nome} nos Secrets do Colab, no ambiente ou no .env.")
    return valor


LLM_BASE_URL = "https://api.groq.com/openai/v1"
LLM_MODEL = "openai/gpt-oss-20b"

# Preco publicado em console.groq.com/pricing, copiado do exemplar do professor.
# Dolares por MILHAO de tokens.
PRECOS = {
    "openai/gpt-oss-20b":  {"entrada": 0.075, "saida": 0.30},
    "openai/gpt-oss-120b": {"entrada": 0.150, "saida": 0.60},
}
TPM = 8_000

_cliente = None

# Erros 400 de ferramenta malformada que uma nova tentativa resolveu.
# Entram no rastro: sao custo e fragilidade reais do agente.
FALHAS_RECUPERADAS = []


def definir_cliente(novo) -> None:
    """Troca o cliente. Os autotestes usam isto para simular o modelo sem rede."""
    global _cliente
    _cliente = novo


def obter_cliente():
    """Cria o cliente so na primeira chamada: autoteste nao precisa de chave."""
    global _cliente
    if _cliente is None:
        from openai import OpenAI
        _cliente = OpenAI(base_url=LLM_BASE_URL, api_key=obter_chave("GROQ_API_KEY"))
    return _cliente


def _espera_sugerida(erro, padrao: float) -> float:
    """Le o cabecalho retry-after, se o provedor mandou. Senao usa o padrao."""
    try:
        cab = getattr(getattr(erro, "response", None), "headers", {}) or {}
        v = cab.get("retry-after") or cab.get("Retry-After")
        if v:
            return float(v)
    except (TypeError, ValueError):
        pass
    return padrao


def chamar(mensagens: list, temperatura: float = 0.0, tentativas: int = 5,
           max_tokens: int = 1200, **extra):
    """Chama o modelo tolerando 429/5xx. O modelo nunca muda: a variavel e a forma."""
    espera = 2.0
    for t in range(tentativas):
        try:
            r = obter_cliente().chat.completions.create(
                model=LLM_MODEL, messages=mensagens,
                temperature=temperatura, max_tokens=max_tokens, **extra)
            if r.choices[0].finish_reason == "length":
                print("  [AVISO: resposta CORTADA por max_tokens.]")
            return r
        except Exception as e:
            codigo = getattr(e, "status_code", None)
            # 400 em que o PROVEDOR nao conseguiu ler a saida do modelo.
            # E falha transitoria de formato, como o 429: tentar de novo nao
            # muda o experimento, e cada ocorrencia fica registrada.
            ferramenta_malformada = codigo == 400 and any(
                c in str(e) for c in ("tool_use_failed", "output_parse_failed"))
            if not (codigo in (429, 500, 502, 503, 504) or ferramenta_malformada)                     or t == tentativas - 1:
                raise
            if ferramenta_malformada:
                FALHAS_RECUPERADAS.append(str(e)[:300])
            pausa = _espera_sugerida(e, espera)
            motivo = "saida malformada do modelo" if ferramenta_malformada else codigo
            print(f"  [{motivo}] tentando de novo em {pausa:.0f}s")
            time.sleep(pausa)
            espera *= 2
    raise RuntimeError("todas as tentativas falharam")


def custo_dolares(prompt_tokens: int, completion_tokens: int,
                  modelo: str = LLM_MODEL) -> float:
    tabela = PRECOS[modelo]
    return (prompt_tokens * tabela["entrada"]
            + completion_tokens * tabela["saida"]) / 1_000_000
