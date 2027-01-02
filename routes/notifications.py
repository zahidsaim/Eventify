from flask import Blueprint, render_template, redirect, url_for, flash, session
from database.db import get_db_connection


notifications = Blueprint('notifications', __name__)


def create_notification(user_id, message, notification_type='general'):
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO notification (user_id, message, notification_type, is_read)
            VALUES (%s, %s, %s, FALSE)
        """, (user_id, message, notification_type))
        connection.commit()
    except Exception as e:
        print("Notification error:", e)
        if connection:
            connection.rollback()
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


def notify_event_participants(event_id, message, notification_type='event'):
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO notification (user_id, message, notification_type, is_read)
            SELECT p.user_id, %s, %s, FALSE
            FROM registration r
            INNER JOIN participant p ON p.participant_id = r.participant_id
            WHERE r.event_id = %s
              AND r.registration_status IN ('pending', 'confirmed')
        """, (message, notification_type, event_id))
        connection.commit()
    except Exception as e:
        print("Participant notification error:", e)
        if connection:
            connection.rollback()
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


def notify_completed_event_participants(event_id, event_name):
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        message = f"Event completed: please rate and review {event_name}."
        cursor.execute("""
            INSERT INTO notification (user_id, message, notification_type, is_read)
            SELECT p.user_id, %s, 'feedback', FALSE
            FROM registration r
            INNER JOIN participant p ON p.participant_id = r.participant_id
            WHERE r.event_id = %s AND r.registration_status = 'confirmed'
              AND NOT EXISTS (
                  SELECT 1 FROM notification n
                  WHERE n.user_id = p.user_id AND n.message = %s
              )
        """, (message, event_id, message))
        connection.commit()
    except Exception as e:
        print("Feedback notification error:", e)
        if connection:
            connection.rollback()
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@notifications.route('/notifications')
def notification_list():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT notification_id, message, notification_type, is_read, created_at
            FROM notification WHERE user_id = %s ORDER BY created_at DESC
        """, (session['user_id'],))
        return render_template('notifications.html', notifications=cursor.fetchall())
    except Exception as e:
        print("Notification list error:", e)
        flash('Could not load notifications.', 'error')
        return redirect(url_for('home'))
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@notifications.route('/notifications/<int:notification_id>/read', methods=['POST'])
def mark_notification_read(notification_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE notification SET is_read = TRUE
            WHERE notification_id = %s AND user_id = %s
        """, (notification_id, session['user_id']))
        connection.commit()
    except Exception as e:
        if connection:
            connection.rollback()
        print("Mark notification read error:", e)
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
    return redirect(url_for('notifications.notification_list'))
