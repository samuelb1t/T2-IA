import argparse
import math
import random
from dataclasses import dataclass
from pathlib import Path


TEMPERATURA_INICIAL = 100.0
TEMPERATURA_MINIMA = 0.001
RESFRIAMENTO = 0.995

# No modo passo a passo o usuario pode acompanhar iteracao por iteracao
# ou trocar para automatico durante a execucao.
MAX_ITERACOES_AUTO = 10000
MOSTRAR_CADA_AUTO = 100
MOSTRAR_CADA_PASSO = 1


@dataclass(frozen=True)
class Problema:
    n: int
    preferencias_a: dict[int, list[int]]
    preferencias_b: dict[int, list[int]]
    ranking_a: dict[int, dict[int, int]]
    ranking_b: dict[int, dict[int, int]]


@dataclass(frozen=True)
class Avaliacao:
    custo: int
    heuristica: float


@dataclass(frozen=True)
class RegistroHistorico:
    iteracao: int
    temperatura: float
    heuristica_atual: float
    melhor_heuristica: float
    custo_atual: int
    melhor_custo: int


@dataclass(frozen=True)
class ResultadoBusca:
    melhor_solucao: list[int]
    melhor_avaliacao: Avaliacao
    solucao_final: list[int]
    avaliacao_final: Avaliacao
    historico: list[RegistroHistorico]
    iteracoes: int
    continuou_automatico: bool


def carregar_problema(caminho: Path) -> Problema:
    if not caminho.exists():
        raise ValueError(f"Arquivo nao encontrado: {caminho}")

    conteudo = caminho.read_text(encoding="utf-8").split()
    if not conteudo:
        raise ValueError("Arquivo de entrada vazio.")

    try:
        valores = [int(valor) for valor in conteudo]
    except ValueError as exc:
        raise ValueError("A entrada deve conter apenas numeros inteiros.") from exc

    n = valores[0]
    if n <= 0:
        raise ValueError("O valor de n deve ser maior que zero.")

    # Entrada esperada: n + n linhas da escola 1 + n linhas da escola 2.
    # Cada linha de aluno tem o identificador e n preferencias.
    tamanho_esperado = 1 + (2 * n * (n + 1))
    if len(valores) != tamanho_esperado:
        raise ValueError(
            "Quantidade de valores invalida. "
            f"Esperado: {tamanho_esperado}; encontrado: {len(valores)}."
        )

    preferencias_a: dict[int, list[int]] = {}
    preferencias_b: dict[int, list[int]] = {}
    indice = 1

    for nome_grupo, destino in (("escola 1", preferencias_a), ("escola 2", preferencias_b)):
        alunos_lidos: set[int] = set()
        for _ in range(n):
            aluno = valores[indice]
            prefs = valores[indice + 1 : indice + 1 + n]
            indice += n + 1
            validar_linha_preferencia(nome_grupo, aluno, prefs, n, alunos_lidos)
            destino[aluno] = prefs
            alunos_lidos.add(aluno)

    ranking_a = criar_ranking(preferencias_a)
    ranking_b = criar_ranking(preferencias_b)
    return Problema(n, preferencias_a, preferencias_b, ranking_a, ranking_b)


def validar_linha_preferencia(
    nome_grupo: str,
    aluno: int,
    preferencias: list[int],
    n: int,
    alunos_lidos: set[int],
) -> None:
    esperado = set(range(1, n + 1))
    if aluno not in esperado:
        raise ValueError(f"Aluno {aluno} da {nome_grupo} fora do intervalo 1..{n}.")
    if aluno in alunos_lidos:
        raise ValueError(f"Aluno {aluno} repetido na {nome_grupo}.")
    if len(preferencias) != n:
        raise ValueError(f"Aluno {aluno} da {nome_grupo} deve ter {n} preferencias.")
    if set(preferencias) != esperado:
        raise ValueError(
            f"Preferencias invalidas para aluno {aluno} da {nome_grupo}: "
            f"devem ser uma permutacao de 1..{n}."
        )


def criar_ranking(preferencias: dict[int, list[int]]) -> dict[int, dict[int, int]]:
    # Transforma listas de preferencias em consulta direta de posicao.
    # Exemplo: ranking[1][3] responde em que posicao o aluno 1 colocou o aluno 3.
    return {
        aluno: {preferido: posicao for posicao, preferido in enumerate(lista, start=1)}
        for aluno, lista in preferencias.items()
    }


def solucao_inicial(n: int, rng: random.Random) -> list[int]:
    # A solucao e uma permutacao dos alunos da escola 2.
    # A posicao 1 representa A1, a posicao 2 representa A2, e assim por diante.
    solucao = list(range(1, n + 1))
    rng.shuffle(solucao)
    return solucao


