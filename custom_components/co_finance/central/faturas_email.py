"""Faturas de cartão que chegam por e-mail com o PDF (muitas vezes com senha). A integração pega o anexo na caixa do
CoFinance (⚙ › Pedidos online) e guarda o PDF como veio, numa pasta privada dos dados. O sino mostra a fatura e pede a
senha; o PDF é aberto no navegador (o mesmo leitor das faturas pela tela) e entra na leitura de fatura de sempre.
A senha não é gravada em lugar nenhum: só serve para abrir o PDF naquele momento."""
from __future__ import annotations

import base64
import binascii
import hashlib
import html
import re
import unicodedata
from datetime import datetime
from typing import Any

from .base import Falha, now_iso
from .config import DATA_DIR
from .dados import file_lock, load_db, save_db

PASTA = DATA_DIR / "faturas_email"
MAXIMO = 12  # faturas esperando no sino (a mais velha sai)
VISTAS = 300  # e-mails de fatura já tratados (a integração revê os últimos da caixa a cada e-mail novo)
PEDACO = 400_000  # caracteres de base64 por resposta, para o navegador baixar o PDF
TAMANHO_MAX = 15 * 1024 * 1024

# nomes de bancos e emissores (públicos), só para o título no sino; o que não casar fica "Cartão"
_BANCOS = [(r"santander", "Santander"), (r"\bitau\b|itaucard", "Itaú"), (r"banco do brasil|\bbb\b|ourocard", "Banco do Brasil"),
           (r"bradesco", "Bradesco"), (r"\bcaixa\b", "Caixa"), (r"nubank", "Nubank"), (r"banco inter\b|\binter\b", "Inter"),
           (r"\bc6\b", "C6"), (r"\bbtg\b", "BTG"), (r"mercado ?pago", "Mercado Pago"), (r"\bbrb\b", "BRB"),
           (r"sicoob", "Sicoob"), (r"sicredi", "Sicredi"), (r"porto ?(seguro|bank)", "Porto"), (r"\bxp\b", "XP")]
_CARTAO = r"cart[aã]o|cartoes|card\b|credito|visa|master|\belo\b|amex"


def _sem_acento(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s or "") if unicodedata.category(c) != "Mn").lower()


def _banco(texto: str) -> str:
    """O banco que aparece primeiro no texto (no e-mail encaminhado, o remetente original vem logo no começo)."""
    t, achados = _sem_acento(texto), []
    for rx, nome in _BANCOS:
        m = re.search(rx, t)
        if m:
            achados.append((m.start(), nome))
    return min(achados)[1] if achados else ""


def parece_fatura(remetente: str, assunto: str, arquivo: str, texto: str = "") -> bool:
    """E-mail de fatura de cartão: fala em fatura (assunto ou nome do PDF) e é de cartão ou de banco. Conta de luz ou
    de água também chega como "fatura", mas sem cartão nem banco no remetente e no assunto."""
    t = _sem_acento(f"{assunto} {arquivo}")
    if "fatura" not in t:
        return False
    tudo = _sem_acento(f"{remetente} {assunto} {arquivo} {html.unescape(texto[:3000])}")
    return bool(re.search(_CARTAO, tudo) or _banco(tudo))


_NUMEROS = {"quatro": 4, "cinco": 5, "seis": 6, "sete": 7, "oito": 8, "onze": 11}


def dica_senha(texto: str) -> str:
    """O que o e-mail diz da senha do PDF, só em quantidade de dígitos: "5 primeiros dígitos", "11 dígitos" (CPF inteiro).
    Nada do CPF em si: só a regra que o banco escreve no e-mail."""
    t = re.sub(r"\s+", " ", _sem_acento(html.unescape(texto)))
    q = r"(\d{1,2}|quatro|cinco|seis|sete|oito|onze)"
    cpf = re.search(q + r" (primeiros |ultimos )?(digitos|numeros|caracteres) (do|de seu|do seu) cpf", t) \
        or re.search(r"(primeiros|ultimos) " + q + r" (digitos|numeros|caracteres) (do|de seu|do seu) cpf", t)
    if cpf:  # "os 5 primeiros dígitos do seu CPF": é a regra da senha, mesmo sem a palavra "senha" por perto
        g = cpf.groups()
        qtd, lado = (g[0], g[1]) if g[0] not in ("primeiros", "ultimos") else (g[1], g[0])
        qtd = int(qtd) if qtd.isdigit() else _NUMEROS[qtd]
        lado = (lado or "").strip()
        if 3 <= qtd <= 11:
            return f"{qtd} {'primeiros ' if lado == 'primeiros' else 'últimos ' if lado == 'ultimos' else ''}dígitos"
    for m in re.finditer(r"senha|protegid|para abrir", t):
        w = t[max(0, m.start() - 60):m.start() + 260]
        n = re.search(r"\b(\d{1,2}|quatro|cinco|seis|sete|oito|onze) (primeiros |ultimos )?(digitos|numeros|caracteres)", w) \
            or re.search(r"\b(primeiros|ultimos) (\d{1,2}|quatro|cinco|seis|sete|oito|onze) (digitos|numeros|caracteres)", w)
        if n:
            g = n.groups()
            qtd, lado = (g[0], g[1]) if g[0] not in ("primeiros", "ultimos") else (g[1], g[0])
            qtd = int(qtd) if qtd.isdigit() else _NUMEROS[qtd]
            lado = (lado or "").strip()
            if 3 <= qtd <= 11:  # quase sempre do CPF (não precisa dizer); do cartão, diz
                cartao = " do cartão" if re.match(r" (do|de seu|do seu) cartao", w[n.end():n.end() + 20]) else ""
                return f"{qtd} {'primeiros ' if lado == 'primeiros' else 'últimos ' if lado == 'ultimos' else ''}dígitos{cartao}"
        if "cpf" in w:  # "a senha é o seu CPF (somente números)": o CPF inteiro
            return "11 dígitos"
    return ""


