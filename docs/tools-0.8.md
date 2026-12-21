# Ferramentas locais 0.8

## Escopo e critérios de aceitação

Controlar comandos enviados no campo de pedido, inclusive ditado revisado.
Não interpretar notas, histórico ou respostas do modelo como ações. Os botões
manuais de notas, navegador, disco e voz permanecem ações diretas do usuário.

- Nível 0 permite conversa. Nível 1 acrescenta horário e espaço livre.
  Nível 2 permite solicitar abertura de aplicativos autorizados. Níveis superiores
  ficam fora desta entrega. Começar em 1, com simulação de abertura ligada.
- Aceitar pedidos completos em português para Calculadora, Bloco de Notas e
  Paint. Não aceitar caminhos, parâmetros, sequências de comandos ou executáveis arbitrários.
- Aceitar um único verbo de abertura com dois ou três aplicativos
  distintos, separados por vírgula ou “e”. Validar a lista inteira e mostrar
  todos os nomes em uma única confirmação por pedido. Um item inválido, sem permissão ou
  recusado impede todas as aberturas. Simular sem solicitar confirmação.
  Após a aprovação, executar em ordem e informar os resultados individuais.
  Uma falha de execução não desfaz as aberturas anteriores.
- Simular sem iniciar processos. Para executar, exigir nível 2, aplicativo
  marcado para cada item e confirmação do pedido com recusa padrão.
- Na dev4, lembrar nível, simulação e lista apenas por opção explícita.
  Desmarcar e aplicar remove a preferência. Sem arquivo válido, iniciar nos
  padrões. Nunca salvar confirmações. Resumir listas aceitas pelo Windows,
  preservando detalhes em caso de falha de execução ou auditoria.
- Registrar horário UTC, ferramenta, nível e resultado localmente sem texto do
  usuário. Se a auditoria inicial falhar, bloquear a execução. Distinguir falha
  de registro posterior de falha na ação.
- Executar fora da thread Tk. Verificar o processo inicial e comunicar quando
  não for possível comprovar a abertura da janela. Não repetir automaticamente.
- Testar regras e falhas com processos simulados e diretório temporário.
  Validar a simulação local e deixar a abertura interativa para teste manual.

## Limites

O registro acompanha comandos reconhecidos, recusas e simulações. Não abrange
mudanças de configuração ou cliques nos botões manuais legados. A recusa na
confirmação cancela a abertura. Nova conversa descarta a resposta pendente,
mas não desfaz uma abertura já confirmada.

Executáveis são resolvidos pelo diretório de sistema do Windows. Na ausência
de mspaint.exe, solicitar ao Windows o aplicativo empacotado pelo identificador
fixo Microsoft.Paint_8wekyb3d8bbwe!App. O processo inicial pode delegar a abertura
a outra instância. O usuário ainda precisa conferir se a janela apareceu.
