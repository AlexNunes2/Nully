# Estado do projeto

## Base verificada
Versão estável: 0.4, commit remoto `c171be0`. Local inicial: 0.3 sem Git; diferenças
analisadas e arquivo preservado em backup local ignorado. Sincronização preservou
o histórico remoto. `main` acompanha `origin/main`; trabalho em `develop`.

## Implementado
Interface Tkinter, SQLite de notas, seleção de contexto, Ollama com dois modelos,
quatro trocas temporárias, comandos locais, duas vozes Windows, leitura automática,
atalho Ctrl+Enter, prévia/cópia e abertura manual de ChatGPT.

## Fundação
Ambiente virtual Python 3.13 criado. Documentação de continuidade e segurança
adicionada; estratégia de modularização incremental definida. Sem migração de banco
e sem alteração de funcionalidades da versão estável nesta etapa.

## Testes realizados
`python teste_interface.py`: passou na base 0.4, com Tk real oculto, banco temporário
e respostas de IA simuladas. Não comprova qualidade dos modelos nem áudio real.

## Pendências
Implementar e verificar captura/transcrição 0.5. Validar integração real com Ollama
e síntese Windows. Medir latência e qualidade pt-BR; validar microfone com usuário.
Permissões, logging estruturado, instalador e CI continuam futuros. Licença do
projeto permanece indefinida. Nenhuma publicação nova autorizada.
