from app.tools.folder_control import FolderControl


def test_search_files_finds_matching_filename(tmp_path):
    (tmp_path / "data_engineering_cv.pdf").write_text("test")

    control = FolderControl()
    results = control.search_files(
        "data engineering cv",
        search_location=str(tmp_path),
    )

    assert len(results) == 1
    assert results[0].endswith("data_engineering_cv.pdf")


def test_search_files_returns_empty_for_blank_query(tmp_path):
    control = FolderControl()

    results = control.search_files(
        "   ",
        search_location=str(tmp_path),
    )

    assert results == []


def test_search_files_ignores_excluded_directories(tmp_path):
    normal_folder = tmp_path / "documents"
    ignored_folder = tmp_path / ".venv"

    normal_folder.mkdir()
    ignored_folder.mkdir()

    (normal_folder / "report.pdf").write_text("normal")
    (ignored_folder / "report.pdf").write_text("ignored")

    control = FolderControl()
    results = control.search_files(
        "report",
        search_location=str(tmp_path),
    )

    assert len(results) == 1
    assert "documents" in results[0]


def test_search_files_returns_sorted_results(tmp_path):
    (tmp_path / "zebra.txt").write_text("z")
    (tmp_path / "apple.txt").write_text("a")

    control = FolderControl()
    results = control.search_files(
        ".txt",
        search_location=str(tmp_path),
    )

    assert [result.split("\\")[-1] for result in results] == [
        "apple.txt",
        "zebra.txt",
    ]


def test_search_folders_finds_matching_folder(tmp_path, monkeypatch):
    target = tmp_path / "Engineering Documents"
    target.mkdir()

    control = FolderControl()

    monkeypatch.setattr(
        control,
        "_available_drive_paths",
        lambda: [tmp_path],
    )

    results = control.search_folders("engineering")

    assert len(results) == 1
    assert results[0] == str(target)


def test_open_file_rejects_missing_file(tmp_path):
    control = FolderControl()

    result = control.open_file(str(tmp_path / "missing.pdf"))

    assert result == "That file does not exist."


def test_open_file_opens_existing_file(tmp_path, monkeypatch):
    target = tmp_path / "report.pdf"
    target.write_text("test")

    opened_paths = []

    monkeypatch.setattr(
        "app.tools.folder_control.os.startfile",
        lambda path: opened_paths.append(path),
        raising=False,
    )

    control = FolderControl()
    result = control.open_file(str(target))

    assert result == "Opening report.pdf."
    assert opened_paths == [str(target)]


def test_search_files_prioritizes_exact_filename_match(tmp_path):
    (tmp_path / "report_backup.pdf").write_text("backup")
    (tmp_path / "my_report.pdf").write_text("other")
    (tmp_path / "report.pdf").write_text("exact")

    control = FolderControl()
    results = control.search_files(
        "report.pdf",
        search_location=str(tmp_path),
    )

    assert results[0] == str(tmp_path / "report.pdf")
