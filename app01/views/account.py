"""登录 / 注销 / 个人资料。"""
import time

from django.contrib import auth, messages
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from app01.forms import ProfileForm
from app01.utils.captcha import build_captcha_image, gen_code_text


def captcha(request):
    code = gen_code_text(4)
    request.session['captcha_code'] = code.lower()
    return HttpResponse(build_captcha_image(code), content_type='image/png')


def login(request):
    """登录：先校验图形验证码，再校验账号密码。"""
    if request.user.is_authenticated:
        return redirect('/index/')

    if request.method == 'GET':
        return render(request, 'login.html')

    username = (request.POST.get('username') or '').strip()
    password = request.POST.get('password') or ''
    captcha_input = (request.POST.get('captcha') or '').strip().lower()
    session_code = request.session.pop('captcha_code', '')  # 一次性验证码，用完即失效

    if not captcha_input or captcha_input != session_code:
        return render(request, 'login.html',
                      {'error': '验证码不正确，请重新输入', 'username': username,
                       'captcha_ver': time.time()})

    user = auth.authenticate(request, username=username, password=password)
    if not user or not user.is_active:
        return render(request, 'login.html',
                      {'error': '账号或密码错误，请检查后重试', 'username': username,
                       'captcha_ver': time.time()})

    auth.login(request, user)
    next_url = request.GET.get('next') or '/index/'
    # 只允许站内跳转，避免 ?next=https://evil.com 这类开放重定向
    if not url_has_allowed_host_and_scheme(
            next_url, allowed_hosts={request.get_host()}, require_https=False):
        next_url = '/index/'
    return redirect(next_url)


def logout(request):
    auth.logout(request)
    return redirect('/login/')


def forbidden(request):
    return render(request, 'error.html', {'code': 403,
                                          'message': '你没有访问该页面的权限'})


def profile(request):
    """个人资料：修改姓名、手机号、城市、头像。"""
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, '个人资料已更新')
            return redirect('/profile/')
        messages.error(request, '资料保存失败，请检查填写内容')
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'profile.html', {'form': form})
