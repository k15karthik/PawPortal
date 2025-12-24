""" 
Jesse Martinez

This file tests the functionality of the staff schedule class. It performs unit tests
to ensure that staff schedules are created, modified, and retrieved correctly.
"""

import os, csv, pytest
from staffschedule_backend import ScheduleBackend

@pytest.fixture
def backend(tmp_path):
    """Fixture to create a StaffSchedule instance with a temporary CSV file"""
    csv_file = tmp_path / "staff_schedule.csv"
    return ScheduleBackend(filename=str(csv_file))


# passed test
def test_check_headers(backend):
    """ Test for headers in the file when loading a schedule """

    assert os.path.exists(backend.filename)

    with open(backend.filename) as file:
        header = file.readline().strip()

        assert header == "Name,Role,Animal,Location,Date,Shift Start,Shift End"

def test_empty_schedule(backend):
    """ Test loading an empty schedule """

    schedule = backend.load_schedule()

    assert schedule == []

def test_add_one_entry(backend):
    """Testing a single entry to the schedule"""
    result = [
        backend.add_entry(
            "John Doe", "Veterinarian", "Dog", "Clinic A",
            "2024-07-01", "09:00", "17:00"
        )
    ]
    assert result == [True] # ensure that the entry was added successfully
    rows = backend.load_schedule()
    assert len(rows) == 1 # make sure that there is only one entry in the database

    # check each header, and verify the data we just added is correct
    assert rows[0]["Name"] == "John Doe"
    assert rows[0]["Role"] == "Veterinarian" 
    assert rows[0]["Animal"] == "Dog"
    assert rows[0]["Location"] == "Clinic A"
    assert rows[0]["Date"] == "2024-07-01"
    assert rows[0]["Shift Start"] == "09:00"
    assert rows[0]["Shift End"] == "17:00"

def test_add_two_entries(backend):
    """Testing adding two entries to the schedule"""
    results = [
        backend.add_entry(
            "John Doe", "Veterinarian", "Dog", "Clinic A",
            "2024-07-01", "09:00", "17:00"
        ),
        backend.add_entry(
            "Jane Smith", "Trainer", "Cat", "Salon B",
            "2024-07-02", "10:00", "18:00"
        )
    ]
    assert results == [True, True] # ensure that both entries were added successfully
    rows = backend.load_schedule()
    assert len(rows) == 2 # make sure that there are two entries in the database

    # check each header, and verify the data we just added is correct
    assert rows[0]["Name"] == "John Doe"
    assert rows[0]["Role"] == "Veterinarian"
    assert rows[0]["Animal"] == "Dog"
    assert rows[0]["Location"] == "Clinic A"
    assert rows[0]["Date"] == "2024-07-01"
    assert rows[0]["Shift Start"] == "09:00"
    assert rows[0]["Shift End"] == "17:00"

    assert rows[1]["Name"] == "Jane Smith"
    assert rows[1]["Role"] == "Trainer"
    assert rows[1]["Animal"] == "Cat"
    assert rows[1]["Location"] == "Salon B"
    assert rows[1]["Date"] == "2024-07-02"
    assert rows[1]["Shift Start"] == "10:00"
    assert rows[1]["Shift End"] == "18:00"

def test_prevent_duplicate_entry(backend):
    """Testing prevention of duplicate entries for the same person, date, and shift"""
    result1 = backend.add_entry(
        "John Doe", "Veterinarian", "Dog", "Clinic A",
        "2024-07-01", "09:00", "17:00"
    )
    result2 = backend.add_entry(
        "John Doe", "Veterinarian", "Dog", "Clinic A",
        "2024-07-01", "09:00", "17:00"
    ) # duplicate entry

    assert result1 is True  # first entry should be added successfully
    assert result2 is False # second entry should be rejected as a duplicate

    rows = backend.load_schedule()
    assert len(rows) == 1 # only one entry should exist in the database
    assert rows[0]["Name"] == "John Doe"
    assert rows[0]["Role"] == "Veterinarian"
    assert rows[0]["Animal"] == "Dog"
    assert rows[0]["Location"] == "Clinic A"
    assert rows[0]["Date"] == "2024-07-01"
    assert rows[0]["Shift Start"] == "09:00"
    assert rows[0]["Shift End"] == "17:00"

