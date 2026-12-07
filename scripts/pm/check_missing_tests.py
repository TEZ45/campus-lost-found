"""Check which apps are missing a tests.py file. Read-only."""
from pathlib import Path


def check_missing_tests() -> None:
    """Find apps that lack a tests.py or tests/ directory."""
    apps_dir = Path("apps")
    if not apps_dir.exists():
        print("Directory 'apps/' not found. Skipping check.")
        return

    missing_tests = []

    for app_path in apps_dir.iterdir():
        if app_path.is_dir() and not app_path.name.startswith("__"):
            if app_path.name in ["migrations", "templates", "static"]:
                continue

            tests_file = app_path / "tests.py"
            tests_dir = app_path / "tests"

            if not tests_file.exists() and not tests_dir.exists():
                missing_tests.append(app_path.name)

    if missing_tests:
        print(f"Warning: {len(missing_tests)} apps are missing tests:")
        for name in missing_tests:
            print(f"  - {name}")
    else:
        print("All apps have test files. Great job!")


if __name__ == "__main__":
    check_missing_tests()
