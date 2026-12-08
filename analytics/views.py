from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import Count
from django.utils import timezone
from datetime import timedelta
from qr_codes.models import QRCode
from .models import ScanEvent
@login_required
def overview(request):
    qs=QRCode.objects.filter(user=request.user,qr_mode="dynamic"); events=ScanEvent.objects.filter(qr_code__in=qs)
    today=timezone.localdate(); daily=[]
    for offset in range(6,-1,-1):
        day=today-timedelta(days=offset); daily.append({"day":day.strftime("%a"),"count":events.filter(scanned_at__date=day).count()})
    return render(request,"analytics.html",{"total":events.count(),"today":events.filter(scanned_at__date=today).count(),"codes":qs.annotate(total_scans=Count("scan_events")).order_by("-total_scans"),"events":events[:30],"daily":daily})
