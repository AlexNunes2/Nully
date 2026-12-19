# Nully 0.4

Assistente de texto para Windows 11 com leitura em voz alta. Requer Python 3.10+ com Tk e Ollama para perguntas livres. Não usa chaves de API. O botão ChatGPT abre o navegador e a transferência de textos é manual.

## Como executar

1. Abra o Ollama. Confira os modelos instalados com `ollama list`. Para usar o modo de conversa, tenha pelo menos um destes modelos locais disponíveis, `qwen3.5:4b` ou `gemma4:e4b`.
2. Execute `python Nully.py`. Escolha o modelo no rodapé. Para leitura de voz use Maria ou Daniel do Windows em pt-BR.
3. Digite uma pergunta e pressione Ctrl + Enter. A primeira resposta pode demorar enquanto o modelo carrega.
4. Selecione apenas notas que deseja incluir na consulta. Uma única nota selecionada com campo vazio vira o pedido. Use Nova conversa para apagar o contexto temporário e desmarcar notas. A seleção de voz é persistente.

## Privacidade e limites

As consultas vão para o Ollama em 127.0.0.1 na porta 11434. A Nully mantém até quatro trocas recentes em memória, abreviadas para o modelo, incluindo notas enviadas. Excluir uma nota no banco não remove o contexto da sessão. As notas ficam em texto simples em %LOCALAPPDATA%\AlexAssistente\notas.sqlite. Não inclua esse banco no repositório. Não há captura do microfone. Respostas do modelo não são executadas como comandos.

## Teste

Execute `python teste_interface.py` para testar o contexto e a limpeza da conversa com respostas simuladas. Para testar o modelo real, informe uma cidade fictícia e pergunte o nome dela na próxima mensagem.
