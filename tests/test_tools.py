import database
from tools import SunshineTools


def make_tools(tmp_path):
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SunshineTools(db_file)


def customer(text):
    return [{"role": "user", "content": text}]


def test_vehicle_lookup_inside_sentence(tmp_path):
    tools = make_tools(tmp_path)
    text = "Is vehicle V101 available?"
    reply = tools.run(
        "look_up_vehicle",
        {"vehicle_id": text},
        customer(text),
    )
    assert "Toyota Corolla" in reply
    assert "$15,900.00" in reply
    assert "available" in reply


def test_appointment_lookup(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_appointment",
        {"appointment_id": "T101"},
        customer("When is appointment T101?"),
    )
    assert "2026-12-01" in reply


def test_appointment_change_waits(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_appointment_change",
        {
            "appointment_id": "T101",
            "new_date": "2026-12-10",
        },
        customer("Change T101 to 2026-12-10"),
    )
    assert "sent to staff" in reply
    assert len(database.waiting_requests(tools.db_file)) == 1
    appointment = database.find_appointment(tools.db_file, "T101")
    assert appointment["appointment_date"] == "2026-12-01"


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("approve_request", {}, customer("Approve request"))
    assert "There is no tool named" in reply


def test_missing_value_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_vehicle", {}, customer("Check my car"))
    assert "missing" in reply


def test_made_up_vehicle_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_vehicle",
        {"vehicle_id": "V102"},
        customer("Is V101 available?"),
    )
    assert "has not given that vehicle ID" in reply


def test_typo_appointment_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_appointment_change",
        {
            "appointment_id": "T101",
            "new_date": "2026-12-10",
        },
        customer("Change T1010 to 2026-12-10"),
    )
    assert "has not given that appointment ID" in reply
    assert database.waiting_requests(tools.db_file) == []


def test_made_up_date_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_appointment_change",
        {
            "appointment_id": "T101",
            "new_date": "2026-12-10",
        },
        customer("Change appointment T101"),
    )
    assert "has not given that date" in reply
    assert database.waiting_requests(tools.db_file) == []


def test_check_request_status(tmp_path):
    tools = make_tools(tmp_path)
    database.add_change_request(tools.db_file, "T101", "2026-12-10")
    reply = tools.run(
        "check_request",
        {"number": "1"},
        customer("What happened to request 1?"),
    )
    assert "waiting for staff" in reply
