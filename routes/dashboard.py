
from flask import Blueprint, render_template, session, redirect, url_for

dashboard = Blueprint('dashboard', __name__)


@dashboard.route('/organizer/dashboard')
def organizer_dashboard():

    if 'user_id' not in session or session.get('role') != 'organizer':
        return redirect(url_for('auth.login'))

    return render_template('organizer_dashboard.html')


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
