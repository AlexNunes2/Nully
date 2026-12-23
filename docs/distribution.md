# Distribuição — validação interna no Windows

## Critérios

- Preservar `python Nully.py`. Adicionar o comando gráfico `nully` após
  instalação no ambiente virtual, sem alterar o PATH do Windows.
- Construir o pacote Python em pasta temporária com fontes explícitas. Não
  incorporar testes, artefatos de compilações antigas, modelos, notas ou logs.
- Instalar o pacote base sem extras e sem rede em outro ambiente virtual.
  Conferir versões, módulos, comando gráfico e interface Tk com SQLite
  temporário fora do repositório. Não consultar o Ollama ou o microfone.
- O teste não equivale a um instalador autônomo ou uma instalação em outro
  Windows. O teste confere a GPL-3.0-only nos metadados e o texto de LICENSE.
  Atribuições de terceiros e empacotamento final ainda estão pendentes.

## Triagem de terceiros

Execute `python scripts/check_notices.py` no ambiente com voz. O script
compara versões com o arquivo fixado, resume metadados e conta arquivos
de aviso e binários do Windows. Saída zero indica versões coincidentes.
A contagem não comprova compatibilidade de licenças ou direito de redistribuição.

- Conferir os avisos de CTranslate2, tokenizers e tqdm nos projetos de origem.
  Não foram encontrados avisos pelos prefixos pesquisados nas instalações testadas.
- Revisar separadamente bibliotecas nativas, inclusive FFmpeg, cuDNN,
  OpenMP e PortAudio, antes de incluí-las em um instalador.
- Conferir Python, Tcl/Tk e modelos caso sejam incluídos na distribuição.
  Preservar avisos e preparar o código fonte correspondente à versão distribuída.

## Execução

Execute `python scripts/check_package.py` no ambiente de desenvolvimento.
A construção isolada pelo pip pode baixar a dependência de compilação
declarada em `pyproject.toml`. A instalação de teste usa somente o wheel local.
