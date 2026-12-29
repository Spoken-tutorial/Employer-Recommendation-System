"""
Django settings for employer_recommendation_system project (Django 5.2 LTS, Python 3.14).

Names, passwords and paths of the server are in config.py, which is not part of the
repository: copy config_sample.py and fill it in.

https://docs.djangoproject.com/en/5.2/topics/settings/
https://docs.djangoproject.com/en/5.2/ref/settings/
"""
import os
from pathlib import Path

from .config import *
from . import config
from django.contrib.messages import constants as messages
# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = SECRET_KEY

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = getattr(config, 'DEBUG', False)

ALLOWED_HOSTS = getattr(config, 'ALLOWED_HOSTS', ['jrs.spoken-tutorial.org', 'localhost', '127.0.0.1'])
CSRF_TRUSTED_ORIGINS = getattr(config, 'CSRF_TRUSTED_ORIGINS', ['https://jrs.spoken-tutorial.org'])

# The site is only served over https, so are its cookies.
SESSION_COOKIE_SECURE = getattr(config, 'COOKIES_SECURE', True)
CSRF_COOKIE_SECURE = getattr(config, 'COOKIES_SECURE', True)
# Django 4 sends this header by default, the site never did (the same as on the main site)
SECURE_CROSS_ORIGIN_OPENER_POLICY = None


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django_filters',
    'emp',
    'accounts',
    'crispy_forms',
    'crispy_bootstrap4',
    'moodle',
    'spoken',
    'ckeditor',
    'events',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'employer_recommendation_system.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'emp.context_processors.student_context_processor'
            ],
        },
    },
]

WSGI_APPLICATION = 'employer_recommendation_system.wsgi.application'


# Database
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases

# default: own tables (ersdb)
# spk:     database of the main site (spoken-tutorial.org), its tables are not managed here
# moodle:  database of the Moodle site for the online tests, not managed here either
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': DB,
        'USER': DB_USER,
        'PASSWORD': DB_PASS,
        'HOST': getattr(config, 'DB_HOST', '127.0.0.1'),
        'PORT': getattr(config, 'DB_PORT', ''),
        'OPTIONS': {
            'charset': 'utf8mb4',
            'init_command': "SET NAMES utf8mb4 COLLATE utf8mb4_unicode_ci;",
        },
    },

    'spk': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': SPOKEN_DB,
        'USER': SPOKEN_DB_USER,
        'PASSWORD': SPOKEN_DB_PASS,
        'HOST': SPOKEN_DB_HOST,
        'PORT': getattr(config, 'SPOKEN_DB_PORT', ''),
        'OPTIONS': {'charset': 'utf8mb4'},
    },

    'moodle': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': MDB,
        'USER': MDB_USER,
        'PASSWORD': MDB_PASS,
        'HOST': MDB_HOST,
        'PORT': getattr(config, 'MDB_PORT', ''),
        # this one is on another server: do not wait for minutes when it is away
        'OPTIONS': {'charset': 'utf8mb4', 'connect_timeout': 5},
    },
}

# The tables were made with these types of keys
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# Password validation
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/5.2/topics/i18n/

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.2/howto/static-files/

# "v52" is only part of the address (nginx: location /static/v52/): browsers keep static files for
# months, and with a new address they never mix old and new files. Change it (here and in nginx)
# after an update of Django, the editor or own scripts and styles.
STATIC_URL = '/static/v52/'
# own files (part of the repository); "manage.py collectstatic" puts them together with those
# of Django and the editor into STATIC_ROOT, the folder that the web server hands out
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = getattr(config, 'STATIC_ROOT', BASE_DIR / 'staticfiles')
# uploaded files
MEDIA_ROOT = str(getattr(config, 'MEDIA_ROOT', BASE_DIR / 'media'))
MEDIA_URL = '/media/'
# logs of sent mails: contain addresses, so never below STATIC_ROOT or MEDIA_ROOT
DATA_DIR = str(getattr(config, 'DATA_DIR', BASE_DIR / 'data'))
STUDENT_PROFILE_PIC='profile'
#Define ROLE Constants
ROLE_NAME = {
    'MANAGER':'MANAGER','STUDENT':'MANAGER','EMPLOYER_ROLE':'employer'
}
ROLE_ID = { 'MANAGER': 1,'STUDENT':2,'EMPLOYER':3}
ROLES = {'MANAGER':(1,'MANAGER'),'STUDENT':(2,'STUDENT'),'EMPLOYER':(3,'EMPLOYER')}
CRISPY_ALLOWED_TEMPLATE_PACKS = 'bootstrap4'
CRISPY_TEMPLATE_PACK = 'bootstrap4'
MESSAGE_TAGS = {
    messages.DEBUG: 'alert-info',
    messages.INFO: 'alert-info',
    messages.SUCCESS: 'alert-success',
    messages.WARNING: 'alert-warning',
    messages.ERROR: 'alert-danger',
    # messages.DANGER: 'alert-danger',
    #messages.ERROR: 'danger',
}

