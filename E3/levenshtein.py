def levenshtein(a, b):
    """cuenta los cambios mínimos para convertir una palabra en otra

    cada cambio puede agregar, quitar o cambiar una letra
    """
    # crea casillas para guardar cuántos cambios hacen falta entre partes de las palabras
    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    # si una palabra está vacía, hacen falta tantos cambios como letras tiene la otra
    for i in range(len(a) + 1):
        dp[i][0] = i
    for j in range(len(b) + 1):
        dp[0][j] = j
    # compara las letras de las dos palabras, una pareja a la vez
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            # las letras iguales no necesitan cambio; las distintas cuentan como un cambio
            costo = 0 if a[i - 1] == b[j - 1] else 1
            # elige lo que necesita menos cambios: quitar, agregar o cambiar una letra
            dp[i][j] = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1,
                           dp[i - 1][j - 1] + costo)
    # la última casilla dice cuántos cambios hacen falta para comparar las palabras completas
    return dp[len(a)][len(b)]
