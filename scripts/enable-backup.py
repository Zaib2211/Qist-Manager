from pathlib import Path

root = Path("QistManager-Android")
html = root / "app/src/main/assets/index.html"
s = html.read_text(encoding="utf-8")
start = s.index("function more(){")
end = s.index('\ndocument.querySelectorAll("nav button")', start)
backup = r'''function more(){return `<h1>Backup</h1>
 <div class="c"><div class="row"><b>Automatic phone backup</b><span class="tag">ON</span></div><p class="k">Har tabdeeli isi phone par automatically save hoti hai. App data clear ya app uninstall karne se yeh copy mit sakti hai.</p></div>
 <div class="c" style="margin-top:10px"><b>Backup file save karein</b><p class="k">File phone ke Downloads mein save karein, ya Android save window mein Google Drive select karke cloud copy bana lein.</p><button onclick="exp()">Save backup to phone / Google Drive</button>
 <label>Purani backup file restore karein</label><input type="file" id="backupFile" accept=".json,application/json,text/plain" onchange="restoreFile(this.files&&this.files[0])"><p class="k">File phone ya Google Drive se select ki ja sakti hai. Restore karne se mojooda records replace ho jayenge.</p></div>
 <div class="c" style="margin-top:10px"><b>Text backup (optional)</b><label>Backup text</label><textarea id="imp" style="width:100%;height:75px;padding:10px;border:1px solid var(--bd);border-radius:10px;background:var(--card);color:var(--tx)"></textarea><div style="margin-top:10px"><button class="s" onclick="imp()">Restore from text</button></div></div>
 <div class="c" style="margin-top:12px"><button class="d" onclick="if(confirmed('rs')){D=SEED.map(r=>({id:r[0],name:r[1],product:r[2],cost:r[3],down:r[4],monthly:r[5],months:r[6],total:r[7],paid:r[8],pay:[]}));save();render()}">Original data par reset</button></div>`}
function backupPayload(){return JSON.stringify({app:"Qist Manager",version:1,exportedAt:new Date().toISOString(),customers:D},null,2)}
function exp(){const t=backupPayload();if(window.Android&&Android.saveBackup){Android.saveBackup(t);return}const blob=new Blob([t],{type:"application/json"}),url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download="Qist-Manager-Backup-"+new Date().toISOString().slice(0,10)+".json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1500)}
function applyBackup(raw){const x=JSON.parse(raw),records=Array.isArray(x)?x:x&&Array.isArray(x.customers)?x.customers:null;if(!records||records.some(c=>!c||typeof c!=="object"||!c.id||!c.name))throw Error("invalid");if(!confirm("Restore se mojooda tamam records replace ho jayenge. Kya aap jari rakhna chahte hain?"))return;D=records;save();tab="home";sel=null;render();alert2("Backup restore ho gaya")}
function restoreFile(file){if(!file)return;const reader=new FileReader();reader.onload=()=>{try{applyBackup(reader.result)}catch(e){alert2("Backup file galat ya kharab hai")}};reader.onerror=()=>alert2("File read nahi ho saki");reader.readAsText(file)}
function imp(){try{applyBackup($("#imp").value)}catch(e){alert2("Backup text galat hai")}}'''
s = s[:start] + backup + s[end:]
html.write_text(s, encoding="utf-8")

java = root / "app/src/main/java/com/qistmanager/app/MainActivity.java"
java.write_text(r'''package com.qistmanager.app;

import android.app.Activity;
import android.os.Bundle;
import android.content.Intent;
import android.net.Uri;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.view.Window;
import android.graphics.Color;
import android.widget.Toast;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

public class MainActivity extends Activity {
    private static final int CREATE_BACKUP = 7101;
    private static final int OPEN_BACKUP = 7102;
    private WebView webView;
    private String pendingBackup;
    private ValueCallback<Uri[]> fileCallback;

    @Override protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        Window window = getWindow();
        window.setStatusBarColor(Color.rgb(246, 245, 241));
        window.setNavigationBarColor(Color.rgb(246, 245, 241));
        window.getDecorView().setSystemUiVisibility(android.view.View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR | android.view.View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR);
        webView = new WebView(this);
        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setDatabaseEnabled(true);
        settings.setAllowFileAccess(true);
        settings.setAllowContentAccess(true);
        settings.setJavaScriptCanOpenWindowsAutomatically(false);
        settings.setSupportMultipleWindows(false);
        webView.addJavascriptInterface(new Object() {
            @JavascriptInterface public void saveBackup(String json) { runOnUiThread(() -> beginSave(json)); }
        }, "Android");
        webView.setWebViewClient(new WebViewClient());
        webView.setWebChromeClient(new WebChromeClient() {
            @Override public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback, FileChooserParams params) {
                if (fileCallback != null) fileCallback.onReceiveValue(null);
                fileCallback = callback;
                Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);
                intent.addCategory(Intent.CATEGORY_OPENABLE);
                intent.setType("*/*");
                intent.putExtra(Intent.EXTRA_MIME_TYPES, new String[]{"application/json", "text/plain", "application/octet-stream"});
                startActivityForResult(intent, OPEN_BACKUP);
                return true;
            }
        });
        webView.setOverScrollMode(WebView.OVER_SCROLL_NEVER);
        setContentView(webView);
        webView.loadUrl("file:///android_asset/index.html");
    }

    private void beginSave(String json) {
        pendingBackup = json;
        String date = new SimpleDateFormat("yyyy-MM-dd", Locale.US).format(new Date());
        Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT);
        intent.addCategory(Intent.CATEGORY_OPENABLE);
        intent.setType("application/json");
        intent.putExtra(Intent.EXTRA_TITLE, "Qist-Manager-Backup-" + date + ".json");
        startActivityForResult(intent, CREATE_BACKUP);
    }

    @Override protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == CREATE_BACKUP) {
            if (resultCode == RESULT_OK && data != null && data.getData() != null && pendingBackup != null) {
                try (OutputStream out = getContentResolver().openOutputStream(data.getData())) {
                    out.write(pendingBackup.getBytes(StandardCharsets.UTF_8));
                    Toast.makeText(this, "Backup file saved", Toast.LENGTH_LONG).show();
                } catch (Exception e) { Toast.makeText(this, "Backup save failed", Toast.LENGTH_LONG).show(); }
            }
            pendingBackup = null;
        } else if (requestCode == OPEN_BACKUP && fileCallback != null) {
            Uri[] result = resultCode == RESULT_OK && data != null && data.getData() != null ? new Uri[]{data.getData()} : null;
            fileCallback.onReceiveValue(result);
            fileCallback = null;
        }
    }

    @Override public void onBackPressed() {
        if (webView != null && webView.canGoBack()) webView.goBack(); else super.onBackPressed();
    }

    @Override protected void onDestroy() {
        if (fileCallback != null) { fileCallback.onReceiveValue(null); fileCallback = null; }
        if (webView != null) { webView.destroy(); webView = null; }
        super.onDestroy();
    }
}
''', encoding="utf-8")
print("Patched Qist Manager HTML and Android backup bridge")
