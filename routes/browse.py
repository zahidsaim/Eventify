
from flask import Blueprint, render_template, request
from database.db import get_db_connection

browse = Blueprint('browse', __name__)


@browse.route('/events')
def browse_events():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        search = request.args.get('search', '').strip()
        category = request.args.get('category', '').strip()
        city = request.args.get('city', '').strip()
        date_from = request.args.get('date_from', '').strip()
        date_to = request.args.get('date_to', '').strip()

        sql = """
            SELECT *
            FROM event
            WHERE status = 'published'
        """

        values = []

        if search:
            sql += " AND event_name LIKE %s"
            values.append('%' + search + '%')

        if category:
            sql += " AND category = %s"
            values.append(category)

        if city:
            sql += " AND city LIKE %s"
            values.append('%' + city + '%')

        if date_from:
            sql += " AND DATE(start_date) >= %s"
            values.append(date_from)

        if date_to:
            sql += " AND DATE(start_date) <= %s"
            values.append(date_to)

        sql += " ORDER BY start_date ASC"

        cursor.execute(sql, tuple(values))
        event_list = cursor.fetchall()

        return render_template(
            'browse_events.html',
            events=event_list,
            search=search,
            category=category,
            city=city,
            date_from=date_from,
            date_to=date_to
        )

    except Exception as e:
        print("Browse events error:", e)
        return "Something went wrong while loading events.", 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()
