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
  Windows. Licença, atribuições de terceiros e empacotamento final estão pendentes.

## Execução

Execute `python scripts/check_package.py` no ambiente de desenvolvimento.
A construção isolada pelo pip pode baixar a dependência de compilação
declarada em `pyproject.toml`. A instalação de teste usa somente o wheel local.
