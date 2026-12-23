# Arquitetura

## Base 0.9
`Nully.py` coordena a interface Tkinter, SQLite, comandos explícitos e
síntese Windows. A interface consulta modelos e sintetiza voz em
threads, verificadas por `after`. `teste_interface.py` exercita histórico e limpeza
com modelo simulado e banco temporário.

Ollama recebe apenas pedidos, notas selecionadas e até quatro trocas abreviadas,
em `127.0.0.1:11434`. Respostas não são interpretadas como código. O botão ChatGPT
somente abre o site. Não existe integração autenticada com ChatGPT Plus.
O [diagnóstico da 0.9](integrations-0.9.md) roda separadamente da interface.
O aplicativo não inicia o Codex e não depende dele.

## Evolução incremental
Adicionar módulos concretos em `src/nully/`, começando pela captura/transcrição e
sua integração visual. Manter o lançador e APIs existentes durante a transição.
O lançador localiza `src/`; isso evita confusão de importação entre `Nully.py` e um
pacote `nully` na mesma pasta em sistemas com nomes de arquivos sem distinção de caixa.
O módulo `intelligence.py` fornece o catálogo de modelos e a função de
conversa. Uma tabela imutável associa cada modelo permitido ao cliente
Ollama. O cliente recebe o contexto já filtrado. Uma falha encerra a
consulta sem selecionar outro destino.

Comandos reconhecidos seguem diretamente para o controle de permissões.
Perguntas livres passam pelo contexto e pelo roteador. A resposta do
modelo não retorna ao reconhecedor de comandos.
Personalidade será configuração independente da voz.

## Comandos da 0.8

`tools.py` reconhece pedidos explícitos antes da recuperação de memórias.
O painel `tools_ui.py` permite salvar a política localmente por opção explícita.
Tk solicita uma confirmação por pedido de abertura e passa a política imutável,
as chaves dos aplicativos e a decisão à thread de execução.
O executor verifica a política antes de abrir o aplicativo. Nenhum retorno
do Ollama entra no executor. O resultado volta ao Tk pela consulta periódica.

## Área de notificação do Windows

`tray.py` coordena a visibilidade e o cancelamento do áudio pelo Tk.
`windows_tray.py` carrega as APIs Win32 sob demanda via ctypes. Uma janela
auxiliar recebe as mensagens do ícone e registra a ação escolhida. O Tk
consulta a ação por temporizador e libera o ícone ao restaurar ou sair.

## RAM do processo

`ram.py` usa GetPhysicallyInstalledSystemMemory e K32GetProcessMemoryInfo.
As consultas ocorrem fora da thread Tk. O Tk atualiza o indicador e delega
a liberação do modelo ao mesmo painel que serializa as operações de voz.
O Ollama tem processo próprio e não é controlado pelo monitor.

## Débitos identificados
- Monólito, imports duplicados, tipagem escassa e tratamento genérico de erros.
- Modelos e prompt de personalidade fixos; falta descoberta/configuração.
- Permissões e auditoria restritas aos comandos locais. Cancelamento global e plugins pendentes.
- Banco em texto simples. A 0.7 adiciona categorias e recuperação lexical em
  `memory.py`, com revisão em `memory_ui.py`. A busca percorre as notas em RAM.
- Teste de interface é um script, não uma suíte abrangente.
- O código da Nully usa GPL-3.0-only. Revisar componentes de terceiros antes de distribuir binários.

Não há justificativa atual para PostgreSQL, banco vetorial, serviço HTTP próprio
ou reescrita em PySide6. SQLite e Tkinter continuam adequados ao escopo.
