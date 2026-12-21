# 1.0 — residência no Windows

## Primeira entrega

- O X envia a janela para a área de notificação. Um clique no ícone restaura
  a mesma sessão. O menu de contexto oferece Abrir e Sair. Sair na janela
  também encerra o programa, inclusive se a bandeja estiver indisponível.
- Instalar o ícone antes de ocultar. Se falhar, manter a janela aberta.
  Quando o Explorer reiniciar, restaurar a janela para evitar uma sessão
  invisível. Remover o ícone ao restaurar ou sair.
- Cancelar captura, espera pela palavra de ativação e transcrição antes de
  ocultar. Aguardar a conclusão do cancelamento sem bloquear o Tk. Não
  iniciar gravação ou leitura de respostas na bandeja. Ações autorizadas
  já iniciadas podem terminar. Não instalar inicialização com o Windows.
- Preservar as permissões atuais ao ocultar, pois não é uma nova sessão.
  O modo residente não concede autorização para monitorar o computador.
- Testar com painel de voz simulado, falha de registro do ícone e sessão
  Tk temporária. Verificar o ciclo nativo sem abrir o microfone.
