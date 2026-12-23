# Nully — 1.0.0.dev5

## Relógio local

Pergunte “Quantas horas faltam para o final do dia?” ou “Quanto falta
até a meia-noite?”. A Nully usa a hora local do Windows nos níveis 1 e 2,
sem consultar o Ollama. A resposta considera horas e minutos completos.

## Edição portátil básica para Windows

O [guia de construção local](docs/distribution.md) explica como produzir
um ZIP de teste com o Python incorporado. Esta edição aceita texto e mantém
a leitura por voz do Windows. Para usar o microfone, siga a instalação completa.

## RAM da Nully

Marque **Monitorar RAM da Nully** para acompanhar o uso de memória durante
a sessão. O indicador compara a RAM residente deste processo com a RAM física
instalada, a cada 15 segundos. Processos separados, como o Ollama, ficam fora
da medição. Não há histórico nem monitoramento de disco.

A partir de 10%, a Nully sinaliza o consumo e libera o modelo de voz ocioso.
O próximo ditado pode demorar mais ao recarregá-lo. A meta não impõe um
limite rígido. O monitor começa desligado a cada sessão.

## Bandeja do Windows

O **X** oculta a janela e mantém a sessão. Procure o **N branco em fundo azul**
na área de notificação, inclusive nos ícones ocultos. Clique para reabrir ou
use o botão direito e escolha **Sair**. O botão **Sair** da janela também
encerra o programa. Se o ícone falhar, a janela permanece disponível.

Ocultar cancela o ditado e a escuta. A Nully aguarda o microfone desligar.
Pedidos já enviados podem terminar. A fala em andamento pode concluir, mas
novas respostas não são lidas enquanto a janela estiver oculta.
Não há inicialização automática com o Windows.

## Inteligência local

Selecione Qwen ou Gemma na interface. Se o modelo escolhido estiver
indisponível, a Nully mantém o pedido para nova tentativa. Nenhum outro
provedor recebe a consulta automaticamente. Os comandos locais continuam
disponíveis com o Ollama desligado.

O [diagnóstico opcional do Codex](docs/integrations-0.9.md) roda separado
do aplicativo. A Nully não exige login, assinatura ou chave de API.

## Ferramentas do Windows

Digite **Abra a calculadora** e pressione Ctrl+Enter. Por padrão, a Nully
simula a abertura. Também reconhece “Abra o Bloco de Notas” e “Inicie o Paint”.
Use um verbo para até três aplicativos distintos. Por exemplo, “Nully, abra a
Calculadora, o Bloco de Notas e o Paint”. Revise o ditado antes de enviar.
Todos precisam estar autorizados para a execução. Uma única confirmação mostra a
lista completa. Uma recusa cancela tudo antes da primeira abertura.

Clique em **Ferramentas** para ajustar a sessão. O nível 0 mantém a conversa.
O nível 1 permite consultar horário e espaço livre e simular aberturas.
Para abrir um aplicativo, escolha o nível 2, marque o aplicativo, desmarque
a simulação e clique em **Aplicar**. A confirmação vale só para o pedido atual.
Por padrão, cada sessão começa no nível 1 com simulação ligada e permissões vazias.
Para reutilizar suas escolhas, marque **Lembrar configurações neste computador**
e clique em **Aplicar**. Desmarque e aplique para apagar as preferências salvas.
A confirmação de abertura continua obrigatória a cada pedido.

O controle cobre os comandos do campo de pedido. Os botões manuais, inclusive
**Abrir ChatGPT** e **Inserir espaço livre**, continuam independentes. A auditoria
dos comandos fica em `%LOCALAPPDATA%\AlexAssistente\acoes.jsonl`.
Consulte [escopo e limites](docs/tools-0.8.md).

## Memórias locais

Ao executar `python Nully.py`, as notas salvas ficam disponíveis nas próximas
aberturas. **Nova conversa** limpa a seleção e o histórico temporário, preservando
as notas. Uma demonstração com banco temporário é independente do banco normal.

