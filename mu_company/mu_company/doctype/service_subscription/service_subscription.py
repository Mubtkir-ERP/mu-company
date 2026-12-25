import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_days, add_months, flt, getdate, now_datetime

PERIOD_TO_MONTHS = {
	"Monthly": 1,
	"Quarterly": 3,
	"Semi-Annual": 6,
	"Annual": 12,
}


class ServiceSubscription(Document):
	def validate(self):
		self.calculate_additional_services()
		self.calculate_end_date()
		self.enforce_service_field_rules()

	def calculate_additional_services(self):
		for row in self.additional_services or []:
			row.amount = flt(row.qty or 1) * flt(row.rate)

	def calculate_end_date(self):
		if not self.start_date:
			return
		months = PERIOD_TO_MONTHS.get(self.billing_period)
		if months:
			self.duration_months = months
		elif self.billing_period == "Custom" and self.duration_months:
			months = int(self.duration_months)

		if months and (not self.end_date or self.billing_period != "Custom"):
			self.end_date = add_days(add_months(getdate(self.start_date), months), -1)

	def enforce_service_field_rules(self):
		if not self.service_type:
			return
		rules = get_service_field_rules(self.service_type).get("rules", [])
		missing = []
		for rule in rules:
			if rule.get("is_mandatory") and not self.get(rule["fieldname"]):
				missing.append(_(rule.get("field_label") or rule["fieldname"]))
		if missing:
			frappe.throw(
				_("Missing mandatory fields for {0}: {1}").format(
					self.service_type, ", ".join(missing)
				)
			)

	@frappe.whitelist()
	def build_whatsapp_message(self, message_type="Reminder", log_send=False):
		"""Build a WhatsApp message from the Subscription Service's field rules."""
		if not isinstance(message_type, str):
			frappe.throw(_("Invalid message type"))

		should_log = frappe.parse_json(log_send) if isinstance(log_send, str) else bool(log_send)
		if should_log:
			self.check_permission("write")

		service = frappe.get_cached_doc("Subscription Service", self.service_type)
		template = (
			service.activation_message_template
			if message_type == "Activation"
			else service.reminder_message_template
		)

		lines = []
		if template:
			lines.append(template.strip())
		else:
			header = (
				_("Subscription Activation Details: {0}").format(self.service_type)
				if message_type == "Activation"
				else _("Subscription Renewal Reminder: {0}").format(self.service_type)
			)
			lines.append(header)

		lines.append(f"{_('Customer')}: {self.customer_name or self.customer}")
		if self.start_date:
			lines.append(f"{_('Start Date')}: {self.start_date}")
		if self.end_date:
			lines.append(f"{_('End Date')}: {self.end_date}")
		if self.amount:
			lines.append(f"{_('Amount')}: {self.amount}")

		meta = frappe.get_meta(self.doctype)
		allowed_triggers = {"Always", "On Activation" if message_type == "Activation" else "On Reminder"}
		for rule in service.field_rules:
			if rule.send_in_whatsapp in allowed_triggers:
				df = meta.get_field(rule.fieldname)
				if df and df.fieldtype == "Password":
					continue
				val = self.get(rule.fieldname)
				if val not in (None, "", 0):
					lines.append(f"{_(rule.field_label or rule.fieldname)}: {val}")

		message = "\n".join(lines)
		if should_log:
			self.db_set(
				{
					"last_whatsapp_sent_on": now_datetime(),
					"last_whatsapp_type": message_type,
					"last_whatsapp_message": message,
				}
			)
		return {"mobile_no": self.mobile_no, "message": message}


@frappe.whitelist()
def get_service_field_rules(service_type):
	if not service_type or not isinstance(service_type, str):
		return {"rules": [], "default_billing_period": None}

	frappe.has_permission("Service Subscription", "read", throw=True)
	if not frappe.db.exists("Subscription Service", service_type):
		return {"rules": [], "default_billing_period": None}

	service = frappe.get_cached_doc("Subscription Service", service_type)
	rules = [
		{
			"fieldname": r.fieldname,
			"field_label": r.field_label,
			"is_visible": bool(r.is_visible),
			"is_mandatory": bool(r.is_mandatory),
			"send_in_whatsapp": r.send_in_whatsapp,
		}
		for r in service.field_rules
	]
	return {
		"rules": rules,
		"default_billing_period": service.default_billing_period,
		"enable_whatsapp_alerts": bool(service.enable_whatsapp_alerts),
	}
