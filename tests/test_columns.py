from leviathan.silver.columns import COLUMNS, DROPPED


def test_names_follow_the_grammar():
    assert all(name.split("_")[0] in ("sys", "event", "bkmkr") for name in COLUMNS)


def test_each_source_name_used_once():
    sources = [s for names in COLUMNS.values() for s in names]
    assert len(sources) == len(set(sources))
    assert not set(sources) & set(DROPPED)
