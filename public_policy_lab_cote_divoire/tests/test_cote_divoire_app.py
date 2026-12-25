"""Adaptateur Côte d'Ivoire de l'app multi-pays, sans données d'enquête (tourne en CI)."""

import pytest

pytest.importorskip("openfisca_policy_app")
pytest.importorskip("openfisca_cote_d_ivoire")

from openfisca_policy_app.engine import Options, cache_key
from openfisca_policy_app.engine.reform import reform_class
from openfisca_policy_app.engine.registry import load_country

from public_policy_lab_cote_divoire.app import COUNTRY as CIV
from public_policy_lab_cote_divoire.tests.conftest import missing_data

# Variables créées avec les postes de consommation (lecture de la nomenclature des produits).
FROM_CONSUMPTION_ITEMS = {"droits_douane", "consumption"}


@pytest.fixture(scope="module")
def legislation():
    # Le système passe par openfisca_ceq, qui lit la section [ceq] de raw_data.ini dès l'import.
    reason = missing_data()
    if reason:
        pytest.skip(reason)
    return CIV.legislation_system()


def test_registre():
    assert load_country("cote-divoire") is CIV
    assert CIV.code == "ci" and CIV.currency == "FCFA" and CIV.survey_year == 2014
    assert CIV.legislation_country == "cote_d_ivoire" and CIV.iso == "CIV"


def test_catalogue_complet():
    assert CIV.texts().missing("en") == []
    keys = {CIV.name} | {a.label for a in CIV.aggregates} | {c.label for c in CIV.income_concepts}
    assert keys <= set(CIV.catalog.keys())
    assert CIV.label("country.name", "fr") == "Côte d'Ivoire"
    assert CIV.label("aggregate.value_added_tax", "en") == "VAT"


def test_variables_declarees(legislation):
    declared = ({a.variable for a in CIV.aggregates} | {c.variable for c in CIV.income_concepts}
                | set(CIV.weights.values()) | {CIV.people_variable})
    assert declared - FROM_CONSUMPTION_ITEMS <= set(legislation.variables)
    for concept in CIV.income_concepts:
        assert legislation.variables[concept.variable].entity.key == CIV.household_entity


def test_reforme_tva(legislation):
    reform = reform_class({CIV.vat_rate: 0.20}, CIV.survey_year)(legislation)

    def rate(system, instant):
        return system.parameters(instant).prelevements_obligatoires.impots_indirects.tva.taux_normal

    assert rate(reform, "2014-01-01") == pytest.approx(0.20)
    assert rate(reform, "2013-12-31") == pytest.approx(0.18)
    assert rate(legislation, "2014-01-01") == pytest.approx(0.18)   # la référence n'est pas modifiée


def test_cle_de_cache(monkeypatch):
    monkeypatch.setattr(CIV, "_fingerprints", {CIV.survey_year: "empreinte-factice"})
    options = CIV.default_options()
    assert options == Options(year=2014)
    reference = cache_key(CIV.cache_content(options, {}))
    assert reference != cache_key(CIV.cache_content(options, {CIV.vat_rate: 0.2}))


def test_repli_conventionnel(legislation):
    """Bande à 35 % absente en 2014 : repli conventionnel tracé, borné à la veille de la valeur légale."""
    assert [f.parameter.rsplit(".", 1)[1] for f in CIV.applied_fallbacks] == ["biens_specifiques"]
    customs = legislation.parameters.prelevements_obligatoires.impots_indirects.droits_douane
    assert customs.biens_specifiques("2014-12-31") == pytest.approx(0.20)
    assert customs.biens_specifiques("2015-01-01") == pytest.approx(0.35)
    trace = customs.biens_specifiques.metadata["repli_conventionnel"]
    assert trace["status"] == "conventionnel" and trace["stop"] == "2014-12-31"
    assert "1687" in trace["source"]
    assert customs.biens_specifiques("2013-12-31") is None  # avant l'année simulée : rien n'est inventé


def test_population_sans_ajustement():
    assert CIV.population_adjustments == () and CIV.population_exclusions == ()


def test_parameter_sections_exist_in_the_system(legislation):
    """Les sections de l'interface générique nomment des paramètres du système ivoirien."""
    from openfisca_policy_app.engine import parameter_node

    for section in CIV.parameter_sections:
        for path in section.parameters:
            parameter_node(legislation.parameters, path)


@pytest.mark.parametrize("year, expected, absent", [
    (2014, {"impot_salaires", "contribution_nationale", "bareme"}, {"bareme_its", "ricf"}),
    (2024, {"bareme_its", "ricf"}, {"impot_salaires", "contribution_nationale", "bareme"}),
])
def test_income_tax_section_by_year(legislation, year, expected, absent):
    """La section de l'impôt sur le revenu s'édite avant et après l'ITS de 2024 (bouton « Réforme » du lab public)."""
    from openfisca_policy_app.shiny import params

    fields = [f for f in params.fields(CIV, legislation, year, "fr") if f.section == "section.income_tax"]
    names = {f.path.split(".")[2].split("[")[0] for f in fields}
    assert expected <= names and not names & absent
    # Libellés : descriptions du modèle (racine du YAML), pas le nom brut du paramètre.
    from openfisca_policy_app.engine import parameter_node

    for name in expected:
        path = f"prelevements_obligatoires.impot_revenu.{name}"
        assert parameter_node(legislation.parameters, path).description, path