def gerar_vizinho(solucao: list[int], rng: random.Random) -> list[int]:
    # Um vizinho e criado trocando dois alunos da escola 2 de lugar.
    vizinho = solucao[:]
    if len(vizinho) < 2:
        return vizinho
    i, j = rng.sample(range(len(vizinho)), 2)
    vizinho[i], vizinho[j] = vizinho[j], vizinho[i]
    return vizinho


def avaliar(problema: Problema, solucao: list[int]) -> Avaliacao:
    custo_total = 0
    for indice_a, aluno_b in enumerate(solucao, start=1):
        aluno_a = indice_a
        # O custo da dupla considera a satisfacao dos dois alunos.
        custo_total += problema.ranking_a[aluno_a][aluno_b]
        custo_total += problema.ranking_b[aluno_b][aluno_a]

    # Normalizacao para comparar solucoes em uma escala de 0 a 100,
    # independentemente da quantidade de duplas.
    custo_minimo = 2 * problema.n
    custo_maximo = 2 * problema.n * problema.n
    if custo_maximo == custo_minimo:
        heuristica = 100.0
    else:
        heuristica = 100.0 * (custo_maximo - custo_total) / (custo_maximo - custo_minimo)

    return Avaliacao(custo=custo_total, heuristica=heuristica)


def simulated_annealing(
    problema: Problema,
    temperatura_inicial: float,
    temperatura_minima: float,
    resfriamento: float,
    max_iteracoes: int,
    seed: int | None = None,
    modo_passo: bool = False,
    mostrar_cada: int = 100,
) -> ResultadoBusca:
    if temperatura_inicial <= 0:
        raise ValueError("A temperatura inicial deve ser maior que zero.")
    if temperatura_minima <= 0:
        raise ValueError("A temperatura minima deve ser maior que zero.")
    if not 0 < resfriamento < 1:
        raise ValueError("A taxa de resfriamento deve estar entre 0 e 1.")
    if max_iteracoes < 0:
        raise ValueError("O numero maximo de iteracoes nao pode ser negativo.")
    if mostrar_cada <= 0:
        raise ValueError("mostrar_cada deve ser maior que zero.")

    rng = random.Random(seed)
    atual = solucao_inicial(problema.n, rng)
    avaliacao_atual = avaliar(problema, atual)
    melhor = atual[:]
    melhor_avaliacao = avaliacao_atual
    temperatura = temperatura_inicial
    historico: list[RegistroHistorico] = []
    pausas_ativas = modo_passo
    continuou_automatico = False

    def registrar(iteracao: int) -> None:
        historico.append(
            RegistroHistorico(
                iteracao=iteracao,
                temperatura=temperatura,
                heuristica_atual=avaliacao_atual.heuristica,
                melhor_heuristica=melhor_avaliacao.heuristica,
                custo_atual=avaliacao_atual.custo,
                melhor_custo=melhor_avaliacao.custo,
            )
        )

    registrar(0)
    if imprimir_passo_se_necessario(
        modo_passo, 0, temperatura, avaliacao_atual, melhor_avaliacao, atual, mostrar_cada
    ):
        pausas_ativas = False
        continuou_automatico = True

    iteracao = 0
    while temperatura > temperatura_minima and iteracao < max_iteracoes:
        iteracao += 1

        # Gera e avalia uma solucao vizinha a partir da solucao atual.
        vizinho = gerar_vizinho(atual, rng)
        avaliacao_vizinho = avaliar(problema, vizinho)
        diferenca = avaliacao_vizinho.heuristica - avaliacao_atual.heuristica

        if diferenca >= 0:
            aceitar = True
        else:
            # No Simulated Annealing, uma solucao pior ainda pode ser aceita.
            # Essa chance diminui conforme a temperatura esfria.
            probabilidade = math.exp(diferenca / temperatura)
            aceitar = rng.random() < probabilidade

        if aceitar:
            atual = vizinho
            avaliacao_atual = avaliacao_vizinho

        if avaliacao_atual.heuristica > melhor_avaliacao.heuristica:
            melhor = atual[:]
            melhor_avaliacao = avaliacao_atual

        # Resfriamento: reduz a temperatura a cada iteracao.
        temperatura *= resfriamento
        registrar(iteracao)
        if imprimir_passo_se_necessario(
            pausas_ativas,
            iteracao,
            temperatura,
            avaliacao_atual,
            melhor_avaliacao,
            atual,
            mostrar_cada,
        ):
            pausas_ativas = False
            continuou_automatico = True

    return ResultadoBusca(
        melhor_solucao=melhor,
        melhor_avaliacao=melhor_avaliacao,
        solucao_final=atual,
        avaliacao_final=avaliacao_atual,
        historico=historico,
        iteracoes=iteracao,
        continuou_automatico=continuou_automatico,
    )


