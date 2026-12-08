import csv,io,zipfile
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.http import HttpResponse
from django.core.exceptions import ValidationError
from qr_codes.services import payload_for,make_qr
@login_required
def bulk(request):
    errors=[]; generated=0; archive=None
    if request.method=="POST":
        f=request.FILES.get("csv_file")
        if not f or f.size>2*1024*1024: errors.append("Upload a CSV file smaller than 2 MB.")
        else:
            try:
                text=f.read().decode("utf-8-sig"); reader=csv.DictReader(io.StringIO(text))
                if not reader.fieldnames or not {"type","title"}.issubset(set(reader.fieldnames)): raise ValueError("CSV requires type,title and the matching value column.")
                out=io.BytesIO()
                with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
                    for index,row in enumerate(reader,1):
                        if index>300: errors.append("Only the first 300 rows are processed."); break
                        try:
                            kind=row.get("type","").lower().strip(); value=row.get("value","")
                            if kind not in ["url","text","phone"]: raise ValidationError("Supported bulk types: url, text, phone.")
                            content=payload_for(kind,{kind:value,"content":value,"url":value,"text":value,"phone":value})
                            png,_=make_qr(content); name=f"{index:03d}-{''.join(c for c in row.get('title','QR') if c.isalnum() or c in '-_')[:40] or 'qr'}.png"; z.writestr(name,png); generated+=1
                        except Exception as exc: errors.append(f"Row {index}: {exc}")
                archive=out.getvalue()
            except (UnicodeDecodeError,ValueError,csv.Error) as exc: errors.append(str(exc))
    if archive is not None and request.POST.get("download")=="1":
        response=HttpResponse(archive,content_type="application/zip"); response["Content-Disposition"]='attachment; filename="qr-bulk.zip"'; return response
    return render(request,"bulk_generator.html",{"errors":errors,"generated":generated,"has_archive":archive is not None})
