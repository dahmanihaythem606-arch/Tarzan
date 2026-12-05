import random

LIBRE = "."
MUR = "#"
DEPART = "R"
VICTIME = "V"


def generer_carte_batiment(
    lignes=11,
    colonnes=15,
    nb_victimes=3,
    taux_ouverture=0.25,
    graine=None,
):
    """
    Génère un plan de bâtiment aléatoire respectant les conventions du projet :
    - Dimensions impaires recommandées (ex: 11x15) pour des murs et couloirs propres.
    - Bordure extérieure complète de murs ('#').
    - Couloirs, salles ouvertes et impasses.
    - Un départ 'R' et `nb_victimes` victimes 'V' sur des cases libres distinctes.
    - `graine` (int | None) : permet de reproduire exactement une carte de test.
    """
    if lignes % 2 == 0:
        lignes += 1
    if colonnes % 2 == 0:
        colonnes += 1

    rng = random.Random(graine)

    # 1. Initialiser une grille pleine de murs '#'
    grille = [[MUR for _ in range(colonnes)] for _ in range(lignes)]

    # 2. Creuser des couloirs et impasses (parcours en profondeur aléatoire)
    depart_l, depart_c = 1, 1
    grille[depart_l][depart_c] = LIBRE
    pile = [(depart_l, depart_c)]

    while pile:
        l, c = pile[-1]
        voisins_loins = []
        for dl, dc in ((0, 2), (2, 0), (0, -2), (-2, 0)):
            nl, nc = l + dl, c + dc
            if 1 <= nl < lignes - 1 and 1 <= nc < colonnes - 1:
                if grille[nl][nc] == MUR:
                    voisins_loins.append((nl, nc, l + dl // 2, c + dc // 2))

        if voisins_loins:
            nl, nc, mur_l, mur_c = rng.choice(voisins_loins)
            grille[mur_l][mur_c] = LIBRE
            grille[nl][nc] = LIBRE
            pile.append((nl, nc))
        else:
            pile.pop()

    # 3. Ouvrir quelques murs internes pour créer des salles et des boucles
    murs_internes = [
        (l, c)
        for l in range(1, lignes - 1)
        for c in range(1, colonnes - 1)
        if grille[l][c] == MUR
    ]
    nb_a_ouvrir = int(len(murs_internes) * taux_ouverture)
    for l, c in rng.sample(murs_internes, nb_a_ouvrir):
        grille[l][c] = LIBRE

    # 4. Lister toutes les cases libres et placer 'R' et les 'V'
    cases_libres = [
        (l, c)
        for l in range(1, lignes - 1)
        for c in range(1, colonnes - 1)
        if grille[l][c] == LIBRE
    ]

    if len(cases_libres) < nb_victimes + 1:
        raise ValueError("Carte trop petite pour placer le robot et toutes les victimes.")

    selections = rng.sample(cases_libres, nb_victimes + 1)
    pos_robot = selections[0]
    pos_victimes = selections[1:]

    grille[pos_robot[0]][pos_robot[1]] = DEPART
    for vl, vc in pos_victimes:
        grille[vl][vc] = VICTIME

    return ["".join(ligne) for ligne in grille]


if __name__ == "__main__":
    # Carte différente à chaque exécution (graine=None)
    carte = generer_carte_batiment(lignes=11, colonnes=15, nb_victimes=3, graine=None)
    for ligne in carte:
        print(ligne)