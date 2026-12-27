from django.shortcuts import render,redirect
from django.contrib.auth.views import LoginView
from django.views import generic
from django.urls import reverse_lazy, reverse
from django.contrib.auth.decorators import login_required
from spoken.models import SpokenGroup
from moodle.models import MdlUser
from .forms import ChangePasswordForm, RegisterForm, PasswordResetForm
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib import messages
from django.contrib.auth.models import Group,User
from django.contrib.auth import get_user_model
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.contrib.auth import authenticate, login
from emp.models import *
from django.conf import settings
UserModel = get_user_model()
from emp.models import Student as RecStudent
from spoken.models import SpokenStudent as SpkStudent
import logging
import secrets
import string
from spoken.backends import *
from spoken.hashers import make_spoken_password
from django.core.mail import EmailMultiAlternatives
from django.http import HttpResponseRedirect
from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)
SITE_URL = getattr(settings, "SITE_URL", "https://jrs.spoken-tutorial.org/")
PASSWORD_MAIL_SENDER = getattr(settings, "NO_REPLY_SPOKEN_MAIL", "no-reply@spoken-tutorial.org")

class LoginViewCustom(LoginView):
	template_name = 'accounts/login.html'					

	def get_success_url(self):	
		role_url = {
		settings.ROLES['MANAGER'][1]:'/manager',
		settings.ROLES['STUDENT'][1]:'/student',
		settings.ROLES['EMPLOYER'][1]:'/employer',
		"STUDENT_ILW" : '/student',
		}
		group = self.request.user.groups.first()
		url = role_url.get(group.name if group else None, '/') # no group: start page
		r2 = self.request.get_full_path()
		if 'change-password' in r2:
			return reverse('change_password')
		wanted = self.get_redirect_url() # 'next', only addresses of this site
		if wanted.startswith('/media/students/'): # link to a CV, for example from the Excel export
			return wanted
		return url

class RegisterView(generic.CreateView):
	# Shows the page only: its form is sent to register_student. (The page once accepted
	# registrations itself and let everybody choose his group, also MANAGER.)
	http_method_names = ['get', 'head', 'options']
	form_class = RegisterForm
	template_name = 'accounts/register.html'

def update_msg(request):
	django_messages = []
	for message in messages.get_messages(request):
			django_messages.append({'message':message.message,'tag':message.tags})	
			return django_messages

def validate_student(request):
	email = request.GET.get('email', None)
	data = {}
	#check if user is jrs student
	is_jrs_student = Student.objects.filter(user__email__iexact=email).exists()
	is_spk_student = SpokenStudent.objects.filter(user__email__iexact=email).exists()
	if is_jrs_student or is_spk_student:
		data['is_student'] = True
		messages.success(request,"Email Id is already registered. Please click below sign in button & login using your Spoken Tutorial credentials.")
		data['messages'] = update_msg(request)
		return JsonResponse(data)
	data['is_student'] = False
	return JsonResponse(data)
	
def register_student(request):
	if request.method == 'POST':
		email = request.POST.get('email','')
		password = request.POST.get('password','')
		first_name = request.POST.get('first_name','')
		last_name = request.POST.get('last_name','')
		try:
			if not password:
				raise ValueError('no password')
			user = User.objects.create_user(username=email,email=email,password=password,first_name=first_name,last_name=last_name)
			student_group = Group.objects.get(id=settings.ROLES['STUDENT'][0])
			user.groups.add(student_group)
			user.save()
			student_obj=RecStudent.objects.create(user=user)
			messages.add_message(request, messages.INFO, f'User with email {email} registered successfully!')
		except Exception as e:
			logger.warning('register_student: %s', type(e).__name__)
	return redirect(reverse('login'))

def create_profile(user, phone):
    confirmation_code = ''.join(secrets.choice(string.ascii_uppercase + string.digits + string.ascii_lowercase) for x in range(7))
    profile = Profile(user=user, confirmation_code=confirmation_code, phone=phone,created=timezone.now())
    profile.save()
    return profile

