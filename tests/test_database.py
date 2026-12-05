import database


def make_db(tmp_path):
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.create_tables(db_file)
    assert len(database.all_vehicles(db_file)) == 5
    assert len(database.all_appointments(db_file)) == 5


def test_find_vehicle_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_vehicle(db_file, "V101") is not None
    assert database.find_vehicle(db_file, "V1010") is None
    assert database.find_vehicle(db_file, "v101") is None


def test_sql_in_an_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_vehicle(db_file, "V101'; DROP TABLE vehicles;--") is None
    assert len(database.all_vehicles(db_file)) == 5


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)
    number = database.add_change_request(db_file, "T101", "2026-12-10")
    assert number == 1
    request = database.find_request(db_file, number)
    assert request["status"] == "waiting"
    assert len(database.waiting_requests(db_file)) == 1
    assert (
        database.find_appointment(db_file, "T101")["appointment_date"] == "2026-12-01"
    )


def test_approve_changes_the_appointment_once(tmp_path):
    db_file = make_db(tmp_path)
    number = database.add_change_request(db_file, "T101", "2026-12-10")
    assert database.approve_request(db_file, number) == "Request 1 approved."
    assert (
        database.find_appointment(db_file, "T101")["appointment_date"] == "2026-12-10"
    )
    assert database.approve_request(db_file, number) == "Request 1 is already approved."
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)
    number = database.add_change_request(db_file, "T101", "2026-12-10")
    assert database.reject_request(db_file, number) == "Request 1 rejected."
    assert (
        database.find_appointment(db_file, "T101")["appointment_date"] == "2026-12-01"
    )
    assert database.approve_request(db_file, number) == "Request 1 is already rejected."
    assert database.waiting_requests(db_file) == []


def test_status_report_counts_appointments(tmp_path):
    db_file = make_db(tmp_path)
    assert database.status_report(db_file) == [
        {"status": "cancelled", "appointments": 1},
        {"status": "scheduled", "appointments": 4},
    ]


def test_update_vehicle_price(tmp_path):
    db_file = make_db(tmp_path)
    database.update_vehicle_price(db_file, "V101", 16500.00)
    assert database.find_vehicle(db_file, "V101")["price"] == 16500.00


def test_update_price_leaves_other_vehicles_unchanged(tmp_path):
    db_file = make_db(tmp_path)
    database.update_vehicle_price(db_file, "V101", 16500.00)
    assert database.find_vehicle(db_file, "V102")["price"] == 14800.00
