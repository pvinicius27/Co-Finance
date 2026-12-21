"""O que antes ficava no pacote de automações (packages/compras.yaml), agora dentro da integração: o webhook do Atalho do
iPhone, os avisos no celular, os lembretes de hora em hora e as respostas às notificações (✓ Paguei e Apple Pay).
A regra de quem recebe cada aviso é da Central (⚙ › Pessoas e ⚙ › Avisos): aqui só se entrega o que ela devolve."""
from __future__ import annotations

import asyncio
import html
import logging
import re
import time
import unicodedata
from datetime import datetime, timedelta
from typing import Any, Callable

from aiohttp import web
from homeassistant.core import Event, HomeAssistant
from homeassistant.util import dt as dt_util

from .const import DOMAIN

_LOG = logging.getLogger(__name__)


class Ponte:
    def __init__(self, hass: HomeAssistant, executar: Callable[[dict[str, Any]], dict[str, Any]]) -> None:
        self.hass = hass
        self._executar = executar
        self._trava = asyncio.Lock()  # um pedido por vez: o código da Central foi feito para rodar um de cada vez
        self._trava_imap = asyncio.Lock()  # um aviso de e-mail por vez (cada um revisa os últimos 10 da caixa)
        # pagamento pelo Android já tratado: valor → {t, esperando, ...}. O banco avisa em todos os celulares do cartão e a
        # carteira avisa junto: o mesmo valor em poucos minutos é a mesma compra
        self._recentes: list[dict[str, Any]] = []

    async def rodar(self, pedido: dict[str, Any]) -> dict[str, Any]:
        async with self._trava:
            return await self.hass.async_add_executor_job(self._executar, pedido)

    async def exclusivo(self, funcao: Callable[..., Any], *args: Any) -> Any:
        """Outra função do motor (exportar/importar), na mesma fila dos pedidos."""
        async with self._trava:
            return await self.hass.async_add_executor_job(funcao, *args)

    # ---------------------------------------------------------------- entregar os avisos
    async def entregar(self, avisos: list[dict[str, Any]] | None) -> None:
        """[{servico: notify.mobile_app_…, titulo, mensagem, dados}] → cada celular. Um que falhar não impede os outros."""
        for a in avisos or []:
            servico = str(a.get("servico") or "")
            if "." not in servico:
                continue
            dominio, nome = servico.split(".", 1)
            dados: dict[str, Any] = {"message": a.get("mensagem") or ""}
            if a.get("titulo"):
                dados["title"] = a["titulo"]
            if a.get("dados"):
                dados["data"] = a["dados"]
            try:
                await self.hass.services.async_call(dominio, nome, dados, blocking=False)
            except Exception as e:  # app desinstalado, celular renomeado...
                _LOG.warning("CoFinance: aviso para %s não foi entregue (%s)", servico, e)

    async def avisar(self, **pedido: Any) -> None:
        r = await self.rodar({"acao": "avisar", **pedido})
        await self.entregar(r.get("avisar"))

    def diario(self, mensagem: str) -> None:
        try:
            from homeassistant.components.logbook import async_log_entry
            async_log_entry(self.hass, "CoFinance", mensagem, domain=DOMAIN)
        except Exception:  # sem o diário (logbook) instalado
            pass

    # ---------------------------------------------------------------- webhook do Atalho do iPhone
    async def webhook(self, hass: HomeAssistant, webhook_id: str, request: web.Request) -> web.Response:
        try:
            j = await request.json()
        except ValueError:
            j = {}
        if not isinstance(j, dict):
            j = {}
        if str(j.get("acao") or "").strip().lower() == "applepay":
            # pagamento pelo telefone (fila do iPhone): espera gravar e diz quantas entraram, para o Atalho só apagar a fila
            # quando leu ao menos uma compra válida (as já recebidas antes contam como ignoradas)
            r = await self._cupom(j)
            if r.get("ok") is False or r.get("status") == "erro":
                return web.json_response({"ok": False, "erro": str(r.get("mensagem") or "nenhuma compra válida")})
            return web.json_response({"ok": True, "registradas": int(r.get("registradas") or 0), "ignoradas": int(r.get("ignoradas") or 0)})
        hass.async_create_task(self._cupom(j))  # responde já: a SEFAZ pode demorar
        return web.Response(status=200)

    async def _cupom(self, j: dict[str, Any]) -> dict[str, Any]:
        acao = str(j.get("acao") or "").strip().lower()
        quem = str(j.get("quem") or "")
        e_consulta = acao in ("consultar", "consulta") or (not acao and ("codigo" in j or "termo" in j))
        if e_consulta:  # "Já comprei?"
            pedido = {"acao": "consultar", "codigo": j.get("codigo", ""), "termo": j.get("termo", ""), "quem": quem}
        elif acao == "applepay":  # automação "Transação" do Atalhos
            # a compra solta ({valor, loja, cartao, quem, quando}) ou a fila do iPhone ({quem, fila}: um JSON por linha, ou uma
            # lista) com o que ainda não tinha subido; sem a fila o valor "não vinha" (ela era jogada fora aqui)
            pedido = {"acao": "applepay", **{k: str(j.get(k) or "") for k in ("valor", "loja", "cartao", "quem", "quando")}}
            fila = j.get("fila")
            if isinstance(fila, list):
                pedido["fila"] = [x for x in fila if isinstance(x, dict)]
            elif fila:
                pedido["fila"] = str(fila)
        elif acao == "print" or (not acao and re.search(r"(?i)Detalhes da transa", str(j.get("texto") or ""))):
            # print "Detalhes da transação" do Mercado Livre: o texto que o celular leu da imagem
            pedido = {"acao": "pedido_email", "via": "print", "texto": str(j.get("texto") or j.get("url") or ""), "quem": quem}
        elif acao == "pedaco":  # nota grande (página do portal / XML) em pedaços
            pedido = {"acao": "pedaco", **{k: j.get(k) for k in ("envio", "n", "total", "dados", "tipo", "quem")}, "reembolso": j.get("reembolso", False)}
        else:
            pedido = {"acao": "registrar", "url": j.get("url", ""), "quem": quem, "reembolso": j.get("reembolso", False)}
        if acao not in ("applepay",) and not e_consulta and (acao != "pedaco" or int(j.get("n") or 0) == 1):
            u = str(j.get("url") or "")
            self.diario(f"Recebido do celular: quem='{quem[:40]}', " + (f"nota ({j.get('tipo', '')}) em {j.get('total', '?')} pedaço(s)" if acao == "pedaco"
                                                                          else "print do Mercado Livre" if pedido.get("via") == "print"
                                                                          else f"url='{u.split('?')[0][:45]}…'"))
        r = await self.rodar(pedido)
        if r.get("status") == "parcial":  # pedaços do meio não avisam
            return r
        guardado = False
        if (r.get("ok") is False or r.get("status") == "erro") and pedido["acao"] in ("registrar", "pedido_email"):
            # não leu: guarda o que chegou (vai para o sino, com Tentar de novo) e o aviso diz o motivo
            g = await self.rodar({"acao": "nao_lida_guardar", "pedido": pedido, "motivo": r.get("mensagem", ""), "quem": quem.split("—")[0].strip().title()})
            guardado = g.get("status") == "guardado"
        await self.avisar(guardado=guardado, tipo="applepay" if r.get("status") == "applepay" else "compra", status=r.get("status"), titulo=r.get("titulo", ""),
                          mensagem=r.get("mensagem", ""), quem=r.get("quem") or quem.title(), id=r.get("id", ""))
        if r.get("status") not in ("consulta", "applepay"):
            self.diario(str(r.get("mensagem") or ""))
        return r

    # ---------------------------------------------------------------- lembretes de contas e faturas (de hora em hora)
    async def lembretes(self, agora: Any) -> None:
        r = await self.rodar({"acao": "lembretes", "hora": str(agora.hour)})
        await self.entregar(r.get("avisar"))

    # ---------------------------------------------------------------- pedidos de lojas online pelo e-mail (integração IMAP)
    async def imap(self, ev: Event) -> None:
        """A integração IMAP avisa só o e-mail mais recente: busca os últimos 10 da caixa (do mais antigo ao mais novo) e
        entrega à Central os que parecem pedido. Só a caixa escolhida em ⚙ › Pedidos online; as outras caixas do HA ficam de fora.
        O que já foi lançado volta "repetido", sem gravar; o que não é pedido não é marcado como lido."""
        d = ev.data
        usuario, entrada, ultimo = str(d.get("username") or "").lower(), d.get("entry_id"), int(d.get("uid") or 0)
        if not usuario or not entrada or not ultimo:
            return
        async with self._trava_imap:
            cx = (await self.rodar({"acao": "pedidos_caixa"})).get("caixa") or ""
            if cx != usuario:
                return
            for uid in range(max(ultimo - 9, 1), ultimo + 1):
                try:
                    msg = await self.hass.services.async_call("imap", "fetch", {"entry": entrada, "uid": str(uid)},
                                                              blocking=True, return_response=True) or {}
                except Exception:  # noqa: BLE001 - apagado, movido...
                    continue
                eu = uid == ultimo
                remetente, assunto = str(msg.get("sender") or ""), str(msg.get("subject") or "")
                anexo = _anexo_fatura(assunto, msg.get("parts"))
                if anexo:  # fatura de cartão em PDF: guarda para o sino pedir a senha
                    await self._fatura_email(entrada, uid, anexo, remetente, assunto, str(msg.get("date") or ""),
                                             re.sub(r"\s+", " ", html.unescape(_texto(str(msg.get("text") or ""))))[:20000])
                    continue
                corpo = _texto(str(msg.get("text") or ""))
                if len(corpo) <= 50 or not _parece_pedido(remetente, assunto, corpo):
                    continue
                r = await self.rodar({"acao": "pedido_email", "via": "email", "html": corpo, "remetente": remetente, "assunto": assunto,
                                      "quando": str((d.get("date") if eu else msg.get("date")) or "")})
                st = r.get("status")
                if st == "ignorado":
                    continue
                try:
                    await self.hass.services.async_call("imap", "seen", {"entry": entrada, "uid": str(uid)}, blocking=True)
                except Exception:  # noqa: BLE001
                    pass
                if eu or not r.get("silencioso"):
                    await self.avisar(tipo="compra", status=st, mensagem=r.get("mensagem", ""), quem=r.get("quem", ""),
                                      id=r.get("id", ""), pedido=r.get("pedido", ""))
                if eu or st != "repetido":
                    self.diario(f"Pedido por e-mail: {r.get('mensagem', '')}")

    async def _fatura_email(self, entrada: str, uid: int, anexo: tuple[str, str], remetente: str, assunto: str, quando: str,
                            texto: str = "") -> None:
        """Fatura de cartão em PDF no e-mail: a Central decide se é fatura e se ainda falta; o anexo vem pela ação
        imap.fetch_part (Home Assistant 2025 em diante) e fica guardado como veio (com senha ou não)."""
        base = {"acao": "fatura_email_guardar", "remetente": remetente, "assunto": assunto, "quando": quando, "arquivo": anexo[1],
                "texto": texto}
        if (await self.rodar(base)).get("status") != "pedir":
            return
        if not self.hass.services.has_service("imap", "fetch_part"):
            _LOG.warning("CoFinance: este Home Assistant não tem a ação imap.fetch_part; a fatura do e-mail não foi baixada")
            return
        try:
            r = await self.hass.services.async_call("imap", "fetch_part", {"entry": entrada, "uid": str(uid), "part": anexo[0]},
                                                    blocking=True, return_response=True) or {}
        except Exception as e:  # noqa: BLE001
            _LOG.warning("CoFinance: não consegui baixar o PDF da fatura do e-mail (%s)", e)
            return
        if str(r.get("content_transfer_encoding") or "").lower() != "base64":
            _LOG.warning("CoFinance: o PDF da fatura do e-mail veio num formato que não sei abrir")
            return
        res = await self.rodar({**base, "arquivo": str(r.get("filename") or anexo[1]), "conteudo": str(r.get("part_data") or "")})
        if res.get("status") != "nova":
            if not res.get("ok", True):
                self.diario(f"Fatura por e-mail: {res.get('mensagem', 'não consegui guardar')}")
            return
        try:
            await self.hass.services.async_call("imap", "seen", {"entry": entrada, "uid": str(uid)}, blocking=True)
        except Exception:  # noqa: BLE001
            pass
        await self.avisar(tipo="fatura_email", id=res.get("id", ""), banco=res.get("banco", ""), protegida=res.get("protegida", False))
        self.diario(f"Fatura por e-mail: {res.get('mensagem', '')}")

    # ---------------------------------------------------------------- pagamento pelo telefone no Android (sensor "Última notificação")
    async def notificacao_android(self, ev: Event) -> None:
        """O app do HA no Android expõe a última notificação do celular (sensor.<celular>_last_notification). Aviso de pagamento
        (Google Wallet, Samsung Wallet ou o app do banco: "Compra de R$ 45,90 em PADARIA") → a mesma pergunta do iPhone."""
        ent = str(ev.data.get("entity_id") or "")
        if not ent.startswith("sensor.") or not ent.endswith("_last_notification"):
            return
        novo = ev.data.get("new_state")
        if not novo:
            return
        at = novo.attributes or {}
        if str(at.get("package") or "").startswith("io.homeassistant"):  # os avisos do próprio CoFinance
            return
        titulo = str(at.get("android.title") or "")
        texto = str(at.get("android.bigText") or at.get("android.text") or novo.state or "")
        pg = _pagamento(titulo, texto, str(at.get("package") or ""))
        if not pg:
            return
        # a hora da compra escrita no aviso ("no dia 21/12 às 13:01"): o banco avisa em todos os celulares do cartão, às vezes
        # um deles bem depois (21/12: 11 min); com a hora da compra, o motor reconhece que é a mesma e não lança de novo
        pg["quando"] = _hora_da_compra(f"{titulo}\n{texto}", dt_util.now())
        nomes = self._nomes_celular(ent)
        pessoas = (await self.rodar({"acao": "pagamento_telefones"})).get("pessoas") or []
        dono_cel = next((x["quem"] for x in pessoas if str(x.get("celular") or "").removeprefix("notify.mobile_app_") in nomes), None)
        if not dono_cel:
            _LOG.warning("CoFinance: aviso de pagamento em %s, mas nenhuma pessoa tem esse celular com o pagamento pelo telefone ligado", ent)
            return
        carteira = str(at.get("package") or "") in _CARTEIRAS
        agora = time.monotonic()
        self._recentes = [v for v in self._recentes if agora - v["t"] < MESMA_COMPRA_S]
        ja = next((v for v in self._recentes if _mesma_compra(v["pg"], pg)), None)
        if ja:
            if ja.get("esperando") and carteira:  # cartão compartilhado: a carteira avisa só no celular de quem pagou
                ja["esperando"] = False
                if ja.get("tarefa"):
                    ja["tarefa"].cancel()
                banco = ja["pg"]
                await self._lancar({**banco, "loja": banco["loja"] or pg["loja"], "cartao": pg["cartao"] or banco["cartao"]}, dono_cel)
            return  # a mesma compra já chegou (outro celular, ou a carteira e o banco juntos)
        if carteira:  # Samsung Wallet / Google Wallet: quem aproximou o celular é quem comprou
            self._recentes.append({"t": agora, "pg": pg})
            await self._lancar(pg, dono_cel)
            return
        info = await self.rodar({"acao": "pagamento_cartao", "cartao": pg["cartao"], "quem": dono_cel})
        comp = info.get("compartilhado") or []
        if len(comp) >= 2:  # o mesmo cartão no celular de mais de uma pessoa: espera a carteira; sem ela, pergunta
            ent_ = {"t": agora, "esperando": True, "pg": pg, "pessoas": comp, "dono": info.get("dono") or comp[0]}
            self._recentes.append(ent_)
            ent_["tarefa"] = self.hass.async_create_task(self._esperar_carteira(ent_))
            return
        self._recentes.append({"t": agora, "pg": pg})
        await self._lancar(pg, info.get("unico") or dono_cel)  # cartão de uma pessoa só: é ela; senão, o dono do celular

    async def _lancar(self, pg: dict[str, Any], quem: str, avisar: bool = True) -> dict[str, Any]:
        r = await self.rodar({"acao": "applepay", "valor": f"{pg['valor']:.2f}".replace(".", ","), "loja": pg["loja"], "cartao": pg["cartao"],
                              "parcelas": pg.get("parcelas") or 1, "quem": quem, **({"quando": pg["quando"]} if pg.get("quando") else {})})
        if r.get("registradas") == 0:  # a mesma compra já tinha chegado (aviso atrasado de outro celular): nada a perguntar
            self.diario(f"Pagamento pelo telefone (Android): aviso repetido, já lançado ({pg['valor']:.2f} em {pg['loja'] or '?'})")
            return {**r, "repetido": True}
        if avisar:
            await self.avisar(tipo="applepay" if r.get("status") == "applepay" else "compra", status=r.get("status"), titulo=r.get("titulo", ""),
                              mensagem=r.get("mensagem", ""), quem=r.get("quem") or quem, id=r.get("id", ""))
        self.diario(f"Pagamento pelo telefone (Android): {r.get('mensagem', '')}")
        return r

    async def _esperar_carteira(self, ent: dict[str, Any]) -> None:
        """Cartão compartilhado: até ESPERA_CARTEIRA_S pelo aviso da carteira. Sem ele (compra online, cartão de plástico), a
        compra entra no nome do dono do cartão e a pergunta "Quem comprou?" vai para os celulares de quem tem o cartão."""
        try:
            await asyncio.sleep(ESPERA_CARTEIRA_S)
        except asyncio.CancelledError:
            return
        if not ent.get("esperando"):
            return
        ent["esperando"] = False
        r = await self._lancar(ent["pg"], ent["dono"], avisar=False)
        if r.get("repetido"):
            return
        if r.get("status") == "applepay" and r.get("id"):
            await self.avisar(tipo="quem_comprou", id=r["id"], pessoas=ent["pessoas"], mensagem=r.get("mensagem", ""), quem=ent["dono"])
        else:
            await self.avisar(tipo="compra", status=r.get("status"), titulo=r.get("titulo", ""), mensagem=r.get("mensagem", ""),
                              quem=r.get("quem") or ent["dono"], id=r.get("id", ""))

    def _nomes_celular(self, ent: str) -> set[str]:
        """Os nomes que o celular do sensor pode ter no serviço de aviso (notify.mobile_app_<nome>). O app do Android
        nem sempre dá o mesmo nome aos dois (sensor.z_fold_zfold_last_notification × notify.mobile_app_zfold): vale o
        nome do sensor e o do aparelho no HA (o que o app registrou e os nomes do aparelho)."""
        nomes = {ent[len("sensor."):-len("_last_notification")]}
        try:
            from homeassistant.helpers import device_registry as dr, entity_registry as er
            from homeassistant.util import slugify
            reg = er.async_get(self.hass).async_get(ent)
            if reg and reg.config_entry_id and (entrada := self.hass.config_entries.async_get_entry(reg.config_entry_id)):
                if entrada.domain == "mobile_app" and entrada.data.get("device_name"):
                    nomes.add(slugify(entrada.data["device_name"]))
            if reg and reg.device_id and (ap := dr.async_get(self.hass).async_get(reg.device_id)):
                nomes |= {slugify(n) for n in (ap.name, ap.name_by_user) if n}
        except Exception:  # noqa: BLE001 - sem o registro, fica o nome do sensor (como antes)
            _LOG.debug("CoFinance: não deu para ler o aparelho de %s", ent, exc_info=True)
        return nomes

    # ---------------------------------------------------------------- respostas às notificações
    async def acao_notificacao(self, ev: Event) -> None:
        acao = str(ev.data.get("action") or "")
        if acao.startswith("COMPRAS_AP_"):  # Apple Pay: [Lançar sem cupom] (com o "O que foi?") ou [Tenho cupom]
            partes = acao.split("|")
            decisao = "lancar" if partes[0] == "COMPRAS_AP_LANCAR" else "cupom"
            r = await self.rodar({"acao": "applepay_decidir", "id": partes[1] if len(partes) > 1 else "", "decisao": decisao,
                                  "item": str(ev.data.get("reply_text") or "")})
            await self.avisar(tipo="applepay_resp", decisao=decisao, ok=bool(r.get("ok")), mensagem=r.get("mensagem", ""), quem=r.get("quem", ""))
            self.diario(f"Apple Pay: {r.get('mensagem', '')}")
        elif acao.startswith("COMPRAS_QUEM|"):  # "Quem comprou?" (cartão compartilhado): COMPRAS_QUEM|<pagamento>|<pessoa>
            partes = (acao.split("|") + ["", ""])[:3]
            r = await self.rodar({"acao": "compra_quem", "id": partes[1], "quem": partes[2]})
            await self.avisar(tipo="quem_resp", id=partes[1], pessoas=r.get("pessoas") or [], ok=bool(r.get("ok")), mensagem=r.get("mensagem", ""),
                              quem=partes[2])
            if r.get("ok"):  # a pessoa que comprou recebe o aviso normal da compra (cartão, crédito ou débito, cupom)
                await self.avisar(tipo="applepay", id=partes[1], titulo="💳 Pagamento pelo telefone", mensagem=r.get("mensagem", ""), quem=partes[2])
            self.diario(f"Quem comprou: {r.get('mensagem', '')}")
        elif acao.startswith("COMPRAS_CARTAO|"):  # 💳 Como pagou?: COMPRAS_CARTAO|<compra>|<pagamento (-1 = criar)>|<cartão>|<forma C/D/A/P/$>
            partes = (acao.split("|") + [""] * 5)[:5]
            r = await self.rodar({"acao": "cartao_aviso", "id": partes[1], "pg": partes[2], "cartao": partes[3], "forma": partes[4]})
            await self.avisar(tipo="cartao_resp", id=partes[1], ok=bool(r.get("ok")), mensagem=r.get("mensagem", ""), quem=r.get("quem", ""))
            self.diario(f"Cartão pelo aviso: {r.get('mensagem', '')}")
        elif acao.startswith("COMPRAS_KM|"):  # km do painel respondido no aviso do abastecimento ("52300" ou "52300 cheio")
            item = acao.split("|", 1)[1]
            r = await self.rodar({"acao": "km", "id": item, "km": str(ev.data.get("reply_text") or "")})
            await self.avisar(tipo="km_resp", id=item, ok=bool(r.get("ok")), mensagem=r.get("mensagem", ""))
            self.diario(f"Km pelo aviso: {r.get('mensagem', '')}")
        elif acao.startswith("COMPRAS_PAGUEI|"):  # ✓ Paguei
            item = acao.split("|", 1)[1]
            r = await self.rodar({"acao": "pagar", "id": item, "via": "aviso"})
            await self.avisar(tipo="paguei", id=item, ok=bool(r.get("ok")), mensagem=r.get("mensagem", ""))
            self.diario(f"{r.get('mensagem', '')} (pelo aviso)")


