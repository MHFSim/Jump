package at.letsjump.game;

import android.app.Activity;
import android.content.Context;
import android.graphics.Color;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.net.wifi.WifiManager;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.Socket;
import java.util.HashMap;
import java.util.Map;

/** Zeigt das mitgelieferte Spiel und verbindet es mit dem lokalen Netz. Es wird nichts aus dem Internet geladen. */
public class MainActivity extends Activity {
    // Interne Adresse: wird nie aufgerufen, sondern immer aus der App beantwortet
    private static final String HOST = "appassets.androidplatform.net", START = "https://" + HOST + "/index.html";
    private static final float MAX_RATIO = 0.64f;          // Tablets: Spielfeld mittig, nie breiter als ein Handy

    private WebView web;
    private byte[] page;
    private final Handler ui = new Handler(Looper.getMainLooper());
    private WifiManager.MulticastLock multicast;
    private final LanFinder finder = new LanFinder();
    private LanServer server;
    private LanClient client;
    private boolean wantSearch;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        if (Build.VERSION.SDK_INT >= 28) {
            WindowManager.LayoutParams lp = getWindow().getAttributes();
            lp.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
            getWindow().setAttributes(lp);
        }
        try { page = readAsset("index.html"); } catch (IOException e) { throw new IllegalStateException(e); }
        WifiManager wm = (WifiManager) getApplicationContext().getSystemService(Context.WIFI_SERVICE);
        if (wm != null) { multicast = wm.createMulticastLock("letsjump"); multicast.setReferenceCounted(false); }

