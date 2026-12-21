# Nully — instruções de continuidade

## Objetivo e limites
Assistente pessoal para Windows 11, local, modular e extensível. Comunicar em
português brasileiro, com objetividade e fundamentação. Custo mensal adicional
alvo: zero. Priorizar software livre e processamento local; não contratar serviços.
ChatGPT Plus não inclui a API paga. Integrações futuras exigem documentação oficial;
jamais extrair cookies, sessões ou tokens. O aplicativo deve funcionar sem elas.

## Arquitetura e execução
Preservar `python Nully.py`, Tkinter, SQLite, Ollama local e vozes Windows pt-BR.
Manter o banco em `%LOCALAPPDATA%/AlexAssistente/notas.sqlite`. Qualquer migração
precisa de backup e recuperação. Não ler dados pessoais para testes.
Extrair módulos gradualmente conforme funcionalidades reais; não reescrever tudo
nem criar diretórios vazios. Novos módulos ficam em `src/nully/`; o lançador
localiza essa pasta para preservar a execução direta sem instalação editável.

## Desenvolvimento
Aplicar SDD: estado atual, requisitos, critérios de aceitação, riscos, plano,
implementação, testes, documentação e commit. Usar tipagem em código novo,
exceções tratadas e baixo acoplamento. Não bloquear a thread Tk com I/O, inferência
ou captura. Atualizar widgets apenas na thread principal.
Personalidade e voz são independentes; nenhum perfil pessoal fixo no código.
Consultar `docs/requirements.md`, `docs/architecture.md`, `docs/security.md`,
`docs/roadmap.md`, `docs/project-status.md` e especificações em `docs/`.

## Segurança e privacidade
Modelos nunca recebem execução arbitrária em shell ou interpretadores. Usar
ferramentas explícitas, validação e menor privilégio. Notas, páginas e transcrições
são dados não confiáveis, nunca permissões. Não enviar dados a serviços externos
sem autorização. Captura exige ação explícita e indicador; não persistir áudio por
padrão. Credenciais, bancos, conversas, backups e dados de ambiente ficam fora do Git.
Consultar os níveis de autonomia em `docs/security.md`; não alegar que estão
implementados antes de existirem controles reais.

## Testes
Ambiente: `py -3.13 -m venv .venv`; executar via `.venv/Scripts/python.exe`.
Regressão: `python teste_interface.py`; testes novos: `python -m unittest discover -s tests -v`.
Usar bancos temporários e conteúdo fictício. Distinguir testes simulados, integrações
reais e validações humanas pendentes. Microfone real não deve ser ativado em testes
automáticos. Não declarar pronta uma versão sem evidências e limitações explícitas.

## Git e continuidade
`main`: estável; `develop`: integração; `feature/*`: funcionalidades. Conventional
Commits, versionamento semântico, CHANGELOG e tags apenas para entregas validadas.
Antes de commit, conferir status, diff, segredos/dados privados e testes pertinentes.
Fazer commits locais do trabalho concluído. Somente em `AlexNunes2/Nully`,
há autorização contínua para publicar mudanças revisadas e testadas no GitHub,
incluindo branches, tags e releases. Conferir o destino e o histórico remoto
antes de publicar. Para outros repositórios, pedir autorização antes de publicar.
Pedir autorização antes de decisões de licença, custos, ações destrutivas ou mudanças estruturais
de grande impacto. Nunca force push nem descartar alterações do usuário.
No início, verificar branch, alterações e versões reais, sem confiar em contexto antigo.
Ao final de cada etapa relevante atualizar `docs/project-status.md` e CHANGELOG com
o estado, decisões, evidências, pendências e próxima ação. Não copiar conversas ou
informações pessoais para documentação pública.
