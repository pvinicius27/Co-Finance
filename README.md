# CoFinance

Compras, cartões, faturas e contas da casa dentro do Home Assistant. O CoFinance lê o cupom fiscal pelo QR Code (NFC-e), as faturas de cartão em PDF e o que você lançar à mão, junta tudo num card e avisa no celular o que está para vencer. Roda **localmente**: nenhum dado sai da sua casa.

## O que ele faz

- **Cupom fiscal pelo QR Code (NFC-e):** os itens entram sozinhos, com loja, data e forma de pagamento.
- **Faturas de cartão em PDF:** são lidas no navegador, conferidas com as compras, e o que faltar vira compra. Cada fatura mostra o **gasto do mês** (custo real) e o boleto: quando parte da fatura é paga antes do vencimento (antecipação para liberar limite), o boleto fica menor, mas o gasto do mês continua o mesmo. Antecipou antes de a fatura fechar? Toque em **Antecipei** no cartão, em A pagar: o valor sai do que falta pagar na hora, e quando a fatura do banco for lida o pagamento dela confirma (sem contar duas vezes). Bancos: Santander, Bradesco, Banco do Brasil, Itaú, BRB, BTG, Caixa, Inter e Nubank.
- **Lançamento à mão** do que não tem nota.
- **Quatro abas:** Resumo do mês, A pagar (30, 60, 90 dias ou 12 meses), Áreas de gasto (mercado, casa, carro…) e Compras.
- **Busca única em Compras:** loja, área, pessoa, forma de pagamento, final do cartão, número do pedido, item ou valor. Buscar um produto mostra o histórico de preço dele entre mercados.
- **Avisos no telefone** do que vence, com o botão "✓ Paguei".
- **Financiamento imobiliário (SAC + TR):** lê o extrato do banco em PDF e mostra o saldo devedor, a próxima parcela calculada com a TR do Banco Central, a projeção até a quitação, o simulador de amortização extra e o que informar no Imposto de Renda. A parcela entra em A pagar como conta da casa.
- **Pessoas, cartões e áreas** saem do seu cadastro. Nada vem com nomes prontos.

## Privacidade

Tudo fica no seu Home Assistant, na pasta `/config/co_dados/co_finance/`:

- `dados/`: as compras, os cartões e o cadastro;
- `notas/`: a cópia de cada nota.

Nome, CPF e endereço do consumidor **não** entram nas compras. Eles ficam só na cópia da nota.

No extrato do financiamento, o navegador manda ao Home Assistant só a tabela de números (parcelas, datas, valores e índices). Nome, CPF, endereço e número do contrato ficam no aparelho, e o PDF não é guardado. Para prever a parcela, o Home Assistant consulta a TR no site oficial do Banco Central (`api.bcb.gov.br`), no máximo uma vez a cada 6 horas e só quando há financiamento cadastrado. A consulta leva apenas o intervalo de datas.

## Antes de começar