        FrameLayout root = new FrameLayout(this);
        root.setBackgroundColor(Color.rgb(24, 40, 66));
        web = new WebView(this);
        web.setBackgroundColor(Color.rgb(56, 198, 238));
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setTextZoom(100);
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        if ((getApplicationInfo().flags & android.content.pm.ApplicationInfo.FLAG_DEBUGGABLE) != 0) WebView.setWebContentsDebuggingEnabled(true);
        web.addJavascriptInterface(new Bridge(), "LANB");
        web.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
                String p = r.getUrl().getPath();
                if (HOST.equals(r.getUrl().getHost()) && ("/index.html".equals(p) || "/".equals(p))) return answer(200, "OK", "text/html", page);
                return answer(404, "Not Found", "text/plain", new byte[0]);     // nichts anderes laden
            }
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return !HOST.equals(r.getUrl().getHost()); }
            @Override public boolean onRenderProcessGone(WebView v, android.webkit.RenderProcessGoneDetail d) { recreate(); return true; }
        });
        root.addView(web, new FrameLayout.LayoutParams(FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT, Gravity.CENTER));
        root.addOnLayoutChangeListener((v, l, t, r, bo, ol, ot, or, ob) -> {
            int w = r - l, h = bo - t, max = Math.round(h * MAX_RATIO), want = w > max ? max : FrameLayout.LayoutParams.MATCH_PARENT;
            if (web.getLayoutParams().width != want) ui.post(() -> { web.getLayoutParams().width = want; web.requestLayout(); });
        });
        setContentView(root);
        web.loadUrl(START);
        if (Build.VERSION.SDK_INT >= 33) getOnBackInvokedDispatcher().registerOnBackInvokedCallback(android.window.OnBackInvokedDispatcher.PRIORITY_DEFAULT, this::back);
        immersive();
    }

    private static WebResourceResponse answer(int code, String reason, String type, byte[] d) {
        Map<String, String> h = new HashMap<>(); h.put("Cache-Control", "no-store");
        return new WebResourceResponse(type, "utf-8", code, reason, h, new ByteArrayInputStream(d));
    }

    private byte[] readAsset(String n) throws IOException {
        try (InputStream in = getAssets().open(n)) {
            ByteArrayOutputStream b = new ByteArrayOutputStream(); byte[] k = new byte[65536]; int c;
            while ((c = in.read(k)) > 0) b.write(k, 0, c);
            return b.toByteArray();
        }
    }

    // ───────── Zurück-Taste: im Spiel öffnet sie die Pause, im Menü beendet sie die App
    private void back() { web.evaluateJavascript("!!(window.lanBack&&lanBack())", r -> { if (!"true".equals(r)) finish(); }); }
    @SuppressWarnings("deprecation") @Override public void onBackPressed() { back(); }

    @SuppressWarnings("deprecation")
    private void immersive() {
        if (Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(false);
            WindowInsetsController c = getWindow().getInsetsController();
            if (c != null) { c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE); c.hide(WindowInsets.Type.systemBars()); }
        } else getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }
    @Override public void onWindowFocusChanged(boolean f) { super.onWindowFocusChanged(f); if (f) immersive(); }
    @Override protected void onPause() { super.onPause(); web.onPause(); finder.stopSearch(); }
    @Override protected void onResume() { super.onResume(); web.onResume(); if (wantSearch) search(); }
    @Override protected void onDestroy() { stopHost(); leave(); finder.stopSearch(); lock(false); web.destroy(); super.onDestroy(); }

    // ───────── Ereignisse gebündelt ins Spiel geben
    private final Object evLock = new Object();
    private JSONArray events = new JSONArray();
    private boolean posted;
    private void event(Object... e) {
        JSONArray a = new JSONArray(); for (Object o : e) a.put(o);
        synchronized (evLock) { events.put(a); if (posted) return; posted = true; }
        ui.post(() -> {
            String js; synchronized (evLock) { js = events.toString(); events = new JSONArray(); posted = false; }
            // U+2028/2029 sind in JSON erlaubt, in älteren JavaScript-Texten nicht
            web.evaluateJavascript("window.lanEv&&lanEv(" + js.replace("\u2028", "").replace("\u2029", "") + ")", null);
        });
    }

    private void lock(boolean on) { try { if (multicast != null) { if (on) multicast.acquire(); else if (multicast.isHeld()) multicast.release(); } } catch (RuntimeException e) { /* ohne geht es meist auch */ } }

    private void search() { finder.search((ip, info) -> event("f", ip, info)); }

    private synchronized void stopHost() { if (server != null) { finder.stopAnswer(); server.stop(); server = null; lock(false); } }
    private synchronized void leave() { if (client != null) { client.close(); client = null; } }

    /** Mitspieler: über das WLAN verbinden, auch wenn es kein Internet hat und das Handy sonst Mobilfunk nimmt. */
    @SuppressWarnings("deprecation")
    private void bindWifi(Socket s) {
        try {
            ConnectivityManager cm = (ConnectivityManager) getSystemService(Context.CONNECTIVITY_SERVICE);
            if (cm != null) for (Network n : cm.getAllNetworks()) {
                NetworkCapabilities c = cm.getNetworkCapabilities(n);
                if (c != null && c.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) && !c.hasTransport(NetworkCapabilities.TRANSPORT_VPN)) { n.bindSocket(s); return; }
            }
        } catch (IOException | RuntimeException e) { /* normales Netz benutzen */ }
    }

    /** Diese Funktionen ruft das Spiel auf (window.LANB). */
    private final class Bridge {
        @JavascriptInterface public void search(boolean on) { wantSearch = on; if (on) MainActivity.this.search(); else finder.stopSearch(); }
        @JavascriptInterface public String ip() { return LanFinder.myIp(); }
        @JavascriptInterface public String host() {
            stopHost();
            JSONObject o = new JSONObject();
            try {
                LanServer s = new LanServer(page, new LanServer.Listener() {
                    @Override public void onJoin(int c) { }
                    @Override public void onText(int c, String t) { event("t", c, t); }
                    @Override public void onLeave(int c) { event("l", c); }
                });
                int port = s.start(); server = s; lock(true); finder.answer(s);
                o.put("ip", LanFinder.myIp()); o.put("port", port);
            } catch (IOException | JSONException e) { return "{\"ip\":\"\"}"; }
            return o.toString();
        }
        @JavascriptInterface public void stop() { stopHost(); }
        @JavascriptInterface public void info(String js) { LanServer s = server; if (s != null) s.setInfo(js); }
        @JavascriptInterface public void join(String ip, int port, final int gen) {
            leave();
            LanClient c = new LanClient(new LanClient.Listener() {
                @Override public void onOpen(LanClient x) { event("o", gen); }
                @Override public void onText(LanClient x, String t) { event("m", gen, t); }
                @Override public void onClose(LanClient x, String why) { event("c", gen, why); }
            });
            client = c; c.connect(ip, port, MainActivity.this::bindWifi);
        }
        @JavascriptInterface public void leave() { MainActivity.this.leave(); }
        @JavascriptInterface public void send(String t) { LanServer s = server; if (s != null) { s.send(t); return; } LanClient c = client; if (c != null) c.send(t); }
    }
}
