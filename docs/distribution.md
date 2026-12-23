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

## Edição portátil básica de teste

Critérios para o Windows x64: iniciar sem Python no PATH, exibir a interface
Tk, validar SQLite com dados fictícios, relógio e RAM. O perfil normal continua
em LOCALAPPDATA. O teste usa outro diretório e não abre o microfone.
Manter síntese do Windows e Ollama externo. Excluir reconhecimento de voz,
dependências opcionais e modelos. Falha de teste impede a geração do ZIP.
Nenhum instalador, serviço ou início automático será registrado.

### Construção local

Use Python 3.13 de 64 bits no Windows com Tcl/Tk. Execute na raiz do projeto.

```powershell
py -3.13 -m venv build\portable-env
.\build\portable-env\Scripts\python.exe -m pip install --only-binary=:all: -r requirements-build.txt
.\build\portable-env\Scripts\python.exe scripts\build_portable.py
```

O diretório em `dist` recebe o ZIP e `SHA256.txt`. Confira o hash com
`Get-FileHash`, extraia a pasta inteira e abra `Nully.exe`. O executável
aceita `--self-test` para validar a inicialização com dados temporários.
Para uso normal, feche outra instância pelo botão Sair. As edições usam
o mesmo perfil do Windows. A pasta extraída não contém as notas.

O [modo de pasta do PyInstaller](https://pyinstaller.org/en/stable/operating-mode.html)
permite inspecionar os componentes. O pacote inclui LICENSE e avisos de
Python, Tk e [PyInstaller](https://pyinstaller.org/en/stable/license.html).
Antes de redistribuir, revisar também Tcl, SQLite, OpenSSL, libffi, zlib e
os módulos de runtime do Windows. Verificar abertura de programas externos,
síntese, bandeja e inicialização em uma máquina sem Python.
