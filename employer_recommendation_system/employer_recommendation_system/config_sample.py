# Copy to config.py (not part of the repository) and fill in. Keep config.py unreadable for
# others: chown root:jrsweb config.py; chmod 640 config.py

SECRET_KEY = ''

# own database
DB = 'ersdb'
DB_USER = ''
DB_PASS = ''
# database of the main site
SPOKEN_DB = ''
SPOKEN_DB_USER = ''
SPOKEN_DB_PASS = ''
SPOKEN_DB_HOST = '127.0.0.1'
# database of the Moodle site with the online tests
MDB = ''
MDB_USER = ''
MDB_PASS = ''
MDB_HOST = ''

# pages of the main site that managers use
GRADE_FILTER = 'https://spoken-tutorial.org/software-training/student-grade-filter/'
MASS_MAIL = 'https://spoken-tutorial.org/cron/upload_task/'
MASS_MAIL_PAGE = 'https://spoken-tutorial.org/cron/mail_list_create/'
BASE_URL = 'https://jrs.spoken-tutorial.org'

# folders inside MEDIA_ROOT
GALLERY_IMAGES = 'gallery/'
GALLERY_TESTIMONIAL = 'testimonial/'

# mail addresses: sender of the shortlist mails, contact form, sender of all other mails
ADMINISTRATOR_EMAIL = ''
CONTACT_MAIL = ''
NO_REPLY_SPOKEN_MAIL = ''
# who gets the tracebacks of errors, and their sender
ADMINS = []
SERVER_EMAIL = ''

PASS_GRADE = 60

# folders outside of the code
# STATIC_ROOT = '/websites_dir/django_ers/static52'
# MEDIA_ROOT = '/websites_dir/django_ers/.../media'
# DATA_DIR = '/websites_dir/django_ers/data'

# development only
# DEBUG = True
# ALLOWED_HOSTS = ['localhost']
# COOKIES_SECURE = False
# SITE_URL = 'http://localhost:8000/'