def imprimir_passo_se_necessario(
    modo_passo: bool,
    iteracao: int,
    temperatura: float,
    avaliacao_atual: Avaliacao,
    melhor_avaliacao: Avaliacao,
    solucao_atual: list[int],
    mostrar_cada: int,
) -> bool:
    if not modo_passo:
        return False
    if iteracao % mostrar_cada != 0:
        return False
    print()
    print(f"Iteracao: {iteracao}")
    print(f"Temperatura: {temperatura:.6f}")
    print(f"Heuristica atual: {avaliacao_atual.heuristica:.2f}")
    print(f"Melhor heuristica: {melhor_avaliacao.heuristica:.2f}")
    print(f"Custo atual: {avaliacao_atual.custo}")
    print(f"Solucao atual: {solucao_atual}")
    opcao = input("Pressione Enter para continuar ou digite A para automatico: ")
    return opcao.strip().lower() == "a"


def solucao_codificada_didatica(solucao: list[int]) -> str:
    pares = [f"(A{indice_a}, B{aluno_b})" for indice_a, aluno_b in enumerate(solucao, start=1)]
    return "[" + ", ".join(pares) + "]"


def formatar_tabela_solucao(solucao: list[int]) -> str:
    linhas = [
        "Aluno Escola 1 | Aluno Escola 2",
        "---------------|---------------",
    ]
    for indice_a, aluno_b in enumerate(solucao, start=1):
        linhas.append(f"A{indice_a:<13} | B{aluno_b}")
    return "\n".join(linhas)


def formatar_resumo_historico(historico: list[RegistroHistorico], mostrar_cada: int) -> str:
    linhas = [
        "Iteracao | Temperatura | Atual  | Melhor",
        "---------|-------------|--------|--------",
    ]
    for registro in historico:
        if registro.iteracao % mostrar_cada == 0 or registro.iteracao == historico[-1].iteracao:
            linhas.append(
                f"{registro.iteracao:<8} | "
                f"{registro.temperatura:<11.6f} | "
                f"{registro.heuristica_atual:<6.2f} | "
                f"{registro.melhor_heuristica:<6.2f}"
            )
    return "\n".join(linhas)


def formatar_resultado(
    problema: Problema,
    resultado: ResultadoBusca,
    mostrar_cada: int,
    modo: str,
) -> str:
    linhas = [
        "=== Resultado do Simulated Annealing ===",
        "",
        "Parametros:",
        f"- n: {problema.n}",
        f"- modo: {modo}",
        f"- temperatura inicial: {TEMPERATURA_INICIAL}",
        f"- temperatura minima: {TEMPERATURA_MINIMA}",
        f"- taxa de resfriamento: {RESFRIAMENTO}",
        f"- maximo de iteracoes: {MAX_ITERACOES_AUTO}",
        f"- iteracoes executadas: {resultado.iteracoes}",
        "",
        "Evolucao da heuristica:",
        formatar_resumo_historico(resultado.historico, mostrar_cada),
        "",
        "Solucao codificada interna:",
        str(resultado.melhor_solucao),
        "",
        "Solucao codificada didatica:",
        solucao_codificada_didatica(resultado.melhor_solucao),
        "",
        "Solucao decodificada:",
        formatar_tabela_solucao(resultado.melhor_solucao),
        "",
        "Avaliacao da melhor solucao:",
        f"Custo total: {resultado.melhor_avaliacao.custo}",
        f"Heuristica: {resultado.melhor_avaliacao.heuristica:.2f}",
    ]
    return "\n".join(linhas)


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="T2 IA - Distribuicao de alunos em quartos duplos com Simulated Annealing."
    )
    parser.add_argument("arquivo", type=Path, help="Arquivo texto com as preferencias.")
    parser.add_argument(
        "--modo",
        choices=["auto", "passo"],
        default="auto",
        help="Modo de execucao: automatico ou passo a passo.",
    )
    return parser


def main() -> int:
    parser = criar_parser()
    args = parser.parse_args()

    try:
        problema = carregar_problema(args.arquivo)
        modo_passo = args.modo == "passo"
        mostrar_cada = MOSTRAR_CADA_PASSO if modo_passo else MOSTRAR_CADA_AUTO

        resultado = simulated_annealing(
            problema=problema,
            temperatura_inicial=TEMPERATURA_INICIAL,
            temperatura_minima=TEMPERATURA_MINIMA,
            resfriamento=RESFRIAMENTO,
            max_iteracoes=MAX_ITERACOES_AUTO,
            modo_passo=modo_passo,
            mostrar_cada=mostrar_cada,
        )

        mostrar_resumo = MOSTRAR_CADA_AUTO if resultado.continuou_automatico else mostrar_cada
        texto_resultado = formatar_resultado(problema, resultado, mostrar_resumo, args.modo)
        print(texto_resultado)

    except ValueError as exc:
        print(f"Erro: {exc}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
