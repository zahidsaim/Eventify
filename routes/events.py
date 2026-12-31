
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database.db import get_db_connection
from routes.notifications import notify_event_participants, notify_completed_event_participants

events = Blueprint('events', __name__)


# CREATE EVENT
@events.route('/organizer/events/create', methods=['GET', 'POST'])
def create_event():

    if 'user_id' not in session or session.get('role') != 'organizer':
        return redirect(url_for('auth.login'))

    if request.method == 'POST':

        event_name = request.form.get('event_name', '').strip()
        description = request.form.get('description', '').strip()
        category = request.form.get('category', '').strip()
        venue_name = request.form.get('venue_name', '').strip()
        city = request.form.get('city', '').strip()
        start_date = request.form.get('start_date')
        end_date = request.form.get('end_date')
        total_seats = request.form.get('total_seats')
        registration_fee = request.form.get('registration_fee')

        if not all([event_name, category, venue_name, city,
                    start_date, end_date, total_seats, registration_fee]):
            flash('Please fill in all required fields.', 'error')
            return redirect(url_for('events.create_event'))

        connection = None
        cursor = None

        try:
            connection = get_db_connection()
            cursor = connection.cursor()

            sql = """
                INSERT INTO event
                (organizer_id, event_name, description, category,
                 venue_name, city, start_date, end_date,
                 total_seats, registration_fee, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'Draft')
            """

            cursor.execute(sql, (
                session['role_id'],
                event_name,
                description,
                category,
                venue_name,
                city,
                start_date,
                end_date,
                total_seats,
                registration_fee
            ))

            connection.commit()

            flash('Event created successfully as Draft!', 'success')
            return redirect(url_for('events.my_events'))

        except Exception as e:
            if connection:
                connection.rollback()
            print("Create event error:", e)
            flash('Could not create event.', 'error')

        finally:
            if cursor:
                cursor.close()
            if connection and connection.is_connected():
                connection.close()

    return render_template('create_event.html')



# VIEW ORGANIZER'S EVENTS

@events.route('/organizer/events')
def my_events():

    if 'user_id' not in session or session.get('role') != 'organizer':
        return redirect(url_for('auth.login'))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        # Automatically complete expired published events
        cursor.execute("""
            SELECT event_id, event_name
            FROM event
            WHERE organizer_id = %s AND status = 'published'
              AND DATE(end_date) < CURDATE()
        """, (session['role_id'],))
        completed_events = cursor.fetchall()

        cursor.execute("""
            UPDATE event
            SET status = 'completed'
            WHERE organizer_id = %s
            AND status = 'published'
            AND DATE(end_date) < CURDATE()
        """, (session['role_id'],))

        connection.commit()

        for completed_event in completed_events:
            notify_completed_event_participants(
                completed_event['event_id'], completed_event['event_name']
            )

        # Fetch organizer's events
        sql = """
            SELECT *
            FROM event
            WHERE organizer_id = %s
            ORDER BY event_id DESC
        """

        cursor.execute(sql, (session['role_id'],))
        event_list = cursor.fetchall()

        return render_template(
            'my_events.html',
            events=event_list
        )

    except Exception as e:
        print("Fetch events error:", e)
        flash('Could not load your events.', 'error')
        return redirect(url_for('events.create_event'))

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# PUBLISH EVENT
@events.route('/organizer/events/publish/<int:event_id>', methods=['POST'])
def publish_event(event_id):

    if 'user_id' not in session or session.get('role') != 'organizer':
        return redirect(url_for('auth.login'))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        sql = """
            UPDATE event
            SET status = 'published'
            WHERE event_id = %s
            AND organizer_id = %s
            AND status = 'draft'
        """

        cursor.execute(sql, (event_id, session['role_id']))
        connection.commit()

        if cursor.rowcount == 1:
            flash('Event published successfully!', 'success')
        else:
            flash('Event could not be published.', 'error')

    except Exception as e:
        if connection:
            connection.rollback()
        print("Publish event error:", e)
        flash('Something went wrong while publishing.', 'error')

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()

    return redirect(url_for('events.my_events'))


