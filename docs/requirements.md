# Requisitos

## Permanentes
- Windows 11, Python com Tk; execução por `python Nully.py`.
- Custo mensal adicional zero; processamento e armazenamento locais prioritários.
- Operação parcial offline; integrações opcionais e oficiais, sem API paga presumida.
- Preservar notas, seleção de contexto, quatro trocas, comandos, Ollama, duas vozes
  pt-BR, leitura automática, Ctrl+Enter e limpeza de conversa.
- Manter compatibilidade com `%LOCALAPPDATA%/AlexAssistente/notas.sqlite`.
- Dados pessoais separados do código; sem credenciais ou conversas no Git.
- Interface responsiva, dependências justificadas e modularização incremental.

## Entrega 0.5
Captura explícita com seleção de microfone, iniciar/parar, indicador visual,
transcrição local em português editável antes do envio, resposta por voz,
tratamento de silêncio/ruído, limite de captura e cancelamento. Não persistir áudio
por padrão nem captar durante a síntese da própria Nully. Detalhes e aceitação em
`docs/voice-0.5.md` quando implementada.

## Memória futura
Identidade, preferências, episódios, conhecimento semântico e trabalho operacional.
Usuário deverá consultar, editar, exportar e excluir. Memórias não concedem
autorizações. Nenhuma informação pessoal será fixa no software.
