# Especificação — voz 0.5

## Decisão
Faster-Whisper com Whisper small multilíngue, CPU INT8, português (`pt`), até seis
threads. Sounddevice/PortAudio captura mono float32 em 16 kHz. NumPy mantém os
blocos em RAM. Dependências opcionais: texto, notas e Ollama não exigem voz instalada.

| Opção | Benefício | Limite e decisão |
| --- | --- | --- |
| Faster-Whisper | API Python, INT8 CPU, Silero VAD | Escolhido; medir latência e pt-BR localmente |
| whisper.cpp | CPU e possíveis backends Vulkan/AMD | Alternativa futura; empacotamento/compilação adicionais |
| Vosk | Offline, modelos menores, streaming | Alternativa para comandos; qualidade pt-BR precisa comparação real |

Não foi realizado benchmark comparativo entre motores. Não presumir aceleração
CUDA em GPU AMD. O tamanho small é um ponto de partida para equilibrar recursos
e qualidade, não uma conclusão experimental. Licenças dos motores: Faster-Whisper
e whisper.cpp MIT; Vosk Apache-2.0. O modelo escolhido informa MIT. As licenças
dos componentes não escolhem a licença da Nully, ainda pendente de discussão.
Antes de distribuir, revisar também licenças transitivas e arquivos de atribuição.

Fontes consultadas:
- https://github.com/SYSTRAN/faster-whisper
- https://huggingface.co/Systran/faster-whisper-small
- https://github.com/ggml-org/whisper.cpp
- https://github.com/alphacep/vosk-api
- https://python-sounddevice.readthedocs.io/en/latest/installation.html

## Fluxo e critérios de aceitação
1. Ao abrir, listar em segundo plano sem capturar. Selecionar apenas o padrão
   indicado pelo PortAudio (`sounddevice.default.device[0]`) na primeira lista
   com entradas compatíveis. Sem padrão compatível, exigir escolha manual.
   A indicação de padrão não integra a identidade usada para manter a escolha.
2. Preparar modelo confirma download público (~500 MB) sem enviar áudio/texto.
   Armazenamento: `%LOCALAPPDATA%/Nully/models/whisper-small`; banco antigo inalterado.
3. Iniciar captura usa exclusivamente o dispositivo selecionado e mostra indicador.
   Dispositivo/driver deve aceitar mono 16 kHz; falha orienta escolher outra entrada.
4. Parar encerra captura e transcreve. Limite máximo 30 s, silêncio inicial 8 s,
   silêncio final 2 s. Limiar RMS inicial 0,008 e Silero VAD reduzem silêncio/ruído.
   Ruído contínuo ainda pode atingir o limite; não há supressão acústica sofisticada.
5. Captura e inferência não manipulam Tk nem bloqueiam a interface. Fila é consumida
   na thread principal. Apenas uma operação de voz fica ativa por vez.
6. Texto transcrito é acrescentado ao pedido, preservando o que já estava digitado.
   Usuário edita e envia por botão/Ctrl+Enter. Nenhum envio automático de transcrição.
7. Síntese e captura são mutuamente exclusivas. Consulta pendente bloqueia captura,
   evitando resposta falada durante gravação. Outras aplicações ainda podem produzir
   áudio captado pelo microfone; isso precisa de revisão humana.
8. Cancelar descarta o resultado e sinaliza parada. Inferência nativa em andamento
   pode terminar antes de observar o cancelamento; UI permanece responsiva.
9. Fechar encerra captura por sinal; nenhum WAV, log de fala ou transcrição é gravado
   automaticamente. Salvar nota continua uma ação explícita do usuário.
10. Modelo é carregado de caminho local com `local_files_only=True`. Somente o botão
    Preparar modelo usa rede; não existe fallback de transcrição para nuvem.

## Validação
### Refinamento dev2 — seleção de entrada
Consultar compatibilidade mono float32/16 kHz na listagem, em worker e sem abrir
stream. Oferecer somente entradas compatíveis. Atualizar deve preservar a seleção
se índice e nome continuarem iguais; se desaparecer, exigir nova seleção explícita.
Falha ou cancelamento da atualização deve limpar a lista para impedir uso de índices
obsoletos. A captura ainda revalida o formato para tratar desconexões posteriores.
Cobrir essas condições com dispositivos simulados e consulta real sem captura.

Automatizar silêncio/limites, captura simulada, liberação do stream, erros, ausência
de modelo, configuração offline, cancelamento, entrega editável e bloqueio TTS.
Preservar teste de regressão 0.4. Validar modelo real com fala sintética fictícia e
VAD, sem microfone. Validação humana: voz natural pt-BR, ruído ambiente, escolha de
microfone, latência percebida, layout/escala e saída sonora Maria/Daniel.

## Limites conhecidos
Não há wake word, gravação contínua, interrupção da síntese ou transcrição em tempo
real. Download pode ser retomado, mas não tem cancelamento fino nesta versão.
Qualidade com ruído e sotaques precisa de avaliação humana; revisar sempre o texto.
