def fibonacci(n: int) -> list[int]:
    """n 項分のフィボナッチ数列を返します。

    Args:
        n: 生成する項数。0以上である必要があります。

    Returns:
        先頭から n 個のフィボナッチ数。

    Raises:
        ValueError: n が負の場合。
    """
    if n < 0:
        raise ValueError("n は0以上である必要があります")

    sequence = []
    a, b = 0, 1

    for _ in range(n):
        sequence.append(a)
        a, b = b, a + b

    return sequence


if __name__ == "__main__":
    print(fibonacci(10))
