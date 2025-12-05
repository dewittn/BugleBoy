"""Flask-Admin setup for schedule management."""

from flask import redirect, url_for, request, flash, current_app
from flask_admin import Admin, AdminIndexView, BaseView, expose
from flask_basicauth import BasicAuth
from wtforms import Form, StringField, SelectField, validators

from .models import ScheduleManager, ScheduleEntry

basic_auth = BasicAuth()


class ScheduleEntryForm(Form):
    """Form for adding/editing schedule entries."""
    name = StringField('Name', [validators.DataRequired(), validators.Length(min=1, max=100)])
    time = StringField('Time', [validators.DataRequired(), validators.Regexp(
        r'^\d{1,2}:\d{2}\s*(AM|PM|am|pm)$',
        message='Time must be in format HH:MM AM/PM'
    )])
    file = SelectField('Sound File', [validators.DataRequired()])


class ProtectedBaseView(BaseView):
    """Base view with basic auth protection."""

    def is_accessible(self):
        return basic_auth.authenticate()

    def inaccessible_callback(self, name, **kwargs):
        return basic_auth.challenge()


class ProtectedAdminIndexView(AdminIndexView):
    """Admin index with basic auth protection."""

    @expose('/')
    def index(self):
        if not basic_auth.authenticate():
            return basic_auth.challenge()

        from .services.scheduler import bugle_scheduler
        schedule_files = bugle_scheduler.get_schedule_files()

        return self.render('admin/index.html', schedule_files=schedule_files)


class ScheduleView(ProtectedBaseView):
    """View for managing schedules."""

    @expose('/')
    def index(self):
        """List all schedule files."""
        manager = ScheduleManager(current_app.config['SCHEDULE_DIR'])
        files = manager.get_schedule_files()
        return self.render('admin/schedules.html', files=files)

    @expose('/view/<filename>')
    def view(self, filename):
        """View a specific schedule."""
        manager = ScheduleManager(current_app.config['SCHEDULE_DIR'])
        entries = manager.load_schedule(filename)

        from .services.audio import audio_player
        sounds = audio_player.get_sounds()

        return self.render('admin/schedule_view.html',
                           filename=filename,
                           entries=entries,
                           sounds=sounds)

    @expose('/add/<filename>', methods=['GET', 'POST'])
    def add_entry(self, filename):
        """Add a new entry to a schedule."""
        from .services.audio import audio_player
        sounds = audio_player.get_sounds()

        form = ScheduleEntryForm(request.form)
        form.file.choices = [(s, s) for s in sounds]

        if request.method == 'POST' and form.validate():
            manager = ScheduleManager(current_app.config['SCHEDULE_DIR'])
            entry = ScheduleEntry(
                name=form.name.data,
                time=form.time.data.upper(),
                file=form.file.data
            )
            manager.add_entry(filename, entry)

            # Reload schedule in scheduler
            from .services.scheduler import bugle_scheduler
            bugle_scheduler.load_schedule(filename)

            flash(f'Entry added: {entry.name} at {entry.time}', 'success')
            return redirect(url_for('.view', filename=filename))

        return self.render('admin/schedule_form.html',
                           form=form,
                           filename=filename,
                           action='Add')

    @expose('/edit/<filename>/<int:index>', methods=['GET', 'POST'])
    def edit_entry(self, filename, index):
        """Edit an existing entry."""
        manager = ScheduleManager(current_app.config['SCHEDULE_DIR'])
        entries = manager.load_schedule(filename)

        if index < 0 or index >= len(entries):
            flash('Entry not found', 'error')
            return redirect(url_for('.view', filename=filename))

        from .services.audio import audio_player
        sounds = audio_player.get_sounds()

        entry = entries[index]

        if request.method == 'POST':
            form = ScheduleEntryForm(request.form)
            form.file.choices = [(s, s) for s in sounds]

            if form.validate():
                updated_entry = ScheduleEntry(
                    name=form.name.data,
                    time=form.time.data.upper(),
                    file=form.file.data
                )
                manager.update_entry(filename, index, updated_entry)

                # Reload schedule in scheduler
                from .services.scheduler import bugle_scheduler
                bugle_scheduler.load_schedule(filename)

                flash(f'Entry updated: {updated_entry.name}', 'success')
                return redirect(url_for('.view', filename=filename))
        else:
            form = ScheduleEntryForm(data={
                'name': entry.name,
                'time': entry.time,
                'file': entry.file
            })
            form.file.choices = [(s, s) for s in sounds]

        return self.render('admin/schedule_form.html',
                           form=form,
                           filename=filename,
                           action='Edit',
                           index=index)

    @expose('/delete/<filename>/<int:index>', methods=['POST'])
    def delete_entry(self, filename, index):
        """Delete an entry."""
        manager = ScheduleManager(current_app.config['SCHEDULE_DIR'])
        entries = manager.load_schedule(filename)

        if 0 <= index < len(entries):
            entry = entries[index]
            manager.delete_entry(filename, index)

            # Reload schedule in scheduler
            from .services.scheduler import bugle_scheduler
            bugle_scheduler.load_schedule(filename)

            flash(f'Entry deleted: {entry.name}', 'success')
        else:
            flash('Entry not found', 'error')

        return redirect(url_for('.view', filename=filename))

    @expose('/activate/<filename>', methods=['POST'])
    def activate(self, filename):
        """Set a schedule as the active schedule."""
        from .services.scheduler import bugle_scheduler
        bugle_scheduler.load_schedule(filename)
        flash(f'Active schedule changed to: {filename}', 'success')
        return redirect(url_for('.index'))

    @expose('/create', methods=['GET', 'POST'])
    def create_schedule(self):
        """Create a new schedule file."""
        if request.method == 'POST':
            filename = request.form.get('filename', '').strip()
            if filename:
                if not filename.endswith('.json'):
                    filename += '.json'

                manager = ScheduleManager(current_app.config['SCHEDULE_DIR'])
                manager.create_schedule(filename)
                flash(f'Schedule created: {filename}', 'success')
                return redirect(url_for('.view', filename=filename))
            else:
                flash('Please enter a filename', 'error')

        return self.render('admin/schedule_create.html')


def setup_admin(app):
    """Setup Flask-Admin interface."""
    basic_auth.init_app(app)

    admin = Admin(
        app,
        name='BugleBoy Admin',
        template_mode='bootstrap3',
        index_view=ProtectedAdminIndexView(
            name='Home',
            url='/admin'
        )
    )

    # Add schedule management view
    admin.add_view(ScheduleView(name='Schedules', endpoint='schedules'))

    return admin
