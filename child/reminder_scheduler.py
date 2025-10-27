import threading
from datetime import timedelta
from django.utils import timezone
from django.core.mail import send_mail
from families.models import Reminder

def send_due_reminders():
    """Check all reminders and send if due"""
    now = timezone.now()
    reminders = Reminder.objects.filter(sent_at__isnull=True)

    for reminder in reminders:
        event = reminder.event
        event_time = event.starts_at
        remind_time = event_time - timedelta(minutes=reminder.minutes_before)

        # If it's time to send
        if now >= remind_time:
            subject = f"⏰ Reminder: {event.title} is coming soon!"
            message = (
                f"Hi {reminder.user.full_name or reminder.user.username},\n\n"
                f"This is a reminder that your event '{event.title}' starts at "
                f"{event.starts_at.strftime('%b %d, %Y %I:%M %p')}.\n\n"
                f"Location: {event.location or 'Not specified'}\n"
                f"Description: {event.description or 'No description provided.'}\n\n"
                f"Best,\nFamily Calendar App"
            )

            send_mail(
                subject,
                message,
                None,
                [reminder.user.email],
                fail_silently=True,
            )

            reminder.sent_at = now
            reminder.save()

    # Run again in 60 seconds
    threading.Timer(60, send_due_reminders).start()
