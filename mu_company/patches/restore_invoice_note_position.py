import frappe

from mu_company.invoice_note_position import apply


def execute():
	for dt in ("Sales Invoice", "Purchase Invoice"):
		name = f"{dt}-remarks-print_hide"
		if not frappe.db.exists("Property Setter", name):
			frappe.make_property_setter(
				{
					"doctype": dt,
					"doctype_or_field": "DocField",
					"fieldname": "remarks",
					"property": "print_hide",
					"value": "0",
					"property_type": "Check",
				},
				is_system_generated=False,
			)
			frappe.db.set_value("Property Setter", name, "module", "Mu Company")

	moved = apply(overwrite=False)
	if moved:
		print(f"mu_company: note repositioned under the tax number on {', '.join(moved)}")
