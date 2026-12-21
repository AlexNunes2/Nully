# Segurança e privacidade

## Estado real
SQLite local sem criptografia de aplicação; proteção depende da conta e do disco.
Notas selecionadas, confirmadas ou autorizadas no modo automático seguem para o
Ollama local. O modo assistido pede confirmação por consulta. O automático usa
permissões individuais persistentes, negadas por padrão. A seleção manual explícita
independe dessas permissões. Trocas com notas só são reenviadas quando o contexto
atual inclui os mesmos IDs e textos. Excluir uma nota não elimina a cópia
do contexto temporário: usar Nova conversa. Não existe execução de respostas do
modelo. A síntese usa script PowerShell fixo, voz validada e texto por stdin/base64;
o modelo não recebe acesso ao interpretador.

## Política de autonomia
| Nível | Escopo |
| --- | --- |
| 0 | Conversação |
| 1 | Consultas e leituras autorizadas |
| 2 | Aplicativos explicitamente permitidos |
| 3 | Criar arquivos em diretórios permitidos |
| 4 | Configurações com confirmação |
| 5 | Exclusões, comunicação externa e irreversíveis com autorização explícita |
| 6 | Administração crítica com autenticação adicional |

Na 0.8.0, os níveis 0 a 2 limitam os comandos do campo de pedido.
A opção de lembrar preferências começa desmarcada. Quando ativa, grava apenas
nível, simulação e chaves de aplicativos em `ferramentas.json` junto às notas.
O arquivo local pode ser alterado por quem tem acesso ao perfil. Valores
inválidos restauram os padrões. Nenhuma confirmação é persistida.
Os botões manuais existentes são independentes. Os níveis 3 a 6 são futuros.
Uma nota sozinha não dispara ferramentas. O executor aceita apenas chaves internas.
A auditoria em `acoes.jsonl` guarda horário UTC, nível, ferramenta e resultado,
sem texto livre. O arquivo local não é inviolável e ainda não possui rotação.
Antes de ferramentas novas, implementar validação de parâmetros, limites de
diretório, registro de ações sem conteúdo privado e autorização independente do LLM.
Planejar simulação, cancelamento, emergência e reversão quando possível.

## Fronteiras de confiança
Ocultar a Nully mantém a sessão, inclusive histórico e permissões. A bandeja
não bloqueia o acesso ao conteúdo. Use Sair para encerrar. A captura em
andamento é cancelada antes de ocultar e permanece bloqueada na bandeja.

Notas, transcrições e conteúdo externo são dados não confiáveis. Prompt de sistema
sozinho não impede prompt injection: a segurança depende de não disponibilizar
execução arbitrária. Downloads devem ser explícitos; áudio não sai do computador.
Captura requer indicador visível e encerramento ao fechar a janela.

Testes usam dados fictícios, banco temporário e microfone simulado. Não registrar
áudio de pessoas em testes automáticos. Não coletar conteúdo do banco pessoal.
Não publicar backups, logs, modelos, tokens, nomes de dispositivos ou ambiente.
