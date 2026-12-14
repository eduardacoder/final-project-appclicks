# Sistema de Biblioteca

Aplicativo desktop feito em Python, PySide6/Qt e SQLite para administrar um
pequeno acervo. A interface e o acesso ao banco ficam separados: `app.py`
apresenta os dados e recebe as ações; `banco.py` executa as operações SQLite.

## Equipe

- Integrantes: preencher com os nomes da equipe.

## Funcionalidades

- Cadastrar livros; o banco gera o ID automaticamente.
- Consultar o acervo e filtrar títulos sem diferenciar maiúsculas/minúsculas.
- Editar o título de um livro.
- Emprestar e devolver sem remover o registro: `disponivel = 0` significa
  emprestado e `disponivel = 1` significa disponível.
- Excluir um livro somente após confirmação.
- Explicar no formulário por que um título vazio ou composto apenas por espaços
  é inválido.
- Destacar a linha inteira do livro selecionado.
- Manter texto legível mesmo com o tema escuro do Windows.
- Salvar os dados localmente em `biblioteca.db`.

## Arquivos do projeto

- `app.py`: interface, formulários, filtro e ações.
- `banco.py`: criação da tabela, dados de demonstração e funções CRUD.
- `biblioteca.db`: banco SQLite de demonstração.
- `requirements.txt`: dependências Python.
- `tests/test_banco.py`: testes automatizados do banco.
- `prints/`: capturas da interface.
- `biblioteca_app.zip`: pacote do aplicativo com banco de demonstração.

## Organização e funcionamento

### Interface: `app.py`

#### Formulário de livro

A classe `LivroDialog` é usada tanto para cadastrar quanto para editar. Ela
contém o campo do título e os botões Salvar e Cancelar.

Ao salvar, `_salvar` aplica `strip()` ao texto para verificar se existe algum
caractere além de espaços. Se o campo estiver vazio, a mensagem explicativa
aparece em vermelho abaixo do campo, o formulário continua aberto e o foco
retorna ao título. Ao digitar conteúdo válido, `_limpar_erro` esconde a
mensagem. A propriedade `titulo` fornece o valor sem espaços nas pontas.

#### Janela principal

A classe `BibliotecaWindow` cria a janela e contém:

- Um campo de busca. O sinal `textChanged` chama `atualizar_lista` a cada
  alteração do filtro.
- Uma tabela com as colunas ID, Título e Disponibilidade. A tabela não permite
  edição direta das células e seleciona uma linha inteira por vez.
- Botões para adicionar, editar, emprestar, devolver e excluir.
- Estilos explícitos para texto, fundo e seleção; assim a cor herdada do tema
  escuro do Windows não torna os dados ilegíveis.

`atualizar_lista` consulta o banco e preenche as linhas. O ID também é guardado
nos dados internos da primeira célula (`Qt.ItemDataRole.UserRole`); as ações
usam esse valor para identificar o livro, em vez de depender do texto visível.

#### Fluxo dos botões

1. **Adicionar:** abre `LivroDialog`; após salvar, insere o livro e atualiza a
   tabela.
2. **Editar título:** exige uma linha selecionada, abre o formulário com o
   título atual e atualiza aquele registro pelo ID.
3. **Emprestar/devolver:** atualiza `disponivel` para `0` ou `1`. O livro
   permanece no banco.
4. **Excluir:** mostra uma confirmação e só então remove o registro.
5. **Nenhum livro selecionado:** a interface informa que é preciso selecionar
   uma linha antes de editar, emprestar, devolver ou excluir.

`main` inicializa a tabela, cria o aplicativo Qt, configura a fonte Segoe UI
quando disponível no Windows e inicia o ciclo de eventos da janela.

### Banco de dados: `banco.py`

O caminho de `biblioteca.db` é calculado a partir da localização de `banco.py`,
portanto o arquivo não depende da pasta atual do terminal.

A tabela `livros` tem esta estrutura:

| Campo | Tipo | Regra |
|---|---|---|
| `id` | `INTEGER` | Chave primária, gerada automaticamente |
| `titulo` | `TEXT` | Obrigatório |
| `disponivel` | `INTEGER` | `1` disponível ou `0` emprestado; padrão `1` |

As funções de banco são:

- `inicializar_banco`: cria a tabela se ainda não existir.
- `adicionar_livro`: valida o título, insere o registro e retorna o ID gerado.
- `consultar_livros`: filtra e ordena os títulos e retorna os dados para a tela.
- `atualizar_titulo`: altera o título do livro identificado pelo ID.
- `atualizar_disponibilidade`: marca como disponível ou emprestado.
- `excluir_livro`: apaga o livro identificado pelo ID.
- `criar_dados_exemplo`: insere livros fictícios apenas se a tabela estiver
  vazia.

Os comandos SQL usam parâmetros (`?`) para passar títulos, estados e IDs sem
concatenar os dados diretamente no comando. As conexões são fechadas após cada
operação; as operações que escrevem dados são confirmadas ou revertidas pelo
contexto da conexão.

Na busca, a função `PY_CASEFOLD` permite comparar texto sem diferenciar
maiúsculas/minúsculas, inclusive em letras acentuadas.

## Instalação e execução

Requer Python 3.10 ou superior. No PowerShell, na pasta do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

O aplicativo usa o banco ao lado dos arquivos. `python banco.py` inicializa uma
tabela vazia, se necessário. `python banco.py --exemplo` cria os dados fictícios
somente quando a tabela ainda não possui livros.

**Atenção ao banco:** o ZIP contém um banco de demonstração. Ao extrair uma nova
cópia do ZIP sobre uma pasta com seus próprios dados, não substitua o seu
`biblioteca.db`.

PySide6/Qt é uma aplicação desktop e não é executada dentro do Streamlit.

## Testes

Execute os testes automatizados com:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

`tests/test_banco.py` cria bancos temporários para não alterar
`biblioteca.db`. Os casos verificam o CRUD, a preservação do livro emprestado,
a disponibilidade, a rejeição de título vazio e a busca parametrizada,
incluindo títulos com acentos.

Os testes automatizados cobrem o banco, não a interface Qt. Para uma verificação
manual da tela, execute `app.py` e experimente cadastro, título vazio, filtro,
edição, empréstimo/devolução, seleção da linha e exclusão com confirmação.

## Simplificações e decisões de manutenção


- Seria útil adicionar testes automatizados específicos da interface para a
  mensagem de título inválido e o destaque da linha. Atualmente esses
  comportamentos são verificados manualmente; os testes existentes focam no
  banco.
- Extrair o estilo visual para um arquivo separado ou criar uma camada de
  repositório adicional é possível, mas acrescentaria arquivos e abstrações
  sem grande benefício para este aplicativo pequeno.

## Prompts comentados

1. `# Crie uma interface desktop em PySide6 para cadastrar, consultar, filtrar, editar, emprestar, devolver e excluir livros com confirmação.`
2. `# Implemente persistência SQLite em banco.py com id INTEGER, titulo TEXT, disponivel INTEGER, CRUD por parâmetros SQL e dados fictícios de demonstração.`
