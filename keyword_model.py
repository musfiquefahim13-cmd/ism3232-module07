import re


class KeywordModel:
    """A rule-based model that works without Ollama."""

    def decide(self, instructions, history, tools):
        last = history[-1]

        if last["role"] == "tool":
            return {"text": last["content"]}

        text = last["content"]
        lower = text.lower()

        vehicle = re.search(r"\bV\d+\b", text, re.IGNORECASE)
        appointment = re.search(r"\bT\d+\b", text, re.IGNORECASE)
        date = re.search(r"\b\d{4}-\d{2}-\d{2}\b", text)
        request = re.search(r"\brequest\s+(\d+)\b", lower)

        if any(word in lower for word in ("change", "move", "reschedule")):
            if appointment is None:
                return {"text": "Please provide your appointment ID."}

            if date is None:
                return {"text": "Please provide a date in YYYY-MM-DD format."}

            return {
                "tool": "request_appointment_change",
                "arguments": {
                    "appointment_id": appointment.group().upper(),
                    "new_date": date.group(),
                },
            }

        if request:
            return {
                "tool": "check_request",
                "arguments": {"number": request.group(1)},
            }

        if vehicle:
            return {
                "tool": "look_up_vehicle",
                "arguments": {"vehicle_id": vehicle.group().upper()},
            }

        if appointment:
            return {
                "tool": "look_up_appointment",
                "arguments": {"appointment_id": appointment.group().upper()},
            }

        if "hello" in lower or lower == "hi":
            return {"text": "Welcome to Sunshine Auto Sales! How can I help?"}

        return {"text": "Please provide your vehicle ID or appointment ID."}
