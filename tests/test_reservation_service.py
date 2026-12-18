from datetime import timedelta

import pytest

from app.models import StatutReservation as S
from app.services import ErreurMetier


def soumettre(c, user, debut=None, heures=2, participants=10):
    debut = debut or c["d"]
    return c["rs"].soumettre(user, c["salle"].id, debut, debut + timedelta(hours=heures),
                             "Motif", participants, maintenant=c["now"])


def test_etudiant_en_attente_et_prof_valide(ctx):
    assert soumettre(ctx, ctx["etu"]).statut == S.EN_ATTENTE
    r = soumettre(ctx, ctx["prof"], ctx["d"] + timedelta(hours=4))
    assert r.statut == S.VALIDEE


@pytest.mark.parametrize("kw", [{"heures": 3}, {"participants": 99}])
def test_regles_refusees(ctx, kw):
    with pytest.raises(ErreurMetier):
        soumettre(ctx, ctx["etu"], **kw)


def test_delai_minimum(ctx):
    with pytest.raises(ErreurMetier):
        soumettre(ctx, ctx["etu"], ctx["now"] + timedelta(hours=2))


def test_quota(ctx):
    for i in range(3):
        soumettre(ctx, ctx["etu"], ctx["d"] + timedelta(days=i))
    with pytest.raises(ErreurMetier):
        soumettre(ctx, ctx["etu"], ctx["d"] + timedelta(days=4))


def test_validation_refuse_les_conflits(ctx):
    a = soumettre(ctx, ctx["etu"])
    b = soumettre(ctx, ctx["etu2"])
    ctx["rs"].valider(a.id)
    assert ctx["rs"]._get(b.id).statut == S.REFUSEE
    with pytest.raises(ErreurMetier):  # créneau désormais occupé
        soumettre(ctx, ctx["etu2"])


def test_refus_exige_motif(ctx):
    a = soumettre(ctx, ctx["etu"])
    with pytest.raises(ErreurMetier):
        ctx["rs"].refuser(a.id, " ")
    assert ctx["rs"].refuser(a.id, "Salle en travaux").statut == S.REFUSEE


def test_expiration(ctx):
    a = soumettre(ctx, ctx["etu"])
    assert ctx["rs"].expirer_demandes(ctx["now"] + timedelta(hours=49)) == 1
    assert ctx["rs"]._get(a.id).statut == S.EXPIREE


def test_annulation_par_un_autre_interdite(ctx):
    a = soumettre(ctx, ctx["etu"])
    with pytest.raises(ErreurMetier):
        ctx["rs"].annuler(ctx["etu2"], a.id)
    assert ctx["rs"].annuler(ctx["etu"], a.id).statut == S.ANNULEE
