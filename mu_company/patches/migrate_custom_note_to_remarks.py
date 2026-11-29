import frappe

CANDIDATES = ["Sales Invoice", "Purchase Invoice"]


def execute():
	for doctype in CANDIDATES:
		if not frappe.db.table_exists(doctype):
			continue
		if not frappe.db.has_column(doctype, "custom_note"):
			continue
		if not frappe.db.has_column(doctype, "remarks"):
			continue

		frappe.db.sql(
			f"""
			UPDATE `tab{doctype}`
			SET remarks = custom_note
			WHERE custom_note IS NOT NULL
			  AND custom_note != ''
			  AND (remarks IS NULL OR remarks = '')
			"""
		)

		leftover = frappe.db.sql(
			f"""
			SELECT COUNT(*) FROM `tab{doctype}`
			WHERE custom_note IS NOT NULL AND custom_note != ''
			  AND remarks IS NOT NULL AND remarks != ''
			  AND remarks != custom_note
			"""
		)[0][0]

		if leftover:
			frappe.log_error(
				title="mu_company: custom_note not retired",
				message=(
					f"{doctype}: {leftover} document(s) have both remarks and a different "
					"custom_note. The custom field was kept so nothing is lost."
				),
			)
			continue

		name = f"{doctype}-custom_note"
		if frappe.db.exists("Custom Field", name):
			frappe.delete_doc("Custom Field", name, ignore_permissions=True, force=True)

		frappe.clear_cache(doctype=doctype)
