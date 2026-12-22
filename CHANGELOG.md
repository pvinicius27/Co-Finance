# Novidades

Cada versão sai como **Release** no GitHub. O HACS mostra o número da versão (1.0.0, 1.0.1…) e deixa escolher qual instalar: veja [Atualizar ou voltar de versão](README.md#atualizar-ou-voltar-de-versão).

## 1.3.3 — Vale (Alelo, VR…) no aviso "Como pagou?"

- A maquininha costuma imprimir "Cartão de Crédito" (ou débito) na nota também quando o pagamento foi com vale. Agora, quando a nota diz crédito ou débito sem dizer o cartão, o aviso "Como pagou?" mostra também os cartões de benefício da pessoa. Tocar no vale grava a forma como Benefício, mesmo que a nota diga crédito.

## 1.3.2 — Pagamento pelo telefone não duplica mais

- **Cartão usado por duas pessoas (Android):** o banco avisa a compra nos dois celulares, às vezes um deles bem depois. Agora vale a hora da compra escrita no aviso ("no dia 21/12 às 13:01"): o aviso atrasado do outro celular é reconhecido como a mesma compra, não lança de novo e não manda outra notificação. A compra fica com a hora real da compra.
- **Mesma pessoa ou mesmo cartão:** mesmo que alguém tenha respondido "Quem comprou?" com outra pessoa, o aviso repetido do mesmo cartão não vira outra compra.
- **Repetido sem a hora:** outro pagamento igual (mesmo valor e loja, mesma pessoa ou mesmo cartão) em até 60 minutos entra, mas vai para o sino: Confirmar = foram duas compras · Desfazer = foi uma só (vai para as excluídas).
- **Nota com dois pagamentos iguais:** a nota junta com o pagamento de hora mais perto, e o outro vai para o sino com a mesma pergunta. Antes a nota não juntava com nenhum e a compra ficava em triplo.

## 1.3.1 — Nota do vendedor com cupom não fica mais em dobro

- **Cupom da plataforma:** a nota do vendedor vem com o preço cheio e o cartão cobra com o cupom, então os valores não batem e a compra ficava em dobro. Agora a nota e a cobrança do banco (fatura ou aviso do telefone) juntam pelo pedido do e-mail (mesmo vendedor, mesmo dia), sem precisar do print.
- **Vale o valor do banco:** a compra fica com os itens da nota e o valor pago no cartão; a diferença aparece como desconto ("cupom, saldo ou promoção"). Com o print do pedido, aparece o motivo exato.
- **Banco cobrou mais que a nota** (frete ou juros?): não junta sozinho; o sino avisa uma vez.
- **Na dúvida, não junta:** dois pedidos do mesmo vendedor, duas cobranças no mesmo dia ou dias diferentes ficam como estão.
- **Não é esta compra:** na ficha da compra, "Nota e banco › Não é esta compra" volta tudo como era (a compra do banco sai da lixeira) e não junta de novo.
- Na atualização, isso roda uma vez nas compras antigas (o arquivo de antes fica guardado).

## 1.3.0 — Mercado Livre antigos saem do sino

- **Desempate pelo mesmo dia:** o e-mail do Mercado Livre sem valor junta com a linha "MERCADOLIVRE*" da fatura quando há uma só possível, ou, havendo várias, uma só no mesmo dia do e-mail. Duas no mesmo dia: não junta.
- **Faturas já lidas:** o e-mail que chegou depois da fatura agora também encontra a compra da fatura (e a nota do vendedor que a fatura já confirmou). Na atualização, isso roda uma vez nas compras antigas (o arquivo de antes fica guardado). Valor, cartão e data não mudam: a compra só ganha o produto e o vendedor.
- **Sino mais limpo:** a compra do Mercado Livre que a fatura ainda pode trazer fica só no calendário ("aguardando o valor"); vai para o sino quando as faturas daquele período já foram lidas sem ela, ou depois de 45 dias.
- **Não é esta compra:** na ficha da compra, "Produto pelo e-mail › Não é esta compra" separa de novo e devolve o e-mail ao sino.

## 1.2.9 — Mercado Livre junta com o aviso do banco

- **Mercado Livre + pagamento pelo telefone:** o aviso do banco no celular (Android; no iPhone, quando passa pela Carteira) traz o valor e o cartão; o e-mail "Você comprou" traz o produto e o vendedor. Quando os dois chegam perto um do outro, viram uma compra só, sem pedir o print. A ordem não importa. Duas compras na loja ao mesmo tempo: não junta (fica o print ou a fatura).
- **⚙ › Pedidos online:** o intervalo para juntar é editável (padrão: 60 minutos).
- O print que chegar depois fica no lugar da compra do telefone (traz o preço de cada produto), sem duplicar.

## 1.2.8 — Número do pedido para o Co-Baby

- **Fraldas:** a lista de compras de fralda que o Co-Baby lê passa a trazer o número do pedido da loja. Quando a nota fiscal chega depois do pedido e é juntada a ele, o Co-Baby reconhece que é a mesma compra e não avisa de novo.

## 1.2.7 — Cupom conferido com o QR Code

- **Cupom (NFC-e):** antes de gravar, o CoFinance confere se a nota que a SEFAZ devolveu é a do QR Code (loja, número, série e mês, que vêm na chave). Se não bater, nada é gravado e aparece no sino "A SEFAZ devolveu outro cupom". Antes, uma resposta errada da SEFAZ podia gravar a compra de outro cupom.

## 1.2.6 — Fatura do Banco do Brasil no formato novo

- **Banco do Brasil:** lê o formato novo da fatura (dez/2026, o PDF que chega por e-mail), com "Resumo da fatura" e o total em "Total R$". Antes dava "Abri a fatura, mas não achei o vencimento ou o total". O formato antigo continua sendo lido.

## 1.2.5 — Dica da senha nos e-mails em HTML

- **Dica da senha da fatura do e-mail:** agora lê os e-mails dos bancos em HTML (acentos codificados, como `d&iacute;gitos`) e o texto inteiro do e-mail, não só o começo. Também entende "os 5 primeiros dígitos do CPF" mesmo sem a palavra "senha" por perto.

## 1.2.4 — Banco e dica da senha na fatura do e-mail

- **Fatura que chega por e-mail:** o nome do banco no sino agora também é procurado no texto do e-mail. Antes, e-mail encaminhado (Fwd:) aparecia só como "Cartão". Vale para as faturas que chegarem daqui em diante.
- **Dica da senha:** o campo de senha no sino mostra o que o e-mail do banco diz da senha, em quantidade de dígitos (ex.: "Senha do PDF — 5 primeiros dígitos"; "11 dígitos" quando é o CPF inteiro). Nada do CPF é guardado, só a regra.

## 1.2.3 — Fatura do cartão pelo e-mail (com senha)

- **Fatura em PDF que chega por e-mail:** e-mail de fatura de cartão com o PDF anexo, na caixa que o CoFinance lê (⚙ › Pedidos online), vai para o sino (🔔 › Faturas que chegaram por e-mail) e avisa no celular.
- **PDF com senha:** digite a senha no sino e toque em **Ler a fatura**. O PDF abre no navegador e entra na leitura de fatura de sempre. A senha não fica gravada.
- Precisa do Home Assistant 2025 ou mais novo (ação `imap.fetch_part`, da integração IMAP).

## 1.2.2
- **Cartões do Mercado Pago:** dois desenhos novos em ⚙ › Cartões › modelo, desenhados a partir da foto: **Mercado Pago Visa (preto)** e **Mercado Pago Visa Virtual**.

## 1.2.1
- **Correção urgente:** a 1.2.0 não carregava (erro ao iniciar a integração). Corrigido; nada muda nos dados.

## 1.2.0
- **Print do Mercado Livre pelo celular:** o Atalho do iPhone (ou o HTTP Shortcuts do Android) que manda o texto do print de "Detalhes da transação" ao webhook (`acao: print`, `texto`) agora é lido direto. Antes, o texto caía no caminho do cupom fiscal e era recusado.
- **⚠ Não consegui ler:** quando o que chega pelo celular (print ou link do cupom) não é lido, quem mandou recebe o aviso no celular com o motivo, mesmo sem receber os avisos de compras. O envio fica guardado no sino, em **Não consegui ler**, com **Tentar de novo** (lê outra vez, sem mandar de novo) e **Descartar**. Ficam guardados os 20 últimos.

## 1.1.9
- **⏳ Aguardando o valor:** a compra do Mercado Livre que chegou só pelo e-mail aparece na lista de Compras e no calendário, no dia do pedido, sem valor e fora de todos os totais. Tocando nela: **Enviar a nota fiscal**, **Colar o texto do print** ou **Não comprei**.
- **A nota fiscal do vendedor completa o pedido:** a nota (PDF ou XML) com o mesmo CNPJ do vendedor do e-mail, em data plausível e com um único pedido possível, entra como a compra do pedido, com o valor da nota. Se a fatura já tinha trazido a cobrança, a nota fica no lugar dela, com o cartão e as parcelas da fatura. Antes, a nota virava outra compra.

## 1.1.8
- **Mercado Livre esperando o print aparece no sino:** o pedido lido do e-mail "Você comprou" (sem valor nem cartão) fica em 🔔 › Pedidos para conferir, com o produto, o vendedor e um campo para colar o texto do print de Detalhes da transação (**Ler o print**) ou **Não comprei**. No Android, o texto sai do print pelo Google Lens. Antes, o pedido ficava parado sem aparecer, e o aviso mandava colar o texto num campo que não existia mais.
- **A fatura completa o pedido sem print:** ao trazer as compras da fatura, a cobrança do Mercado Livre ganha o produto, o vendedor e quem comprou do e-mail, quando há um único pedido possível (mesma loja, até 10 dias) e um única cobrança para ele. Com dúvida, nada muda. O print que chegar depois junta na mesma compra, sem duplicar.
- O aviso do celular "Mercado Livre: falta o print" agora diz o caminho certo no iOS e no Android.

## 1.1.7
- **Endereço do Home Assistant dentro do celular da pessoa:** em ⚙ › Pessoas › 📱 Celular › 3. Montar o botão CoFinance, o endereço aparece pronto (com "trocar") ou, se faltar, o campo para preencher e salvar ali mesmo, sem sair da pessoa. É um só para a casa toda; o código do final o CoFinance cria sozinho.
- **Sem código incompleto:** "Copiar código do atalho" (Android) e o novo **"Copiar endereço completo"** (iOS) só liberam com o endereço preenchido.
- O item "Endereço para os celulares" saiu do menu ⚙ (e dos primeiros passos). Quem já tinha o endereço não precisa fazer nada; o antigo "em casa" continua valendo se o de fora estiver vazio.

## 1.1.6
- **Sistema do celular manda no resto:** em ⚙ › Pessoas › 📱 Celular, escolher "— escolha —" e salvar desliga o celular da pessoa (sem aparelho, avisos, pagamento pelo telefone, lembretes e link do atalho), e tudo abaixo do campo some. Antes, ao abrir de novo, a sugestão pelo aparelho voltava a preencher o sistema. Quem já tinha celular e nunca escolheu o sistema continua como antes (sugestão pelo aparelho, ou iOS).

## 1.1.5
- **Android com botão CoFinance, como o Atalho do iPhone:** em ⚙ › Pessoas › 📱 Celular, o código do atalho do app HTTP Shortcuts já vem pronto (endereço e nome da pessoa) para copiar. Um toque no atalho e você escolhe **Cupom fiscal**, **Nota fiscal** ou **Já comprei?**; a câmera lê o código e manda para o CoFinance.
- **Enviar nota aceita a página baixada pelo Chrome do Android** (.mhtml). Nota fiscal comum pelo portal da NF-e no Android: resolva o captcha, baixe a página e envie o arquivo.
- **Celular de cada pessoa num lugar só:** ⚙ › Pessoas › (nome) › **📱 Celular**, na ordem em que se faz: sistema (iOS ou Android), aparelho, passo a passo do botão CoFinance, pagamento pelo telefone e o que recebe. Cada pessoa vê só o passo a passo do sistema dela; o CoFinance sugere o sistema pelo aparelho, e quem ainda não escolheu continua como antes (iOS). "Atalho do telefone" passa a se chamar **Endereço para os celulares**. O texto da caixinha de pagamento pelo telefone agora diz o que acontece: a compra entra na hora e o aviso pede só o que falta.
- **Botão "📷 Escanear cupom/NF" no aviso de pagamento** (antes "Ler cupom"). No Android, com o link do atalho em ⚙ › Pessoas › 📱 Celular, ele abre o atalho CoFinance (antes só funcionava no iOS); sem o link, o botão não aparece.
- **Cupom pelo Compartilhar do Android:** o CoFinance acha o endereço do cupom mesmo quando o navegador manda o título da página junto.

## 1.1.4
- **Cadastro de cartão salvando de novo:** com dois cartões do mesmo banco marcados em "Ler a fatura deste cartão em PDF" (dois Itaú, dois BTG), nenhuma mudança nesses cartões era salva ("Outro cartão já usa esse banco"). A leitura da fatura já separa os cartões pelos finais, então a trava saiu.
- O erro ao salvar um cartão aparece junto do botão **Salvar** (antes ficava no alto da página, fora da vista).

## 1.1.3
- **Mesmo cartão no celular de mais de uma pessoa:** opção nova em ⚙ › Cartões, para o cartão (o mesmo número) que mais de uma pessoa da casa tem no celular. O aviso do banco chega nos celulares de todas; o CoFinance descobre quem comprou assim:
  - pagou aproximando o celular: a Samsung Wallet ou o Google Wallet avisa só no celular de quem pagou, e isso decide (o CoFinance espera até 1 minuto por esse aviso);
  - sem esse aviso (compra pela internet, cartão de plástico): a compra entra no nome do titular e chega a pergunta **Quem comprou?** nos celulares marcados. Segure o aviso e escolha o nome; a pergunta sai dos outros celulares. Sem resposta, fica com o titular.
  - No Android aparecem até 3 nomes no aviso.
- **Uma compra só:** o mesmo valor avisado por mais de um celular em poucos minutos (o banco em cada celular, ou o banco e a carteira juntos) vira uma compra só.
- **Cartão de uma pessoa só:** a compra fica com essa pessoa, mesmo quando o aviso do banco chega no celular de outra.
- **Compra parcelada:** o aviso "R$ 129,24 em 5x em LOJA" entra em 5 parcelas (antes entrava à vista), e a loja não leva mais o "5x em" junto. Na fatura, as parcelas casam com essa compra.
- **Avisos do Itaú:** o nome do cartão também é lido quando o aviso diz "no cartão …" (sem "seu").

## 1.1.2
- **Avisos no Android:** tocar no aviso do CoFinance agora abre a tela do CoFinance (o endereço de ⚙ › Avisos no telefone › Endereço do painel). Antes o Android abria a tela principal do Home Assistant; no iPhone já funcionava. Não precisa mudar nada na configuração.

## 1.1.1
- **Pagamento pelo telefone no Android:** o CoFinance passa a reconhecer o celular pelo aparelho do Home Assistant. Antes, quando o app dava nomes diferentes ao sensor **Última notificação** e ao celular de aviso (por exemplo `sensor.z_fold_zfold_last_notification` e `notify.mobile_app_zfold`), o aviso chegava, mas a compra era ignorada sem avisar.
- **Samsung Wallet:** a loja vem do texto do aviso ("PADARIA R$ 45,90") e o nome do cartão, do título. Antes o nome do cartão aparecia no lugar da loja.
- **Avisos do banco:** a loja não leva mais o "no dia 15/12" junto, e o nome do cartão do aviso ("no seu cartão …") ajuda a achar o cartão.
- Quando chega um aviso de pagamento de um celular que não está em nenhuma pessoa (⚙ › Pessoas › Pagamento pelo telefone), o registro do Home Assistant diz isso.
- A página da versão no GitHub volta a mostrar as novidades.

## 1.1.0
Tela nova em várias partes e duas funções novas. Os dados de antes continuam valendo; nada precisa ser refeito.

**Resumo**
- Topo com **Gastei**, **Já paguei** e **Falta pagar**, e a comparação com o normal ao lado ("▼ 12% vs normal"). Variação muito grande aparece como "mais de 3×".
- **Régua do mês:** os vencimentos num traço do dia 1 ao fim do mês, com o dia de hoje marcado. Tocar num ponto mostra o que vence.
- Cartões maiores, com o **Extrato do ciclo** ao lado e os botões **Paguei** e **Abrir fatura** ali mesmo.
- Calendário "Gastos por dia" mais limpo: os dias que ainda não chegaram mostram só o número.
- Barra de configuração numa linha só ("3 de 6 prontos"), contando os 6 passos certos.

**A pagar**
- **Valor de um mês só nas contas da casa:** dá para mudar o valor de **só este mês**, **deste mês em diante** ou **de todos os meses não pagos**, e voltar ao padrão. Mês já pago não muda: vale o que foi pago.
- **Não é assinatura:** tira da lista de Assinaturas uma loja que não é assinatura (as compras continuam onde estão). Dá para voltar.
- Filtro por cartão no **Mês a mês** e no **Já comprometido**. Cartão sem fatura no mês não aparece mais.
- Gráfico **Já comprometido** com escala pelas barras (dá para comparar os meses); a média, quando fica muito acima, vira um rótulo no alto. Sem nada comprometido, aparece uma frase em vez do gráfico vazio.
- Um aviso só quando há conta vencida (antes vinham dois parecidos).

**Lançar e configurar**
- O **+** do topo agora também abre **Fatura do cartão** e **Conta da casa**.
- ⚙ Configurações com caixas, campos e horários de aviso no mesmo visual da tela (os horários viraram botões grandes).

**Mais firme**
- Sem conexão com o Home Assistant no meio do uso: aparece "Sem conexão… Última atualização às HH:MM" com **Tentar de novo**, e os números continuam na tela. Mensagens de erro em português.
- Valores grandes (a partir de R$ 100 mil) não se sobrepõem no celular; nomes longos de loja terminam com "…".
- Teclado e leitor de tela: o foco volta ao botão depois de fechar uma janela, o menu ⋯ fecha com Esc, e as barrinhas do topo têm nome.
- Novo ícone da integração.

## 1.0.15
- Resumo: mês sem compras continua mostrando o calendário (dias vazios), sem a mensagem de lançar; lançar fica no "+" do topo.

## 1.0.14
- Janela da fatura e da compra: a faixa **Resumo · Compras · Editar** não some mais quando a lista de compras é comprida
  (antes ela era espremida até virar uma linha fina e não dava para trocar de aba).

## 1.0.13
- Fatura que veio maior porque a anterior não foi paga inteira: o cartão mostra o **valor do boleto** e o **Extrato do ciclo**
  explica a conta (fatura anterior, quanto foi pago e quando, o que ficou, encargos, compras) com os números impressos.
- **✓ Paguei** com duas opções: **Paguei o total** ou **Paguei parcial** (quanto foi pago). Fatura paga parcial mostra o que
  falta, e o gasto do mês passa a ser o que foi pago (o resto conta na fatura seguinte, sem contar duas vezes).
- **Sino › Fatura paga em parte?**: quando a fatura foi marcada como paga inteira, mas a seguinte mostra que o banco
  recebeu menos. Botões **Corrigir para paga parcial** ou **Está certo**; nada muda sozinho. Diferença de centavos não avisa.

## 1.0.12

- **Leitores de fatura mais robustos:** os rótulos dos bancos (vencimento, total, total anterior, cartão, parcela, saldo anterior, cotação do dólar…) são reconhecidos com letra maiúscula ou minúscula em todos os leitores (Itaú/Latam, Santander, Banco do Brasil, Bradesco, Bradescard, BRB e Inter). Uma mudança na escrita do banco não quebra mais a leitura da fatura.
- **Resumo · Preços que mudaram:** a referência é a última compra de cada produto, nos últimos 90 dias, comparada com a compra anterior de outro dia, também nos 90 dias, em qualquer loja ("outra loja" quando mudou). Cada linha mostra as duas datas. Taxa de entrega, frete e serviço ficam de fora.

## 1.0.11

- **Fatura do Itaú / Latam Pass:** os encargos do rotativo que aparecem só no resumo da primeira página ("Encargos (Financiamento + moratório)") voltaram a ser lidos quando o banco escreve com letra maiúscula. Sem eles a soma das linhas não batia com o total e a fatura não era gravada.

## 1.0.10

- **Resumo · Preços que mudaram:** quadro novo, logo abaixo do Mês a mês, com os produtos que subiram e os que baixaram nos últimos 90 dias (o último preço contra a compra anterior na mesma loja). Cada linha mostra o preço de antes e o de agora; tocar abre o histórico do produto; "Ver todos" abre a lista inteira.
- **A pagar · Cartões e parcelamentos:** o desenho do cartão mostra a próxima fatura de verdade ("Fatura aberta" enquanto ela ainda pode crescer). Antes ele dizia "Fatura · vence" mas mostrava o comprometido inteiro (fatura + parcelas futuras), que continua na linha de baixo.

## 1.0.9

- **Fatura › aba Compras:** cada compra da fatura agora abre a ficha dela (com a nota fiscal, os itens e as datas). Antes a lista era só texto e não abria nada.

## 1.0.8

- **Juntar o mesmo produto de outra compra:** na janela do histórico de preço (Compras › buscar › tocar no produto), a seção "Mesmo produto em outra compra" junta uma compra lançada à mão (sem nota) ou o mesmo produto com outro nome ou outra loja. Depois de juntado, o preço entra no histórico, no gráfico e nos números (marcado "à mão" quando não tem nota). "Separar" desfaz.
- **Gráfico do histórico:** com preços muito próximos, os números do eixo não ficam mais um em cima do outro.

## 1.0.7

- **Apple Pay × nota com valor um pouco diferente:** quando a hora do pagamento e a da nota estão até 180 minutos uma da outra e o valor difere até 2%, é a mesma compra (antes só juntava com o valor exatamente igual e ficavam duas compras). Os itens vêm da nota e conta o valor pago; vai para o sino com Confirmar/Desfazer (Desfazer = usar o valor da nota). Se houver uma nota de valor igual, ela tem preferência; com duas parecidas, não junta.

## 1.0.6

- **Resumo · Mês a mês em "Todo o período":** Crédito, Pix/débito e Sem forma ficam no alto, do mesmo tamanho do modo mês (antes desciam para baixo do título).
- **Escolher os anos para comparar:** os botões de ano viraram um seletor com caixinhas ("Todos os anos", "2024, 2025"…). Marque quantos anos quiser; o gráfico mostra só os marcados. "Todos os anos" marca tudo; desmarcar deixa só o mais recente. Cada ano ganha um tom próprio de verde.

## 1.0.5

- **A pagar · Cartões e parcelamentos:** tocar no cartão da frente voltou a abrir a janela com tudo do cartão (no "Lado a lado" o toque não chegava).
- **Mais espaço para os cartões:** no computador o leque ocupa a largura do quadro e espaça os cartões até os de trás aparecerem inteiros; em tela menor ele aperta sozinho, e no celular fica como antes.

## 1.0.4

- **A pagar · Cartões e parcelamentos:** os cartões aparecem igual ao Resumo em qualquer tela (computador e celular), seguindo a escolha feita lá (▥ Lado a lado ou ▤ Empilhados), com setas, pontinhos e arrastar para passar de um para o outro. Tocar no cartão da frente abre tudo dele. A fileira reta do computador saiu (não dava para passar os cartões com o mouse).

## 1.0.3

- **Resumo · Pagamentos:** as antecipações não aparecem mais uma por uma dentro do quadro (no ano inteiro viravam um bloco enorme de texto). Fica só o resumo, por exemplo "inclui 14 antecipações (R$ 13.618,85) ›"; tocar abre a janela com o total, quanto foi antecipado em cada cartão e a lista por mês (data, cartão e a fatura que cada uma abateu).

## 1.0.2

- **A pagar · Cartões e parcelamentos:** com muitos cartões, a fileira passava da largura do quadro e empurrava a página para o lado, sem as setas ‹ ›. Agora ela fica dentro do quadro, rola para o lado com as setas e para certinho em cada cartão. Cartão em pé (Inter, BRB, C6…) ao lado de cartão deitado: o valor embaixo de cada um fica na mesma altura.
- **⚙ Configurações:** saiu o grupo "Tela do Resumo" (Layout A/B). Ele era do Resumo antigo; o Resumo atual tem a montagem própria.

## 1.0.1

- **Importar um backup:** depois de importar, a tela recarrega todos os dados (financiamento, contas de água e luz, faturas do banco, busca e produtos). Antes, ela podia continuar mostrando o que tinha guardado de antes do import (por exemplo, pedir para ler o extrato do financiamento de novo) até a página ser recarregada.

## 1.0.0

A primeira versão com número de release. A tela nova, que estava em teste, passa a ser **a** tela do CoFinance.

### Tela nova

- **Quatro abas:** Resumo, A pagar, Áreas e Compras. O item **Finanças** da barra lateral e o card `custom:co-finance-card` já abrem a tela nova.
- **Compras · busca única:** um campo só procura por loja, área, pessoa, forma de pagamento, final do cartão, número do pedido, item e valor. Uma palavra que é nome de produto procura só nos itens. O período é o mesmo seletor de mês do topo; com busca, o padrão é "Todo o período".
- **Produto:** buscar um produto mostra cartões com o total gasto nele (e o valor da nota inteira embaixo). Tocar abre o histórico de preço: gráfico, tabela com data, loja, quantidade e preço, e o código de barras (EAN) ou o código da loja.
- **Áreas:** ao tocar numa área, a janela mostra o gráfico e as subcategorias. "Onde gastou" aparece só ao escolher uma subcategoria, ao lado da lista. Com uma subcategoria só, aparece direto.
- **A pagar:** o seletor do topo virou o período, com as opções 30 dias, 60 dias, 90 dias e 12 meses. A pagar conta sempre de hoje para frente, por isso o seletor de mês saiu. Em "Cartões e parcelamentos", os cartões ficam lado a lado no computador e no tablet, e rolam para o lado quando não cabem. No celular, aparecem como no Resumo, empilhados ou lado a lado. Ao rolar a página, os cartões passam por baixo da barra do topo.
- A aba **Produtos** saiu do menu. O que ela mostrava agora aparece na busca de Compras.

### Contas da casa

- **Apagar uma conta de água ou de luz** (lançada errado, de outra unidade…): abra a conta e vá em **Editar › Apagar esta conta**. Ela sai de A pagar e do histórico, como se nunca tivesse entrado: ler a pasta ou o PDF de novo traz a conta de volta. Para ela não voltar, tire o PDF errado da pasta.

### Datas das compras

- **Compra no cartão de crédito** fica no dia em que a cobrança aparece na fatura do banco. Antes de a fatura chegar, a compra em loja online (Shopee, Amazon, Mercado Livre, TikTok Shop) fica no dia do pedido, e as outras compras na data que já tinham. A data da nota fiscal não muda o dia. Pix e débito não mudam.
- A ficha da compra mostra as datas separadas: data da compra, nota fiscal emitida, cobrança no cartão e número do pedido.

### Compras

- Novo botão **Compra cancelada?** na ficha, que pode ser desfeito. A ficha mostra "aguardando estorno" até o estorno aparecer na fatura, e depois "estornada".
- **Nota × fatura:**
  - no parcelado em que o banco mostra só a 1ª parcela, a diferença de centavos do arredondamento é aceita;
  - na compra em marketplace, bastam o valor e o dia, porque a fatura traz o nome da plataforma e a nota sai no nome do vendedor;
  - pedido sem cartão pega o cartão da fatura.
- **Pedidos do Mercado Livre:** dois produtos com medida diferente (por exemplo 12V e 24V) não são tratados como a mesma compra.
- **Fatura do Bradesco:** o leitor deixou de confundir "Total para as próximas faturas" com o total da fatura.
- **Atalho do telefone (pagamento por aproximação):** o endereço do atalho responde quantas compras registrou (`{"ok": true, "registradas": N, "ignoradas": M}`) ou o erro (`{"ok": false, "erro": "…"}`). Assim o atalho só limpa a fila quando a compra entrou.
- **Integrações:** o serviço `co_finance.pedido` ganhou a ação `fraldas`. Ela lista as compras de fralda das notas (data, loja, descrição, código de barras, pacotes e valor), para outro app da casa usar.

## 0.0.50

A última versão com a tela antiga. Ela trouxe a aba Áreas: resumo do período, rosca e lista das áreas, pontos de atenção e detalhe da área (6 meses, subcategorias, linha do tempo, veículo, lojas e quem gastou).
