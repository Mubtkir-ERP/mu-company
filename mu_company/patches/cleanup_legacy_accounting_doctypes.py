import frappe

LEGACY_CUSTOMER_FIELDS = [
	"custom_accounting_soft",
	"custom_software_details",
	"custom_daftra",
	"custom_column_break_jpfrt",
	"custom_almanara",
	"custom_column_break_pasbh",
	"custom_alameen",
	"custom_column_break_dg9yv",
	"custom_zoho",
	"custom_column_break_lzlsv",
	"custom_a2hosting",
	"custom_name_cheap",
	"custom_section_break_2kvgp",
	"custom_daftra_details",
	"custom_almanara_details",
	"custom_fff",
	"custom_alameen_details",
	"custom_alameen_details44",
	"custom_zoho_details",
	"custom_zoho_table",
]

LEGACY_DOCTYPES = [
	"Daftra Details",
	"Al-Manara Soft",
	"Al-Ameen Soft",
	"Zoho",
]


def execute():
	for fieldname in LEGACY_CUSTOMER_FIELDS:
		frappe.delete_doc_if_exists("Custom Field", f"Customer-{fieldname}", force=1)

	for doctype in LEGACY_DOCTYPES:
		frappe.delete_doc_if_exists("DocType", doctype, force=1)
