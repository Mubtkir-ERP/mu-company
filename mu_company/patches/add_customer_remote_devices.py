from pathlib import Path


def execute():
	from mu_company.install import _create_missing_custom_fields

	app_dir = Path(__file__).resolve().parent.parent
	_create_missing_custom_fields(app_dir / "fixtures" / "custom_field.json")