def _texto(html: str) -> str:
    """O corpo em HTML vira texto (a Central termina a limpeza)."""
    t = re.sub(r"(?is)<(style|script|head)\b.*?</\1>", " ", html)
    t = re.sub(r"(?i)<br\s*/?>|</(p|div|tr|td|th|li|h[1-6]|table)>", "\n", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"[ \t\r\u00a0]+", " ", t)
    return re.sub(r"\n( ?\n)+", "\n", t)


def _anexo_fatura(assunto: str, partes: Any) -> tuple[str, str] | None:
    """(parte, nome) do PDF de um e-mail que fala em fatura (no assunto ou no nome do PDF); a Central confirma se é de cartão."""
    if not isinstance(partes, dict):
        return None
    for chave, info in partes.items():
        if not isinstance(info, dict):
            continue
        nome = str(info.get("filename") or "")
        if str(info.get("content_type") or "").lower() != "application/pdf" and not nome.lower().endswith(".pdf"):
            continue
        if "fatura" in unicodedata.normalize("NFD", f"{assunto} {nome}").lower():
            return str(chave), nome
    return None


def _parece_pedido(remetente: str, assunto: str, corpo: str) -> bool:
    r, s, c = remetente.lower(), assunto.lower(), corpo.lower()
    return ("info@mail.shopee.com.br" in r or "recebemos seu pedido" in s or "confirmação de pagamento" in s
            or "confirmacao de pagamento" in s or ("id do pedido" in c and "shopee" in c)
            or "@amazon.com.br" in r or ("amazon.com.br" in c and ("pedido nº" in c or "número do pedido" in c))
            or "shop.tiktok.com" in r or ("tiktok" in c and ("id do pedido" in c or "cancelamento do pedido" in c))
            or "mercadolivre.com.br" in r or ("mercado livre" in c and "você comprou de" in c)
            or "7me.app" in r or ("7me" in s and "transa" in s))


