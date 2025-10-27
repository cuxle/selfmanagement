from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse
from datetime import date, timedelta
from .models import VirtueRecord, DailySummary, FRANKLIN_VIRTUES, HumanNatureRecord, HUMAN_NATURE_PRACTICES

class LoginForm(forms.Form):
    username = forms.CharField(label='用户名')
    password = forms.CharField(label='密码', widget=forms.PasswordInput)

class SignUpForm(UserCreationForm):
    email = forms.EmailField(max_length=254, help_text='必填，请输入有效的邮箱地址。')
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

# 首页视图
@login_required
def home(request):
    return render(request, 'index.html')

# 主页面重定向到home
def hello_world(request):
    if request.user.is_authenticated:
        return redirect('home')
    else:
        return redirect('login')

# 登录后跳转的主页（仪表盘）
@login_required
def dashboard(request):
    # 获取当前日期或从URL参数获取特定日期
    selected_date = request.GET.get('date')
    if selected_date:
        try:
            year, month, day = map(int, selected_date.split('-'))
            selected_date = date(year, month, day)
        except:
            selected_date = date.today()
    else:
        selected_date = date.today()
    
    # 获取或创建该日期的记录
    records = []
    for virtue_key, virtue_name in FRANKLIN_VIRTUES:
        record, created = VirtueRecord.objects.get_or_create(
            user=request.user,
            date=selected_date,
            virtue=virtue_key,
            defaults={'achieved': False}
        )
        records.append(record)
    
    # 获取或创建当天的总结
    summary, created = DailySummary.objects.get_or_create(
        user=request.user,
        date=selected_date,
        defaults={'summary': ''}
    )
    
    # 计算当天的达成率
    total_virtues = len(records)
    achieved_count = sum(1 for r in records if r.achieved)
    achievement_rate = (achieved_count / total_virtues * 100) if total_virtues > 0 else 0
    
    # 准备上下文数据
    context = {
        'selected_date': selected_date,
        'records': records,
        'summary': summary,
        'achievement_rate': round(achievement_rate, 1),
        'yesterday': selected_date - timedelta(days=1),
        'tomorrow': selected_date + timedelta(days=1)
    }
    
    return render(request, 'dashboard.html', context)

# 保存美德记录
@login_required
def save_virtue_record(request):
    if request.method == 'POST':
        record_id = request.POST.get('id')
        achieved = request.POST.get('achieved') == 'true'
        notes = request.POST.get('notes', '')
        
        try:
            record = VirtueRecord.objects.get(id=record_id, user=request.user)
            record.achieved = achieved
            record.notes = notes
            record.save()
            return HttpResponse('success')
        except VirtueRecord.DoesNotExist:
            return HttpResponse('error: record not found')
    return HttpResponse('error: invalid request')

# 保存每日总结
@login_required
def save_daily_summary(request):
    if request.method == 'POST':
        summary_date = request.POST.get('date')
        summary_text = request.POST.get('summary', '')
        
        try:
            year, month, day = map(int, summary_date.split('-'))
            summary_date = date(year, month, day)
            
            summary, created = DailySummary.objects.get_or_create(
                user=request.user,
                date=summary_date
            )
            summary.summary = summary_text
            summary.save()
            return HttpResponse('success')
        except:
            return HttpResponse('error: invalid date format')
    return HttpResponse('error: invalid request')

# 历史记录页面
@login_required
def history(request):
    # 获取最近30天的记录
    end_date = date.today()
    start_date = end_date - timedelta(days=30)
    records = VirtueRecord.objects.filter(
        user=request.user,
        date__gte=start_date
    ).order_by('-date')
    
    # 按日期分组
    records_by_date = {}
    for record in records:
        if record.date not in records_by_date:
            records_by_date[record.date] = []
        records_by_date[record.date].append(record)
    
    # 计算每天的达成率
    daily_stats = []
    for record_date, day_records in sorted(records_by_date.items(), reverse=True):
        total = len(day_records)
        achieved = sum(1 for r in day_records if r.achieved)
        achievement_rate = (achieved / total * 100) if total > 0 else 0
        
        # 尝试获取当天的总结
        try:
            summary = DailySummary.objects.get(user=request.user, date=record_date)
            summary_text = summary.summary
        except DailySummary.DoesNotExist:
            summary_text = None
        
        daily_stats.append({
            'date': record_date,
            'achievement_rate': achievement_rate,
            'summary': summary_text
        })
    
    context = {
        'daily_stats': daily_stats
    }
    
    return render(request, 'history.html', context)

