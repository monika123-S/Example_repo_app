# Copyright (c) 2026, Monika and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import validate_phone_number


class JobCard(Document):
	def validate(self):
		self.validate_customer_phone()
		self.validate_status()
		self.set_total_price_and_total_parts()
		self.set_labour_charge_settings_if_not_set()
		self.set_final_amount()

	def before_submit(self):
		self.check_for_sumbmission_status()
		self.check_for_stock_qty()

	def on_submit(self):
		pass

	def on_cancel(self):
		self.set_status()
		self.cancel_service_invoice()

	def on_trash(self):
		self.check_status()

	def on_update(self):
		self.save()

	def validate_customer_phone(self):
		if self.customer_phone:
			validate_phone_number(self.customer_phone)

	def validate_status(self):
		if self.status in ["In Repair", "Ready for Delivery", "Delivered", "Cancelled"]:
			if not self.assigned_technician:
				frappe.throw("Please assign the technincian")

	def set_total_price_and_total_parts(self):
		total_parts_amount = 0
		for rows in self.parts_used:
			rows.total_price = rows.unit_price * rows.quantity
			total_parts_amount += rows.total_price
		self.parts_total = total_parts_amount

	def set_labour_charge_settings_if_not_set(self):
		if not self.labour_charge:
			self.labour_charge = frappe.db.get_single_value("QuickFix Settings", "default_labour_charge")

	def set_final_amount(self):
		self.final_amount = self.labour_charge + self.parts_total

	def check_for_sumbmission_status(self):
		if self.status != "Ready for Delivery":
			frappe.throw("Please make the status as Ready for delivery to submit the job card")

	def check_for_stock_qty(self):
		pass

	def set_status(self):
		self.status = "Cancelled"

	def cancel_service_invoice(self):
		job_card = frappe.db.get_value("Service Invoice", filters={"job_card": self.name}, fieldname="name")
		if job_card:
			doc = frappe.get_doc("Service Invoice", job_card)
			doc.cancel()

	def check_status(self):
		if self.status not in ["Cancelled", "Draft"]:
			frappe.throw("Cannot delete the document unless the status is in Draft or Cancelled")
