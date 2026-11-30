"""A data de cada compra no cartão de crédito no calendário (combinado em 29/11/2026): a fatura do banco manda.
1. a fatura do banco (o dia em que o cartão foi cobrado): quando a fatura sobe, a compra vai para esse dia;
2. antes dela: nas lojas online (Amazon, Shopee, Mercado Livre, TikTok Shop) o dia do pedido do e-mail; nas outras, a data
   que a compra já tem (a da nota, do pagamento pelo telefone ou a lançada à mão). A data da nota não muda o dia na loja online.
Pix, débito, dinheiro e afins não mudam. c["datas"] guarda o pedido, a compra e a cobrança para a ficha mostrar."""
from __future__ import annotations

from typing import Any

import re

from .base import norm_txt
from .pagamentos import _tipo_pag

_ONLINE = re.compile(r"AMAZON|AMAZONMKTPLC|SHOPEE|MERCADO ?LIVRE|MERCADOLIVRE|EBAZAR|TIKTOK|TIK TOK")


def _dia(s: Any) -> str:
    s = str(s or "")[:10]
    return s if len(s) == 10 and s[4] == "-" and s[7] == "-" else ""


def _no_credito(c: dict[str, Any]) -> bool:
    pgs = (c.get("cobrado") or {}).get("pagamentos") or c.get("pagamentos") or []
    return any(_tipo_pag(p) == "Crédito" for p in pgs)


def _online(c: dict[str, Any], desc_fatura: str) -> bool:
    """Compra numa das lojas online: pelo pedido do e-mail, pelo nome da loja na nota ou pelo texto da linha da fatura."""
    txt = " ".join([str((c.get("pedido") or {}).get("loja") or ""), str((c.get("loja") or {}).get("nome") or ""), desc_fatura])
    return bool(_ONLINE.search(norm_txt(txt)))


def alinhar_datas(db: dict[str, Any]) -> int:
    """Ajusta data_compra de todas as compras pela regra acima e guarda o histórico. Devolve quantas mudaram de dia."""
    cobranca: dict[str, str] = {}
    desc: dict[str, str] = {}
    for f in (db.get("faturas_banco") or {}).values():
        for l in f.get("linhas") or []:
            cid, d = l.get("compra"), _dia(l.get("data"))
            if cid and d and (l.get("tipo") or "compra") == "compra" and (cid not in cobranca or d < cobranca[cid]):
                cobranca[cid], desc[cid] = d, str(l.get("descricao") or "")
    pedidos = {p["id"]: p for p in db.get("pedidos") or [] if p.get("id")}
    mudou = 0
    for c in db.get("compras") or []:
        if c.get("moeda"):
            continue
        online, d_cob = _online(c, desc.get(c["id"], "")), cobranca.get(c["id"], "")
        if not online and not (d_cob and _no_credito(c)):
            continue  # fora da loja online, só mexe no crédito que já tem a cobrança na fatura
        ped = pedidos.get((c.get("pedido") or {}).get("id") or "")
        d_ped = _dia((ped or {}).get("pago_em") or (ped or {}).get("data")) if ped else (_dia(c.get("emissao")) if c.get("via") == "pedido" else "")
        d_orig = "" if (online and d_ped) else _dia((c.get("datas") or {}).get("compra") or c.get("data_compra") or c.get("emissao"))  # a data de antes da fatura
        hist = {k: v for k, v in (("pedido", d_ped), ("compra", d_orig), ("cobranca", d_cob)) if v}
        if hist:
            c["datas"] = hist
        else:
            c.pop("datas", None)
        alvo = d_cob or d_ped
        if not alvo:
            continue  # sem pedido e sem fatura: fica com a data que já tem
        antes = _dia(c.get("data_compra") or c.get("emissao"))
        if alvo == _dia(c.get("emissao")):
            c.pop("data_compra", None)
        else:
            c["data_compra"] = alvo
        if alvo != antes:
            mudou += 1
    return mudou