O seletor **Modo de memória** volta a **Assistido** a cada abertura.
As notas selecionadas manualmente entram nos três modos.

- **Manual** usa apenas a seleção.
- **Assistido** pede confirmação para acrescentar até três notas relevantes.
  **Sim** inclui as notas completas, **Não** usa só a seleção e **Cancelar**
  preserva o pedido sem enviar. A prévia mostra a seleção antes da confirmação.
- **Automático** acrescenta até três notas relevantes autorizadas. Em **Gerenciar
  memórias**, selecione a nota, marque **Permitir uso desta nota no modo Automático**
  e clique em **Salvar edição**. Para revogar, desmarque e salve. A permissão
  persiste no banco. Desmarque também a nota na janela principal caso esteja
  selecionada manualmente. **Gerar prévia** mostra as inclusões automáticas.

O rodapé indica os números das notas da última resposta. Trocas anteriores
com notas só voltam ao modelo quando essas mesmas notas continuam no contexto
com os mesmos textos. **Nova conversa** limpa o histórico e a seleção manual.

Digite um pedido e clique em **Gerenciar memórias**. A janela sugere até três
notas por palavras em comum. Revise o conteúdo e clique em **Incluir no contexto**.
Confira a seleção em **Gerar prévia** antes de enviar. Para ver o acervo inteiro,
use **Todas**. Para criar uma memória, use **Salvar nota** na janela principal
e depois edite sua categoria no gerenciador. Salvar uma nota nova já a seleciona.

**Exportar nota** grava um JSON em texto simples. Escolha um arquivo novo em
uma pasta privada. **Excluir seleção** fica na janela principal. Após editar ou
excluir, use **Nova conversa** para descartar o histórico temporário anterior.
Veja a [especificação de memória](docs/memory-0.7.md).

Para testar a [ativação experimental](docs/voice-0.6.md), clique em **Escutar “Nully” (10 s)**.
Diga apenas “Nully”. Aguarde **GRAVANDO** antes de falar o pedido. A verificação
local pode levar alguns segundos. Revise e envie o texto manualmente.
Cada clique autoriza uma tentativa e, se o nome for reconhecido, uma captura
do pedido. Use **Cancelar áudio** para sair. Não há reativação automática.

Assistente pessoal para Windows 11 com texto, notas, IA local, síntese de voz e
transcrição local opcional. A versão 0.7.0 passou pela aceitação local no Windows 11.
Requer Python 3.10+ com Tk (validado com 3.13) e Ollama para perguntas livres.
Não usa chaves de API. ChatGPT Plus não inclui a API; o botão ChatGPT apenas abre
o navegador, com transferência manual de texto.

## Instalação local

