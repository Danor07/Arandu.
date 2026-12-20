import random

from banco import PUBLICAS


def reservadas():
    from reserva import audit_inputs

    prev = audit_inputs()
    rng = random.Random(95173)
    lists = []
    texts = []
    while len(lists) < 128:
        x = [
            rng.choice([-4, -2, -1, 0, 0, 1, 2, 3, 5, 6])
            for _ in range(rng.randint(1, 13))
        ]
        if x not in PUBLICAS["grupos"] + prev["grupos"] + lists:
            lists.append(x)
    bits = [
        "x",
        "B",
        "É",
        "β",
        "ع",
        "ß",
        "07",
        "™",
        "🍇",
        "\t",
        "\n",
        "\n\n",
        " ",
        "/",
        "'",
        "--",
        "_",
        ":",
        "<p>",
        "</p>",
        "&amp;",
        "zebras",
        "buffalo",
        "children",
        "tomatoes",
        "analysis",
    ]
    while len(texts) < 128:
        x = "".join(rng.choices(bits, k=rng.randint(1, 9)))
        if x not in PUBLICAS["texto"] + prev["texto"] + texts:
            texts.append(x)
    return dict(consulta=lists, grupos=lists, texto=texts)