DATABASE_ROUTERS = [
    'spoken.router.SpokenRouter',
    'moodle.router.MdlRouter'
]

AUTHENTICATION_BACKENDS = (
    'spoken.backends.SpokenStudentBackend',
    'django.contrib.auth.backends.ModelBackend'
)

# New passwords of accounts that exist only here are stored with PBKDF2. Passwords of the main
# site are written as before (see spoken/hashers.py) and read in all formats the main site has.
PASSWORD_HASHERS = (
    'django.contrib.auth.hashers.PBKDF2PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher',
    'django.contrib.auth.hashers.BCryptSHA256PasswordHasher',
    'django.contrib.auth.hashers.BCryptPasswordHasher',
    'spoken.hashers.UnsaltedMD5PasswordHasher',
    'django.contrib.auth.hashers.MD5PasswordHasher',
)

MASS_MAIL=MASS_MAIL
GRADE_FILTER=GRADE_FILTER
MASS_MAIL_PAGE=MASS_MAIL_PAGE

X_FRAME_OPTIONS = 'SAMEORIGIN'

# exportpdf sends the text to a service outside; nobody uses it here
CKEDITOR_CONFIGS = {'default': {'removePlugins': 'exportpdf'}}
# second shortlist email setting
# The table ShortlistEmailStatus stores "emp/email_logs/<file>"; the files are in DATA_DIR.
LOG_LOCATION = os.path.join('emp', 'email_logs')
EMAIL_LOG_FILE = os.path.join(DATA_DIR, 'email_logs')

ADMINISTRATOR_EMAIL = ADMINISTRATOR_EMAIL
BASE_URL = BASE_URL 
GALLERY_IMAGES=GALLERY_IMAGES
GALLERY_TESTIMONIAL = GALLERY_TESTIMONIAL
CONTACT_MAIL = CONTACT_MAIL

PASS_GRADE=PASS_GRADE
DATA_UPLOAD_MAX_MEMORY_SIZE = 5242880
FILE_UPLOAD_MAX_MEMORY_SIZE = 5242880 #5 MB

PROFILE_EMAIL_LOG_FILE = os.path.join(DATA_DIR, 'profile_email_logs')
SITE_URL = getattr(config, 'SITE_URL', 'https://jrs.spoken-tutorial.org/')
LOGIN_URL = SITE_URL + 'login/'
NO_REPLY_SPOKEN_MAIL = NO_REPLY_SPOKEN_MAIL
DEFAULT_FROM_EMAIL = NO_REPLY_SPOKEN_MAIL

# Known and harmless: options without effect in old model fields (fields.W122, fields.W340);
# the strict mode is set in the database server itself (mysql.W002);
# CKEditor 4 has no free successor, only managers can use it (ckeditor.W001)
SILENCED_SYSTEM_CHECKS = ['fields.W122', 'fields.W340', 'mysql.W002', 'ckeditor.W001']

# Errors with their traceback go to the log of the service and by mail to ADMINS.
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'filters': {
        'require_debug_false': {'()': 'django.utils.log.RequireDebugFalse'},
    },
    'formatters': {
        'line': {'format': '{levelname} {name}: {message}', 'style': '{'}, # the journal adds the time
    },
    'handlers': {
        'null': {'class': 'logging.NullHandler'},
        'console': {'class': 'logging.StreamHandler', 'formatter': 'line'},
        'mail_admins': {
            'class': 'django.utils.log.AdminEmailHandler', 'level': 'ERROR',
            'filters': ['require_debug_false'],
        },
    },
    'root': {'handlers': ['console'], 'level': 'WARNING'},
    'loggers': {
        'django': {'handlers': ['console', 'mail_admins'], 'level': 'INFO', 'propagate': False},
        # one line for each 4xx answer is already in the log of the web server
        'django.request': {'handlers': ['console', 'mail_admins'], 'level': 'ERROR', 'propagate': False},
        'django.security.DisallowedHost': {'handlers': ['null'], 'propagate': False},
    },
}