def reset_password(request):
	context = {}
	form = PasswordResetForm()
	context['form'] = form
	if request.method == "POST":
		form = PasswordResetForm(request.POST)
		context['form'] = form
		if form.is_valid():
			email=request.POST['email']
			password = ''.join( secrets.choice(string.ascii_uppercase + string.digits) for _ in range(8))
			
			# check if the user exists in SpokenUser
			spoken_user = SpokenUser.objects.filter(Q(email=email) | Q(username=email)).first()
			# check if the user exists in MdlUser
			mdl_user = MdlUser.objects.filter(email=email).first()
			if mdl_user:
				mdl_pwd = encript_mdl_password(password)
				mdl_user.password = mdl_pwd
				mdl_user.save(update_fields=['password'])
				if not spoken_user:
					spoken_user = SpokenUser.objects.create(email=email,username=email,password=make_spoken_password(password),
                    is_active=True,is_superuser=0,is_staff=0,date_joined=timezone.now(),first_name=mdl_user.firstname,last_name=mdl_user.lastname)
					group = SpokenGroup.objects.get(name='Student')
					SpokenUserGroup.objects.create(user=spoken_user,group=group)

			spoken_user.password = make_spoken_password(password)
			spoken_user.save(update_fields=['password'])
			
			
			if not spoken_user.profile_set.first():
				profile = create_profile(spoken_user,None)
			changePassUrl = SITE_URL+"accounts/change-password"
			
			subject  = "Spoken Tutorial password reset"
			to = [spoken_user.email]
			message = '''Hi {0},

Your account password at 'Spoken Tutorials' has been reset
and you have been issued with a new temporary password.

Your current login information is now:
   username: {1}
   password: {2}

With respect to change your password kindly follow the steps written below :

Step 1. Visit below link to change the password. Provide temporary password given above in the place of Old Password field.
    {3}

Step 2.Use this changed password for spoken Forum Login, Moodle Login & Job Recommendation System also.

In most mail programs, this should appear as a blue link which you can just click on.  If that doesn't work, then cut and 
paste the address into the address line at the top of your web browser window.

Best Wishes,
Admin
Spoken Tutorials
IIT Bombay.
'''.format(spoken_user.username, spoken_user.email, password,changePassUrl)

			email = EmailMultiAlternatives(
                subject, message, PASSWORD_MAIL_SENDER,
                to = to, bcc = [], cc = [],
                headers={'Reply-To': PASSWORD_MAIL_SENDER, "Content-type":"text/html;charset=iso-8859-1"}
            )
			try:
				result = email.send(fail_silently=False)
				messages.success(request, "New password has been sent to your email "+spoken_user.email)
				return HttpResponseRedirect(SITE_URL+'accounts/change-password/')

			except Exception:
				logger.exception('reset_password: mail')
	return render(request, 'accounts/password_reset.html',context)

def changeMdlUserPass(email, password_string):
    # updated mdl pass when auth user pass change
    try:
        user = MdlUser.objects.filter(email=email).first()
        password_encript = encript_mdl_password(password_string)
        if not user:
            return False
        user.password = password_encript
        user.save(update_fields=['password'])
        return True
    except Exception:
        logger.exception('changeMdlUserPass')
        return False

# @login_required
def change_password(request):
	context = {}
	form = ChangePasswordForm()
	if request.user.is_anonymous:
		# return HttpResponseRedirect(reverse('change_password'))
		return HttpResponseRedirect(SITE_URL+'login/?next=/accounts/change-password')

	if request.method == 'POST':
		form = ChangePasswordForm(request.POST)
		if form.is_valid():
			profile = Profile.objects.get(user_id = form.cleaned_data['userid'], confirmation_code = form.cleaned_data['code'])
			user = profile.user
			user.password = make_spoken_password(form.cleaned_data['new_password'])
			# user.set_password(form.cleaned_data['new_password'])
			user.save(update_fields=['password'])
			changeMdlUserPass(user.email, form.cleaned_data['new_password'])
			messages.success(request, "Your account password has been updated successfully!")
			# return HttpResponseRedirect("/login/")
			return HttpResponseRedirect(reverse('login'))
	
	context['form'] = form
	# get code from profile
	# s = request.user.student
	# spk_user_id = s.spk_usr_id
	spk_user = SpokenUser.objects.filter(email=request.user.email).first()
	if not spk_user: #fossee user, or registered only here
		messages.error(request, "Your account is not a Spoken Tutorial account. Its password cannot be changed here.")
		return render(request, 'accounts/change_password.html', context)
	context['userid'] = spk_user.id
	profile = Profile.objects.filter(user_id=spk_user.id).first()
	if profile:
		context['code'] = profile.confirmation_code

	return render(request, 'accounts/change_password.html', context)
