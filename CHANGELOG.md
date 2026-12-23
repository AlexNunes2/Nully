# Changelog

## 1.0.0.dev5 — portátil básica de teste
- Construção local de um ZIP para Windows x64 com executável e autoteste isolado.
- Entrada por texto, sem microfone ou download de modelos na edição básica.
  A instalação completa preserva a entrada por voz.

## 1.0.0.dev4 — validação do pacote
- Teste do texto e dos metadados de licença do pacote e triagem das dependências de voz.
- Comando gráfico `nully` após instalação no ambiente virtual. Execução direta preservada.
- Teste de construção, conteúdo e instalação do wheel em ambiente temporário.

## 1.0.0.dev3 — relógio validado
- A Nully calcula o tempo até a meia-noite pelo relógio local, inclusive sem Ollama.
- Fluxo de transcrição, cálculo e síntese validado com áudio sintético nas duas vozes.

## 1.0.0.dev2 — indicador de RAM validado
- Monitor opcional de RAM da Nully com meta de 10% da memória física instalada.
- Ao atingir a meta, o painel libera o modelo de voz ocioso sem apagar arquivos.

## 1.0.0.dev1 — bandeja validada
- A restauração pelo ícone preservou o campo de entrada sem inserir o ditado cancelado no teste manual.
- No teste manual, o indicador de microfone do Windows desapareceu ao minimizar durante a captura.
- Teste manual confirmou o ícone, a minimização pelo X e o encerramento por Sair.
- O painel descarta áudio cancelado ao terminar a captura antes de chamar o reconhecedor.
- No Windows, o X envia a sessão para a bandeja após cancelar o áudio de entrada.
- Clique para restaurar. Use Sair no menu do ícone ou na janela para encerrar.

## Licenciamento após a 0.9.0
- Adoção da GNU GPL versão 3 exclusivamente (GPL-3.0-only) para o código da Nully.

## 0.9.0
- Roteador local com destinos explícitos para Qwen e Gemma, sem troca automática de provedor.
- Mensagens de falha do Ollama sem exibição do conteúdo bruto de erros.
- Verificação opcional de configuração e sessão efêmera do Codex sem autenticação ou envio de pedidos ao modelo.
- Diagnóstico opcional do Codex App Server por stdio, sem conversa nem envio de notas.

## 0.8.0
- Abertura da Calculadora, do Bloco de Notas e do Paint por texto ou ditado revisado, com até três aplicativos por pedido.
- Simulação por padrão, permissões por aplicativo e uma confirmação para a lista completa.
- Preferências locais opcionais, auditoria e resposta resumida. Confira as janelas no Windows.

## 0.8.0.dev4
- Opção de lembrar as configurações de ferramentas neste computador.
- Resposta resumida para listas encaminhadas ao Windows sem erros.
- Teste manual no Windows confirmou a persistência após reiniciar e a adaptação da resposta ao número de aplicativos.

## 0.8.0.dev3
- Uma única confirmação exibe todos os aplicativos do pedido. Cada aplicativo ainda precisa estar autorizado na sessão.

## 0.8.0.dev2
- Teste manual no Windows confirmou a abertura dos três aplicativos em um pedido após três confirmações.
- Listas de até três aplicativos distintos com um único verbo, simulação e confirmação individual antes de iniciar qualquer abertura.
- Uma recusa ou permissão ausente bloqueia toda a lista.

## 0.8.0.dev1
- Aberturas individuais do Bloco de Notas e do Paint validadas manualmente no Windows.
- Simulação da Calculadora validada manualmente. Novo teste Tk verifica a restauração das permissões entre sessões.
- Testes manuais no Windows confirmaram a abertura da Calculadora após autorização e o cancelamento após recusa.
- Reconhecimento local das transcrições “Em Nul” e “Em Null” antes de comandos de abertura.
- Permissões de sessão para comandos locais, com níveis 0 a 2.
- Simulação, confirmação por abertura e auditoria local de ferramentas.
- Calculadora, Bloco de Notas e Paint com destinos fixos.
- Pedidos de abertura com “Ei Nully”, “Nuli” ou “Nú-li” são reconhecidos localmente.

## 0.7.0
- Validação manual do modo Manual com e sem seleção e da exportação JSON com texto e categoria.
- Teste manual confirmou que a recuperação automática usou o texto atualizado
  da nota em nova conversa.
- Teste manual confirmou a recuperação automática de uma nota autorizada e
  a ausência da informação após revogação em nova conversa.
- Modos Manual, Assistido (padrão) e Automático, com autorização por nota.
- Indicação das notas usadas e filtro do histórico conforme o contexto atual.

### Gestão de memórias
- Orientação para consultar memórias quando faltam dados pessoais ou de projeto
  em uma pergunta sem notas anexadas.
- Gerenciador com cinco categorias, busca, edição e exportação individual em JSON.
- Sugestões locais por termos do pedido, com inclusão explícita no contexto.

## 0.6.0
- Cancelamento e ativação com ruído de fundo passaram no teste manual.
  O ruído isolado não iniciou a gravação do pedido.
- Três frases de controle sem o nome foram rejeitadas no teste manual de ativação.
- Teste com voz natural confirmou que “Nuli” (Nú-li) inicia a gravação do pedido.
- Ativação também aceita “nulai”, “nuuli” e “Nú-li” isoladamente.
- Escuta opcional por uma tentativa com verificação local do nome antes do pedido.
- Teste sintético de ativação com Maria e Daniel em `scripts/validate_voice.py --wake`.

## 0.5.0
- O teste manual de fala com ruído ambiente teve resultado satisfatório nas condições avaliadas.
- Teste manual confirmou que a captura termina automaticamente em silêncio
  sem acrescentar texto ao pedido.
- Respostas exibem negrito e itálico simples sem mostrar os delimitadores.
  O botão de cópia preserva a marcação original. A verificação manual confirmou
  a exibição do negrito sem asteriscos.
- A leitura automática e a prévia removem marcas de ênfase como ** no texto
  enviado à síntese. A resposta original continua disponível para cópia.
- A janela identifica e seleciona a entrada padrão compatível ao abrir, sem gravar.
  O cancelamento da captura foi confirmado em teste manual.
- Validação manual da dev2 confirmou fala, resposta e reprodução sonora.
- Após perder a seleção, atualizar novamente não escolhe outro microfone automaticamente.
- 0.5.0.dev2: listar somente entradas compatíveis, preservar seleção na atualização
  e descartar dispositivos obsoletos em falhas/cancelamento da listagem.
- 0.5.0.dev1: captura local opcional com seleção de dispositivo, indicador e limite.
- Transcrição Whisper small em CPU, filtro de silêncio e texto editável antes do envio.
- Cancelamento e exclusão mútua entre captura, consulta e síntese.
- Modelo local preparado por download explícito; nenhum áudio persistido por padrão.
- Testes de voz/interface e scripts de integração real com dados fictícios.
- Dependências opcionais e versões verificadas; restrição de PyAV após falha real.
- Fundação: instruções AGENTS, documentação técnica, ambiente virtual e política Git.
- Preservação da versão local anterior e sincronização com a base remota 0.4.

## 0.4
- Conversação local via Ollama, seleção de modelo e contexto de quatro trocas.

## 0.3 e anteriores
- Interface Tkinter, notas SQLite, comandos locais e síntese Windows pt-BR.
