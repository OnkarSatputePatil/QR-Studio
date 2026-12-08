from django import forms
from .models import QRCode
class QRCreateForm(forms.Form):
    title=forms.CharField(max_length=120)
    qr_type=forms.ChoiceField(choices=QRCode.TYPES)
    qr_mode=forms.ChoiceField(choices=QRCode.MODES)
    content=forms.CharField(required=False,widget=forms.Textarea)
    destination=forms.URLField(required=False)
    foreground=forms.CharField(initial="#111827",max_length=7)
    background=forms.CharField(initial="#FFFFFF",max_length=7)
    size=forms.IntegerField(initial=512,min_value=256,max_value=2048)
    border=forms.IntegerField(initial=4,min_value=4,max_value=16)
    error_correction=forms.ChoiceField(choices=[(x,x) for x in "LMQH"],initial="M")
