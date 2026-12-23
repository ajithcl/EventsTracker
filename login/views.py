from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST


def login(request):
    if request.user.is_authenticated:
        return redirect('/entities/')
    return render(request, 'login.html')


def logout(request):
    auth_logout(request)
    return redirect('/')


@require_POST
def verify_login(request):
    user = authenticate(request,
                        username=request.POST.get('login_name', ''),
                        password=request.POST.get('login_password', ''))
    if user is None:
        return JsonResponse({'result': 'error'})
    auth_login(request, user)
    return JsonResponse({'result': 'success'})
