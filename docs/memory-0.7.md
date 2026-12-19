# Memória local 0.7

Preservar a tabela de notas e o caminho do banco. Criar uma tabela auxiliar
para a categoria, vinculada ao ID da nota. Sem categoria explícita, considerar
a nota semântica. Apagar a classificação junto com a nota.

No gerenciador, mostrar o conteúdo completo, permitir editar e classificar,
consultar por termos e exportar em JSON UTF-8 sem sobrescrever arquivos.
A exclusão continua na tela principal, com confirmação.

Ao abrir o gerenciador com um pedido, sugerir até três notas por termos comuns,
ignorando acentos e palavras frequentes. Desempatar pelo ID mais recente.
No modo Manual, usar somente a seleção. No Assistido, padrão a cada abertura,
confirmar as sugestões antes da consulta, com opção de recusar ou cancelar.
No Automático, filtrar por autorização individual antes de ordenar os resultados.
Preservar a seleção explícita nos três modos, sem duplicar IDs. Mostrar os IDs
enviados. Restringir o histórico com notas ao contexto que ainda as inclui.
Não consultar sugestões para comandos locais ou nota usada como pedido.
A recuperação é lexical,
sem inferência de sinônimos. Não armazenar perguntas automaticamente.

Validar com banco legado fictício, buscas negativas, edição, exclusão, exportação
e seleção na interface. Verificar regressões de voz e conversa.
