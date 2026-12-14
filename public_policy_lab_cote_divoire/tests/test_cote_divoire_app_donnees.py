"""Adaptateur Côte d'Ivoire sur la base harmonisée TaxeIneq 2014 (données locales, ignoré en CI).

Population vérifiée le 16/12/2026 : 47 553 personnes, 12 884 ménages, un chef par ménage, aucun lien, âge,
sexe ou poids manquant ; la somme des poids des personnes du scénario est celle des ``pond_i`` du fichier.

Taux 2014 : la nomenclature ``Produits_CIV.xlsx`` classe 13 produits dans la catégorie 4 du TEC CEDEAO
(35 %), en vigueur au 2015-01-01 ; repli conventionnel tracé (bande à 20 %) : voir
``CoteDIvoire.conventional_fallbacks``. Les montants qui en dépendent ne sont pas du droit établi.
"""

import numpy as np
import pandas as pd
import pytest

pytest.importorskip("openfisca_policy_app")
pytest.importorskip("openfisca_cote_d_ivoire")

from openfisca_ceq_afrique_ouest.data import get_data_file_paths
from openfisca_policy_app.engine import simulate

from public_policy_lab_cote_divoire.app import COUNTRY as CIV

N_PERSONS, N_HOUSEHOLDS, WEIGHT_SUM = 47_553, 12_884, 23_076_921.0


@pytest.fixture(scope="module")
def scenario():
    return CIV.build_scenario(CIV.default_options(), None)


def test_population(scenario):
    _, income_path = get_data_file_paths("cote_d_ivoire", 2014)
    data = pd.read_stata(income_path, columns=["hh_id", "cov_i_lien_cm", "pond_i"])
    assert (len(data), data.hh_id.nunique()) == (N_PERSONS, N_HOUSEHOLDS)
    assert float(data.pond_i.sum()) == pytest.approx(WEIGHT_SUM, abs=0.5)
    assert (data.cov_i_lien_cm.eq("Chef du menage").groupby(data.hh_id).sum() == 1).all()
    simulation = scenario.simulations["baseline"]
    person_weight = np.asarray(simulation.calculate("person_weight", scenario.period), dtype=float)
    household_weight = np.asarray(simulation.calculate("household_weight", scenario.period), dtype=float)
    assert (len(person_weight), len(household_weight)) == (N_PERSONS, N_HOUSEHOLDS)
    assert person_weight.sum() == pytest.approx(WEIGHT_SUM, abs=0.5)
    households = simulation.populations["household"]
    assert (households.nb_persons(households.entity.PERSONNE_DE_REFERENCE) == 1).all()


def test_simulation_reforme_tva():
    result = simulate(CIV, changes={CIV.vat_rate: 0.20})
    baseline, reform = result.aggregates_baseline, result.aggregates_reform
    assert baseline["value_added_tax"] > 0 and baseline["droits_douane"] > 0
    # Dépenses TTC fixes : hausse de la TVA au plus 0,20/1,20 ÷ 0,18/1,18 - 1 (+9,26 %), moindre ici
    # car une partie des produits est au taux réduit (9 %).
    increase = reform["value_added_tax"] / baseline["value_added_tax"] - 1
    assert 0 < increase <= (0.20 / 1.20) / (0.18 / 1.18) - 1 + 1e-9
    assert result.extended
