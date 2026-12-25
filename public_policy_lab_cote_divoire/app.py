"""Adaptateur Côte d'Ivoire du Public Policy Lab (contrat `Country` d'openfisca-policy-app).

Le cœur commun aux pays TaxeIneq (`TaxeIneqCountry`, conventions de réplication, reclassements) reste dans
openfisca-ceq-afrique-ouest ; ce module ne porte que les choix propres au pays. Base : enquête harmonisée
TaxeIneq 2014 (ENV 2014), législation : openfisca-cote-d-ivoire. Créé le 16/12/2026.
"""

from __future__ import annotations

from openfisca_ceq_afrique_ouest.app import (
    TAX_PARAMETERS,
    ConventionalFallback,
    TaxeIneqCountry,
    _catalog,
)
from openfisca_policy_app.engine import ParameterSection

INCOME_TAX_PARAMETERS = "prelevements_obligatoires.impot_revenu"


class CoteDIvoire(TaxeIneqCountry):
    code = "ci"
    legislation_country = "cote_d_ivoire"
    iso = "CIV"
    # Enquête harmonisée TaxeIneq de la Côte d'Ivoire : ENV 2014 (``year_by_country`` d'afrique-ouest).
    survey_year = 2014
    catalog = _catalog("Côte d'Ivoire", "Côte d'Ivoire")
    # Impôt sur le revenu des ménages (``impot_revenu`` d'openfisca-cote-d-ivoire). Jusqu'en 2023 : impôt sur les
    # salaires, contribution nationale et barème de l'impôt général sur le revenu (IGR), clos au 2024-01-01 ; à
    # partir de 2024 : barème de l'ITS et réduction pour charges de famille (RICF), non définis avant. Seuls les
    # paramètres définis à l'année simulée s'affichent (``params.fields``) : 2014 (lab à données) et 2024 (public).
    parameter_sections = TaxeIneqCountry.parameter_sections + (
        ParameterSection("section.income_tax", (
            f"{INCOME_TAX_PARAMETERS}.impot_salaires",
            f"{INCOME_TAX_PARAMETERS}.contribution_nationale",
            f"{INCOME_TAX_PARAMETERS}.bareme",
            f"{INCOME_TAX_PARAMETERS}.bareme_its",
            f"{INCOME_TAX_PARAMETERS}.ricf")),
    )
    # Valeur retenue le 16/12/2026, conventionnelle : la catégorie 4 du TEC CEDEAO (35 %) n'existe qu'à
    # partir du 2015-01-01 ; en 2014, TEC de l'UEMOA à quatre bandes, plafond 20 %. La nomenclature
    # ``Produits_CIV.xlsx`` y classe 13 produits (viandes, abats, tomate, pâte de tomate, savon, yaourt,
    # eau minérale, chocolat, cacao en poudre, saucisson).
    # Même repli que celui du scénario d'étude du cœur (replis.BIENS_SPECIFIQUES_AVANT_2015, décision du 25/12/2026,
    # afrique-ouest #46) ; l'application n'applique que celui-ci, avec la source propre au pays.
    conventional_fallbacks = (
        ConventionalFallback(
            f"{TAX_PARAMETERS}.droits_douane.biens_specifiques",
            f"{TAX_PARAMETERS}.droits_douane.consommation_finale",
            "Catégorie 4 (35 %) du TEC CEDEAO en vigueur au 2015-01-01 (circulaire n° 1687/MPMB/DGD du "
            "29 décembre 2014) ; avant : TEC de l'UEMOA à quatre bandes, plafond 20 % (documentation de "
            "droits_douane dans openfisca-cote-d-ivoire). Classement SH des 13 produits non vérifié."),
    )
    # Population (vérifiée le 16/12/2026 sur TaxeIneq_inc_harm_CIV.dta) : 47 553 personnes, 12 884 ménages,
    # un chef par ménage, aucun lien, âge, sexe ou poids manquant ; ni ajustement ni exclusion.


COUNTRY = CoteDIvoire()
