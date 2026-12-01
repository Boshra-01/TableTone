import sqlite3

# Global settings: maximum guests allowed per time slot and database filename.
SLOT_CAPACITY = 12
DB_FILE = "restaurant.sqlite"

# Check if enough seats are open for a given date, time, and group size.
# --->>
# def check_availability(reservation_date, reservation_time, party_size):
#     connection = sqlite3.connect(DB_FILE)

def check_availability(reservation_date, reservation_time, party_size, connection=None):
    opened_here = connection is None

    if opened_here:
        connection = sqlite3.connect(DB_FILE)


 # Add up all confirmed guests for this exact date and time.
# COALESCE handles an empty slot. If there are no confirmed bookings, 
# SUM returns NULL. COALESCE turns that into 0 --->>>
    query = """
    SELECT COALESCE(SUM(party_size), 0)
    FROM reservations
    WHERE reservation_date = ?
      AND reservation_time = ?
      AND status = 'confirmed'
    """

    row = connection.execute(
        query, (reservation_date, reservation_time)
    ).fetchone()
    if opened_here:
        connection.close()

    # Extract the total number from the tuple (e.g., (10,) -> 10) and calculate open seats.
    booked_guests = row[0]
    seats_left = SLOT_CAPACITY - booked_guests
    can_book = 0 < party_size <= seats_left
    # ABOVE: checks two things: the party has at least one guest, and 
    # it fits in the remaining seats. If two seats are left, 2 passes, while 0 and 3 fail.

    return can_book, seats_left


def save_reservation(guest_name, reservation_date, reservation_time, party_size):
    """Save a confirmed reservation if seats are available; otherwise return None."""
    connection = sqlite3.connect(DB_FILE)

    try:
        # Wait for any other writer before checking and saving.
        connection.execute("BEGIN IMMEDIATE") # BEGIN IMMEDIATE--> keeps another booking from being written between final seat check and insert.

        # Step 1: Double-check that enough seats are still available before booking.
        can_book, _ = check_availability(
            reservation_date, reservation_time, party_size, connection
        )

        if not can_book:
            return None

        # Step 2: Insert the new confirmed booking into the database.
        query = """
        INSERT INTO reservations (
            guest_name, reservation_date, reservation_time, party_size, status
        )
        VALUES (?, ?, ?, ?, 'confirmed')
        """

        cursor = connection.execute(
            query, (guest_name, reservation_date, reservation_time, party_size)
        )

        # Grab the new auto-generated reservation ID to use as a confirmation number.
        reservation_id = cursor.lastrowid

        # Commit saves the new row permanently to disk before closing.
        connection.commit()
        return reservation_id
    finally:
        connection.close()


# Test block: only runs when you run reservations.py directly (skipped when imported).
if __name__ == "__main__":
    date = "2030-06-15"
    time = "19:00"
    party = 2

    can_book, seats_left = check_availability(date, time, party)
    print(f"Seats remaining: {seats_left}")

    if can_book:
        answer = input(f"Reserve {party} seats on {date} at {time}? (yes/no): ").strip().lower()
        if answer == "yes":
            reservation_id = save_reservation("Demo Guest E", date, time, party)
            if reservation_id:
                print(f"Reservation confirmed. Reference: {reservation_id}")
            else:
                print("Sorry, those seats were just taken.")
        else:
            print("No reservation saved.")
    else:
        print("This time has too few seats for your party.")
