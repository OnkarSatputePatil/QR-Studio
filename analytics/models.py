from django.db import models
from django.utils import timezone
class ScanEvent(models.Model):
    qr_code=models.ForeignKey("qr_codes.QRCode",on_delete=models.CASCADE,related_name="scan_events")
    scanned_at=models.DateTimeField(default=timezone.now,db_index=True)
    user_agent=models.CharField(max_length=300,blank=True)
    referrer=models.CharField(max_length=300,blank=True)
    class Meta: ordering=["-scanned_at"]; indexes=[models.Index(fields=["qr_code","scanned_at"],name="scan_qr_date_idx")]
