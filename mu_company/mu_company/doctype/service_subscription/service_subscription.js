const CONFIGURABLE_SECTIONS = [
	"account_section",
	"capacity_section",
	"web_section",
	"infra_section",
	"ops_section",
	"additional_services_section",
];

const CORE_FIELDS = new Set([
	"naming_series",
	"customer",
	"customer_name",
	"mobile_no",
	"enable_whatsapp_alerts",
	"service_type",
	"item",
	"subscription_type",
	"subscription_status",
	"billing_period",
	"duration_months",
	"amount",
	"start_date",
	"end_date",
	"notes",
	"last_whatsapp_sent_on",
	"last_whatsapp_type",
	"last_whatsapp_message",
]);

const PERIOD_MONTHS = {
	Monthly: 1,
	Quarterly: 3,
	"Semi-Annual": 6,
	Annual: 12,
};

function apply_service_rules(frm) {
	if (!frm.doc.service_type) {
		frm.fields_dict &&
			Object.keys(frm.fields_dict).forEach((fn) => {
				const df = frm.fields_dict[fn].df;
				if (df && !CORE_FIELDS.has(fn) && !["Section Break", "Column Break"].includes(df.fieldtype)) {
					frm.toggle_display(fn, false);
					frm.toggle_reqd(fn, false);
				}
			});
		CONFIGURABLE_SECTIONS.forEach((sec) => frm.toggle_display(sec, false));
		return;
	}

	frappe.call({
		method: "mu_company.mu_company.doctype.service_subscription.service_subscription.get_service_field_rules",
		args: { service_type: frm.doc.service_type },
		callback(r) {
			if (!r.message) return;
			const ruleMap = {};
			(r.message.rules || []).forEach((rule) => {
				ruleMap[rule.fieldname] = rule;
			});

			const visibleFields = new Set();
			Object.keys(frm.fields_dict).forEach((fn) => {
				const df = frm.fields_dict[fn].df;
				if (!df || CORE_FIELDS.has(fn) || ["Section Break", "Column Break"].includes(df.fieldtype)) {
					return;
				}
				const rule = ruleMap[fn];
				const show = rule ? Boolean(rule.is_visible) : false;
				const reqd = rule ? Boolean(rule.is_mandatory) : false;
				frm.toggle_display(fn, show);
				frm.toggle_reqd(fn, reqd);
				if (show) visibleFields.add(fn);
			});

			// Hide any configurable section that has no visible fields
			let currentSection = null;
			const sectionHasVisible = {};
			(frm.meta.fields || []).forEach((df) => {
				if (df.fieldtype === "Section Break") {
					currentSection = df.fieldname;
					sectionHasVisible[currentSection] = false;
				} else if (currentSection && visibleFields.has(df.fieldname)) {
					sectionHasVisible[currentSection] = true;
				}
			});
			CONFIGURABLE_SECTIONS.forEach((sec) => {
				frm.toggle_display(sec, Boolean(sectionHasVisible[sec]));
			});

			if (frm.is_new() && r.message.default_billing_period && frm.doc.billing_period !== r.message.default_billing_period) {
				frm.set_value("billing_period", r.message.default_billing_period);
			}
		},
	});
}

function update_end_date(frm) {
	if (!frm.doc.start_date) return;
	let months = PERIOD_MONTHS[frm.doc.billing_period];
	if (months) {
		if (frm.doc.duration_months !== months) {
			frm.set_value("duration_months", months);
		}
	} else if (frm.doc.billing_period === "Custom" && frm.doc.duration_months) {
		months = cint(frm.doc.duration_months);
	}
	if (months) {
		const end = frappe.datetime.add_days(frappe.datetime.add_months(frm.doc.start_date, months), -1);
		frm.set_value("end_date", end);
	}
}

frappe.ui.form.on("Service Subscription", {
	refresh(frm) {
		apply_service_rules(frm);

		if (!frm.is_new() && frm.doc.service_type) {
			frm.add_custom_button(
				__("Preview WhatsApp Message"),
				() => {
					frm.call("build_whatsapp_message", { message_type: "Reminder" }).then((r) => {
						if (!r.message) return;
						frappe.msgprint({
							title: __("WhatsApp Message ({0})", [r.message.mobile_no || __("No Mobile")]),
							message: `<pre style="white-space:pre-wrap;direction:rtl;text-align:right;">${frappe.utils.escape_html(
								r.message.message
							)}</pre>`,
							indicator: "green",
						});
					});
				},
				__("WhatsApp")
			);
		}
	},

	service_type(frm) {
		apply_service_rules(frm);
	},

	billing_period(frm) {
		update_end_date(frm);
	},

	duration_months(frm) {
		update_end_date(frm);
	},

	start_date(frm) {
		update_end_date(frm);
	},
});

frappe.ui.form.on("Subscription Additional Service", {
	qty(frm, cdt, cdn) {
		const row = frappe.get_doc(cdt, cdn);
		frappe.model.set_value(cdt, cdn, "amount", flt(row.qty || 1) * flt(row.rate));
	},
	rate(frm, cdt, cdn) {
		const row = frappe.get_doc(cdt, cdn);
		frappe.model.set_value(cdt, cdn, "amount", flt(row.qty || 1) * flt(row.rate));
	},
});
