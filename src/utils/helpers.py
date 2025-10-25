import os, re, math, asyncio
import pandas as pd
from typing import Optional, Literal
from pydantic import BaseModel, Field
from tqdm import tqdm
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
load_dotenv()

API_KEY = os.getenv("api_key_openai")

# -----------------------
# Configurações principais
# -----------------------
LLM_MODEL = "gpt-4o-mini"
LLM_TEMPERATURE = 0.0
MAX_CONCURRENCY = 6  # ajuste se tomar 429

CATEGORIES = [
    "Alimentação","Transporte","Moradia","Saúde","Educação",
    "Lazer","Compras","Serviços","Tarifas/Taxas","Transferência",
    "Renda/Crédito","Investimentos","Impostos/Tributos","Outros"
]

MCC_MAP = {
    5411: "Alimentação",
    5812: "Alimentação",
    5814: "Alimentação",
    4111: "Transporte",
    5541: "Transporte",
    4814: "Serviços",
    4899: "Serviços",
    4900: "Moradia",
    6300: "Seguros",
}

class TxnClass(BaseModel):
    classificacao: Literal[
        "Alimentação","Transporte","Moradia","Saúde","Educação",
        "Lazer","Compras","Serviços","Tarifas/Taxas","Transferência",
        "Renda/Crédito","Investimentos","Impostos/Tributos","Outros"
    ] = Field(..., description="Categoria principal.")
    subcategoria: Optional[str] = Field(None, description="Subcategoria curta, se fizer sentido.")
    confianca: float = Field(..., ge=0.0, le=1.0, description="Confiança (0-1).")
    explicacao: Optional[str] = Field(None, description="Racional curto.")

SYSTEM = f"""
Você é um classificador financeiro (pt-BR). Categorize transações bancárias Nubank.
Use exatamente um rótulo dentre: {CATEGORIES}.
(Regras resumidas...)
"""

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM),
    ("human", "Classifique a transação a seguir.\n\nJSON:\n{tx_json}\n")
])

def _ensure_api_key(api_key: Optional[str] = None) -> str:
    """Retorna a chave: parâmetro > API_KEY variável no arquivo > env api_key_openai"""
    k = api_key or API_KEY or os.environ.get("api_key_openai")
    if not k:
        raise RuntimeError(
            "api_key_openai não definida. Defina api_key_openai no ambiente, "
            "ou atribua a variável API_KEY neste arquivo (apenas para testes)."
        )
    return k

def build_chain(api_key: Optional[str] = None):
    key = _ensure_api_key(api_key)
    llm = ChatOpenAI(model=LLM_MODEL, temperature=LLM_TEMPERATURE, api_key=key)
    chain = (prompt | llm.with_structured_output(TxnClass))
    return chain

# constrói o chain usando a chave disponível
_chain = build_chain()

def _to_float(x):
    try:
        return float(x)
    except Exception:
        return math.nan

def _pre_rules(row: pd.Series):
    desc = str(row.get("descricao", "") or "").lower()
    favorecido = str(row.get("favorecido", "") or "").lower()
    tipo = str(row.get("tipo_transacao", "") or "").lower()
    mcc = row.get("cod_mcc", None)
    try:
        mcc = int(mcc) if pd.notna(mcc) else None
    except Exception:
        mcc = None

    if mcc in MCC_MAP:
        cat = MCC_MAP[mcc]
        if cat == "Seguros":
            cat = "Serviços"
        return dict(classificacao=cat, subcategoria=f"MCC {mcc}", confianca=0.9, explicacao="Mapeado por MCC")

    if any(k in desc for k in ["pix", "transferência", "transferencia"]) or any(k in favorecido for k in ["pix","nubank"]):
        if not re.search(r"mercado|supermerc|restaurante|ifood|uber|posto|combust", desc):
            return dict(classificacao="Transferência", subcategoria="PIX/TEF", confianca=0.85, explicacao="Indício claro de transferência")

    if re.search(r"tarifa|anuidade|iof|juros|encargo|taxa", desc):
        return dict(classificacao="Tarifas/Taxas", subcategoria=None, confianca=0.9, explicacao="Tarifa/encargo identificado")

    if tipo == "credit" and re.search(r"sal[aá]rio|folha|provent|reembolso|dep[oó]sito|receb|cashback", desc):
        return dict(classificacao="Renda/Crédito", subcategoria=None, confianca=0.85, explicacao="Crédito recorrente/depósito")

    if re.search(r"nuinvest|corretora|aplic|rendimento|cdb|tesouro|fundo", desc):
        return dict(classificacao="Investimentos", subcategoria=None, confianca=0.8, explicacao="Palavras-chave de investimentos")

    if re.search(r"condom|aluguel|energia|copasa|saneamento|internet|vivo fibra|claro net|oi fibra|celesc|cemig|enel|cpfl", desc):
        return dict(classificacao="Moradia", subcategoria="Contas/Utilities", confianca=0.8, explicacao="Despesa de moradia")

    return None

def _row_to_tx_json(row: pd.Series) -> dict:
    return {
        "descricao": str(row.get("descricao", ""))[:400],
        "favorecido": str(row.get("favorecido", ""))[:120],
        "valor": _to_float(row.get("valor", 0.0)),
        "tipo_transacao": str(row.get("tipo_transacao", "")),
        "data": str(row.get("data", "")),
        "cod_mcc": None if pd.isna(row.get("cod_mcc", None)) else str(row.get("cod_mcc")),
        "origem": None if pd.isna(row.get("origem", None)) else str(row.get("origem")),
    }

async def _classify_one(tx_json: dict) -> TxnClass:
    return await _chain.ainvoke({"tx_json": tx_json})

async def _gather_limit(coros, limit: int):
    sem = asyncio.Semaphore(limit)
    async def run(c):
        async with sem:
            return await c
    return await asyncio.gather(*(run(c) for c in coros))

async def classificar_transacoes_df(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in ["classificacao","subcategoria","confianca","explicacao"]:
        if col not in df.columns:
            df[col] = None

    mask_sem_class = df["classificacao"].isna()
    for idx in df.index[mask_sem_class]:
        pr = _pre_rules(df.loc[idx])
        if pr:
            df.loc[idx, ["classificacao","subcategoria","confianca","explicacao"]] = [
                pr["classificacao"], pr.get("subcategoria"), pr.get("confianca"), pr.get("explicacao")
            ]

    pend_mask = df["classificacao"].isna()
    idxs = list(df.index[pend_mask])
    if idxs:
        payloads = [_row_to_tx_json(df.loc[i]) for i in idxs]
        tasks = [_classify_one(p) for p in payloads]

        results = []
        for start in tqdm(range(0, len(tasks), 200), desc="Classificando (LLM)"):
            chunk = tasks[start:start+200]
            out = await _gather_limit(chunk, MAX_CONCURRENCY)
            results.extend(out)

        for i, res in zip(idxs, results):
            df.loc[i, ["classificacao","subcategoria","confianca","explicacao"]] = [
                res.classificacao, res.subcategoria, res.confianca, res.explicacao
            ]

    return df

def classificar(df: pd.DataFrame) -> pd.DataFrame:
    coro = classificar_transacoes_df(df)
    try:
        return asyncio.run(coro)
    except RuntimeError as e:
        if "running event loop" in str(e).lower():
            import nest_asyncio
            nest_asyncio.apply()
            loop = asyncio.get_event_loop()
            return loop.run_until_complete(coro)
        raise
