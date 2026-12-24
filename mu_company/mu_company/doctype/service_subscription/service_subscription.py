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
				missing.append(rule.get("field_label") or rule["fieldname"])
		if missing:
			frappe.throw(
				_("Missing mandatory fields for {0}: {1}").format(
					self.service_type, ", ".join(missing)
				)
			)

	@frappe.whitelist()
	def build_whatsapp_message(self, message_type="Reminder", log_send=False):
		"""Build a WhatsApp message from the Subscription Service's field rules."""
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
				_("تفاصيل تفعيل اشتراك: {0}").format(self.service_type)
				if message_type == "Activation"
				else _("تذكير باشتراك: {0}").format(self.service_type)
			)
			lines.append(header)

		lines.append(f"{_('العميل')}: {self.customer_name or self.customer}")
		if self.start_date:
			lines.append(f"{_('بداية الاشتراك')}: {self.start_date}")
		if self.end_date:
			lines.append(f"{_('نهاية الاشتراك')}: {self.end_date}")
		if self.amount:
			lines.append(f"{_('القيمة')}: {self.amount}")

		allowed_triggers = {"Always", "On Activation" if message_type == "Activation" else "On Reminder"}
		for rule in service.field_rules:
			if rule.send_in_whatsapp in allowed_triggers:
				val = self.get(rule.fieldname)
				if val not in (None, "", 0):
					lines.append(f"{rule.field_label or rule.fieldname}: {val}")

		message = "\n".join(lines)
		if frappe.parse_json(log_send) if isinstance(log_send, str) else log_send:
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
	if not service_type or not frappe.db.exists("Subscription Service", service_type):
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