_VALOR = re.compile(r"R\$\s?(\d{1,3}(?:\.\d{3})*,\d{2}|\d+,\d{2})")
_COMPRA = re.compile(r"(?i)\b(compra|pagamento|pago|paga|aprovad|transa[cç][aã]o|d[eé]bito|cr[eé]dito)")
_NAO = re.compile(r"(?i)\b(recebe|recebid|pix recebido|transfer[eê]ncia recebida|estorn|reembols|cashback|fatura|boleto|limite|negad|recusad|n[aã]o aprovad)")
_LOJA = re.compile(r"(?i)\b(?:em|no|na|para)\s+([^\n]{2,40}?)(?=\s+(?:com|no|na|para|pelo|pela)\s+(?:o\s+|seu\s+)?(?:cart|final|visa|master|elo)|\s+(?:às|as|em)\s+\d|\s+(?:no\s+)?dia\s+\d|[.,;!\n]|$)")
_CARTAO_TXT = re.compile(r"(?i)\b(?:no|na)\s+(?:(?:seu|sua)\s+)?cart[aã]o\s+([^.\n,;!]{2,40}?)\s*(?=[.,;!\n]|$)")
_PARCELAS = re.compile(r"(?i)\s*\bem\s+(\d{1,2})\s*(?:x|vezes)\b")  # "R$ 129,24 em 5x em LOJA"
MESMA_COMPRA_S = 300  # o mesmo valor em 5 minutos, de qualquer celular, é a mesma compra
ESPERA_CARTEIRA_S = 60  # cartão compartilhado: quanto esperar o aviso da carteira antes de perguntar quem comprou
_CARTEIRA_NOME = re.compile(r"(?i)^(samsung|google)\s*(wallet|pay|carteira)$")
_FINAL = re.compile(r"(?i)(?:final|••••|\*{2,4}|x{2,4})\s*(\d{4})")


