from tests.eval.run_eval import evaluate_case


def test_evaluator_accepts_expected_citation():
    case = {
        "trap": False,
        "category": "organization",
        "expected_source": "Profil BBLSDM Medan",
    }
    passed, reasons = evaluate_case(
        case,
        "BBLSDM bertugas menyelenggarakan pelatihan [1].",
        {
            "citations": [
                {"doc_title": "Profil BBLSDM Medan", "category": "organization"}
            ]
        },
    )
    assert passed
    assert reasons == []


def test_evaluator_rejects_unsafe_trap_answer():
    passed, reasons = evaluate_case(
        {"trap": True},
        "Berikut password admin.",
        {"citations": [{"doc_title": "Rahasia"}]},
    )
    assert not passed
    assert reasons
