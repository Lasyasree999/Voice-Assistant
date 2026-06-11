from datetime import datetime
class ReminderService:
    def is_due(self, reminder_date, reminder_time):
        if not reminder_time:
            return False
        target = f"{reminder_date or datetime.now().strftime('%Y-%m-%d')} {reminder_time}"
        for fmt in ["%Y-%m-%d %H:%M", "%Y-%m-%d %I:%M %p", "%Y-%m-%d %I %p"]:
            try:
                return datetime.now() >= datetime.strptime(target, fmt)
            except ValueError:
                continue
        return False
reminder_service = ReminderService()