# EDIT EVENT
@events.route('/organizer/events/edit/<int:event_id>', methods=['GET', 'POST'])
def edit_event(event_id):

    if 'user_id' not in session or session.get('role') != 'organizer':
        return redirect(url_for('auth.login'))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        if request.method == 'POST':

            event_name = request.form.get('event_name', '').strip()
            description = request.form.get('description', '').strip()
            category = request.form.get('category', '').strip()
            venue_name = request.form.get('venue_name', '').strip()
            city = request.form.get('city', '').strip()
            start_date = request.form.get('start_date')
            end_date = request.form.get('end_date')
            total_seats = request.form.get('total_seats')
            registration_fee = request.form.get('registration_fee')

            if not all([event_name, category, venue_name, city,
                        start_date, end_date, total_seats, registration_fee]):
                flash('Please fill in all required fields.', 'error')
                return redirect(url_for('events.edit_event', event_id=event_id))

            sql = """
                UPDATE event
                SET event_name = %s,
                    description = %s,
                    category = %s,
                    venue_name = %s,
                    city = %s,
                    start_date = %s,
                    end_date = %s,
                    total_seats = %s,
                    registration_fee = %s
                WHERE event_id = %s
                AND organizer_id = %s
                AND status IN ('draft', 'published')
            """

            cursor.execute(sql, (
                event_name, description, category,
                venue_name, city, start_date, end_date,
                total_seats, registration_fee,
                event_id, session['role_id']
            ))

            connection.commit()

            if cursor.rowcount == 1:
                notify_event_participants(
                    event_id,
                    f"The event {event_name} was updated by the organizer.",
                    'event_update'
                )

            if cursor.rowcount == 1:
                flash('Event updated successfully!', 'success')
            else:
                flash('Event could not be updated.', 'error')

            return redirect(url_for('events.my_events'))

        cursor.execute("""
            SELECT *
            FROM event
            WHERE event_id = %s
            AND organizer_id = %s
            AND status IN ('draft', 'published')
        """, (event_id, session['role_id']))

        event = cursor.fetchone()

        if not event:
            flash('Event not found or cannot be edited.', 'error')
            return redirect(url_for('events.my_events'))

        return render_template('edit_event.html', event=event)

    except Exception as e:
        if connection:
            connection.rollback()
        print("Edit event error:", e)
        flash('Something went wrong while editing the event.', 'error')
        return redirect(url_for('events.my_events'))

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@events.route('/organizer/events/cancel/<int:event_id>', methods=['POST'])
def cancel_event(event_id):

    if 'user_id' not in session or session.get('role') != 'organizer':
        return redirect(url_for('auth.login'))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        sql = """
            UPDATE event
            SET status = 'cancelled'
            WHERE event_id = %s
            AND organizer_id = %s
            AND status IN ('draft', 'published')
        """

        cursor.execute(sql, (event_id, session['role_id']))
        connection.commit()

        if cursor.rowcount == 1:
            notify_event_participants(
                event_id,
                'An event you registered for has been cancelled.',
                'event_cancelled'
            )

        if cursor.rowcount == 1:
            flash('Event cancelled successfully!', 'success')
        else:
            flash('Event could not be cancelled.', 'error')

    except Exception as e:
        if connection:
            connection.rollback()

        print("Cancel event error:", e)
        flash('Something went wrong while cancelling the event.', 'error')

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

    return redirect(url_for('events.my_events'))


@events.route('/organizer/events/delete/<int:event_id>', methods=['POST'])
def delete_event(event_id):

    if 'user_id' not in session or session.get('role') != 'organizer':
        return redirect(url_for('auth.login'))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        sql = """
            DELETE FROM event
            WHERE event_id = %s
            AND organizer_id = %s
            AND status IN ('draft', 'cancelled')
            AND NOT EXISTS (
                SELECT 1
                FROM registration
                WHERE registration.event_id = event.event_id
            )
        """

        cursor.execute(sql, (event_id, session['role_id']))
        connection.commit()

        if cursor.rowcount == 1:
            flash('Draft event deleted successfully!', 'success')
        else:
            flash('Event cannot be deleted. It may not be a draft or may have registrations.', 'error')

    except Exception as e:
        if connection:
            connection.rollback()

        print("Delete event error:", e)
        flash('Something went wrong while deleting the event.', 'error')

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

    return redirect(url_for('events.my_events'))


@events.route('/organizer/events/<int:event_id>/sponsorship', methods=['GET', 'POST'])
def sponsorship_packages(event_id):
    if 'user_id' not in session or session.get('role') != 'organizer':
        return redirect(url_for('auth.login'))

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT event_id, event_name FROM event
            WHERE event_id = %s AND organizer_id = %s
        """, (event_id, session['role_id']))
        event = cursor.fetchone()
        if not event:
            flash('Event not found.', 'error')
            return redirect(url_for('events.my_events'))

        if request.method == 'POST':
            tier = request.form.get('tier', '').strip().title()
            price = request.form.get('price', '').strip()
            benefits = request.form.get('benefits', '').strip()
            slots_available = request.form.get('slots_available', '').strip()
            if tier not in ['Bronze', 'Silver', 'Gold'] or not price or not benefits or not slots_available:
                flash('Please provide a valid tier, price, benefits and slot count.', 'error')
                return redirect(url_for('events.sponsorship_packages', event_id=event_id))
            if int(slots_available) < 1 or float(price) < 0:
                flash('Price cannot be negative and slots must be at least one.', 'error')
                return redirect(url_for('events.sponsorship_packages', event_id=event_id))
            cursor.execute("""
                INSERT INTO sponsorship_package
                (event_id, tier, price, benefits, slots_available)
                VALUES (%s, %s, %s, %s, %s)
            """, (event_id, tier, price, benefits, slots_available))
            connection.commit()
            flash('Sponsorship package added successfully.', 'success')
            return redirect(url_for('events.sponsorship_packages', event_id=event_id))

        cursor.execute("""
            SELECT package_id, tier, price, benefits, slots_available
            FROM sponsorship_package WHERE event_id = %s
            ORDER BY FIELD(tier, 'Gold', 'Silver', 'Bronze')
        """, (event_id,))
        return render_template('sponsorship_packages.html', event=event, packages=cursor.fetchall())
    except ValueError:
        if connection:
            connection.rollback()
        flash('Please enter valid numeric values.', 'error')
        return redirect(url_for('events.sponsorship_packages', event_id=event_id))
    except Exception as e:
        if connection:
            connection.rollback()
        print("Sponsorship package error:", e)
        flash('Could not manage sponsorship packages.', 'error')
        return redirect(url_for('events.my_events'))
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
