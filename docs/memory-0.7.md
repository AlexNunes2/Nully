# Memória local 0.7

Preservar a tabela de notas e o caminho do banco. Criar uma tabela auxiliar
para a categoria, vinculada ao ID da nota. Sem categoria explícita, considerar
a nota semântica. Apagar a classificação junto com a nota.

No gerenciador, mostrar o conteúdo completo, permitir editar e classificar,
consultar por termos e exportar em JSON UTF-8 sem sobrescrever arquivos.
A exclusão continua na tela principal, com confirmação.

Ao abrir o gerenciador com um pedido, sugerir até três notas por termos comuns,
ignorando acentos e palavras frequentes. Desempatar pelo ID mais recente.
Nunca incluir uma sugestão sem escolha explícita. A recuperação é lexical,
sem inferência de sinônimos. Não armazenar perguntas automaticamente.

Validar com banco legado fictício, buscas negativas, edição, exclusão, exportação
e seleção na interface. Verificar regressões de voz e conversa.