# 《人性的弱点》最佳实践仪表盘
@login_required
def human_nature_dashboard(request):
    # 获取当前日期或从URL参数获取特定日期
    selected_date = request.GET.get('date')
    if selected_date:
        try:
            year, month, day = map(int, selected_date.split('-'))
            selected_date = date(year, month, day)
        except:
            selected_date = date.today()
    else:
        selected_date = date.today()
    
    # 获取或创建该日期的记录
    records = []
    for practice_key, practice_name in HUMAN_NATURE_PRACTICES:
        record, created = HumanNatureRecord.objects.get_or_create(
            user=request.user,
            date=selected_date,
            practice=practice_key,
            defaults={'achieved': False}
        )
        records.append(record)
    
    # 获取或创建当天的总结
    summary, created = DailySummary.objects.get_or_create(
        user=request.user,
        date=selected_date,
        defaults={'summary': ''}
    )
    
    # 计算当天的实践率
    total_practices = len(records)
    achieved_count = sum(1 for r in records if r.achieved)
    practice_rate = (achieved_count / total_practices * 100) if total_practices > 0 else 0
    
    # 准备上下文数据
    context = {
        'selected_date': selected_date,
        'records': records,
        'summary': summary,
        'practice_rate': round(practice_rate, 1),
        'yesterday': selected_date - timedelta(days=1),
        'tomorrow': selected_date + timedelta(days=1)
    }
    
    return render(request, 'human_nature_dashboard.html', context)

# 保存《人性的弱点》实践记录
@login_required
def save_human_nature_record(request):
    if request.method == 'POST':
        record_id = request.POST.get('id')
        achieved = request.POST.get('achieved') == 'true'
        notes = request.POST.get('notes', '')
        
        try:
            record = HumanNatureRecord.objects.get(id=record_id, user=request.user)
            record.achieved = achieved
            record.notes = notes
            record.save()
            return HttpResponse('success')
        except HumanNatureRecord.DoesNotExist:
            return HttpResponse('error: record not found')
    return HttpResponse('error: invalid request')

# 《人性的弱点》最佳实践历史记录
@login_required
def human_nature_history(request):
    # 获取最近30天的记录
    end_date = date.today()
    start_date = end_date - timedelta(days=30)
    records = HumanNatureRecord.objects.filter(
        user=request.user,
        date__gte=start_date
    ).order_by('-date')
    
    # 按日期分组
    records_by_date = {}
    for record in records:
        if record.date not in records_by_date:
            records_by_date[record.date] = []
        records_by_date[record.date].append(record)
    
    # 计算每天的实践率
    daily_stats = []
    for record_date, day_records in sorted(records_by_date.items(), reverse=True):
        total = len(day_records)
        achieved = sum(1 for r in day_records if r.achieved)
        practice_rate = (achieved / total * 100) if total > 0 else 0
        
        # 尝试获取当天的总结
        try:
            summary = DailySummary.objects.get(user=request.user, date=record_date)
            summary_text = summary.summary
        except DailySummary.DoesNotExist:
            summary_text = None
        
        daily_stats.append({
            'date': record_date,
            'practice_rate': practice_rate,
            'summary': summary_text
        })
    
    context = {
        'daily_stats': daily_stats
    }
    
    return render(request, 'human_nature_history.html', context)

@login_required
def profile(request):
    return render(request, 'registration/profile.html', {'user': request.user})

def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.refresh_from_db()  # 加载用户对象
            user.email = form.cleaned_data.get('email')
            user.save()
            # 自动登录新用户
            username = form.cleaned_data.get('username')
            raw_password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=raw_password)
            login(request, user)
            return redirect('dashboard')  # 注册后重定向到仪表盘
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})
