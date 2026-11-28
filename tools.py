# tools.py
# Author: Musfique Hossain Fahim

from datetime import date

import database


class SunshineTools:
    """Database tools for Sunshine Auto Sales."""

    def __init__(self, db_file):
        self.db_file = db_file

    def tool_list(self):
        """Return the tools available to the model."""
        return [
            self.look_up_vehicle,
            self.look_up_appointment,
            self.request_appointment_change,
            self.check_request,
        ]

    def look_up_vehicle(self, vehicle_id):
        """Check vehicle price and availability.

        Args:
            vehicle_id: The vehicle ID, like V101.
        """
        for word in vehicle_id.upper().split():
            vehicle = database.find_vehicle(self.db_file, word.strip("?.!,#"))
            if vehicle is not None:
                return (
                    f"Vehicle {vehicle['vehicle_id']} is a "
                    f"{vehicle['model_year']} {vehicle['make']} "
                    f"{vehicle['model']}, priced at "
                    f"${vehicle['price']:,.2f}, "
                    f"and is {vehicle['availability']}."
                )
        return "No vehicle with that ID was found."

    def look_up_appointment(self, appointment_id):
        """Check a test-drive appointment.

        Args:
            appointment_id: The appointment ID, like T101.
        """
        for word in appointment_id.upper().split():
            appointment = database.find_appointment(self.db_file, word.strip("?.!,#"))
            if appointment is not None:
                return (
                    f"Appointment {appointment['appointment_id']} "
                    f"is on {appointment['appointment_date']} "
                    f"and is {appointment['status']}."
                )
        return "No appointment with that ID was found."

    def request_appointment_change(self, appointment_id, new_date):
        """File an appointment change for staff approval.

        Args:
            appointment_id: The appointment ID, like T101.
            new_date: The requested new appointment date.
        """
        try:
            requested_date = date.fromisoformat(new_date)
        except ValueError:
            return "Please enter a valid date in YYYY-MM-DD format."

        if requested_date.isoformat() != new_date:
            return "Please use YYYY-MM-DD format."

        if requested_date <= date.today():
            return "The requested date must be in the future."

        appointment_id = appointment_id.upper()
        appointment = database.find_appointment(self.db_file, appointment_id)
        if appointment is None:
            return "No appointment with that ID was found."

        number = database.add_change_request(self.db_file, appointment_id, new_date)
        return (
            f"Request {number} was sent to staff. The appointment has not changed yet."
        )

    def check_request(self, number):
        """Check the status of an appointment change request.

        Args:
            number: The request number, like 1.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 1."
        except OverflowError:
            return f"There is no request {number}."

        if request is None:
            return f"There is no request {number}."

        appointment_id = request["appointment_id"]

        if request["status"] == "waiting":
            return (
                f"Request {number} for appointment "
                f"{appointment_id} is waiting for staff."
            )

        return (
            f"Request {number} for appointment "
            f"{appointment_id} was {request['status']}."
        )

    def run(self, name, arguments, history):
        """Check every tool request before running it."""

        if name == "look_up_vehicle":
            vehicle_id = self.clean(arguments, "vehicle_id")
            if vehicle_id == "":
                return "The vehicle ID is missing."
            if not self.customer_said(history, vehicle_id):
                return "The customer has not given that vehicle ID."
            return self.look_up_vehicle(vehicle_id)

        if name == "look_up_appointment":
            appointment_id = self.clean(arguments, "appointment_id")
            if appointment_id == "":
                return "The appointment ID is missing."
            if not self.customer_said(history, appointment_id):
                return "The customer has not given that appointment ID."
            return self.look_up_appointment(appointment_id)

        if name == "request_appointment_change":
            appointment_id = self.clean(arguments, "appointment_id")
            new_date = self.clean(arguments, "new_date")

            if appointment_id == "" or new_date == "":
                return "The appointment ID and new date are both needed."

            if not self.customer_said(history, appointment_id):
                return "The customer has not given that appointment ID."

            if not self.customer_said(history, new_date):
                return "The customer has not given that date."

            return self.request_appointment_change(appointment_id, new_date)

        if name == "check_request":
            number = self.clean(arguments, "number")
            if number == "":
                return "The request number is missing."
            if not self.customer_said(history, number):
                return "The customer has not given that request number."
            return self.check_request(number)

        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return an argument as text without extra spaces."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Normalize text for whole-word matching."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Check whether the customer supplied the value."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False