_CARTEIRAS = ("com.google.android.apps.walletnfcrel", "com.samsung.android.spay")  # Google Wallet, Samsung Wallet


def _palavras_loja(loja: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]{3,}", unicodedata.normalize("NFKD", loja.lower()).encode("ascii", "ignore").decode())}


def _mesma_compra(a: dict[str, Any], b: dict[str, Any]) -> bool:
    """O mesmo valor e a mesma loja (o banco e a carteira escrevem a loja um pouco diferente: basta uma palavra em comum;
    loja em branco num dos avisos vale pelo valor)."""
    if abs(a["valor"] - b["valor"]) >= 0.005:
        return False
    la, lb = _palavras_loja(a.get("loja") or ""), _palavras_loja(b.get("loja") or "")
    return not la or not lb or bool(la & lb)


_HORA_TXT = re.compile(r"(?i)\b(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?\s*(?:,|-|às|as)?\s*(\d{1,2})[:h](\d{2})\b")


def _hora_da_compra(texto: str, agora: datetime) -> str | None:
    """"no dia 21/12 às 13:01" → a hora da compra (ISO, no fuso do HA). Sem data e hora no aviso, ou fora de 2 dias: None."""
    m = _HORA_TXT.search(texto)
    if not m:
        return None
    dia, mes, ano, h, mi = (int(x) if x else None for x in m.groups())
    ano = (ano + 2000 if ano < 100 else ano) if ano else agora.year
    try:
        d = agora.replace(year=ano, month=mes, day=dia, hour=h, minute=mi, second=0, microsecond=0)
        if not m[3] and d - agora > timedelta(days=1):  # aviso de 31/12 lido em 01/01
            d = d.replace(year=ano - 1)
    except ValueError:
        return None
    return d.isoformat() if abs((agora - d).total_seconds()) <= 2 * 86400 else None


