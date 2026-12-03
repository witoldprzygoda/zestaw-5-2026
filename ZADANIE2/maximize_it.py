from itertools import product


def maximize_expression(K, M, lists):
    # TODO: najwieksza wartosc (suma kwadratow wybranych liczb) % M, po jednej liczbie z kazdej listy
    pass


if __name__ == "__main__":
    K, M = map(int, input().rstrip().split())

    lists = [list(map(int, input().rstrip().split()[1:])) for _ in range(K)]

    result = maximize_expression(K, M, lists)
    print(result)
