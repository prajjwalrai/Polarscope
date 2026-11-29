from django.apps import AppConfig

class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.core'
    label = 'core'
    verbose_name = 'Core'

    def ready(self):
        # Ensure MongoDB indexes on startup
        try:
            from database.indexes import ensure_indexes
            ensure_indexes()
        except Exception:
            pass  # Don't crash if MongoDB is temporarily unavailable
