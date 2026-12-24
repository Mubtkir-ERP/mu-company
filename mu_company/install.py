import json
from pathlib import Path

import frappe


def after_install():
	"""Create app Custom Fields and Property Setters only if they do not already exist.

	Using after_install instead of hooks.fixtures ensures that running `bench migrate`
	on app updates never overwrites or resets customizations modified on the site.
	"""
	app_dir = Path(__file__).resolve().parent
	fixtures_dir = app_dir / "fixtures"

	_create_missing_custom_fields(fixtures_dir / "custom_field.json")
	_create_missing_property_setters(fixtures_dir / "property_setter.json")

	from mu_company.invoice_note_position import apply
	from mu_company.patches.setup_subscription_services import seed_subscription_services

	apply(overwrite=False)
	seed_subscription_services()


def _create_missing_custom_fields(path: Path):
	if not path.exists():
		return
	with path.open(encoding="utf-8") as f:
		records = json.load(f)

	for row in records:
		dt = row.get("dt")
		fieldname = row.get("fieldname")
		if not dt or not fieldname:
			continue
		if frappe.db.exists("Custom Field", {"dt": dt, "fieldname": fieldname}):
			continue
		doc = frappe.get_doc({**row, "doctype": "Custom Field"})
		doc.insert(ignore_permissions=True)


def _create_missing_property_setters(path: Path):
	if not path.exists():
		return
	with path.open(encoding="utf-8") as f:
		records = json.load(f)

	for row in records:
		name = row.get("name")
		if name and frappe.db.exists("Property Setter", name):
			continue
		doc = frappe.get_doc({**row, "doctype": "Property Setter"})
		doc.insert(ignore_permissions=True)
