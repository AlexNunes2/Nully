# Estado do projeto

## Base verificada
Estável [0.9.0](https://github.com/AlexNunes2/Nully/releases/tag/v0.9.0).
Em desenvolvimento 1.0.0.dev5 na branch `feature/windows-portable`.
Local inicial: 0.3 sem Git; diferenças
analisadas e arquivo preservado em backup local ignorado. Sincronização preservou
o histórico remoto. `main` acompanha `origin/main`; fundação em `develop`, trabalho
de voz na branch `feature/local-speech-recognition`.

## Implementado
Interface Tkinter, SQLite de notas, seleção de contexto, Ollama com dois modelos,
quatro trocas temporárias, comandos locais, duas vozes Windows, leitura automática,
atalho Ctrl+Enter, prévia/cópia e abertura manual de ChatGPT.

## Fundação e voz
Ambiente virtual Python 3.13 criado. Documentação de continuidade e segurança
adicionada; estratégia de modularização incremental definida. Sem migração de banco.
`src/nully/voice.py` implementa captura limitada e transcrição CPU INT8;
`voice_ui.py` controla worker/fila, seleção de entrada, indicador, parada e
cancelamento. Texto fica editável e não é enviado automaticamente. TTS e captura
são mutuamente exclusivos. Modelo fica fora do repositório; runtime usa arquivos
locais. Preparação é uma operação de download explícita.

Dependências opcionais em `pyproject.toml`, versões verificadas em
`requirements-voice-lock.txt`. PyAV 19.1.0 apresentou incompatibilidade real com o
decodificador Faster-Whisper 1.2.1 (`metadata_errors`). Faixa limitada a `<17`;
PyAV 16.1.0 validado. Consulte `docs/voice-0.5.md` para decisão e aceitação.

## Testes realizados
Retomada dev2, Windows/Python 3.13: 31 testes unittest passaram, incluindo sete
novos casos de compatibilidade e atualização da lista. A regressão original passou.
Consulta real encontrou seis entradas compatíveis, sem captura; síntese Maria/Daniel
passou sem reprodução sonora. Dependências não foram alteradas.

Evidências anteriores da dev1 (inferência real não repetida nesta retomada):
- `python teste_interface.py`: passou na base 0.4 e após a integração; Tk oculto,
  banco temporário e respostas de IA simuladas.
- Suíte unittest: 24 testes passaram; silêncio, limites, cancelamento, captura/dispositivo simulados,
  modo offline, entrega revisável, erros, intertravamento com síntese e banco antigo.
- `pip check`: dependências consistentes. Isso sozinho não detectou o problema PyAV;
  o teste de integração real foi necessário.
- `scripts/validate_voice.py`: transcrição real de fala sintética fictícia nas duas
  vozes, com CPU INT8. Maria: 7,57 s de áudio / 3,55 s de processamento (inclui carga);
  Daniel: 7,19 s / 1,95 s. Silêncio: texto vazio. Medidas pontuais, não benchmark geral.
- `scripts/check_local.py --ollama`: síntese Maria/Daniel sem reprodução passou;
  ambos os modelos recuperaram a cidade fictícia na segunda consulta real.
- Dispositivos enumerados e formatos consultados, sem abrir microfone.

Os testes automáticos usaram dispositivos simulados. Em teste manual da dev2
com banco temporário, o usuário confirmou reconhecimento da fala em português,
resposta à pergunta e reprodução sonora. A amostra foi uma única pergunta.

## Aceitação manual concluída

A verificação final da 0.5.0 passou nos 35 testes automatizados e na regressão
original da interface, com banco temporário e sem ativar o microfone.

O usuário confirmou a captura em português, a edição antes do envio, a resposta
falada, o cancelamento e a parada sem texto em silêncio. O teste com ruído foi
satisfatório nas condições avaliadas, sem medição de precisão. A leitura ignora
os marcadores de ênfase e a interface exibe o negrito corretamente.

Também foram confirmados o microfone padrão, a manutenção da escolha manual
após atualizar a lista, as vozes Maria e Daniel e a legibilidade e resposta da janela.
A listagem compara índice e nome. Se a seleção desaparecer, exigir nova escolha.
Dispositivos idênticos podem compartilhar nomes e o formato é revalidado na captura.

## Limites e próxima ação

Cancelamento de inferência é cooperativo. O download não tem cancelamento fino.
Permissões gerais, auditoria, CI, instalador e definição da licença seguem pendentes.
Versão anterior [0.5.0](https://github.com/AlexNunes2/Nully/releases/tag/v0.5.0).

## 0.6.0 — aceitação local concluída

Base publicada v0.5.0, branch local `feature/wake-word`. Ver [especificação](voice-0.6.md).
Uma tentativa por clique, até 10 s para o nome, sem escuta contínua.
O Whisper confundiu o nome isolado com uma saudação no primeiro ensaio.
Uma indicação de vocabulário restrita à ativação permitiu reconhecer o nome.
Esse viés pode produzir falsos positivos. Nenhum pedido é enviado automaticamente.

Passaram 39 testes, a regressão original e `scripts/validate_voice.py --wake`.
Para cada voz sintética, duas pronúncias ativaram e duas saudações foram rejeitadas.
Não foi aberto microfone nos testes automáticos. A amostra não mede precisão geral.

As variantes “nulai”, “nuuli” e “Nú-li” ativaram com Maria e Daniel em ensaio
sintético. Ambas rejeitaram “Bom dia”. Os 39 testes passaram com os novos casos.
Em teste manual com voz natural, “Nuli” (Nú-li) ativou a gravação do pedido.
Essa é a pronúncia de referência para Nully. As demais variantes continuam aceitas.

No teste manual, “Bom dia”, “Olá, tudo bem?” e “Qual é a previsão do tempo?”
não iniciaram a gravação do pedido. A amostra não estima a taxa de falsos positivos.

O teste manual confirmou que cancelar antes da fala desligou o microfone.
Com ruído de fundo, “Nuli” iniciou a captura do pedido. Apenas o ruído
não ativou a captura e a escuta terminou automaticamente.

A aceitação cobre uma tentativa por clique. Não há escuta contínua.
## 0.7.0 — gestão das memórias

Ver [memória local](memory-0.7.md). A abertura do banco cria a tabela auxiliar
categorias_notas e um gatilho de limpeza, sem reescrever notas antigas.
A classificação inicial semântica é um padrão de exibição. A busca por termos
não aprende hábitos nem grava conversas. Selecionar no gerenciador apenas exibe
a nota. Incluir no contexto mantém as demais seleções da janela principal.

Passaram 45 testes e a regressão original com dados fictícios. Foram verificados
esquema legado, reabertura, edição, exclusão, busca, exportação sem sobrescrita,
seleção explícita e prévia Tk. Não foi usado o banco pessoal. A busca e a leitura
SQLite ainda são síncronas e precisam de medição com acervos grandes.

No teste manual, a resposta trouxe o dia correto com a nota selecionada.
Sem a nota, o modelo sugeriu fontes externas sem evidência. A instrução do
Ollama agora orienta a usar o gerenciador se faltar contexto e não houver
notas anexadas. A resposta pode variar. Usar Nova conversa entre cenários,
pois desmarcar uma nota não apaga as quatro trocas recentes.

## 0.7.0 — recuperação e aceitação manual

A abertura usa Assistido. Manual respeita a seleção, Assistido confirma o lote
de sugestões e Automático restringe as sugestões à tabela notas_automaticas.
Nenhuma nota recebe permissão por padrão. Gatilhos removem a autorização na
exclusão ou atualização. O gerenciador salva a escolha na mesma transação.
O histórico com notas é filtrado por ID e texto a cada pergunta. Ver README.

Passaram 48 testes e a regressão original com dados fictícios e IA simulada.
Cobertura inclui confirmação, recusa, cancelamento, permissão persistente,
revogação, isolamento do histórico, prévia e indicação de fontes na interface.

Na demonstração com banco temporário, o modo Assistido identificou a nota
relevante. O Automático recuperou a informação com autorização. Após revogar
a permissão, salvar e iniciar nova conversa sem seleção manual, a resposta
não informou a data. Esse ensaio não avaliou a revogação na mesma conversa.

Na DEMO, após editar a nota, escolher Operacional e autorizar o uso automático,
a nova conversa recuperou sexta-feira em vez de terça-feira. O teste ocorreu
na mesma sessão. A reabertura do banco foi coberta pelos testes automatizados.

Para uso cotidiano e validação manual de persistência, abrir o lançador normal
com `python Nully.py`. Exemplos salvos como notas comuns ficam disponíveis
entre sessões. Usar apenas os exemplos nas verificações manuais. Manter os
testes automatizados em bancos temporários, sem acessar o banco pessoal.

O usuário confirmou os testes finais do modo Manual com e sem seleção e
da exportação pelo diálogo do Windows, incluindo texto e categoria no JSON.
A recuperação usa termos em comum e não identifica sinônimos automaticamente.

## 0.8.0.dev1 — ferramentas do Windows

Base publicada v0.7.0, branch local `feature/windows-tools`. Ver [especificação](tools-0.8.md).
Implementados níveis de sessão 0 a 2, lista fixa de aplicativos, simulação por padrão,
confirmação individual e auditoria local. A política cobre comandos por texto
e ditado enviado pelo usuário. Botões manuais legados continuam independentes.

O reconhecedor aceita a saudação “Ei Nully” e variantes fonéticas antes de
pedidos de abertura. O teste Tk com indisponibilidade simulada do Ollama
confirmou que o pedido entrou em simulação sem consultar o modelo.
O teste Tk cobre agora “Em Nul”. Os testes do reconhecedor também cobrem
“Em Null”, a saudação original e a rejeição de negações e argumentos extras.

Passaram 59 testes e a regressão original com banco temporário. Processos e
abertura do Paint empacotado foram simulados. A consulta real confirmou os
executáveis da Calculadora e do Bloco de Notas e o registro do Paint no Windows.
Nenhuma janela desses aplicativos foi aberta durante os testes automáticos.

Em testes manuais no Windows, a Calculadora abriu após autorização.
Ao recusar o segundo pedido, o usuário confirmou que a abertura foi cancelada.
O usuário também confirmou a mensagem de simulação da Calculadora.
Um teste Tk abriu duas sessões no mesmo processo com o mesmo banco temporário.
Após autorizar a Calculadora e desativar a simulação na primeira, a segunda
iniciou no nível 1, com simulação ativa e nenhum aplicativo marcado.
O usuário confirmou a abertura do Bloco de Notas e do Paint em pedidos
separados. Os três aplicativos previstos tiveram abertura real validada.
Na dev1, cada pedido aceitava apenas um aplicativo.

## 0.8.0.dev2 — listas de aplicativos

Um verbo pode indicar até três aplicativos distintos. A interface mostra a
lista e pede cada confirmação antes de iniciar os processos. Uma recusa
cancela o conjunto. Falhas após o início não desfazem aberturas anteriores.
Passaram 60 testes e a regressão original. O teste Tk simulou uma recusa
na segunda confirmação. O executor foi testado com processos simulados,
incluindo ordem de abertura, simulação e ausência de permissão.
No teste manual, o usuário confirmou que as três janelas abriram após três
confirmações em um único pedido. A Nully detectou o processo da Calculadora
e o envio dos demais pedidos ao Windows. A verificação das janelas foi humana.
## 0.8.0.dev3 — confirmação única

Uma única pergunta mostra a lista completa após verificar cada permissão.
A resposta padrão é Não. A autorização vale somente para o pedido atual.
Passaram 60 testes e a regressão original. O teste Tk simulou aprovação e
recusa e verificou uma chamada de confirmação por pedido em ambos os casos.
O usuário confirmou a abertura dos três aplicativos em um pedido no Windows.

## 0.8.0.dev4 — preferências de ferramentas e resposta resumida

A persistência local é opcional e vem desmarcada. O diálogo mantém a
confirmação por pedido. A resposta resume dois ou três encaminhamentos sem
erros e mantém detalhes se houver falha ou problema de auditoria.
Passaram 62 testes e a regressão original. Sessões Tk com pasta temporária
validaram os padrões, a persistência e a remoção. Processos simulados
validaram os resumos e falhas. A verificação automática de janelas segue pendente.
Em teste manual no Windows, o usuário confirmou que as preferências foram
mantidas após reiniciar e que o resumo se adaptou à quantidade de aplicativos.

## 0.8.0 — versão estável

Mantido o comportamento validado na dev4. O Windows pode delegar a abertura
a outra instância. A confirmação visual das janelas continua a cargo do usuário.

## 0.9 — avaliação inicial

O [diagnóstico opcional](integrations-0.9.md) inicializou o App Server real
por stdio e encerrou sem abrir conversa. A suíte passou em 65 testes,
incluindo simulações de protocolo e CLI ausente. Regressão original aprovada.
Na avaliação inicial o aplicativo estava na 0.8.0. Nenhuma conta foi conectada à
Nully. Não foram testados inferência remota, franquia nem uso de créditos.

O modo opcional `--restrictions` confirmou uma sessão efêmera real sem
turnos, em perfil temporário. Passaram 68 testes e a regressão original.
Os cenários de configuração incompatível e sessão insegura foram simulados.
Decisão — manter Ollama e a transferência manual. A configuração observada
não garante ausência de leitura de arquivos nem bloqueio de créditos pagos.
Antes de reconsiderar inferência remota, verificar isolamento de contexto e
uma garantia de uso exclusivo da franquia. Ver [limites](integrations-0.9.md).

## 0.9.0 — roteamento local

O roteador em `src/nully/intelligence.py` mantém a seleção de Qwen ou Gemma,
o histórico limitado e as APIs do lançador. O Codex continua fora do aplicativo.
Passaram 73 testes e a regressão original. Falhas de rede, respostas inválidas
e tentativas de troca de destino foram simuladas. Ambos os modelos locais
recuperaram contexto fictício em consultas reais. As duas vozes passaram na
síntese sem reprodução. Nenhum microfone foi ativado. Não houve teste com
desconexão física da internet.

Próxima etapa — especificar o modo residente da 1.0, incluindo controles de
saída, comportamento ao fechar a janela e limites de captura em segundo plano.
Na entrega 0.9.0, distribuição e licença ainda estavam pendentes.

## 1.0.0.dev1 — área de notificação

O X preserva a sessão e envia a janela para a bandeja no Windows. Sair
encerra a aplicação. Sem dependências novas ou inicialização automática.
Ver [critérios e limites](resident-1.0.md). A fala já iniciada pode terminar.

Passaram 80 testes e a regressão original. O teste de integração adicional
usou Tk, banco temporário e dois registros reais do ícone. Os cliques,
a seleção do menu e a lista de microfones foram simulados. Cancelamento
de áudio e reinício do Explorer foram testados com simulações.
O usuário confirmou a visibilidade do ícone, o envio à bandeja pelo X e o
encerramento por Sair. A restauração por clique também foi validada manualmente.

Na revisão da dev1, o painel verifica o cancelamento também no retorno da
captura, antes de reconhecer o nome ou iniciar a transcrição. Passaram 81
testes e a regressão original. O teste Tk com captura simulada verificou
os dois modos, o bloqueio de nova captura na bandeja e a restauração.
No teste com captura real, o indicador de uso do microfone no Windows
desapareceu após clicar no X. Ao restaurar a janela pelo ícone, o usuário
confirmou que o campo de entrada permaneceu sem a transcrição cancelada.

## 1.0.0.dev2 — RAM

Monitor opcional por sessão com meta de 10% da RAM física instalada.
Mede apenas o processo atual. Mantém a captura em andamento e libera o
Whisper ocioso quando a meta é atingida. Sem histórico ou consultas de disco.
Passaram 85 testes e a regressão original. Medição real no Windows com
banco temporário e silêncio sintético confirmou dois ciclos de carga e
liberação do Whisper. O limiar e o alerta na interface foram simulados.
O usuário confirmou o indicador de RAM em uso real, abaixo da meta.
Não há garantia de teto rígido. A inicialização com o Windows permanece desativada.

## 1.0.0.dev3 — tempo até a meia-noite

Consulta determinística nos níveis 1 e 2, com auditoria local. A interface
respondeu usando o relógio real sem consultar o Ollama no teste Tk com
banco temporário. Limites de horário e virada do ano testados com datas
fixas. Passaram 88 testes e a regressão original. O Whisper local transcreveu
a pergunta sintetizada por Maria e Daniel. As duas transcrições acionaram
o relógio e a duração foi sintetizada sem reprodução. O teste usou áudio
em memória, sem microfone. O usuário confirmou o funcionamento da consulta
na validação manual. Próxima etapa — verificar o pacote em ambiente isolado.

## 1.0.0.dev4 — pacote Python

O [teste de distribuição](distribution.md) construiu o wheel com fontes
explícitas e verificou os arquivos, as versões e a entrada gráfica. Instalação
base validada sem acesso à rede na etapa de instalação, em ambiente virtual
limpo com Tk e SQLite temporário. A construção usa pip com isolamento.
O comando gráfico instalado abriu a janela no Windows. Passaram 88 testes,
a regressão original e o pip check. As 27 versões do arquivo de dependências
de voz coincidiram com a instalação local.

O comando requer Python e o ambiente instalado. Não foi publicado binário.
Pendente validação em outro Windows sem o ambiente de desenvolvimento.

O mantenedor escolheu GPL-3.0-only para o código da Nully. O texto integral
está em `LICENSE` e a versão exata consta no README e nos metadados Python.
Antes de distribuir binários, verificar atribuições e código fonte correspondente.
O wheel da dev4 passou na verificação de LICENSE, expressão SPDX e instalação
isolada. Repetidos os 88 testes e a regressão original com sucesso.
A [triagem das 27 dependências](distribution.md) identificou avisos e
bibliotecas nativas que exigem revisão antes do instalador.

## 1.0.0.dev5 — edição portátil básica

O [pacote interno](distribution.md) passou no autoteste antes e depois
da extração com espaços e acentos, sem Python no PATH e com perfil temporário.
Foram verificados hash, licença da Nully, janela Tk, SQLite, RAM e relógio.
Passaram 89 testes, a regressão original e a instalação limpa do wheel.
O teste não substitui uma máquina sem Python. Não foram publicados binários.
Próxima etapa — validar a edição extraída em uso interativo, incluindo
síntese do Windows, ferramentas e bandeja. Manter a edição completa para
ditado. Revisar dependências e testar em outro Windows antes de distribuir.
