# Copyright (c) 2026, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class DeliveryNotePOCReference(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		parent: DF.Data
		parentfield: DF.Data
		parenttype: DF.Data
		poc: DF.Link | None
		poc_contact: DF.Data | None
		poc_name: DF.Data | None
		reference_name: DF.Link | None
		sales_person: DF.Link | None
		sales_person_contact: DF.Data | None
		sales_person_name: DF.Data | None
	# end: auto-generated types
	pass
