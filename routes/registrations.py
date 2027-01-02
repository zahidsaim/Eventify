
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database.db import get_db_connection
from routes.notifications import create_notification

registrations = Blueprint('registrations', __name__)


@registrations.route('/participant/bookings')
def my_bookings():
    if 'user_id' not in session or session.get('role') != 'participant':
        return redirect(url_for('auth.login'))

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT r.registration_id AS booking_id,
                   r.event_id,
                   e.event_name,
                   e.start_date AS event_date,
                   e.status AS event_status,
                   r.created_at AS booking_date,
                   r.registration_status AS status
            FROM registration r
            INNER JOIN event e ON e.event_id = r.event_id
            WHERE r.participant_id = %s
            ORDER BY r.created_at DESC
        """, (session['role_id'],))
        bookings = cursor.fetchall()
        return render_template('my_bookings.html', bookings=bookings)
    except Exception as e:
        print("Fetch bookings error:", e)
        flash('Could not load your bookings.', 'error')
        return redirect(url_for('dashboard.participant_dashboard'))
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@registrations.route('/events/<int:event_id>')
def event_details(event_id):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        sql = """
            SELECT *
            FROM event
            WHERE event_id = %s
            AND status = 'published'
        """

        cursor.execute(sql, (event_id,))
        event = cursor.fetchone()

        if not event:
            return "Event not found.", 404

        return render_template(
            'event_details.html',
            event=event
        )

    except Exception as e:
        print("Event details error:", e)
        return "Something went wrong.", 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()



@registrations.route('/events/<int:event_id>/register', methods=['POST'])
def register_event(event_id):

    # Only logged-in participants can register
    if 'user_id' not in session or session.get('role') != 'participant':
        flash('Please log in as a participant to register.', 'error')
        return redirect(url_for('auth.login'))

    connection = None
    cursor = None

    try:
        # Get number of seats
        number_of_seats = int(request.form.get('number_of_seats', 0))

        if number_of_seats < 1:
            flash('Please select at least one seat.', 'error')
            return redirect(
                url_for('registrations.event_details', event_id=event_id)
            )

        # Connect to database
        connection = get_db_connection()
        connection.start_transaction()

        cursor = connection.cursor(dictionary=True)

        # Lock event row to prevent simultaneous overbooking
        cursor.execute("""
            SELECT total_seats, registration_fee
            FROM event
            WHERE event_id = %s
            AND status = 'published'
            FOR UPDATE
        """, (event_id,))

        event = cursor.fetchone()

        if not event:
            connection.rollback()
            flash('Event is not available for registration.', 'error')
            return redirect(url_for('browse.browse_events'))

        # Calculate already booked seats
        cursor.execute("""
            SELECT COALESCE(SUM(number_of_seats), 0) AS booked_seats
            FROM registration
            WHERE event_id = %s
            AND registration_status IN ('pending', 'confirmed')
        """, (event_id,))

        booked = cursor.fetchone()

        available_seats = event['total_seats'] - booked['booked_seats']

        # Check seat availability
        if number_of_seats > available_seats:
            connection.rollback()

            flash(
                f'Not enough seats. Only {available_seats} seats are available.',
                'error'
            )

            return redirect(
                url_for('registrations.event_details', event_id=event_id)
            )

        # Determine registration status
        if event['registration_fee'] == 0:
            registration_status = 'confirmed'
        else:
            registration_status = 'pending'

        # Insert registration
        cursor.execute("""
            INSERT INTO registration
            (participant_id, event_id, number_of_seats, registration_status)
            VALUES (%s, %s, %s, %s)
        """, (
            session['role_id'],
            event_id,
            number_of_seats,
            registration_status
        ))

        # Get generated booking ID
        booking_id = cursor.lastrowid

        # Save changes
        connection.commit()

        if registration_status == 'confirmed':
            create_notification(
                session['user_id'],
                f"Your registration for event #{event_id} has been confirmed.",
                'registration_confirmed'
            )

        # Show success message
        if registration_status == 'confirmed':
            flash(
                f'Registration confirmed! Your Booking ID is {booking_id}.',
                'success'
            )
        else:
            flash(
                f'Registration submitted! Payment is pending. '
                f'Your Booking ID is {booking_id}.',
                'success'
            )

        return redirect(
            url_for('registrations.event_details', event_id=event_id)
        )

    except ValueError:
        if connection:
            connection.rollback()

        flash('Please enter a valid number of seats.', 'error')

    except Exception as e:
        if connection:
            connection.rollback()

        print("Registration error:", e)
        flash('Something went wrong during registration.', 'error')

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

    return redirect(
        url_for('registrations.event_details', event_id=event_id)
    )

        
