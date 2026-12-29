
class SpokenRouter:
    
    def db_for_read(self, model, **hints):
        if model._meta.app_label == 'spoken':
            return 'spk'
        return None

    def db_for_write(self, model, **hints):
        if model._meta.app_label == 'spoken':
            return 'spk'
        if model._meta.app_label == 'moodle':
            return 'moodle'
        
        
        return 'default'

    def allow_relation(self, obj1, obj2, **hints):
        return True

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        # The tables of these databases belong to other programs: no migration may touch
        # them, and nothing of this app is created in the own database either.
        if db != 'default' or app_label == 'spoken':
            return False
        return None