- Home Assistant **2025.1** ou mais novo.
- [HACS](https://hacs.xyz) instalado.
- O app do Home Assistant no celular (iPhone ou Android), para receber os avisos.

## Instalação, passo a passo

### 1. Instalar pelo HACS

1. No Home Assistant, abra **HACS**.
2. No menu **⋮**, abra **Repositórios personalizados**.
3. Cole `https://github.com/pvinicius27/Co-Finance`, escolha o tipo **Integração** e toque em **Adicionar**.
4. Procure **CoFinance** no HACS e toque em **Baixar**.
5. **Reinicie o Home Assistant** (Configurações › Sistema › ⏻ Reiniciar).

O HACS instala a versão mais nova (por exemplo **1.0.0**). O que mudou em cada versão está no [CHANGELOG](CHANGELOG.md).

### 2. Adicionar a integração

1. Abra **Configurações › Dispositivos e serviços › Adicionar integração**.
2. Procure **CoFinance**.
3. O assistente pergunta onde guardar os dados. Deixe o padrão (`/config/co_dados/co_finance`) e confirme.

A integração cria a pasta e um **código secreto** para o celular mandar os cupons (veja o passo 6).

### 3. Abrir a tela

Depois de adicionar a integração, aparece na barra lateral o item **Finanças** (ícone de carteira). Não é preciso criar painel nem adicionar recurso.

**Opcional:** para pôr o CoFinance numa aba do seu próprio painel, ao lado de outras coisas (por exemplo, junto com o CoEnergy), use o card:

1. Numa tela (painel), toque em **✎ Editar › Adicionar card**.
2. Procure **CoFinance**, ou use um card manual com:

```yaml
type: custom:co-finance-card
```

Dica: o card fica melhor numa vista de **painel** (tela cheia).

### 4. Primeiras configurações (⚙ na tela)

Na primeira vez, a tela inicial e a ⚙ mostram os **Primeiros passos**, numerados. Faça na ordem: cada passo pronto ganha ✓ e mostra o próximo.

1. **Pessoas:** cadastre quem compra na casa. Por exemplo, "Júlia" (um nome de exemplo). Para cada pessoa:
   - escolha o celular que recebe os avisos dela (os celulares com o app do HA aparecem na lista);
   - marque o que ela pode ver.
2. **Cartões:** cadastre cada cartão com:
   - o banco;
   - o titular e quem mais usa o cartão;
   - o dia em que a fatura **fecha** e o dia em que **vence**.

   Escolher o banco uma vez basta: ele dá a cor do cartão e diz qual leitor usar na fatura em PDF.
3. **Avisos no telefone:** escolha a que horas avisar das contas e faturas.

### 5. Subir a primeira fatura

1. Baixe a fatura do cartão em **PDF** no app ou no site do banco.
2. No card, toque em **Ler fatura do banco** (no quadro Cartões, ou em ⚙ › Faturas e assinaturas). Escolha o arquivo.
3. O CoFinance confere se a soma das linhas bate com o total da fatura.
4. Toque em **Ver a prévia** para ver o que vai entrar.
5. Toque em **Trazer N compras do …**. Cada linha da fatura vira uma compra, já com área, e tudo fica no **sino** para você conferir.

Com uma fatura dentro, o **Resumo** já mostra quanto foi gasto e onde.

### 6. Ler o cupom fiscal pelo celular (opcional)

O endereço para o celular mandar o QR Code fica em **⚙ › Pessoas › (nome) › 📱 Celular › 3. Montar o botão CoFinance**. Na primeira vez, preencha ali o **endereço do seu Home Assistant** (o que você usa fora de casa, o mesmo do app no celular: Tailscale `https://…ts.net` ou Nabu Casa `https://…ui.nabu.casa`). É um só para a casa toda, e o código do final o CoFinance cria sozinho. O endereço completo tem o formato:

```
https://<endereço do seu Home Assistant>/api/webhook/<código>
```

O código funciona como uma senha. **Não compartilhe.** Se vazar, gere outro em Configurações › Dispositivos e serviços › CoFinance › Configurar.

O celular de cada pessoa se configura em **⚙ › Pessoas › (nome) › 📱 Celular**, nesta ordem: **1. Sistema do celular** (iOS ou Android), **2. Aparelho**, **3. Montar o botão CoFinance** (passo a passo do sistema escolhido), **4. Pagamento pelo telefone** e **5. O que recebe no celular**. O botão **📷 Escanear cupom/NF** dos avisos de pagamento abre o atalho certo de cada sistema.

#### iOS

Use o app **Atalhos**. O atalho lê o QR Code do cupom e faz um `POST` com `{"url": "<link do QR Code>", "quem": "<nome>"}` para o endereço acima. O botão **📷 Escanear cupom/NF** dos avisos abre o Atalho **"Ler cupom / NF"**.

#### Android

Um botão **CoFinance** na tela inicial, como o Atalho do iOS. Você toca, escolhe **Cupom fiscal**, **Nota fiscal** ou **Já comprei?**, e a câmera lê o código.

1. Instale na Play Store o **HTTP Shortcuts** e o **Binary Eye** (leitor de QR Code e código de barras), os dois gratuitos. Abra o Binary Eye uma vez e permita a câmera.
2. No celular, abra o CoFinance › **⚙ › Pessoas › (nome) › 📱 Celular**, escolha **Android** e, no passo 3, toque em **Copiar código do atalho**. O código já vem com o endereço e o nome.
3. No HTTP Shortcuts: **+** › **Scripting Shortcut**, nome **CoFinance**. Cole o código e salve.
4. Segure o atalho › **Colocar na tela inicial**.
5. Opcional: para o botão **📷 Escanear cupom/NF** dos avisos de pagamento abrir esse atalho. O link é criado pelo próprio HTTP Shortcuts, um por celular: no app, segure o atalho **CoFinance** › **Show Info** (Mostrar informações) › copie o **Deep Link** (`http-shortcuts://…`) e cole em **⚙ › Pessoas › (nome) › 📱 Celular › Link do atalho**. Sem ele, o botão CoFinance da tela inicial funciona do mesmo jeito.

Como fica o uso:
- **Cupom fiscal:** lê o QR Code e o cupom entra.
- **Já comprei?:** lê o código de barras do produto; a resposta chega como aviso no celular.
- **Nota fiscal:** lê o código de barras da nota, copia a chave e abre o portal da NF-e. Cole a chave, resolve o captcha e abra a nota. No Chrome, ⋮ › **Baixar** (salva um arquivo `.mhtml`) e envie esse arquivo em **Enviar nota**.

Sem o CoFinance aberto no celular, dá para montar o código à mão: é o mesmo da tela, com o endereço acima em `ENDERECO` e o nome em `QUEM`. Fora de casa, o Tailscale (ou a Nabu Casa) precisa estar ligado. O código tem a senha do Atalho: não mande para ninguém.

O botão **Enviar nota** do card também funciona em qualquer celular ou computador.

### 7. Pedidos de lojas online (opcional)

As compras da Shopee, Amazon, TikTok Shop e Mercado Livre podem entrar sozinhas pelo e-mail de confirmação do pedido. Na tela, em **⚙ › Pedidos de lojas online › Como ligar o automático**, há o passo a passo completo:

1. Escolha a caixa de e-mail: um Gmail novo só para isso (recomendado; o seu e-mail encaminha só os e-mails da loja para ele) ou o seu próprio e-mail.
2. Crie a **senha de app** do Gmail.
3. Adicione a integração **IMAP** do Home Assistant com essa caixa.
4. Volte à tela e toque na caixa para o CoFinance ler. Só a caixa escolhida é lida; outras caixas de e-mail do Home Assistant ficam de fora.

**Mercado Livre:** o e-mail "Você comprou" traz o produto e o vendedor, mas não o valor nem o cartão. A compra aparece na lista de Compras e no calendário como **⏳ aguardando o valor** (fora dos totais) e no sino. Tocando nela, escolha:
- **Enviar a nota fiscal** do vendedor (no app do Mercado Livre: Minhas compras › a compra › Ver nota fiscal): ela se liga ao pedido pelo CNPJ do vendedor e traz o valor;
- ou **colar o texto do print** de *Minhas compras › a compra › Detalhes da transação*:
- **iOS:** compartilhe o print com um Atalho que extrai o texto da imagem e envia ao webhook do CoFinance (POST, corpo JSON: `acao` = `print`, `quem` = o seu nome, `texto` = o texto da imagem);
- **Android:** abra o print na Galeria › **Google Lens** › Texto › Selecionar tudo › Copiar, e cole no campo do pedido, no sino › **Ler o print**.

Se o celular mandar algo que o CoFinance não consegue ler (print ou link do cupom), chega o aviso **⚠ Não consegui ler** com o motivo, e o envio fica guardado no sino, em **Não consegui ler**: **Tentar de novo** ou **Descartar**.

Sem o print, quando a fatura do cartão for lida e as compras trazidas, a cobrança do Mercado Livre vira a compra com o produto e o vendedor do e-mail (só quando há um único pedido possível; havendo dúvida, fica como compra da fatura). O print que chegar depois completa os preços, sem duplicar.

## Atualizar ou voltar de versão

Cada versão do CoFinance sai como **Release** no GitHub, com número (1.0.0, 1.0.1…).

- **Atualizar:** quando sai uma versão nova, o Home Assistant mostra a atualização em Configurações. Instale e reinicie o Home Assistant.
- **Instalar outra versão:** no HACS, abra o CoFinance, toque em **⋮ › Baixar novamente** e escolha a versão na lista. Reinicie o Home Assistant e recarregue a página do navegador.

Antes de voltar para uma versão mais antiga, use **⬇ Exportar tudo** (veja abaixo). Uma versão antiga lê os dados de uma versão nova, mas não conhece os campos que vieram depois.

## Backup e mudança de Home Assistant

Tudo o que o CoFinance guarda está em `/config/co_dados/co_finance/`, e o backup do Home Assistant já inclui essa pasta.

Para guardar à parte ou levar os dados para outro Home Assistant, use o card em **⚙ › Backup e mudança de HA**:

- **⬇ Exportar tudo (.zip):** baixa as compras, os cadastros e as cópias das notas num arquivo só.
- **⬇ Exportar setup:** baixa só a configuração (pessoas, cartões, contas da casa, financiamento, áreas e regras, avisos, atalho e a caixa dos pedidos), sem nenhuma compra. Serve para reinstalar ou montar outro HA sem cadastrar tudo de novo. A senha do e-mail fica na integração IMAP do Home Assistant e não vai no arquivo.
- **⬆ Importar um .zip:** no HA novo, com o CoFinance instalado, escolha esse arquivo.
  - Backup completo: as compras e os cadastros passam a ser os do arquivo, e as notas são somadas às que já existiam.
  - Setup: só a configuração é trocada; as compras ficam como estão. Se o celular de aviso de alguém não existir no HA novo, a tela avisa para escolher de novo.
  - O que havia antes fica guardado em `dados/backups/`.
  - O código do celular da instalação de origem continua valendo, então o Atalho não precisa mudar.

Os botões aparecem só para administradores. O arquivo pode ter até 16 MB, o que dá milhares de compras.

## Ações (para automações)

O CoFinance registra duas ações no Home Assistant. O card usa as duas; você só precisa delas se quiser montar uma automação própria.

| Ação | O que faz |
|---|---|
| `co_finance.pedido` | Recebe um pedido `{"acao": ...}` (o mesmo que o card envia) e devolve a resposta. Exemplo: `{"acao": "financeiro"}` devolve as faturas, as contas da casa e as compras no crédito ainda sem cartão. Pedidos que gravam (pagar, editar, excluir) mudam os seus dados: use com cuidado. |
| `co_finance.avisar` | Manda o aviso de compra no celular das pessoas que recebem avisos (campos opcionais `status`, `mensagem`, `quem`, `id`). |

O CoFinance não cria condições nem gatilhos de automação próprios.

## Remover

Em **Configurações › Dispositivos e serviços › CoFinance › ⋮ › Excluir**, o CoFinance sai por inteiro: o item da barra lateral e a pasta `/config/co_dados/co_finance` (compras, cadastros, notas e backups). **Exporte antes** se quiser guardar os dados. Depois, tire o CoFinance também do HACS.

Por segurança, só é apagada uma pasta dentro de `/config/co_dados/`. Se você escolheu outra pasta na instalação, ela fica, e você apaga à mão.

## Problemas comuns

| O que aparece | O que fazer |
|---|---|
| "fatura do Bradesco, mas nenhum cartão tem esse banco" | Cadastre o cartão daquele banco em ⚙ › Cartões. Se houver dois cartões do mesmo banco, escolha no cadastro qual deles lê a fatura em PDF. |
| "a soma das linhas não bate com a fatura" | O layout do PDF do banco mudou. Abra um *issue* (sem anexar a fatura) dizendo o banco e o mês. |
| O card não aparece | Reinicie o HA depois de instalar pelo HACS e recarregue a página do navegador. |

## Marcas de terceiros

Marcas de terceiros: os nomes, logotipos e marcas de bancos, bandeiras de cartão e lojas exibidos ou citados pelo CoFinance pertencem aos seus respectivos titulares. São usados apenas para identificar, para o próprio usuário, o banco, o cartão ou a loja de cada compra. O CoFinance não é afiliado, patrocinado nem endossado por nenhuma dessas empresas, e a licença do CoFinance não abrange essas marcas. O titular que preferir que sua marca não seja exibida pode pedir a retirada (abra um issue no repositório), e ela será removida.

## Licença

Software proprietário. O uso depende de licença concedida pelo autor e vale
para uma instalação. Redistribuir, revender ou publicar o código não é
permitido. Veja [`LICENSE`](LICENSE).
