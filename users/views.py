from django.shortcuts import render,redirect
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth.views import LoginView
from django.views.generic.edit import FormView
from .forms import RegisterForm
from django.contrib.auth import login
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
# Create your views here.
from .forms import UserUpdateForm, ProfileUpdateForm
from .models import Profile



class MyLoginView(LoginView):
    redirect_authenticated_user=True

    def get_success_url(self):
        return reverse_lazy('tasks')
    
    def form_invalid(self, form):
        messages.error(self.request, 'invalid username or password')
        return self.render_to_response(self.get_context_data(form=form))
    
class RegisterView(FormView):
    template_name='users/register.html'
    form_class=RegisterForm
    redirect_authenticated_user=True
    success_url=reverse_lazy('tasks')

    def form_valid(self, form):
        user=form.save()
        if user:
            login(self.request, user)

        return super(RegisterView, self).form_valid(form)
    




class MyProfile(LoginRequiredMixin, View):
    def get(self, request):
        user = request.user
        # Ensure profile exists
        profile, created = Profile.objects.get_or_create(user=user)

        user_form = UserUpdateForm(instance=user)
        profile_form = ProfileUpdateForm(instance=profile)

        context = {
            'user_form': user_form,
            'profile_form': profile_form
        }

        return render(request, 'users/profile.html', context)

    def post(self, request):
        user = request.user
        profile, created = Profile.objects.get_or_create(user=user)

        user_form = UserUpdateForm(request.POST, instance=user)
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated successfully')
            return redirect('profile')
        else:
            print("User form errors:", user_form.errors)
            print("Profile form errors:", profile_form.errors)

            context = {
                'user_form': user_form,
                'profile_form': profile_form
            }
            messages.error(request, 'Error updating your profile')
            return render(request, 'users/profile.html', context)