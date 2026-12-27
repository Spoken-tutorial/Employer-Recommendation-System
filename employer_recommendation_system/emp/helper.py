from spoken.models import EventTestStatus, Participant, SpokenUser, TestAttendance, Test
from .models import JobShortlist, Job,STATUS
from spoken.models import FossMdlCourses, SpokenCity, SpokenState, InstituteType,FossCategory
import datetime
from functools import wraps
from spoken.helper import is_spk_student_role, is_ILW
from django.conf import settings
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.utils import timezone
from moodle.models import MdlUser, MdlQuizGrades, MdlQuiz


RATING = {
    'ONLY_VISIBLE_TO_ADMIN_HR':0,
    'DISPLAY_ON_HOMEPAGE':1,
    'VISIBLE_TO_ALL_USERS':2
}
JOB_RATING=[(RATING['VISIBLE_TO_ALL_USERS'],'Visible to all users'),(RATING['ONLY_VISIBLE_TO_ADMIN_HR'],'Only visible to Admin/HR'),(RATING['DISPLAY_ON_HOMEPAGE'],'Display on homepage')]
JOB_STATUS=[(1,'Active'),(0,'Inactive')]
COMPANY_RATING = [(RATING['VISIBLE_TO_ALL_USERS'],'Visible to all users'),(RATING['ONLY_VISIBLE_TO_ADMIN_HR'],'Only visible to Admin/HR'),(RATING['DISPLAY_ON_HOMEPAGE'],'Display on homepage')]

CURRENT_EDUCATION = 1
PAST_EDUCATION = 2
JOB_APP_STATUS = {'RECEIVED_APP':0,'FIRST_SHORTLIST':1,'REJECTED':2}
DEFAULT_JOB_TYPE=1
SECOND_SHORTLIST_EMAIL = 2
MANDATORY_FOSS = 1
OPTIONAL_FOSS = 2
DISPLAY_ON_HOMEPAGE = 1
ACTIVE = 1

APPLIED = 0 # student has applied but not yet shortlisted by HR Manager
APPLIED_SHORTLISTED = 1 # student has applied & shortlisted by HR Manager

def get_ids(values):
    """All numbers in values like 5, '5', '12,13', '' or None (fields of Job)."""
    ids = set()
    for value in values:
        for part in str(value).split(','):
            if part.strip().isdecimal():
                ids.add(int(part))
    return ids

def is_student(user): # check for any student role
    return list(set(['STUDENT','STUDENT_ILW']).intersection([x.name for x in user.groups.all()]))

def is_manager(user):
    return settings.ROLES['MANAGER'][1] in [x.name for x in user.groups.all()]

def has_spk_student_role(student):
    return 'STUDENT' in [x.name for x in student.user.groups.all()]

def has_ilw_role(student):
    return 'STUDENT_ILW' in [x.name for x in student.user.groups.all()]

def has_fossee_role(student):
    return 'STUDENT_FOSSEE' in [x.name for x in student.user.groups.all()]

