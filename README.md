# T2 IA - Algoritmos de Busca: Olimpiada

Este projeto resolve o problema de distribuir alunos de duas escolas em quartos
duplos, sempre formando duplas com um aluno de cada escola. A solucao e buscada
com o algoritmo **Simulated Annealing**.

## Requisitos

Para executar o projeto, e necessario ter o Python instalado.

Versao recomendada:

```txt
Python 3.10 ou superior
```

O projeto usa apenas bibliotecas padrao do Python. Portanto, nao e necessario
instalar pacotes adicionais.

## Arquivos principais

```txt
main.py          Codigo principal do projeto
executar.bat    Atalho para executar no Windows
inputs/         Arquivos de entrada e teste
```

## Formato da entrada

O programa recebe um arquivo texto com as preferencias dos alunos.

O formato esperado e:

```txt
n
linhas dos alunos da escola 1
linhas dos alunos da escola 2
```

Cada linha de aluno deve comecar com o identificador do aluno. Depois, na mesma
linha, devem aparecer as preferencias desse aluno em relacao aos alunos da outra
escola.

Exemplo com `n = 4`:

```txt
4
1 1 2 4 3
2 2 3 1 4
3 4 1 3 2
4 3 1 2 4
1 3 2 4 1
2 3 2 4 1
3 2 4 3 1
4 1 3 4 2
```

Nesse exemplo:

- existem 4 alunos em cada escola;
- as 4 primeiras linhas apos o `4` sao da escola 1;
- as 4 ultimas linhas sao da escola 2;
- cada lista de preferencias deve conter todos os alunos da outra escola uma
  unica vez.

## Como executar com Python

Abra o terminal na pasta do projeto e use:

```bash
python main.py inputs/exemplo.txt --modo auto
```

Se o comando `python` nao funcionar no seu Windows, tente:

```bash
py main.py inputs/exemplo.txt --modo auto
```

Para usar outro arquivo de entrada, substitua `inputs/exemplo.txt` pelo caminho
do arquivo desejado:

```bash
python main.py inputs/arquivoDeTeste1.txt --modo auto
```

## Como executar com o arquivo .bat

No Windows, tambem e possivel executar usando o arquivo `executar.bat`.

Modo automatico:

```bat
executar.bat inputs/exemplo.txt --modo auto
```

Modo passo a passo:

```bat
executar.bat inputs/exemplo.txt --modo passo
```

O arquivo `.bat` apenas facilita a execucao. Ele procura automaticamente o
comando `py` ou `python` instalado no computador e chama o `main.py` com os
argumentos informados.

## Modos de execucao

O programa possui dois modos.

### Modo automatico

Executa o Simulated Annealing ate o criterio de parada e mostra o resultado ao
final:

```bash
python main.py inputs/exemplo.txt --modo auto
```

### Modo passo a passo

Executa o algoritmo pausadamente, mostrando as informacoes de cada iteracao. A
cada passo, pressione Enter para continuar:

```bash
python main.py inputs/exemplo.txt --modo passo
```

Durante a execucao passo a passo, o programa mostra a seguinte mensagem:

```txt
Pressione Enter para continuar ou digite A para automatico:
```

Use:

- `Enter` para avancar uma iteracao por vez;
- `A` para parar as pausas e deixar o algoritmo executar automaticamente ate o
  final.

Esse modo e util para acompanhar visualmente a evolucao da heuristica durante a
apresentacao.

## Representacao da solucao

Internamente, cada solucao e representada como uma permutacao dos alunos da
escola 2. A posicao na lista representa o aluno da escola 1.

Exemplo:

```txt
[3, 1, 4, 2]
```

significa:

```txt
A1 - B3
A2 - B1
A3 - B4
A4 - B2
```

Essa codificacao garante que todos os alunos sejam usados exatamente uma vez.

## Heuristica

Para cada dupla `Ai - Bj`, o custo e:

```txt
posicao de Bj na lista de Ai + posicao de Ai na lista de Bj
```

O custo total e a soma dos custos de todas as duplas.

Como a qualidade deve funcionar para qualquer quantidade de alunos, o custo e
convertido para uma heuristica normalizada entre 0 e 100:

```txt
heuristica = 100 * (custo_maximo - custo_total) / (custo_maximo - custo_minimo)
```

Quanto maior a heuristica, melhor a solucao.

## Saida do programa

Ao final da execucao, o programa exibe:

- parametros usados pelo algoritmo;
- evolucao da heuristica;
- solucao codificada interna;
- solucao codificada didatica;
- solucao decodificada em tabela;
- custo total;
- heuristica final.

Exemplo de solucao decodificada:

```txt
Aluno Escola 1 | Aluno Escola 2
---------------|---------------
A1             | B4
A2             | B2
A3             | B1
A4             | B3
```
