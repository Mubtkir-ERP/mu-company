import frappe

REMOVED_FIELDS = [
	"custom_contact_person",
	"custom_whatsapp_no",
	"custom_cr_number",
]


def execute():
	for fieldname in REMOVED_FIELDS:
		frappe.delete_doc_if_exists("Custom Field", f"Customer-{fieldname}", force=1)
