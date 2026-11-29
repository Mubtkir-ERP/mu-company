"""Put the invoice note (`remarks`) directly under the tax number / company."""

import json

import frappe

NOTE_ANCHOR = {
	"Sales Invoice": "company_tax_id",
	"Purchase Invoice": "company",
}

FIELD = "remarks"


def order_with_note_after_anchor(doctype, anchor):
	"""The doctype's current field order with `remarks` moved after `anchor`."""
	order = [df.fieldname for df in frappe.get_meta(doctype).fields]

	if FIELD not in order or anchor not in order:
		return None

	order.remove(FIELD)
	order.insert(order.index(anchor) + 1, FIELD)
	return order


def apply(doctype=None, overwrite=True):
	"""Write the field_order property setter for one or both invoices."""
	moved = []

	for dt, anchor in NOTE_ANCHOR.items():
		if doctype and dt != doctype:
			continue

		if not overwrite and frappe.db.exists("Property Setter", f"{dt}-main-field_order"):
			continue

		order = order_with_note_after_anchor(dt, anchor)
		if not order:
			continue

		frappe.make_property_setter(
			{
				"doctype": dt,
				"doctype_or_field": "DocType",
				"property": "field_order",
				"value": json.dumps(order),
				"property_type": "Text",
			},
			is_system_generated=False,
		)
		frappe.db.set_value("Property Setter", f"{dt}-main-field_order", "module", "Mu Company")
		moved.append(dt)

	if moved:
		frappe.clear_cache()

	return moved
