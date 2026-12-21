# 0.9 — avaliação de integrações opcionais

## Decisão e critérios

Manter o Ollama como provedor local. Avaliar primeiro o transporte do Codex
em um diagnóstico separado, sem alterar a interface nem instalar pacotes.
O teste deve terminar com prazo limitado, verificar a resposta de inicialização,
não criar conversas e não imprimir caminhos, credenciais ou respostas brutas.
Ausência do CLI ou incompatibilidade não afeta a execução de `python Nully.py`.

## Alternativas oficiais

- [ChatGPT Plus](https://help.openai.com/en/articles/6950777-what-is-chatgpt-plus)
  inclui uso do Codex sujeito aos limites do plano. A API tem cobrança separada.
  O projeto não compra créditos, não configura recarga e não usa a API paga.
- [Codex CLI](https://developers.openai.com/codex/auth) permite login com
  ChatGPT ou chave de API. A existência do executável não comprova plano,
  método de login nem saldo. Evitar tarefas automáticas com `codex exec`.
- [App Server](https://developers.openai.com/codex/app-server) oferece
  comunicação estruturada por entrada e saída padrão. Uma conexão local
  não implica inferência local. Escolhido apenas para avaliar o protocolo.
- [MCP](https://developers.openai.com/codex/mcp) conecta ferramentas e
  recursos a clientes. Não concede inferência ou franquia. Nenhum servidor
  MCP será registrado nesta etapa.

## Validação

No Windows, com `codex.exe` de origem confiável no PATH, execute
`python scripts/check_codex.py`. Use uma instalação conhecida do CLI.
O script usa pasta temporária e ambiente reduzido, sem ler o banco da Nully.
O processo externo não é uma sandbox de rede. Não habilitar integração
com contas reais sem verificar custos, contexto enviado e permissões.
