# 0.9 — avaliação de integrações opcionais

## Decisão e critérios

Manter o Ollama como provedor local. Avaliar primeiro o transporte do Codex
em um diagnóstico separado, sem alterar a interface nem instalar pacotes.
O teste deve terminar com prazo limitado, verificar a resposta de inicialização,
não enviar mensagens ao modelo e não imprimir caminhos, credenciais ou respostas brutas.
O modo padrão testa somente a inicialização. Com `--restrictions`, exigir
configuração restrita e sessão efêmera vazia antes de encerrar sem inferência.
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

### Verificação de restrições

Execute `python scripts/check_codex.py --restrictions`. O perfil temporário
restringe o método de login ao ChatGPT, sem autenticar. O teste consulta
`config/read` e exige busca desativada, sem servidores MCP declarados, e
verifica as opções de shell, aplicativos, controle do computador, navegador,
subagentes e hooks. Em seguida usa `thread/start` sem `turn/start` e exige
sessão efêmera, sem turnos ou fontes de instruções declaradas, com sandbox de
leitura e rede desativada para os comandos. O perfil normal não é alterado.

Essas verificações não provam isolamento completo. Somente leitura ainda
permite ler arquivos. A política `never` impede pedidos de elevação, mas
não bloqueia por si só toda ferramenta. O diagnóstico verifica propriedades
declaradas pelo servidor e não executa ferramentas para testar o isolamento.

O [App Server](https://learn.chatgpt.com/docs/app-server) expõe
`account/rateLimits/read` para consulta de limites. A consulta não reserva
franquia. Na [referência de configuração](https://learn.chatgpt.com/docs/config-file/config-reference)
não foi identificada uma opção que garanta uso exclusivo da franquia
incluída por pedido. Manter inferência externa desligada até existir uma
garantia de custo e um limite verificável para o contexto enviado.

## Roteamento local e critérios de aceitação

- Derivar a seleção da interface das rotas autorizadas. Cada modelo tem
  um único destino. Rejeitar escolhas desconhecidas antes de montar o contexto.
- Preservar a instrução de sistema, o pedido e até quatro pares de mensagens
  anteriores limitadas a 650 caracteres por mensagem.
- Manter o transporte HTTP no endereço fixo do Ollama, sem redirecionamentos,
  repetição automática ou troca de provedor. Recusar conteúdo vazio ou inválido.
- Não mostrar texto bruto de erros do servidor. Testar indisponibilidade,
  respostas inválidas, seleção dos modelos e isolamento das ferramentas.
