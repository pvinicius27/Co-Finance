"""O que chegou pelo celular (Atalho do iPhone, HTTP Shortcuts do Android) e não foi lido: o print do Mercado Livre, o link
do cupom. Fica guardado (pasta privada dos dados, os 20 últimos) e aparece no sino com o motivo; "Tentar de novo" lê outra
vez sem a pessoa mandar de novo (depois de uma correção do leitor, por exemplo)."""
from __future__ import annotations

import json
import re
from datetime import datetime
from typing import Any

from .base import Falha, now_iso
from .config import DATA_DIR
from .dados import file_lock, load_db, save_db

PASTA = DATA_DIR / "nao_lidas"
MAXIMO = 20
ORIGENS = {"print": "Print do Mercado Livre", "registrar": "Cupom fiscal"}


def _arquivo(nid: str):
    return PASTA / f"{re.sub(r'[^\w-]', '', nid)}.json"


def _inicio(pedido: dict[str, Any]) -> str:
    t = str(pedido.get("texto") or pedido.get("url") or "")
    return re.sub(r"\s+", " ", t).strip()[:120]


def _origem(pedido: dict[str, Any]) -> str:
    return "print" if pedido.get("via") == "print" else "registrar"


def guardar(pedido: dict[str, Any], motivo: str, quem: str = "") -> str:
    """Guarda o pedido que falhou e põe no sino. Devolve o id."""
    nid = f"nl{datetime.now():%Y%m%d%H%M%S%f}"
    PASTA.mkdir(parents=True, exist_ok=True)
    _arquivo(nid).write_text(json.dumps(pedido, ensure_ascii=False), encoding="utf-8")
    with file_lock():
        db = load_db()
        lista = db.setdefault("nao_lidas", [])
        lista.append({"id": nid, "em": now_iso(), "quem": quem, "origem": _origem(pedido), "motivo": str(motivo)[:300],
                      "inicio": _inicio(pedido)})
        while len(lista) > MAXIMO:
            velho = lista.pop(0)
            _arquivo(velho["id"]).unlink(missing_ok=True)
        save_db(db)
    return nid


def para_o_sino(db: dict[str, Any]) -> list[dict[str, Any]]:
    return [{**x, "nome": ORIGENS.get(x.get("origem"), "Envio")} for x in db.get("nao_lidas") or []]


def _tirar(nid: str) -> None:
    with file_lock():
        db = load_db()
        antes = len(db.get("nao_lidas") or [])
        db["nao_lidas"] = [x for x in db.get("nao_lidas") or [] if x["id"] != nid]
        if len(db["nao_lidas"]) != antes:
            save_db(db)
    _arquivo(nid).unlink(missing_ok=True)


def nao_lida(p: dict[str, Any]) -> dict[str, Any]:
    """{id, decisao: "repetir" | "descartar"}."""
    nid = str(p.get("id") or "")
    with file_lock():
        db = load_db()
        item = next((x for x in db.get("nao_lidas") or [] if x["id"] == nid), None)
    if not item:
        raise Falha("Esse envio não está mais guardado.")
    if p.get("decisao") == "descartar":
        _tirar(nid)
        return {"ok": True, "status": "descartado", "mensagem": "Envio descartado."}
    if p.get("decisao") != "repetir":
        raise Falha("Escolha Tentar de novo ou Descartar.")
    try:
        pedido = json.loads(_arquivo(nid).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        _tirar(nid)
        raise Falha("O conteúdo desse envio se perdeu. Mande de novo pelo celular.")
    from .principal import executar
    r = executar(pedido)
    if r.get("ok") is False or r.get("status") == "erro":
        with file_lock():
            db = load_db()
            for x in db.get("nao_lidas") or []:
                if x["id"] == nid:
                    x["motivo"], x["tentado_em"] = str(r.get("mensagem") or "")[:300], now_iso()
            save_db(db)
        raise Falha(f"Ainda não consegui ler. {r.get('mensagem') or ''}".strip())
    _tirar(nid)
    return {**r, "ok": True}
