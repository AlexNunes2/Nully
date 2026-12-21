# Arquitetura

## Base 0.4
`Nully.py` reúne interface Tkinter, SQLite, comandos explícitos, cliente HTTP local
do Ollama e síntese Windows. A interface consulta modelos e sintetiza voz em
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
Em seguida, extrair memória, cliente de inteligência, síntese e ferramentas,
sempre com testes de regressão antes da movimentação.

Fluxo desejado: texto/voz → orquestração → contexto → provedor → permissões →
ferramenta explícita → verificação → resposta. Esse fluxo completo é futuro.
Personalidade será configuração independente da voz.

## Comandos da 0.8

`tools.py` reconhece pedidos explícitos antes da recuperação de memórias.
O painel `tools_ui.py` permite salvar a política localmente por opção explícita.
Tk solicita uma confirmação por pedido de abertura e passa a política imutável,
as chaves dos aplicativos e a decisão à thread de execução.
O executor verifica a política antes de abrir o aplicativo. Nenhum retorno
do Ollama entra no executor. O resultado volta ao Tk pela consulta periódica.

## Débitos identificados
- Monólito, imports duplicados, tipagem escassa e tratamento genérico de erros.
- Modelos e prompt de personalidade fixos; falta descoberta/configuração.
- Permissões e auditoria restritas aos comandos locais. Cancelamento global e plugins pendentes.
- Banco em texto simples. A 0.7 adiciona categorias e recuperação lexical em
  `memory.py`, com revisão em `memory_ui.py`. A busca percorre as notas em RAM.
- Teste de interface é um script, não uma suíte abrangente.
- Falta política de distribuição e licença; não escolher licença automaticamente.

Não há justificativa atual para PostgreSQL, banco vetorial, serviço HTTP próprio
ou reescrita em PySide6. SQLite e Tkinter continuam adequados ao escopo.
