from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database.db import get_db_connection


feedback = Blueprint('feedback', __name__)


@feedback.route('/events/<int:event_id>/feedback', methods=['GET', 'POST'])
def submit_feedback(event_id):
    if 'user_id' not in session or session.get('role') != 'participant':
        flash('Please log in as a participant to submit feedback.', 'error')
        return redirect(url_for('auth.login'))

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT e.event_id, e.event_name, e.status
            FROM event e INNER JOIN registration r ON r.event_id = e.event_id
            WHERE e.event_id = %s AND r.participant_id = %s
              AND r.registration_status = 'confirmed'
        """, (event_id, session['role_id']))
        event = cursor.fetchone()
        if not event or event['status'].lower() != 'completed':
            flash('Feedback is available only to confirmed participants after completion.', 'error')
            return redirect(url_for('registrations.my_bookings'))

        cursor.execute("""
            SELECT feedback_id FROM feedback
            WHERE event_id = %s AND participant_id = %s
        """, (event_id, session['role_id']))
        if cursor.fetchone():
            flash('You have already submitted feedback for this event.', 'error')
            return redirect(url_for('registrations.my_bookings'))

        if request.method == 'POST':
            rating = request.form.get('rating', '').strip()
            comment = request.form.get('comment', '').strip()
            if rating not in ['1', '2', '3', '4', '5']:
                flash('Please select a rating from 1 to 5.', 'error')
                return redirect(url_for('feedback.submit_feedback', event_id=event_id))
            cursor.execute("""
                INSERT INTO feedback (event_id, participant_id, rating, comment)
                VALUES (%s, %s, %s, %s)
            """, (event_id, session['role_id'], rating, comment or None))
            connection.commit()
            flash('Thank you for your feedback!', 'success')
            return redirect(url_for('registrations.my_bookings'))
        return render_template('feedback_form.html', event=event)
    except Exception as e:
        if connection:
            connection.rollback()
        print("Feedback error:", e)
        flash('Could not process feedback.', 'error')
        return redirect(url_for('registrations.my_bookings'))
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@feedback.route('/organizer/events/<int:event_id>/feedback')
def event_feedback(event_id):
    if 'user_id' not in session or session.get('role') != 'organizer':
        return redirect(url_for('auth.login'))
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT event_id, event_name, status FROM event
            WHERE event_id = %s AND organizer_id = %s
        """, (event_id, session['role_id']))
        event = cursor.fetchone()
        if not event:
            flash('Event not found.', 'error')
            return redirect(url_for('events.my_events'))
        cursor.execute("""
            SELECT f.rating, f.comment, f.created_at, u.name AS participant_name
            FROM feedback f
            INNER JOIN participant p ON p.participant_id = f.participant_id
            INNER JOIN users u ON u.user_id = p.user_id
            WHERE f.event_id = %s ORDER BY f.created_at DESC
        """, (event_id,))
        feedback_list = cursor.fetchall()
        cursor.execute("""
            SELECT COALESCE(AVG(rating), 0) AS average_rating, COUNT(*) AS total_feedback
            FROM feedback WHERE event_id = %s
        """, (event_id,))
        summary = cursor.fetchone()
        return render_template('event_feedback.html', event=event, feedback_list=feedback_list, summary=summary)
    except Exception as e:
        print("Event feedback error:", e)
        flash('Could not load feedback.', 'error')
        return redirect(url_for('events.my_events'))
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