def chave(remetente: str, assunto: str, quando: str) -> str:
    return hashlib.sha1(f"{remetente}|{assunto}|{quando}".encode("utf-8")).hexdigest()[:16]


def _arquivo(fid: str):
    return PASTA / f"{re.sub(r'[^\w-]', '', fid)}.pdf"


def fatura_email_guardar(p: dict[str, Any]) -> dict[str, Any]:
    """Da integração: {remetente, assunto, quando, arquivo, texto (começo do corpo, só para achar o banco), conteudo?: base64 do PDF}.
    Sem conteudo: só pergunta se esse e-mail ainda precisa ser baixado (status "pedir" | "repetida" | "ignorado")."""
    remetente, assunto = str(p.get("remetente") or ""), str(p.get("assunto") or "")
    quando, arquivo = str(p.get("quando") or ""), re.sub(r"[\\/]+", "/", str(p.get("arquivo") or "")).split("/")[-1][:120]
    texto = str(p.get("texto") or "")[:20000]  # não é guardado: só serve para achar o banco e a regra da senha
    if not parece_fatura(remetente, assunto, arquivo, texto):
        return {"ok": True, "status": "ignorado"}
    ch = chave(remetente, assunto, quando)
    with file_lock():
        db = load_db()
        if ch in (db.get("faturas_email_vistas") or []):
            return {"ok": True, "status": "repetida"}
    if not p.get("conteudo"):
        return {"ok": True, "status": "pedir"}
    try:
        pdf = base64.b64decode(re.sub(r"\s", "", str(p["conteudo"])), validate=True)
    except (binascii.Error, ValueError) as e:
        raise Falha("O anexo da fatura veio num formato que não consegui abrir.") from e
    if not pdf.startswith(b"%PDF") or len(pdf) > TAMANHO_MAX:
        raise Falha("O anexo da fatura não é um PDF que eu consiga ler.")
    banco = _banco(f"{remetente} {assunto} {arquivo}") or _banco(html.unescape(texto[:3000])) or "Cartão"
    fid = f"fe{datetime.now():%Y%m%d%H%M%S%f}"
    PASTA.mkdir(parents=True, exist_ok=True)
    _arquivo(fid).write_bytes(pdf)
    item = {"id": fid, "em": now_iso(), "banco": banco, "assunto": assunto[:140], "arquivo": arquivo or f"fatura-{fid}.pdf",
            "protegida": b"/Encrypt" in pdf, "dica": dica_senha(texto)}
    with file_lock():
        db = load_db()
        vistas = db.setdefault("faturas_email_vistas", [])
        if ch in vistas:  # outro aviso de e-mail guardou no meio do caminho
            _arquivo(fid).unlink(missing_ok=True)
            return {"ok": True, "status": "repetida"}
        vistas.append(ch)
        del vistas[:-VISTAS]
        lista = db.setdefault("faturas_email", [])
        lista.append(item)
        while len(lista) > MAXIMO:
            _arquivo(lista.pop(0)["id"]).unlink(missing_ok=True)
        save_db(db)
    return {"ok": True, "status": "nova", "id": fid, "banco": banco, "protegida": item["protegida"],
            "mensagem": f"Fatura {banco} guardada para ler."}


def para_o_sino(db: dict[str, Any]) -> list[dict[str, Any]]:
    return list(db.get("faturas_email") or [])


def _tirar(fid: str) -> None:
    with file_lock():
        db = load_db()
        antes = len(db.get("faturas_email") or [])
        db["faturas_email"] = [x for x in db.get("faturas_email") or [] if x["id"] != fid]
        if len(db["faturas_email"]) != antes:
            save_db(db)
    _arquivo(fid).unlink(missing_ok=True)


def fatura_email(p: dict[str, Any]) -> dict[str, Any]:
    """Da tela: {id, decisao: "baixar" (parte: 1, 2…) | "lida" | "descartar"}."""
    fid = str(p.get("id") or "")
    with file_lock():
        db = load_db()
        item = next((x for x in db.get("faturas_email") or [] if x["id"] == fid), None)
    if not item:
        raise Falha("Essa fatura não está mais guardada.")
    decisao = p.get("decisao")
    if decisao == "baixar":
        try:
            b64 = base64.b64encode(_arquivo(fid).read_bytes()).decode("ascii")
        except OSError as e:
            _tirar(fid)
            raise Falha("O PDF dessa fatura sumiu da pasta. Tirei do sino.") from e
        total = max(1, -(-len(b64) // PEDACO))
        n = min(max(int(p.get("parte") or 1), 1), total)
        return {"ok": True, "status": "parte", "parte": n, "total": total, "dados": b64[(n - 1) * PEDACO:n * PEDACO]}
    if decisao in ("lida", "descartar"):
        _tirar(fid)
        return {"ok": True, "status": decisao, "mensagem": "Fatura descartada." if decisao == "descartar" else "Fatura lida."}
    raise Falha("Escolha Ler a fatura ou Descartar.")
