from pathlib import Path
root = Path("QistManager-Android")
html = root / "app/src/main/assets/index.html"
s = html.read_text(encoding="utf-8")
d = chr(36)
s = s.replace(d+'{f("Product","fp",c.product,"text")}', d+'{f("Product","fp",c.product,"text")}'+d+'{f("Phone number","fphone",c.phone||"","tel")}')
s = s.replace('const o={name,product:$("#fp").value.trim(),cost:val("fc")', 'const o={name,product:$("#fp").value.trim(),phone:$("#fphone").value.trim(),cost:val("fc")')
patch = r'''
function contactCustomer(id,kind){
 const c=D.find(x=>x.id===id);if(!c)return;
 let p=String(c.phone||"").replace(/[^0-9+]/g,"");
 if(!p){alert2("Pehle customer ka phone number add karein");sel=id;edit=id;tab="add";render();return}
 if(p.startsWith("0"))p="92"+p.slice(1);
 if(kind==="call")location.href="tel:"+p;
 else if(kind==="sms")location.href="sms:"+p;
 else location.href="https://wa.me/"+p;
}
function customerReceipt(id){
 const c=D.find(x=>x.id===id);if(!c)return;
 const data={name:c.name,down:c.down||0,given:c.total||0,received:got(c),remaining:rem(c),date:new Date().toLocaleDateString("ur-PK")};
 if(window.Android&&Android.createReceipt){Android.createReceipt(JSON.stringify(data));return}
 alert2("PDF receipt ke liye app ka naya version install karein");
}
function saveMonthPayment(id){
 const c=D.find(x=>x.id===id),el=document.getElementById("mp-"+id);if(!c||!el)return;
 const a=Number(el.value),already=recv(c,mm),due=Math.min(c.monthly,rem(c)+already),left=Math.max(0,due-already);
 if(!Number.isFinite(a)||a<0||a>left){alert2("Raqam 0 se "+n(left)+" ke darmiyan honi chahiye");return}
 if(a>0)c.pay.push({d:mm+"-"+String(new Date().getDate()).padStart(2,"0"),a});
 save();render();
}
function mon(){
 const rows=D.map(c=>{const r=recv(c,mm),due=Math.min(c.monthly,rem(c)+r);return{c,r,due,left:Math.max(0,due-r)}}).filter(x=>x.due>0);
 const S=f=>rows.reduce((a,x)=>a+f(x),0),E=S(x=>x.due),R=S(x=>x.r),L=S(x=>x.left),P=S(x=>x.r*prof(x.c)/x.c.total);
 const ms={};D.forEach(c=>c.pay.forEach(p=>{const m=p.d.slice(0,7);ms[m]=ms[m]||{r:0,p:0};ms[m].r+=p.a;ms[m].p+=p.a*prof(c)/c.total}));
 const keys=Object.keys(ms).sort().reverse();
 return '<h1>Mahana Hisab</h1><div class="mn"><button class="s" onclick="mm=shift(mm,-1);render()">‹</button><b>'+ML(mm)+'</b><button class="s" onclick="mm=shift(mm,1);render()">›</button></div>'+
 '<div class="g"><div class="c"><div class="k">Is Month Ki Qist</div><div class="v">'+n(E)+'</div></div><div class="c"><div class="k">Profit (wasooli par)</div><div class="v pos">'+n(P)+'</div></div>'+
 '<div class="c rb"><div class="k">Received</div><div class="v bl">'+n(R)+'</div></div><div class="c rr"><div class="k">Remaining</div><div class="v neg">'+n(L)+'</div></div></div>'+
 '<div class="sec">CUSTOMERS ('+rows.length+' customers)</div>'+
 (rows.map(x=>'<div class="c item rb" onclick="sel=\''+x.c.id+'\';tab=\'det\';render()"><div class="row"><div><b>'+esc(x.c.name)+'</b> <span class="k">'+esc(x.c.product)+'</span><div class="k">Qist '+n(x.due)+' · Received '+n(x.r)+' · Remaining '+n(x.left)+'</div></div><div style="text-align:right"><div class="bl"><b>'+n(x.r)+'</b></div><span class="tag">Wasool</span></div></div>'+
 '<div class="row" style="margin-top:8px" onclick="event.stopPropagation()"><input id="mp-'+x.c.id+'" type="number" min="0" max="'+x.left+'" inputmode="numeric" placeholder="Wasooli amount" value="'+x.left+'" style="max-width:125px;padding:8px"><button style="padding:8px" onclick="saveMonthPayment(\''+x.c.id+'\')">Save</button></div>'+
 '<div class="fl" onclick="event.stopPropagation()"><button class="s" onclick="contactCustomer(\''+x.c.id+'\',\'wa\')">WhatsApp</button><button class="s" onclick="contactCustomer(\''+x.c.id+'\',\'call\')">Call</button><button class="s" onclick="contactCustomer(\''+x.c.id+'\',\'sms\')">SMS</button><button class="s" onclick="customerReceipt(\''+x.c.id+'\')">رسید PDF</button></div></div>').join('')||'<p class="k">Is month koi qist nahi</p>')+
 (keys.length?'<div class="sec">SAB MAHINE</div><div class="c"><table><tr class="k"><td>Month</td><td align=right>Received</td><td align=right>Profit</td></tr>'+keys.map(m=>'<tr onclick="mm=\''+m+'\';render()" style="cursor:pointer"><td>'+ML(m)+'</td><td align=right class="bl">'+n(ms[m].r)+'</td><td align=right class="pos">'+n(ms[m].p)+'</td></tr>').join('')+'</table></div>':'');
}
'''
s = s.replace('document.querySelectorAll("nav button").forEach', patch + '\ndocument.querySelectorAll("nav button").forEach', 1)
html.write_text(s, encoding="utf-8")
java = root / "app/src/main/java/com/qistmanager/app/MainActivity.java"
j = java.read_text(encoding="utf-8")
j = j.replace('webView.setWebViewClient(new WebViewClient());', 'webView.setWebViewClient(new WebViewClient() { @Override public boolean shouldOverrideUrlLoading(WebView view, String url) { if (url.startsWith("tel:") || url.startsWith("sms:") || url.startsWith("https://wa.me/")) { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url))); return true; } return false; } });')
j = j.replace('import android.graphics.Color;', 'import android.graphics.Color;\nimport android.graphics.pdf.PdfDocument;\nimport android.view.Gravity;\nimport android.view.View;\nimport android.widget.TextView;\nimport org.json.JSONObject;')
j = j.replace('private static final int OPEN_BACKUP = 7102;', 'private static final int OPEN_BACKUP = 7102;\n    private static final int CREATE_RECEIPT = 7103;')
j = j.replace('private String pendingBackup;', 'private String pendingBackup;\n    private JSONObject pendingReceipt;')
j = j.replace('@JavascriptInterface public void saveBackup(String json) { runOnUiThread(() -> beginSave(json)); }', '@JavascriptInterface public void saveBackup(String json) { runOnUiThread(() -> beginSave(json)); }\n            @JavascriptInterface public void createReceipt(String json) { runOnUiThread(() -> beginReceipt(json)); }\n            @JavascriptInterface public void openContact(String kind, String number) { runOnUiThread(() -> launchContact(kind, number)); }')
methods = r'''
    private void beginReceipt(String json) {
        try {
            pendingReceipt = new JSONObject(json);
            Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT);
            intent.addCategory(Intent.CATEGORY_OPENABLE);
            intent.setType("application/pdf");
            intent.putExtra(Intent.EXTRA_TITLE, "Qist-Receipt-" + System.currentTimeMillis() + ".pdf");
            startActivityForResult(intent, CREATE_RECEIPT);
        } catch (Exception e) { Toast.makeText(this, "Receipt could not be prepared", Toast.LENGTH_LONG).show(); }
    }
    private void writeReceipt(Uri uri) {
        PdfDocument pdf = new PdfDocument();
        try {
            int pageWidth = 595, margin = 42;
            TextView view = new TextView(this);
            view.setTextDirection(View.TEXT_DIRECTION_RTL);
            view.setGravity(Gravity.RIGHT);
            view.setTextAlignment(View.TEXT_ALIGNMENT_VIEW_END);
            view.setTextSize(19);
            view.setTextColor(Color.BLACK);
            view.setPadding(18, 24, 18, 24);
            String content = "رسید\\n\\n" +
                "نام گاہک: " + pendingReceipt.optString("name", "") + "\\n\\n" +
                "پیشگی رقم: " + String.format(Locale.US, "%,d", pendingReceipt.optLong("down")) + " روپے\\n\\n" +
                "کل طے شدہ رقم: " + String.format(Locale.US, "%,d", pendingReceipt.optLong("given")) + " روپے\\n\\n" +
                "اب تک وصول شدہ رقم: " + String.format(Locale.US, "%,d", pendingReceipt.optLong("received")) + " روپے\\n\\n" +
                "بقایا رقم: " + String.format(Locale.US, "%,d", pendingReceipt.optLong("remaining")) + " روپے\\n\\n" +
                "تاریخ: " + pendingReceipt.optString("date", "");
            view.setText(content);
            int width = pageWidth - margin * 2;
            view.measure(View.MeasureSpec.makeMeasureSpec(width, View.MeasureSpec.EXACTLY), View.MeasureSpec.makeMeasureSpec(0, View.MeasureSpec.UNSPECIFIED));
            int height = Math.max(360, view.getMeasuredHeight() + margin * 2);
            PdfDocument.PageInfo info = new PdfDocument.PageInfo.Builder(pageWidth, height, 1).create();
            PdfDocument.Page page = pdf.startPage(info);
            view.layout(0, 0, width, view.getMeasuredHeight());
            page.getCanvas().drawColor(Color.WHITE);
            page.getCanvas().save();
            page.getCanvas().translate(margin, margin);
            view.draw(page.getCanvas());
            page.getCanvas().restore();
            pdf.finishPage(page);
            try (OutputStream out = getContentResolver().openOutputStream(uri)) { pdf.writeTo(out); }
            Toast.makeText(this, "اردو رسید محفوظ ہوگئی", Toast.LENGTH_LONG).show();
        } catch (Exception e) { Toast.makeText(this, "PDF save failed", Toast.LENGTH_LONG).show(); }
        finally { pdf.close(); pendingReceipt = null; }
    }
'''
j = j.replace('    @Override protected void onActivityResult', methods + '\n    @Override protected void onActivityResult')
j = j.replace('        if (requestCode == CREATE_BACKUP) {', '        if (requestCode == CREATE_RECEIPT) {\n            if (resultCode == RESULT_OK && data != null && data.getData() != null && pendingReceipt != null) writeReceipt(data.getData()); else pendingReceipt = null;\n        } else if (requestCode == CREATE_BACKUP) {')
java.write_text(j, encoding="utf-8")
print("Monthly features and Urdu PDF receipt patched")


