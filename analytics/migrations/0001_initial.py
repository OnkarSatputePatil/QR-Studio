from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone

class Migration(migrations.Migration):
    initial = True
    dependencies = [("qr_codes", "0001_initial")]
    operations = [migrations.CreateModel(name="ScanEvent", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("scanned_at", models.DateTimeField(db_index=True, default=django.utils.timezone.now)), ("user_agent", models.CharField(blank=True, max_length=300)), ("referrer", models.CharField(blank=True, max_length=300)), ("qr_code", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="scan_events", to="qr_codes.qrcode"))]), migrations.AddIndex(model_name="scanevent", index=models.Index(fields=["qr_code", "scanned_at"], name="scan_qr_date_idx"))]
