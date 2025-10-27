from django.apps import AppConfig



class ChildConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'child'


class FamiliesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "families"

    def ready(self):
        from reminder_scheduler import send_due_reminders
        import threading

        # Run the reminder scheduler in background thread
        threading.Thread(target=send_due_reminders, daemon=True).start()