def _pagamento(titulo: str, texto: str, pacote: str = "") -> dict | None:
    """Aviso de pagamento → {valor, loja, cartao}. Google Wallet: o título é a loja e o texto traz o valor;
    Samsung Wallet: o título é o cartão e o texto é "LOJA R$ valor";
    banco: "Compra aprovada… R$ 45,90 em PADARIA… final 1234". Pix recebido, estorno, fatura, compra negada: não é pagamento."""
    pm = _PARCELAS.search(texto)
    parcelas = int(pm[1]) if pm and 1 < int(pm[1]) <= 24 else 1
    texto = _PARCELAS.sub("", texto, count=1) if pm else texto  # "em 5x" sai: a loja vem depois dele
    tudo = f"{titulo}\n{texto}"
    m = _VALOR.search(tudo)
    if not m or _NAO.search(tudo):
        return None
    valor = float(m[1].replace(".", "").replace(",", "."))
    if valor <= 0:
        return None
    loja, cartao_nome = "", ""
    pos = m.start() - len(titulo) - 1  # onde o valor começa no texto (negativo: o valor está no título)
    if pacote in _CARTEIRAS and pos > 0:
        antes = texto[:pos].strip(" -:•·\n")
        if antes and len(antes) <= 60 and not _COMPRA.search(antes) and not _VALOR.search(antes):
            loja = antes  # Samsung Wallet: "PADARIA R$ 45,90", com o nome do cartão no título
            if titulo.strip() and not _CARTEIRA_NOME.match(titulo.strip()) and not _COMPRA.search(titulo):
                cartao_nome = titulo.strip()
    lm = None if loja else _LOJA.search(texto[m.end() - len(titulo) - 1:] if m.start() > len(titulo) else texto) or _LOJA.search(texto)
    if loja:
        pass
    elif lm and not _VALOR.search(lm[1]):
        loja = lm[1].strip(" -:")
    elif pacote in _CARTEIRAS and titulo and not _COMPRA.search(titulo) and not _VALOR.search(titulo):  # carteira: o título é o comerciante
        loja = titulo.strip()
    elif not _COMPRA.search(tudo):
        return None
    if pacote not in _CARTEIRAS and not _COMPRA.search(tudo):  # fora da carteira, só com "compra", "pagamento"…
        return None
    if not cartao_nome and (ct := _CARTAO_TXT.search(texto)):
        cartao_nome = ct[1].strip()
    f = _FINAL.search(tudo)
    cartao = " ".join(x for x in (cartao_nome[:40], f"final {f[1]}" if f else "") if x)
    return {"valor": round(valor, 2), "loja": loja[:60], "cartao": cartao, "parcelas": parcelas}
