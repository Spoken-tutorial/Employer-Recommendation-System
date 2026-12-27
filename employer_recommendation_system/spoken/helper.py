from django.contrib.auth.models import User
from spoken.models import SpokenUser, SpokenStudent, TestAttendance, Profile, SpokenUserGroup,Participant
from moodle.models import MdlUser
import hashlib
import logging
from django.contrib.auth.hashers import make_password

logger = logging.getLogger(__name__)

def is_jrs_user(email):
    users = list(User.objects.filter(email=email).order_by('id'))
    for user in users: # normally there is only one
        if user.username.lower() == email.lower():
            return user
    return users[0] if users else None

def spk_user_of(jrs_user):
    """Account on the main site for a user of the job site, or None."""
    users = list(SpokenUser.objects.filter(email=jrs_user.email))
    if len(users) > 1: # several accounts with this address: only the one of the student record
        student = getattr(jrs_user, 'student', None)
        users = [u for u in users if student and u.id == student.spk_usr_id]
    return users[0] if users else None

def pwd_exists(email):
    return User.objects.filter(email=email)[0].password

def auth_jrs(email):
    pass

def is_spk_user(email):
    result = SpokenUser.objects.filter(email=email)
    if not result:
        return None
    if len(result) > 1:
        logger.warning("several accounts on the main site with the same address: ids %s", [u.id for u in result])
    else:
        return result[0]

def is_spk_student_role(sp_user):
    b = 'Student' in [role.group.name for role in sp_user.spokenusergroup_set.all()]
    return b

def is_spk_student_record(sp_user):
    return SpokenStudent.objects.filter(user_id=sp_user.id).first()

def is_ILW(sp_user):
    return Participant.objects.filter(user_id=sp_user.id)

def is_hr_manager(sp_user):
    return SpokenUserGroup.objects.filter(group__name='HR-Manager', user=sp_user)

def encript_mdl_password(password):
    password = hashlib.md5((password + 'VuilyKd*PmV?D~lO19jL(Hy4V/7T^G>p').encode('utf-8')).hexdigest()
    return password

def is_mdl_user(email,password):
    if MdlUser.objects.filter(email=email).first():
        mdl_pwd = encript_mdl_password(password)
        mdluser = MdlUser.objects.filter(email=email, password=mdl_pwd).last()
        return mdluser
    return None

    