def check_student(view_func):
    @wraps(view_func)
    def inner(request,pk, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        student = getattr(request.user,'student',None)
        if not student or str(student.id)!=str(pk):
            raise PermissionDenied()
        return view_func(request,pk, *args, **kwargs)
    return inner

def check_student_job(view_func):
    @wraps(view_func)
    def inner(request,pk,job, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        student = getattr(request.user,'student',None)
        if not student or str(student.id)!=str(pk):
            raise PermissionDenied()
        if not job in [x.id for x in get_recommended_jobs(student)]:
            raise PermissionDenied()
        return view_func(request,pk,job, *args, **kwargs)
    return inner

def check_user(view_func):
    @wraps(view_func)
    def inner(request,pk, *args, **kwargs):
        if str(request.user.id)!=str(pk):
            raise PermissionDenied()
        return view_func(request,pk, *args, **kwargs)
    return inner

def access_profile(view_func):
    @wraps(view_func)
    def inner(request,id,job, *args, **kwargs):
        if is_manager(request.user):
            return view_func(request,id,job, *args, **kwargs)
        if is_student(request.user):
            rec_jobs = get_recommended_jobs(request.user.student)
            try:
                job_obj = Job.objects.get(id=job)
                if job_obj in rec_jobs and request.user.student.id==int(id):
                    return view_func(request,id,job, *args, **kwargs)
            except:
                raise PermissionDenied()
        raise PermissionDenied()
    return inner

#called
def get_applied_joblist(rec_student): #Jobs where student has applied
    return JobShortlist.objects.filter(student=rec_student,status__in=[APPLIED,APPLIED_SHORTLISTED])

def has_student_role(student):
    student_roles = list(set(['STUDENT','STUDENT_ILW','STUDENT_FOSSEE']).intersection([x.name for x in student.user.groups.all()]))
    return student_roles
#called
def get_applied_jobs(rec_student):
    js = JobShortlist.objects.filter(student=rec_student)
    return [x.job for x in js]

def get_eligible_jobs(spk_user_id):  #Jobs for which the student has not yet applied
    all_jobs = Job.objects.all().filter(rating=RATING['DISPLAY_ON_HOMEPAGE'],status=STATUS['ACTIVE'])
    if not all_jobs:
        all_jobs = Job.objects.all().filter(status=STATUS['ACTIVE'])
    applied_jobs = [x.job for x in get_applied_joblist(spk_user_id)]
    return list(set(all_jobs)-set(applied_jobs))

def merge_scores(d1,d2):
    for key in d2.keys():
        if key not in d1:
            d1[key] = d2[key]
        else:
            if d2[key] > d1[key]:
                d1[key] = d2[key]


def unique_foss_scores(scores):
    unique_foss = {}
    unique_scores = []

    for item in scores:
        if item['foss'] in list(unique_foss.keys()):
            if item['grade'] > unique_foss[item['foss']]:
                unique_foss[item['foss']] = item['grade']
                unique_scores.append(item)
        else:
            unique_foss[item['foss']] = item['grade']
            unique_scores.append(item)
    
    return unique_scores
    

def fetch_ta_scores(student):
    scores = []
    if student.spk_student_id:
        ta = TestAttendance.objects.filter(student_id = student.spk_student_id,status__gte=3)
        for item in ta :
            try:
                if item.mdlcourse_id and item.mdlquiz_id:
                    test = Test.objects.get(id=item.test_id)
                    foss = test.foss
                    scores.append({'foss': foss.id,
                                'name':foss.foss,'grade':item.mdlgrade,'quiz':item.mdlquiz_id,'mdl':item,'updated':item.created})
            except (Test.DoesNotExist, FossCategory.DoesNotExist):
                pass
        scores = unique_foss_scores(scores)
    return scores


def get_participant(student):
    participant = None
    try:
        participant = Participant.objects.get(user=student.spk_usr_id)
    except Participant.DoesNotExist:
        pass # not an ILW student
    except Participant.MultipleObjectsReturned:
        participants = Participant.objects.filter(user=student.spk_usr_id)
        for participant in participants:
            if EventTestStatus.objects.filter(participant=participant):
                participant=participant
                break
    return participant

def fetch_ilw_scores(student):
    # fmc = FossMdlCourses.objects.values('foss_id','mdlcourse_id','mdlquiz_id')
    # df_fmc = pd.DataFrame(fmc)
    # df_fmc = df_fmc.set_index(['mdlcourse_id','mdlquiz_id'])
    participant = get_participant(student)
    scores = []
    if participant:
        ets = EventTestStatus.objects.filter(participant=participant,part_status__gte=2)
        for item in ets:
            foss_obj = FossCategory.objects.get(id=item.fossid_id)
            scores.append({'foss':foss_obj.id,'name':foss_obj.foss,'grade':item.mdlgrade,'quiz':item.mdlquiz_id,'mdl':item})
        scores = unique_foss_scores(scores)
    return scores

def fetch_fossee_scores(student):
    pass

#function to get student spoken test scores; returns list of dictionary of foss & scores
def fetch_student_scores(student):  #parameter : recommendation student obj
    scores = []    
    groups = [x.name for x in student.user.groups.all()]
    if 'STUDENT' in groups:
        s = fetch_moodle_score(student)
        scores = scores + s
        
    if 'STUDENT_ILW' in groups:
        s = fetch_ilw_scores(student)
        scores = scores + s

    if 'STUDENT_FOSSEE' in groups:
        pass #ToDO #FOSSEE

    # scores = unique_foss_scores(scores)
    return scores


def is_job_recommended_ta(job,student,scores):
    states = get_query_state_list(job)
    cities = get_query_city_list(job)
    insti_type = get_query_insti_type_list(job)
    valid_fosses = get_valid_fosses(job,scores)
    # mdl_quiz_ids = [x.mdlquiz_id for x in FossMdlCourses.objects.filter(foss_id__in=valid_fosses)]
    test_attendance = TestAttendance.objects.filter(student_id=student.spk_student_id, 
                                                    test__foss_id__in=valid_fosses,
                                                    test__academic__state__in=states if states!='' else SpokenState.objects.all(),
                                                    test__academic__city__in=cities if cities!='' else SpokenCity.objects.all(),
                                                    status__gte=3,
                                                    test__academic__institution_type__in=insti_type if insti_type!='' else InstituteType.objects.all()
                                                    )
    
    if job.from_date and job.to_date:
        test_attendance = test_attendance.filter(test__tdate__range=[job.from_date, job.to_date])
    elif job.from_date:
        test_attendance = test_attendance.filter(test__tdate__gte=job.from_date)
    if test_attendance:
        return True
    return False

def get_query_state_list(job):
    if job.state and job.state!='0':
        states = list(map(int,job.state.split(',')))
    else:
        states = ''
    return states


def get_query_city_list(job):
    if job.city and job.city!='0':
        cities = list(map(int,job.city.split(',')))
    else:
        cities = ''
    return cities

def get_query_insti_type_list(job):
    if job.institute_type and job.institute_type!='0':
        insti_type = list(map(int,job.institute_type.split(',')))
    else:
        insti_type = ''
    return insti_type

def get_valid_fosses(job,scores):
    fosses = list(map(int,job.foss.split(',')))
    if 0 in fosses:
        fosses = [x['id'] for x in FossCategory.objects.all().values('id')] 
    valid_fosses = []
    for item in scores:
        if item['foss'] in fosses:
            if item['grade'] >= job.grade:
                valid_fosses.append(item['foss'])
    return valid_fosses


def is_job_recommended_ilw(job,student):
    scores = fetch_ilw_scores(student)
    valid_fosses = get_valid_fosses(job,scores)
    # participant = Participant.objects.get(user_id=student.spk_usr_id)
    participant = get_participant(student)
    if participant:
        ets = EventTestStatus.objects.filter(participant=participant,fossid__in=valid_fosses)
        return ets
    return False

def is_job_recommended_fossee(job,student):
    pass


def get_recommended_jobs(student):
    rec_jobs = []
    jobs = Job.objects.filter(last_app_date__gte=timezone.now(),status=STATUS['ACTIVE'])# All active jobs
    applied_jobs = get_applied_jobs(student)
    jobs = [x for x in jobs if x not in applied_jobs ]
    
    if has_spk_student_role(student):
        scores = fetch_moodle_score(student)
        for job in jobs:
            if is_job_recommended_ta(job,student,scores):
                rec_jobs.append(job)
    
    
    if has_ilw_role(student):
        for job in jobs:
            if is_job_recommended_ilw(job,student):
                rec_jobs.append(job)

    if has_fossee_role(student):
        for job in jobs:
            if is_job_recommended_fossee(job,student):
                rec_jobs.append(job)

    return rec_jobs  

def get_jobs_to_display(rec_student):  
    all_jobs = Job.objects.all().filter(rating=DISPLAY_ON_HOMEPAGE,status=ACTIVE)
    if not all_jobs:
        all_jobs = Job.objects.all().filter(status=ACTIVE)
    return list(set(all_jobs)-set(get_applied_jobs(rec_student)))

def get_state_city_lst():
    states = SpokenState.objects.all()
    cities = SpokenCity.objects.all()
    return states, cities


def get_role(user):
        if user.groups.filter(name='MANAGER').exists():
            return 'MANAGER'
        elif list(set(['STUDENT','STUDENT_ILW']).intersection([x.name for x in user.groups.all()])):
            return 'STUDENT'
        

def fetch_moodle_score(student):
    """
    Fetch Moodle quiz scores for a logged-in student
    using EMAIL as the bridge between ERS and Moodle.
    Output format matches emp/student_form.html
    """
    scores = []
    email = student.user.email
    if not email:
        return scores

    mdl_user = (MdlUser.objects.using('moodle').filter(email__iexact=email.strip()).values('id').first())
    if not mdl_user:
        return scores
    mdl_user_id = mdl_user['id']

    quiz_grades = (MdlQuizGrades.objects.using('moodle').filter(userid=mdl_user_id).values('quiz', 'grade', 'timemodified').order_by('-timemodified'))
    if not quiz_grades:
        return scores
    quiz_ids = [q['quiz'] for q in quiz_grades]
    quiz_foss_map = (FossMdlCourses.objects.filter(mdlquiz_id__in=quiz_ids).select_related('foss').values('mdlquiz_id', 'foss__foss', 'foss__id'))

    quiz_to_foss = {
        q['mdlquiz_id']: q['foss__foss']
        for q in quiz_foss_map
    }

    quiz_to_foss_id = {
        q['mdlquiz_id']: q['foss__id']
        for q in quiz_foss_map
    }


    seen_foss = set()
    for q in quiz_grades:
        foss_name = quiz_to_foss.get(q['quiz'])
        foss_id = quiz_to_foss_id.get(q['quiz'])
        if not foss_name:
            continue

        if foss_name in seen_foss:
            continue

        seen_foss.add(foss_name)

        scores.append({'foss': foss_id,'name': foss_name,'grade': float(q['grade']),'updated': datetime.datetime.fromtimestamp(q['timemodified']).date(),
        })
    return scores

        
# def fetch_moodle_score(student):
#     """
#     Fetch Moodle quiz scores for a logged-in student
#     using EMAIL as the bridge between ERS and Moodle.
#     """
#     scores = []
#         # 1. Spoken user email (login email)
#     email = student.user.email
#     if not email:
#         return scores
#     # 2. Find Moodle user using same email
#     mdl_user = (MdlUser.objects.using('moodle').filter(email__iexact=email.strip()).first())

#     if not mdl_user:
#         return scores
#     # 3. Fetch quiz grades for this Moodle user
#     quiz_grades = (MdlQuizGrades.objects.using('moodle').filter(userid=mdl_user).order_by('-timemodified'))

#     # 4. Fetch quizzes once (performance-safe)
#     quiz_ids = [q.quiz for q in quiz_grades]
#     quizzes = {
#         q.id: q
#         for q in MdlQuiz.objects.using('moodle').filter(id__in=quiz_ids)
#     }

#     # 5. Map quiz name → FOSS
#     foss_list = FossCategory.objects.all()

#     for qg in quiz_grades:
#         quiz = quizzes.get(qg.quiz)
#         if not quiz:
#             continue

#         # Match quiz name with FOSS name
#         foss_obj = None
#         quiz_name = quiz.name.lower()

#         for foss in foss_list:
#             if foss.foss.lower() in quiz_name:
#                 foss_obj = foss
#                 break
            
#         if not foss_obj:
#             continue

#         scores.append({
#             'name': foss_obj.foss,
#             'grade': float(qg.grade),
#             'updated': datetime.datetime.fromtimestamp(qg.timemodified),
#         })

#     return scores

       