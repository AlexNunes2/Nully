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

## Consumo de RAM

- Monitor opcional por sessão, desligado inicialmente. Comparar o conjunto
  de trabalho atual do processo da Nully com 10% da RAM física instalada.
  Excluir outros processos, inclusive Ollama. Não coletar métricas de disco.
- Amostrar a cada 15 segundos, inclusive na bandeja, sem histórico. Mostrar
  o uso na janela. Ao atingir 10%, sinalizar e liberar o modelo de voz se
  estiver carregado e ocioso. Se ocupado, reavaliar na próxima amostra.
- A meta não é um teto obrigatório. Não interromper tarefas, encerrar processos
  ou remover arquivos. Uma leitura inválida não deve iniciar ações.

## Relógio local

Responder quanto falta para a próxima meia-noite pelo relógio local, nos
níveis 1 e 2. Aceitar texto e ditado revisado, sem consultar o modelo.
Usar horas e minutos completos, indicando quando faltar menos de um minuto.
Manter consultas de prazos de projetos fora desse cálculo.
