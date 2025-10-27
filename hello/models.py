from django.db import models
from django.contrib.auth.models import User
from datetime import date

# 富兰克林的十三条美德/戒律
FRANKLIN_VIRTUES = [
    ('temperance', '节制：食不过饱，饮不过量'),
    ('silence', '沉默：言必于人于己有益，避免无益的闲聊'),
    ('order', '秩序：物有定位，事有定时'),
    ('resolution', '决心：当做必做，决定要做的事一定要完成'),
    ('frugality', '节俭：用钱必须于人或于己有益，切勿浪费'),
    ('industry', '勤勉：珍惜时间，时间要花在有用的事情上'),
    ('sincerity', '诚实：不欺骗人，思想要纯洁公正，说话也要如此'),
    ('justice', '正直：不做不利于人的事，不要忘记履行对人有益而且又是你应尽的义务'),
    ('moderation', '中庸：避免极端，人若给你应得的处罚，你应当容忍'),
    ('cleanliness', '整洁：身体、衣服和住所力求清洁'),
    ('tranquility', '宁静：勿因琐事或普通不可避免的事故而烦恼'),
    ('chastity', '贞洁：除了为了健康或生育后代，不常举行房事，切戒房事过度，伤害身体或损害你自己或他人的安宁或名誉'),
    ('humility', '谦逊：仿效耶稣和苏格拉底')
]

# 《人性的弱点》最佳实践
HUMAN_NATURE_PRACTICES = [
    ('understand_needs', '理解与尊重他人需求：先了解他人想要什么，再考虑如何帮助他们获得'),
    ('sincere_praise', '真诚赞美他人：发现并真诚地赞美他人的优点和成就'),
    ('avoid_criticism', '避免批评指责：永远不要直接批评、指责或抱怨他人'),
    ('put_oneself_in_shoes', '换位思考：从他人的角度思考问题，理解他们的立场'),
    ('satisfy_self_esteem', '满足他人自重感：让他人感觉自己很重要，受到尊重'),
    ('smile', '保持微笑：微笑是打开人心的钥匙，展现友好和善意'),
    ('remember_names', '记住他人名字：名字是一个人最重要的声音，记住名字显示尊重'),
    ('listen', '专注倾听：鼓励他人多说话，真正感兴趣地倾听他们'),
    ('ask_questions', '通过提问引导：用提问代替命令，让他人主动思考'),
    ('avoid_argument', '避免争论：争论中没有赢家，即使赢了也会失去人心'),
    ('admit_mistakes', '勇于承认错误：主动承认错误比辩护更能赢得尊重'),
    ('sympathy', '表达同情：理解并同情他人的想法和愿望')
]

class VirtueRecord(models.Model):
    """用户每天的美德记录"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField(default=date.today)
    virtue = models.CharField(max_length=50, choices=FRANKLIN_VIRTUES)
    achieved = models.BooleanField(default=False, verbose_name='是否达成')
    notes = models.TextField(blank=True, null=True, verbose_name='备注')
    
    class Meta:
        unique_together = ('user', 'date', 'virtue')  # 确保每个用户每天每个美德只有一条记录
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.user.username} - {self.get_virtue_display()} - {self.date}"

class HumanNatureRecord(models.Model):
    """用户每天的《人性的弱点》实践记录"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField(default=date.today)
    practice = models.CharField(max_length=50, choices=HUMAN_NATURE_PRACTICES)
    achieved = models.BooleanField(default=False, verbose_name='是否实践')
    notes = models.TextField(blank=True, null=True, verbose_name='备注')
    
    class Meta:
        unique_together = ('user', 'date', 'practice')  # 确保每个用户每天每个实践只有一条记录
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.user.username} - {self.get_practice_display()} - {self.date}"

class DailySummary(models.Model):
    """用户每天的总结"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField(default=date.today)
    summary = models.TextField(blank=True, null=True, verbose_name='每日总结')
    
    class Meta:
        unique_together = ('user', 'date')  # 确保每个用户每天只有一条总结
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.user.username} - 总结 - {self.date}"