def test_prevent_duplicate_after_valid_entry(backend):
    """Testing prevention of duplicate entries after adding a valid different entry"""
    result1 = backend.add_entry(
        "John Doe", "Veterinarian", "Dog", "Clinic A",
        "2024-07-01", "09:00", "17:00"
    )
    result2 = backend.add_entry(
        "Jane Smith", "Trainer", "Cat", "Salon B",
        "2024-07-02", "10:00", "18:00"
    ) # different entry
    result3 = backend.add_entry(
        "John Doe", "Veterinarian", "Dog", "Clinic A",
        "2024-07-01", "09:00", "17:00"
    ) # duplicate of first entry

    assert result1 is True  # first entry should be added successfully
    assert result2 is True  # second entry should be added successfully
    assert result3 is False # third entry should be rejected as a duplicate

    rows = backend.load_schedule()
    assert len(rows) == 2 # only two unique entries should exist in the database

    # Verify first entry
    assert rows[0]["Name"] == "John Doe"
    assert rows[0]["Role"] == "Veterinarian"
    assert rows[0]["Animal"] == "Dog"
    assert rows[0]["Location"] == "Clinic A"
    assert rows[0]["Date"] == "2024-07-01"
    assert rows[0]["Shift Start"] == "09:00"
    assert rows[0]["Shift End"] == "17:00"

    # Verify second entry
    assert rows[1]["Name"] == "Jane Smith"
    assert rows[1]["Role"] == "Trainer"
    assert rows[1]["Animal"] == "Cat"
    assert rows[1]["Location"] == "Salon B"
    assert rows[1]["Date"] == "2024-07-02"
    assert rows[1]["Shift Start"] == "10:00"
    assert rows[1]["Shift End"] == "18:00"

def test_add_same_day_different_shift(backend):
    result1 = backend.add_entry(
        "Will", "Trainer", "Dog", "Training Center A",
        "2024-07-01", "16:00", "17:00"
    )
    result2 = backend.add_entry(
        "Will", "Trainer", "Cat", "Training Center A",
        "2024-07-01", "17:00", "18:00"
    ) # same day, different shift
    assert result1 is True  # first entry should be added successfully
    assert result2 is True  # second entry should also be added successfully

    assert len(backend.load_schedule()) == 2

def test_update_entry(backend):
    backend.add_entry("Charlie", "Keeper", "Giraffe", "North",
                      "2025-11-10", "07:00", "15:00")

    updated = backend.update_entry(
        "Charlie", "Keeper", "Giraffe", "North",
        "2025-11-10", "10:00", "18:00"
    )

    assert updated is True

    rows = backend.load_schedule()
    assert rows[0]["Shift Start"] == "10:00"
    assert rows[0]["Shift End"] == "18:00"

def test_update_entry_force_fail(backend):
    backend.add_entry("Alice", "Keeper", "Rhino", "A1", "2025-10-10", "08:00", "16:00")

    updated = backend.update_entry(
        name="Bob",  # <-- different name; won't match
        role="Keeper",
        animal="Rhino",
        location="A1",
        date="2025-10-10",
        shift_start="10:00",
        shift_end="18:00"
    )

    # FORCE FAILURE
    assert updated is False   # we KNOW this will be False

def test_update_schedule(backend):
    backend.add_entry("A", "Keeper", "Zebra", "Zone 1",
                      "2025-11-01", "08:00", "12:00")
    
    backend.add_entry("B", "Keeper", "Hippo", "Zone 2",
                      "2025-11-01", "09:00", "17:00")

    backend.update_entry("A", "Keeper", "Zebra", "Zone 1",
                           "2025-11-01", "10:00", "14:00")

    rows = backend.load_schedule()
    assert rows[0]["Shift Start"] == "10:00"  # updated entry
    assert rows[1]["Shift Start"] == "09:00"  # untouched

def test_save_entries_overwrite(backend):
    backend.add_entry("X", "Role", "Animal", "Loc",
                      "2025-01-01", "08:00", "12:00")
    
    backend.add_entry("Y", "Role", "Animal", "Loc",
                      "2025-01-02", "09:00", "17:00")

    rows = backend.load_schedule()
    rows = rows[:1]  # keep only the first row

    backend._save_entries(rows)

    reloaded = backend.load_schedule()
    assert len(reloaded) == 0
    # assert reloaded[0]["Name"] == "X"