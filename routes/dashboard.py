
from flask import Blueprint, render_template, session, redirect, url_for, flash
from database.db import get_db_connection

dashboard = Blueprint('dashboard', __name__)


@dashboard.route('/organizer/dashboard')
def organizer_dashboard():

    if 'user_id' not in session or session.get('role') != 'organizer':
        return redirect(url_for('auth.login'))

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT e.event_id, e.event_name,
                   COUNT(r.registration_id) AS total_registrations,
                   COALESCE(SUM(r.number_of_seats), 0) AS total_seats_booked,
                   COALESCE(SUM(CASE WHEN r.registration_status = 'confirmed'
                       THEN e.registration_fee * r.number_of_seats ELSE 0 END), 0) AS revenue,
                   SUM(CASE WHEN r.registration_status = 'confirmed' THEN 1 ELSE 0 END) AS confirmed_count,
                   SUM(CASE WHEN r.registration_status = 'pending' THEN 1 ELSE 0 END) AS pending_count,
                   SUM(CASE WHEN r.registration_status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled_count,
                   SUM(CASE WHEN r.registration_status = 'rejected' THEN 1 ELSE 0 END) AS rejected_count
            FROM event e
            LEFT JOIN registration r ON r.event_id = e.event_id
            WHERE e.organizer_id = %s
            GROUP BY e.event_id, e.event_name
            ORDER BY total_registrations DESC, e.event_id DESC
        """, (session['role_id'],))
        event_statistics = cursor.fetchall()

        cursor.execute("""
            SELECT COUNT(*) AS total_events,
                   COALESCE(SUM(registration_count), 0) AS total_registrations,
                   COALESCE(SUM(revenue), 0) AS total_revenue
            FROM (
                SELECT e.event_id,
                       COUNT(r.registration_id) AS registration_count,
                       COALESCE(SUM(CASE WHEN r.registration_status = 'confirmed'
                           THEN e.registration_fee * r.number_of_seats ELSE 0 END), 0) AS revenue
                FROM event e
                LEFT JOIN registration r ON r.event_id = e.event_id
                WHERE e.organizer_id = %s
                GROUP BY e.event_id
            ) event_totals
        """, (session['role_id'],))
        totals = cursor.fetchone()

        return render_template('organizer_dashboard.html',
                               totals=totals,
                               event_statistics=event_statistics)
    except Exception as e:
        print("Organizer analytics error:", e)
        flash('Could not load dashboard analytics.', 'error')
        return render_template('organizer_dashboard.html', totals={}, event_statistics=[])
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@dashboard.route('/participant/dashboard')
def participant_dashboard():

    if 'user_id' not in session or session.get('role') != 'participant':
        return redirect(url_for('auth.login'))

    return render_template('participant_dashboard.html')


@dashboard.route('/sponsor/dashboard')
def sponsor_dashboard():

    if 'user_id' not in session or session.get('role') != 'sponsor':
        return redirect(url_for('auth.login'))

    return render_template('sponsor_dashboard.html')
