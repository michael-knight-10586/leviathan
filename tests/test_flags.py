from leviathan.bronze.flags import compare

OLD = "Div,HomeTeam,AwayTeam,FTHG,FTAG\nE0,Arsenal,Chelsea,2,1\nE0,Leeds,Spurs,0,0\n"


def test_unchanged_file_has_no_flags():
    assert compare(OLD, OLD) == {
        "header_changed": False, "new_matches": 0, "edited_results": 0, "removed_rows": 0,
    }


def test_rows_added_at_end_are_new_matches():
    new = OLD + "E0,Everton,Fulham,1,3\n"
    assert compare(OLD, new)["new_matches"] == 1
    assert compare(OLD, new)["edited_results"] == 0


def test_changed_score_is_an_edited_result():
    new = OLD.replace("Leeds,Spurs,0,0", "Leeds,Spurs,0,1")
    assert compare(OLD, new)["edited_results"] == 1


def test_added_column_changes_header_but_does_not_edit_rows():
    new = "Div,HomeTeam,AwayTeam,FTHG,FTAG,B365H\nE0,Arsenal,Chelsea,2,1,1.9\nE0,Leeds,Spurs,0,0,2.5\n"
    flags = compare(OLD, new)
    assert flags["header_changed"] is True
    assert flags["edited_results"] == 0


def test_rows_missing_from_end_are_removed():
    new = "Div,HomeTeam,AwayTeam,FTHG,FTAG\nE0,Arsenal,Chelsea,2,1\n"
    assert compare(OLD, new)["removed_rows"] == 1
