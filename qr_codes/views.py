import io, zipfile, csv, json
from datetime import timedelta
from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse,HttpResponseBadRequest
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.contrib.auth.hashers import check_password
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from .models import QRCode
from .forms import QRCreateForm
from .services import create_qr_record,make_qr,safe_url
@login_required
def generator(request):
    form=QRCreateForm(request.POST or None)
    if request.method=="POST" and form.is_valid():
        d=form.cleaned_data; settings={"foreground":d["foreground"],"background":d["background"],"size":d["size"],"border":d["border"],"error_correction":d["error_correction"]}
        kind=d["qr_type"]; raw=d["content"]
        data={"url":raw,"text":raw,"email":raw,"phone":raw,"ssid":raw,"name":raw}
        if kind in {"email", "phone", "sms"}:
            data={"email":raw,"phone":raw,"message":""}
        if kind in {"wifi", "vcard", "location", "event"}:
            try:
                data=json.loads(raw)
                if not isinstance(data,dict): raise ValueError("Structured QR content must be a JSON object.")
            except json.JSONDecodeError:
                form.add_error("content", "For this QR type, enter a JSON object with its required fields.")
                return render(request,"generator.html",{"form":form})
        try:
            obj=create_qr_record(request.user,kind,data,d["title"],d["qr_mode"],settings,d["destination"])
            messages.success(request,"QR code created successfully."); return redirect("qr_detail",pk=obj.pk)
        except (ValidationError,ValueError,TypeError) as exc: form.add_error(None,str(exc))
    return render(request,"generator.html",{"form":form})
@login_required
def history(request):
    qs=QRCode.objects.filter(user=request.user)
    q=request.GET.get("q","").strip(); kind=request.GET.get("type",""); sort=request.GET.get("sort","newest")
    if q: qs=qs.filter(title__icontains=q)
    if kind: qs=qs.filter(qr_type=kind)
    if sort=="oldest": qs=qs.order_by("created_at")
    return render(request,"history.html",{"codes":qs,"query":q,"types":QRCode.TYPES,"selected_type":kind})
@login_required
def detail(request,pk): return render(request,"qr_detail.html",{"code":get_object_or_404(QRCode,user=request.user,pk=pk)})
@login_required
@require_POST
def toggle_favorite(request,pk):
    obj=get_object_or_404(QRCode,user=request.user,pk=pk); obj.is_favorite=not obj.is_favorite; obj.save(update_fields=["is_favorite"]); return redirect(request.POST.get("next") or "history")
@login_required
@require_POST
def delete(request,pk):
    obj=get_object_or_404(QRCode,user=request.user,pk=pk); obj.delete(); messages.success(request,"QR code deleted."); return redirect("history")
@login_required
def download(request,pk,fmt="png"):
    obj=get_object_or_404(QRCode,user=request.user,pk=pk); content=obj.redirect_url if obj.qr_mode=="dynamic" else obj.content
    if fmt=="svg": data,mime=make_qr(content,obj.customization_settings,"SVG"); ext="svg"
    elif fmt=="pdf":
        from reportlab.pdfgen import canvas
        from reportlab.lib.utils import ImageReader
        png,_=make_qr(content,obj.customization_settings); out=io.BytesIO(); c=canvas.Canvas(out,pagesize=(420,480)); c.drawImage(ImageReader(io.BytesIO(png)),45,75,width=330,height=330); c.setFont("Helvetica",14); c.drawCentredString(210,40,obj.title[:60]); c.save(); data=out.getvalue(); mime="application/pdf"; ext="pdf"
    else: data,mime=make_qr(content,obj.customization_settings); ext="png"
    response=HttpResponse(data,content_type=mime); response["Content-Disposition"]=f'attachment; filename="qr-{obj.pk}.{ext}"'; return response
@login_required
def download_zip(request):
    ids=request.GET.get("ids",""); qs=QRCode.objects.filter(user=request.user,pk__in=[x for x in ids.split(",") if x.isdigit()]) if ids else QRCode.objects.filter(user=request.user)
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
        for obj in qs:
            content=obj.redirect_url if obj.qr_mode=="dynamic" else obj.content; data,_=make_qr(content,obj.customization_settings); z.writestr(f"qr-{obj.pk}.png",data)
    response=HttpResponse(out.getvalue(),content_type="application/zip"); response["Content-Disposition"]='attachment; filename="qr-studio-codes.zip"'; return response

def dynamic_redirect(request,code):
    obj=get_object_or_404(QRCode,short_code=code,qr_mode="dynamic")
    if not obj.is_active or (obj.expires_at and obj.expires_at<=timezone.now()): return render(request,"errors/unavailable.html",status=410)
    if obj.password_hash:
        if request.method=="POST" and check_password(request.POST.get("password",""),obj.password_hash): request.session[f"qr_access_{code}"]=True
        if not request.session.get(f"qr_access_{code}"): return render(request,"qr_password.html",{"code":code})
    from analytics.models import ScanEvent
    ScanEvent.objects.create(qr_code=obj,user_agent=request.META.get("HTTP_USER_AGENT","")[:300],referrer=request.META.get("HTTP_REFERER","")[:300])
    return redirect(obj.destination)
