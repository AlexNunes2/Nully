# Estado do projeto

## Base verificada
Versão estável: 0.4, commit remoto `c171be0`. Desenvolvimento: `0.5.0.dev2`.
Local inicial: 0.3 sem Git; diferenças
analisadas e arquivo preservado em backup local ignorado. Sincronização preservou
o histórico remoto. `main` acompanha `origin/main`; fundação em `develop`, trabalho
de voz na branch `feature/local-speech-recognition`. Nenhum push nesta etapa.

## Implementado
Interface Tkinter, SQLite de notas, seleção de contexto, Ollama com dois modelos,
quatro trocas temporárias, comandos locais, duas vozes Windows, leitura automática,
atalho Ctrl+Enter, prévia/cópia e abertura manual de ChatGPT.

## Fundação e voz em desenvolvimento
Ambiente virtual Python 3.13 criado. Documentação de continuidade e segurança
adicionada; estratégia de modularização incremental definida. Sem migração de banco.
`src/nully/voice.py` implementa captura limitada e transcrição CPU INT8;
`voice_ui.py` controla worker/fila, seleção de entrada, indicador, parada e
cancelamento. Texto fica editável e não é enviado automaticamente. TTS e captura
são mutuamente exclusivos. Modelo fica fora do repositório; runtime usa arquivos
locais. Preparação é uma operação de download explícita.

Dependências opcionais em `pyproject.toml`, versões verificadas em
`requirements-voice-lock.txt`. PyAV 19.1.0 apresentou incompatibilidade real com o
decodificador Faster-Whisper 1.2.1 (`metadata_errors`). Faixa limitada a `<17`;
PyAV 16.1.0 validado. Consulte `docs/voice-0.5.md` para decisão e aceitação.

## Testes realizados
Retomada dev2, Windows/Python 3.13: 31 testes unittest passaram, incluindo sete
novos casos de compatibilidade e atualização da lista. A regressão original passou.
Consulta real encontrou seis entradas compatíveis, sem captura; síntese Maria/Daniel
passou sem reprodução sonora. Dependências não foram alteradas.

Evidências anteriores da dev1 (inferência real não repetida nesta retomada):
- `python teste_interface.py`: passou na base 0.4 e após a integração; Tk oculto,
  banco temporário e respostas de IA simuladas.
- Suíte unittest: 24 testes passaram; silêncio, limites, cancelamento, captura/dispositivo simulados,
  modo offline, entrega revisável, erros, intertravamento com síntese e banco antigo.
- `pip check`: dependências consistentes. Isso sozinho não detectou o problema PyAV;
  o teste de integração real foi necessário.
- `scripts/validate_voice.py`: transcrição real de fala sintética fictícia nas duas
  vozes, com CPU INT8. Maria: 7,57 s de áudio / 3,55 s de processamento (inclui carga);
  Daniel: 7,19 s / 1,95 s. Silêncio: texto vazio. Medidas pontuais, não benchmark geral.
- `scripts/check_local.py --ollama`: síntese Maria/Daniel sem reprodução passou;
  ambos os modelos recuperaram a cidade fictícia na segunda consulta real.
- Dispositivos enumerados e formatos consultados, sem abrir microfone.

Os testes automáticos usaram dispositivos simulados. Em teste manual da dev2
com banco temporário, o usuário confirmou reconhecimento da fala em português,
resposta à pergunta e reprodução sonora. A amostra foi uma única pergunta.

## Pendências
Validar troca de entrada, silêncio, ruído, layout e ambas
as vozes. Manter a 0.5 em desenvolvimento. Cancelamento de inferência
é cooperativo; download ainda sem cancelamento fino. Entradas incompatíveis com
16 kHz não são oferecidas; desconexões após a consulta ainda podem causar erro na
captura. Não há wake word.
Permissões gerais, logging estruturado, instalador e CI continuam futuros.
Licença do projeto permanece indefinida. Publicação depende de autorização.

## Próxima ação
Concluir os itens restantes do roteiro abaixo. A implementação dev2 partiu
de `ed70071`, com diretório limpo, e manteve a mesma branch. No dev2, a listagem
consulta o formato antes de oferecer dispositivos e preserva a seleção por índice
e nome. Remoção/troca exige nova seleção; erro/cancelamento limpa a lista obsoleta.
Índice e nome não identificam unicamente hardware: dispositivos idênticos ou uma
troca posterior à consulta ainda exigem atenção do usuário. Nenhuma escolha é
persistida em disco e não há captura automática.

O usuário confirmou o cancelamento durante a captura sem inserir texto.
A suíte passou com 32 testes e a regressão original passou após a mudança.
A edição antes do envio foi confirmada em teste manual. A leitura pronunciou
os asteriscos de negrito. A correção trata a ênfase na entrada da síntese,
preservando a resposta original. Passaram 34 testes, a regressão original e a
síntese Windows nas duas vozes sem reprodução. O usuário confirmou a leitura
audível sem asteriscos. Em seguida, a exibição de respostas passou a ocultar
marcas de ênfase com tags do Tk. O botão de cópia mantém o texto original.
Passaram 35 testes e a regressão original. Falta conferir o resultado visual.
Conferir a seleção automática do padrão ao abrir a janela. Se a escolha desaparecer,
atualizações repetidas devem manter o campo vazio até nova escolha. Só depois da aceitação
consolidar a entrega em `develop` e discutir publicação/tag 0.5.0.

### Roteiro de aceitação humana (parcial)
1. Abrir `python Nully.py`, conferir o padrão e escolher outra entrada disponível.
2. Atualizar novamente e conferir que a escolha foi mantida.
3. Iniciar captura, falar uma frase fictícia e parar; conferir indicador e texto.
4. Editar a transcrição, enviar e ouvir a resposta nas duas vozes disponíveis.
5. Iniciar outra captura e cancelar; nenhum texto dela deve chegar ao pedido.
6. Testar silêncio e ruído ambiente; observar parada e eventuais erros de transcrição.
7. Conferir legibilidade do painel na escala de tela usada e responsividade da janela.

Registrar somente resultado e defeitos reproduzíveis, sem fala pessoal ou nomes
de dispositivos nos arquivos públicos. Não promover a estável sem essa aceitação.