# Fix customer phone storage and native contact intents.
s = s.replace(
    '\${f("Product","fp",c.product,"text")}',
    '\${f("Product","fp",c.product,"text")}\${f("Phone number (Pakistan format)","fphone",c.phone||"","tel")}'
)
s = s.replace(
    'const o={name,product:$("#fp").value.trim(),cost:val("fc")',
    'const o={name,product:$("#fp").value.trim(),phone:$("#fphone").value.trim(),cost:val("fc")'
)
a = s.index("function contactCustomer(")
b = s.index("function customerReceipt(", a)
s = s[:a] + r'''function contactCustomer(id,kind){
 const c=D.find(x=>x.id===id);if(!c)return;
 const p=String(c.phone||"").trim();
 if(!p){alert2("Pehle Edit mein customer ka phone number add karein");sel=id;edit=id;tab="add";render();return}
 if(window.Android&&Android.openContact){Android.openContact(kind,p);return}
 alert2("Contact feature sirf installed Android app mein kaam karega");
}
''' + s[b:]
a = s.rfind("function mon(){")
b = s.index("function addPay(){", a)
s = s[:a] + r'''function saveMonthPayment(id){
 const c=D.find(x=>x.id===id),el=document.getElementById("mp-"+id);if(!c||!el)return;
 const a=Number(el.value),already=recv(c,mm),due=Math.min(c.monthly,rem(c)+already),left=Math.max(0,due-already);
 if(!Number.isFinite(a)||a<0||a>left){alert2("Raqam 0 se "+n(left)+" ke darmiyan honi chahiye");return}
 if(a>0){const dt=document.getElementById("md-"+id);c.pay.push({d:(dt&&dt.value)||mm+"-01",a});}
 save();render();
}
function mon(){
 const rows=D.map(c=>{const r=recv(c,mm),due=Math.min(c.monthly,rem(c)+r);return{c,r,due,left:Math.max(0,due-r)}}).filter(x=>x.due>0);
 const S=f=>rows.reduce((a,x)=>a+f(x),0),E=S(x=>x.due),R=S(x=>x.r),L=S(x=>x.left),P=S(x=>x.r*prof(x.c)/Math.max(1,x.c.total));
 const ms={};D.forEach(c=>c.pay.forEach(p=>{const m=p.d.slice(0,7);ms[m]=ms[m]||{r:0,p:0};ms[m].r+=p.a;ms[m].p+=p.a*prof(c)/Math.max(1,c.total)}));
 const keys=Object.keys(ms).sort().reverse();
 return '<h1>Mahana Hisab</h1><div class="mn"><button class="s" onclick="mm=shift(mm,-1);render()">‹</button><b>'+ML(mm)+'</b><button class="s" onclick="mm=shift(mm,1);render()">›</button></div>'+
 '<div class="g"><div class="c"><div class="k">Is Month Ki Qist</div><div class="v">'+n(E)+'</div></div><div class="c"><div class="k">Profit (wasooli par)</div><div class="v pos">'+n(P)+'</div></div>'+
 '<div class="c rb"><div class="k">Received</div><div class="v bl">'+n(R)+'</div></div><div class="c rr"><div class="k">Remaining</div><div class="v neg">'+n(L)+'</div></div></div>'+
 '<div class="sec">CUSTOMERS ('+rows.filter(x=>x.r>0).length+' received · '+rows.filter(x=>x.r===0).length+' zero received)</div>'+
 (rows.map(x=>'<div class="c item rb" onclick="sel=\''+x.c.id+'\';tab=\'det\';render()"><div class="row"><div><b>'+esc(x.c.name)+'</b> <span class="k">'+esc(x.c.product)+'</span><div class="k">Qist '+n(x.due)+' · Received '+n(x.r)+' · Remaining '+n(x.left)+'</div></div><div style="text-align:right"><div class="bl"><b>'+n(x.r)+'</b></div><span class="tag">Wasool</span></div></div>'+
 '<div class="row" style="margin-top:8px" onclick="event.stopPropagation()"><input id="mp-'+x.c.id+'" type="number" min="0" max="'+x.left+'" inputmode="numeric" placeholder="Wasooli amount" value="'+x.r+'" style="max-width:130px;padding:8px"><input id="md-'+x.c.id+'" type="date" value="'+mm+'-'+String(new Date().getDate()).padStart(2,"0")+'" style="max-width:145px;padding:8px"><button style="padding:8px" onclick="saveMonthPayment(\''+x.c.id+'\')">Save</button></div>'+
 '<div class="fl" onclick="event.stopPropagation()"><button class="s" onclick="contactCustomer(\''+x.c.id+'\',\'wa\')">WhatsApp</button><button class="s" onclick="contactCustomer(\''+x.c.id+'\',\'call\')">Call</button><button class="s" onclick="contactCustomer(\''+x.c.id+'\',\'sms\')">SMS</button><button class="s" onclick="customerReceipt(\''+x.c.id+'\')">رسید PDF</button></div></div>').join('')||'<p class="k">Is month koi qist nahi</p>')+
 (keys.length?'<div class="sec">SAB MAHINE</div><div class="c"><table><tr class="k"><td>Month</td><td align=right>Received</td><td align=right>Profit</td></tr>'+keys.map(m=>'<tr onclick="mm=\''+m+'\';render()" style="cursor:pointer"><td>'+ML(m)+'</td><td align=right class="bl">'+n(ms[m].r)+'</td><td align=right class="pos">'+n(ms[m].p)+'</td></tr>').join('')+'</table></div>':'');
}
''' + s[b:]
html.write_text(s, encoding="utf-8")
s = s.replace("</script>", """
function contactCustomer(id,kind){
 const c=D.find(x=>x.id===id);if(!c)return;
 const p=String(c.phone||"").trim();
 if(!p){alert2("Pehle Edit mein customer ka phone number add karein");sel=id;edit=id;tab="add";render();return}
 if(window.Android&&Android.openContact){Android.openContact(kind,p);return}
 alert2("Contact feature sirf installed Android app mein kaam karega");
}
function customerReceipt(id){
 const c=D.find(x=>x.id===id);if(!c)return;
 const data={name:c.name,down:c.down||0,given:c.total||0,received:got(c),remaining:rem(c),date:new Date().toLocaleDateString("ur-PK")};
 if(window.Android&&Android.createReceipt){Android.createReceipt(JSON.stringify(data));return}
 alert2("PDF receipt ke liye app ka naya version install karein");
}
</script>""")
needle='@JavascriptInterface public void createReceipt(String json) { runOnUiThread(() -> beginReceipt(json)); }'
j = j.replace(needle, needle + '\n            @JavascriptInterface public void openContact(String kind, String number) { runOnUiThread(() -> launchContact(kind, number)); }')
java_marker='    private void beginReceipt(String json) {'
launch = r'''
    private void launchContact(String kind, String rawNumber) {
        try {
            String digits = rawNumber == null ? "" : rawNumber.trim().replaceAll("[^0-9+]", "");
            if (digits.startsWith("0")) digits = "92" + digits.substring(1);
            else if (digits.startsWith("3")) digits = "92" + digits;
            if (digits.isEmpty()) { Toast.makeText(this, "Phone number missing", Toast.LENGTH_SHORT).show(); return; }
            Intent intent;
            if ("call".equals(kind)) intent = new Intent(Intent.ACTION_DIAL, Uri.parse("tel:" + digits));
            else if ("sms".equals(kind)) intent = new Intent(Intent.ACTION_SENDTO, Uri.parse("smsto:" + digits));
            else intent = new Intent(Intent.ACTION_VIEW, Uri.parse("https://wa.me/" + digits.replace("+", "")));
            startActivity(intent);
        } catch (Exception e) { Toast.makeText(this, "Required app is not available", Toast.LENGTH_LONG).show(); }
    }

'''
j = j.replace(java_marker, launch + java_marker)
java.write_text(j, encoding="utf-8")

print('Fixed customer phone field and native contact buttons')