No PowerShell, na pasta do projeto:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install ".[voice]"
.\.venv\Scripts\python.exe Nully.py
```

A opção `[voice]` instala Faster-Whisper, Sounddevice/PortAudio e dependências
para transcrição; sem ela, texto, notas e vozes Windows continuam disponíveis.
Com o ambiente ativado, `python Nully.py` continua válido. A lista de versões
verificadas no Windows/Python 3.13 está em `requirements-voice-lock.txt`;
para reproduzi-la, use `python -m pip install -r requirements-voice-lock.txt`
antes de instalar o projeto. Ela não garante compatibilidade com outros Pythons.
Não há assinatura adicional nem cobrança por transcrição local.

## Como executar

Após instalar o projeto, use `.\.venv\Scripts\nully.exe` para abrir a
interface sem console. Para trabalhar no código-fonte, prefira
`.\.venv\Scripts\python.exe Nully.py`. O comando instalado usa a cópia do
pacote no ambiente virtual. Para atualizá-la após alterações no código,
reinstale o projeto. Veja a [validação do pacote](docs/distribution.md).


1. Abra o Ollama. Confira os modelos instalados com `ollama list`. Para usar o modo de conversa, tenha pelo menos um destes modelos locais disponíveis, `qwen3.5:4b` ou `gemma4:e4b`.
2. Execute `python Nully.py`. Escolha o modelo no rodapé. Para leitura de voz use Maria ou Daniel do Windows em pt-BR.
3. Digite uma pergunta e pressione Ctrl + Enter. A primeira resposta pode demorar enquanto o modelo carrega.
4. Selecione apenas notas que deseja incluir na consulta. Uma única nota selecionada com campo vazio vira o pedido. Use Nova conversa para apagar o contexto temporário e desmarcar notas. A seleção de voz é persistente.

## Microfone e transcrição

1. Clique em **Preparar modelo** e confirme o download público do Whisper small
   (~500 MB). O modelo é salvo em `%LOCALAPPDATA%\Nully\models\whisper-small`.
2. A janela seleciona o microfone padrão ao abrir se ele for compatível. Caso
   contrário, escolha uma entrada manualmente. **Atualizar microfones** mostra somente
   entradas compatíveis com a captura. Atualizar preserva a escolha se ela continuar
   disponível; se desaparecer, será necessário selecionar novamente.
3. Clique em **Iniciar captura**. O indicador mostra quando o microfone está ativo.
4. Clique em **Parar e transcrever**, ou aguarde a parada por silêncio. Limite: 30 s.
5. Revise o texto acrescentado ao pedido e envie pelo botão ou Ctrl+Enter.
6. **Cancelar áudio** descarta o resultado. Inferência em andamento pode levar
   alguns segundos para encerrar. Fechar a janela sinaliza parada da captura.

A captura aguarda consultas e leitura de voz terminarem. Não existe escuta contínua
ou palavra de ativação. Após o download, a transcrição funciona localmente sem
internet. Áudio fica em RAM, sem arquivos permanentes; o transcritor não envia áudio
nem texto ao Hugging Face. Somente a preparação do modelo usa rede externa.

## Privacidade e limites

As consultas vão para o Ollama em 127.0.0.1 na porta 11434. A Nully mantém até quatro trocas recentes em memória, abreviadas para o modelo, incluindo notas enviadas. Excluir uma nota no banco não remove o contexto da sessão. As notas ficam em texto simples em %LOCALAPPDATA%\AlexAssistente\notas.sqlite. Não inclua esse banco no repositório. A captura depende de ação explícita. Respostas do modelo não são executadas como comandos.

## Teste

Execute `python teste_interface.py` para testar o contexto e a limpeza da conversa com respostas simuladas. Para testar o modelo real, informe uma cidade fictícia e pergunte o nome dela na próxima mensagem.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe teste_interface.py
.\.venv\Scripts\python.exe -m pip check
```

Integrações opcionais, sem abrir microfone:

```powershell
.\.venv\Scripts\python.exe scripts\validate_voice.py
.\.venv\Scripts\python.exe scripts\check_local.py --ollama
```

O primeiro usa fala sintética fictícia de Maria/Daniel e exige modelo já baixado.
O segundo verifica dispositivos, síntese sem reprodução e contexto real do Ollama.
Ao mudar de equipamento, confira a entrada selecionada, a transcrição e a saída sonora.

## Desenvolvimento

Leia [AGENTS.md](AGENTS.md), [estado atual](docs/project-status.md),
[arquitetura](docs/architecture.md), [requisitos](docs/requirements.md),
[segurança](docs/security.md), [especificação de voz](docs/voice-0.5.md) e
[roadmap](docs/roadmap.md).

## Licença

O código da Nully é distribuído sob a [GNU GPL versão 3](LICENSE),
exclusivamente nessa versão (SPDX `GPL-3.0-only`), sem garantia.
É permitido usar, modificar e comercializar o software. Ao distribuir
versões derivadas cobertas, preserve os avisos, identifique as alterações
e mantenha a mesma licença. Ao fornecer binários, disponibilize o código
fonte correspondente aos destinatários conforme a seção 6 da GPLv3.

Dependências, modelos e componentes de terceiros mantêm as respectivas licenças.
