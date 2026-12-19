# Ativação por voz 0.6 — experimento local

O botão de escuta autoriza uma tentativa com o microfone selecionado.
Aceitar a transcrição isolada de Nully, Nulai, Nuuli, Nú-li, Nu-li, Núli ou Nuli.
O reconhecimento acústico pode produzir outras grafias. Frases completas
e correspondências parciais não devem ativar a captura.
Dizer apenas “Nully” e esperar o indicador de gravação do pedido. A primeira
captura termina após uma pausa ou em até 10 segundos. Fechar a entrada antes
de reconhecer a palavra. Abrir a captura normal apenas se o nome for reconhecido.

Silêncio, outra frase, erro, cancelamento e fechamento devem encerrar a tentativa
sem entregar texto. Não rearmar automaticamente. Manter a captura manual,
o bloqueio durante a síntese e a revisão antes de enviar. Nenhum áudio em disco.

Reutilizar Whisper para testar a interação sem dependências adicionais.
Ele transcreve o trecho inteiro localmente e pode confundir palavras curtas.
Avaliar com fala sintética positiva e negativa, simular cancelamento e validar
com voz natural antes de considerar um detector dedicado ou escuta prolongada.
