from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from qr_codes.models import QRCode
def landing(request): return render(request,"landing.html")
@login_required
def dashboard(request):
    qs=QRCode.objects.filter(user=request.user)
    context={"total":qs.count(),"static_count":qs.filter(qr_mode="static").count(),"dynamic_count":qs.filter(qr_mode="dynamic").count(),"scans":sum(x.scan_count for x in qs),"recent":qs[:6],"favorites":qs.filter(is_favorite=True)[:5],"popular":qs.filter(qr_mode="dynamic").annotate(total_scans=Count("scan_events")).order_by("-total_scans")[:5]}
    return render(request,"dashboard.html",context)
