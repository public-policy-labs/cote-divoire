# Public Policy Lab — Côte d'Ivoire

Adaptateur pays (contrat `Country`), vues propres à la Côte d'Ivoire et configuration de l'instance `lab-cote-divoire.tax-benefit.org` (identifiant `cote-divoire`). Construit le 16/12/2026 sur le cœur TaxeIneq d'`openfisca/openfisca-ceq-afrique-ouest` ; législation : `openfisca-cote-d-ivoire`.

Partie de [Public Policy Lab](https://github.com/public-policy-labs) : moteur et interface génériques dans [openfisca-policy-app](https://github.com/public-policy-labs/openfisca-policy-app) ; organisation et plan de migration dans [docs/mutualisation-entre-pays.md](https://github.com/public-policy-labs/openfisca-policy-app/blob/main/docs/mutualisation-entre-pays.md) (section « Organisation et noms »).

État (16/12/2026) : adaptateur créé (paquet `public_policy_lab_cote_divoire`, voir ci-dessous).

Instance : déployée le 16/12/2026 sur le serveur (10.131.1.2:8812) par [public-policy-labs/deploy](https://github.com/public-policy-labs/deploy) (`pays/cote-divoire`) ; adresse publique https://lab-cote-divoire.tax-benefit.org en attente du DNS et du client Keycloak `lab-cote-divoire`.

## Adaptateur pays

Le paquet `public_policy_lab_cote_divoire` déclare le pays `cote-divoire` auprès d'[openfisca-policy-app](https://github.com/public-policy-labs/openfisca-policy-app)
(groupe de points d'entrée `openfisca_policy_app.countries`). La classe `public_policy_lab_cote_divoire.app:COUNTRY` hérite de
`TaxeIneqCountry` d'[openfisca-ceq-afrique-ouest](https://github.com/openfisca/openfisca-ceq-afrique-ouest), qui porte le cœur
commun (enquête harmonisée TaxeIneq, rails `reference` et `taxeineq`, conventions de réplication). Ce dépôt ne
garde que les choix propres au pays :

- enquête : TaxeIneq 2014 (ENV 2014), montants en FCFA 2014, sans calage ;
- population (vérifiée le 16/12/2026) : 47 553 personnes, 12 884 ménages, un chef par ménage, rien de manquant :
  ni ajustement ni exclusion ;
- repli conventionnel : la catégorie 4 du TEC CEDEAO (35 %), en vigueur au 1er janvier 2015, reçoit en 2014 la
  bande à 20 % du TEC de l'UEMOA (13 produits de la nomenclature) ; tracé dans les avertissements ;
- sections de paramètres : TVA, droits de douane, impôt sur le revenu (impôt sur les salaires, contribution
  nationale, barème de l'IGR) ;
- pas de reclassement ni de convention de réplication propres : les variantes `reference` et `taxeineq` donnent
  les mêmes montants.

Contrôle (16/12/2026, données locales) : TVA de référence 559 403 M FCFA ; TVA à 20 % au lieu de 18 % → 608 116 M
(+8,71 %, sous le plafond de +9,26 % à dépenses TTC fixes, une partie des produits étant au taux réduit de 9 %).
Aucun oracle chiffré : constats de mise au point.

```bash
pip install -e ".[dev]"
POLICY_APP_COUNTRY=cote-divoire python -m openfisca_policy_app.shiny --port 8766
```

Données : l'enquête et la nomenclature ne sont pas publiques ; elles sont lues hors dépôt par
`raw_data.ini` d'openfisca-data-manager (ex-survey-manager) (sections `[ceq]` et `[cote_d_ivoire]`). Sans elles, seuls les tests sans
données tournent (c'est le cas en CI). Limites et contrôles : voir `documentation/app-multipays.md` d'afrique-ouest.

## Partage du cœur TaxeIneq (vérifié le 28/12/2026)

Trois couches, chacune dans son dépôt ; aucune ne contient les données :

| Couche | Dépôt | Contenu |
|---|---|---|
| Cœur commun | [openfisca-ceq-afrique-ouest](https://github.com/openfisca/openfisca-ceq-afrique-ouest) (`openfisca_ceq_afrique_ouest.app`) | `TaxeIneqCountry`, lecture des enquêtes, rails `reference` et `taxeineq`, types de conventions et d'ajustements, cas types |
| Adaptateur pays | ce dépôt (`public_policy_lab_cote_divoire/app.py`) | sous-classe du pays : code, ISO, catalogue, sections de paramètres, conventions et ajustements propres au pays, point d'entrée `cote-divoire` |
| Données | hors dépôt, `raw_data.ini` (sections `[ceq]` et `[cote_d_ivoire]`) | enquête, nomenclature ; jamais versionnées |

- Surface importée du cœur : `TAX_PARAMETERS`, `ConventionalFallback`, `TaxeIneqCountry`, `_catalog`. `_catalog` est un nom privé du cœur : le renommer ou le retirer casse cet
  adaptateur (à rendre public dans afrique-ouest si le cœur bouge).
- Le cœur ne contient aucune classe pays ni aucun point d'entrée ; il ne connaît les pays que par des tables
  (`SURVEY_NAMES`, etc.). Un choix propre au pays va ici, pas dans le cœur.
- Version du cœur : épinglée par commit dans `pyproject.toml` (développement et CI). La version servie est fixée
  par le `uv.lock` de [public-policy-labs/deploy](https://github.com/public-policy-labs/deploy) (`pays/cote-divoire` et
  `pays/cote-divoire-public`), qui peut différer de cet épinglage.
- Modifier le cœur : PR dans afrique-ouest, puis montée de l'épinglage ici, puis relock dans deploy.
- CI : les tests sans données construisent l'adaptateur sur le cœur épinglé (`tests/test_*_app.py`) ; les tests
  `*_donnees.py` ne tournent qu'en local, données présentes.
