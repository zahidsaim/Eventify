from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database.db import get_db_connection


sponsors = Blueprint('sponsors', __name__)


@sponsors.route('/events/<int:event_id>/sponsorship')
def event_sponsorship(event_id):
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT event_id, event_name, description, start_date, venue_name, city
            FROM event
            WHERE event_id = %s AND status = 'published'
        """, (event_id,))
        event = cursor.fetchone()
        if not event:
            return "Event not found.", 404

        cursor.execute("""
            SELECT package_id, tier, price, benefits, slots_available
            FROM sponsorship_package
            WHERE event_id = %s
            ORDER BY FIELD(tier, 'Gold', 'Silver', 'Bronze')
        """, (event_id,))
        packages = cursor.fetchall()
        return render_template('event_sponsorship.html', event=event, packages=packages)
    except Exception as e:
        print("Sponsorship page error:", e)
        return "Something went wrong.", 500
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@sponsors.route('/events/<int:event_id>/sponsorship/apply/<int:package_id>', methods=['POST'])
def apply_sponsorship(event_id, package_id):
    if 'user_id' not in session or session.get('role') != 'sponsor':
        flash('Please log in as a sponsor to apply.', 'error')
        return redirect(url_for('auth.login'))

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        connection.start_transaction()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT p.package_id, p.slots_available, e.event_name, e.organizer_id
            FROM sponsorship_package p
            INNER JOIN event e ON e.event_id = p.event_id
            WHERE p.package_id = %s AND p.event_id = %s
              AND e.status = 'published'
            FOR UPDATE
        """, (package_id, event_id))
        package = cursor.fetchone()

        if not package or package['slots_available'] <= 0:
            connection.rollback()
            flash('This sponsorship package is sold out or unavailable.', 'error')
            return redirect(url_for('sponsors.event_sponsorship', event_id=event_id))

        cursor.execute("""
            SELECT sponsorship_id FROM sponsorship
            WHERE package_id = %s AND sponsor_id = %s AND status = 'Pending'
        """, (package_id, session['role_id']))
        if cursor.fetchone():
            connection.rollback()
            flash('You already have a pending application for this package.', 'error')
            return redirect(url_for('sponsors.event_sponsorship', event_id=event_id))

        cursor.execute("""
            INSERT INTO sponsorship (package_id, sponsor_id, status)
            VALUES (%s, %s, 'Pending')
        """, (package_id, session['role_id']))
        cursor.execute("""
            INSERT INTO notification (user_id, message, notification_type)
            SELECT o.user_id, %s, 'sponsorship'
            FROM organizer o WHERE o.organizer_id = %s
        """, (f"New sponsorship application for {package['event_name']}.", package['organizer_id']))
        connection.commit()
        flash('Sponsorship application submitted.', 'success')
    except Exception as e:
        if connection:
            connection.rollback()
        print("Sponsorship application error:", e)
        flash('Could not submit sponsorship application.', 'error')
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
    return redirect(url_for('sponsors.event_sponsorship', event_id=event_id))


@sponsors.route('/organizer/sponsorship-applications')
def sponsorship_applications():
    if 'user_id' not in session or session.get('role') != 'organizer':
        return redirect(url_for('auth.login'))

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT s.sponsorship_id, s.status, s.applied_at,
                   p.tier, p.price, e.event_name, sp.company_name
            FROM sponsorship s
            INNER JOIN sponsorship_package p ON p.package_id = s.package_id
            INNER JOIN event e ON e.event_id = p.event_id
            INNER JOIN sponsor sp ON sp.sponsor_id = s.sponsor_id
            WHERE e.organizer_id = %s
            ORDER BY s.applied_at DESC
        """, (session['role_id'],))
        return render_template('sponsorship_applications.html', applications=cursor.fetchall())
    except Exception as e:
        print("Sponsorship applications error:", e)
        flash('Could not load sponsorship applications.', 'error')
        return redirect(url_for('dashboard.organizer_dashboard'))
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@sponsors.route('/organizer/sponsorship-applications/<int:sponsorship_id>/<action>', methods=['POST'])
def review_sponsorship(sponsorship_id, action):
    if 'user_id' not in session or session.get('role') != 'organizer':
        return redirect(url_for('auth.login'))
    if action not in ['approve', 'reject']:
        return redirect(url_for('sponsors.sponsorship_applications'))

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        connection.start_transaction()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT s.status, p.package_id, p.slots_available, sp.user_id
            FROM sponsorship s
            INNER JOIN sponsorship_package p ON p.package_id = s.package_id
            INNER JOIN event e ON e.event_id = p.event_id
            INNER JOIN sponsor sp ON sp.sponsor_id = s.sponsor_id
            WHERE s.sponsorship_id = %s AND e.organizer_id = %s
            FOR UPDATE
        """, (sponsorship_id, session['role_id']))
        application = cursor.fetchone()

        if not application or application['status'] != 'Pending':
            connection.rollback()
            flash('Only pending applications can be reviewed.', 'error')
            return redirect(url_for('sponsors.sponsorship_applications'))
        if action == 'approve' and application['slots_available'] <= 0:
            connection.rollback()
            flash('This package is sold out.', 'error')
            return redirect(url_for('sponsors.sponsorship_applications'))

        new_status = 'Approved' if action == 'approve' else 'Rejected'
        cursor.execute("""
            UPDATE sponsorship SET status = %s, reviewed_at = CURRENT_TIMESTAMP
            WHERE sponsorship_id = %s
        """, (new_status, sponsorship_id))
        if action == 'approve':
            cursor.execute("""
                UPDATE sponsorship_package SET slots_available = slots_available - 1
                WHERE package_id = %s AND slots_available > 0
            """, (application['package_id'],))
        cursor.execute("""
            INSERT INTO notification (user_id, message, notification_type)
            VALUES (%s, %s, 'sponsorship')
        """, (application['user_id'], f"Your sponsorship application was {new_status.lower()}.",))
        connection.commit()
        flash(f'Sponsorship application {new_status.lower()}.', 'success')
    except Exception as e:
        if connection:
            connection.rollback()
        print("Review sponsorship error:", e)
        flash('Could not review sponsorship application.', 'error')
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
    return redirect(url_for('sponsors.sponsorship_applications'))
