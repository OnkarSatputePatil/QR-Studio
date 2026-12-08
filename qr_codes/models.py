import secrets, string
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

def make_code(): return ''.join(secrets.choice(string.ascii_letters+string.digits) for _ in range(9))
class QRCode(models.Model):
    TYPES=[(x,x.title()) for x in ["url","text","email","phone","sms","wifi","vcard","location","event"]]
    MODES=[("static","Static"),("dynamic","Dynamic")]
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name="qr_codes")
    title=models.CharField(max_length=120)
    qr_type=models.CharField(max_length=16,choices=TYPES,default="url")
    content=models.TextField()
    qr_mode=models.CharField(max_length=10,choices=MODES,default="static")
    short_code=models.CharField(max_length=12,unique=True,null=True,blank=True,default=None)
    destination=models.URLField(blank=True)
    customization_settings=models.JSONField(default=dict,blank=True)
    is_favorite=models.BooleanField(default=False)
    is_active=models.BooleanField(default=True)
    expires_at=models.DateTimeField(null=True,blank=True)
    password_hash=models.CharField(max_length=128,blank=True)
    image=models.ImageField(upload_to="qr_codes/",blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    class Meta: ordering=["-created_at"]; indexes=[models.Index(fields=["user","created_at"],name="qr_user_created_idx"),models.Index(fields=["qr_mode","is_active"],name="qr_mode_active_idx")]
    def save(self,*args,**kwargs):
        if self.qr_mode=="dynamic" and not self.short_code: self.short_code=make_code()
        super().save(*args,**kwargs)
    @property
    def scan_count(self): return self.scan_events.count()
    @property
    def redirect_url(self):
        from django.conf import settings
        return f"{settings.BASE_URL}/qr/r/{self.short_code}/" if self.short_code else ""
    def __str__(self): return self.title
