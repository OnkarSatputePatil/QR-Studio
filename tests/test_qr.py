from django.test import TestCase,Client
from django.contrib.auth.models import User
from django.urls import reverse
from qr_codes.services import payload_for,make_qr
from qr_codes.models import QRCode
from analytics.models import ScanEvent
from PIL import Image
import io
class QRServiceTests(TestCase):
    def test_payload_types(self):
        self.assertEqual(payload_for("text",{"text":"hello"}),"hello")
        self.assertTrue(payload_for("url",{"url":"https://example.com"}).startswith("https://"))
        self.assertTrue(payload_for("wifi",{"ssid":"home","password":"abc"}).startswith("WIFI:"))
        self.assertTrue(payload_for("location",{"latitude":"18.5","longitude":"73.8"}).startswith("geo:"))
    def test_png_and_svg_exports(self):
        png,mime=make_qr("https://example.com")
        self.assertEqual(mime,"image/png"); self.assertEqual(Image.open(io.BytesIO(png)).format,"PNG")
        svg,mime=make_qr("hello",{},"SVG"); self.assertEqual(mime,"image/svg+xml"); self.assertIn(b"<svg",svg[:500])
class AuthAndOwnershipTests(TestCase):
    def setUp(self):
        self.user=User.objects.create_user("alice",password="StrongPass123!")
        self.other=User.objects.create_user("bob",password="StrongPass123!")
        self.code=QRCode.objects.create(user=self.user,title="Private",qr_type="text",content="secret")
    def test_dashboard_requires_login(self): self.assertEqual(self.client.get(reverse("dashboard")).status_code,302)
    def test_user_cannot_view_other_qr(self):
        self.client.login(username="bob",password="StrongPass123!")
        self.assertEqual(self.client.get(reverse("qr_detail",args=[self.code.pk])).status_code,404)
    def test_dynamic_redirect_records_scan(self):
        code=QRCode.objects.create(user=self.user,title="Dynamic",qr_type="url",qr_mode="dynamic",destination="https://example.com")
        response=self.client.get(reverse("dynamic_redirect",args=[code.short_code]))
        self.assertEqual(response.status_code,302); self.assertEqual(ScanEvent.objects.filter(qr_code=code).count(),1)
