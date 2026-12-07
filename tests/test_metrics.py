from src.evaluation.metrics import precision_at_k, hit_at_k, first_fit_rank, mean_fit_rank, fmt

def test_precision_at_k():
    ranked_ids = ["001", "002", "003", "004", "005"]
    fit_ids = ["002", "004"]
    assert precision_at_k(ranked_ids, fit_ids, k=5) == 0.4
    assert precision_at_k(ranked_ids, fit_ids, k=3) == 1/3

def test_precision_at_k_with_no_fits():
    ranked_ids = ["001", "002", "003", "004", "005"]
    fit_ids = ["006", "007"]
    assert precision_at_k(ranked_ids, fit_ids, k=5) == 0.0
    assert precision_at_k(ranked_ids, fit_ids, k=3) == 0.0

def test_hit_at_k():
    ranked_ids = ["001", "002", "003", "004", "005"]
    fit_ids = ["002", "004"]
    assert hit_at_k(ranked_ids, fit_ids, k=5) == 1
    assert hit_at_k(ranked_ids, fit_ids, k=1) == 0
    
def test_first_fit_rank():
    ranked_ids = ["001", "002", "003", "004", "005"]
    fit_ids = ["002", "004"]
    assert first_fit_rank(ranked_ids, fit_ids) == 2
    assert first_fit_rank(ranked_ids, ["006"]) is None
    
def test_first_fit_rank_with_no_fits():
    ranked_ids = ["001", "002", "003", "004", "005"]
    fit_ids = ["006", "007"]
    assert first_fit_rank(ranked_ids, fit_ids) is None

def test_mean_fit_rank():
    ranked_ids = ["001", "002", "003", "004", "005"]
    fit_ids = ["002", "004"]
    assert mean_fit_rank(ranked_ids, fit_ids) == 3
    assert mean_fit_rank(ranked_ids, ["006"]) is None
    assert mean_fit_rank(ranked_ids, ["001", "003"]) == 2

def test_fmt_handles_none_and_numbers():
    assert fmt(None) == "-"
    assert fmt(1.234) == "1.23"