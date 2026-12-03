package th.sajja.stories;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import android.speech.tts.Voice;
import android.view.View;
import android.view.WindowInsets;
import android.webkit.JavascriptInterface;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.Toast;
import java.util.Set;
import java.util.Properties;
import java.io.File;
import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import android.util.Base64;

public final class ReaderActivity extends Activity {
    private WebView web;
    private TextToSpeech speech;
    private volatile boolean ready;
    private final ExecutorService downloads=Executors.newSingleThreadExecutor();
    private MediaStore media;
    private static final String HOME = "file:///android_asset/index.html";

    @Override public void onCreate(Bundle saved) {
        super.onCreate(saved);
        FrameLayout frame = new FrameLayout(this);
        frame.setBackgroundColor(Color.rgb(248,246,238));
        frame.setOnApplyWindowInsetsListener((view, insets) -> {
            view.setPadding(insets.getSystemWindowInsetLeft(), insets.getSystemWindowInsetTop(),
                    insets.getSystemWindowInsetRight(), insets.getSystemWindowInsetBottom());
            return insets.consumeSystemWindowInsets();
        });
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR | View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR);
        getWindow().setStatusBarColor(Color.TRANSPARENT);
        getWindow().setNavigationBarColor(Color.TRANSPARENT);
        web = new WebView(this);
        frame.addView(web);
        setContentView(frame);
        web.setBackgroundColor(Color.rgb(248,246,238));
        web.getSettings().setJavaScriptEnabled(true);
        web.getSettings().setDomStorageEnabled(true);
        web.getSettings().setAllowFileAccess(false);
        web.getSettings().setAllowContentAccess(false);
        web.getSettings().setBlockNetworkLoads(true);
        web.getSettings().setMediaPlaybackRequiresUserGesture(false);
        web.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest req) {
                return !HOME.equals(req.getUrl().toString());
            }
        });
        Properties manifest=new Properties();
        try(InputStream input=getAssets().open("archive/media.properties")){manifest.load(input);}
        catch(IOException missing){throw new IllegalStateException("Missing media catalogue",missing);}
        media=new MediaStore(new File(getFilesDir(),"story-media"),manifest,
                "https://game.guardscan.xyz/sajja/media/",
                "https://raw.githubusercontent.com/sunantongsan/wew-app/099eca0c570d46281d21bc14bca1de679020e3a9/media/");
        web.addJavascriptInterface(new Device(), "SajjaDevice");
        speech = new TextToSpeech(this, status -> runOnUiThread(() ->
                ready = (status == TextToSpeech.SUCCESS)));
        speech.setOnUtteranceProgressListener(new UtteranceProgressListener() {
            @Override public void onStart(String id) {}
            @Override public void onDone(String id) { voiceEvent(id, true); }
            @Override public void onError(String id) { voiceEvent(id, false); }
        });
        web.loadUrl(HOME);
    }
    private void voiceEvent(String id, boolean ok) {
        if (id == null || !id.matches("[0-9]{1,15}")) return;
        runOnUiThread(() -> { if (web != null) web.evaluateJavascript(
                "window.sajjaVoiceEvent && sajjaVoiceEvent(" + id + "," + ok + ")", null); });
    }
    private final class Device {
        @JavascriptInterface public boolean hasMedia(String key) {
            return key!=null && media.cached(key);
        }
        @JavascriptInterface public void getMedia(String key,int id,boolean data) {
            if(key==null || key.length()>160 || id<=0 || downloads.isShutdown())return;
            downloads.execute(()->{
                String answer="null";
                try{
                    File file=media.get(key);
                    if(data){
                        String type=key.endsWith(".webp")?"image/webp":"audio/mp4";
                        String encoded=Base64.encodeToString(Files.readAllBytes(file.toPath()),Base64.NO_WRAP);
                        answer="'data:"+type+";base64,"+encoded+"'";
                    }else{answer="true";}
                }catch(IOException | IllegalArgumentException failed){/* The UI offers a retry. */}
                final String result=answer;
                runOnUiThread(()->{if(web!=null)web.evaluateJavascript(
                    "window.sajjaMediaDone && sajjaMediaDone("+id+","+result+")",null);});
            });
        }
        @JavascriptInterface public boolean speak(String lang, String text, double rate, int id) {
            if (!ready || speech == null || !("th".equals(lang) || "en".equals(lang))
                    || text == null || text.length() > 1800 || id < 0) return false;
            try {
                Voice best = null;
                Set<Voice> voices = speech.getVoices();
                if (voices == null) return false;
                for (Voice v : voices) {
                    if (v.isNetworkConnectionRequired() || !lang.equals(v.getLocale().getLanguage())
                            || (v.getFeatures()!=null && v.getFeatures().contains(TextToSpeech.Engine.KEY_FEATURE_NOT_INSTALLED))) continue;
                    if (best==null || v.getQuality()>best.getQuality()) best=v;
                }
                if (best==null || speech.setVoice(best)!=TextToSpeech.SUCCESS) return false;
                speech.setSpeechRate((float)Math.max(0.7,Math.min(1.5,rate)));
                return speech.speak(text, TextToSpeech.QUEUE_FLUSH, new Bundle(), Integer.toString(id))==TextToSpeech.SUCCESS;
            } catch (RuntimeException unavailable) { return false; }
        }
        @JavascriptInterface public void stop() { if (ready && speech != null) speech.stop(); }
        @JavascriptInterface public void openCitation(String url) {
            if (url == null) return;
            Uri link = Uri.parse(url);
            String host = link.getHost();
            if (!"https".equals(link.getScheme()) || link.getUserInfo() != null ||
                    !("84000.org".equals(host) || "ancient-buddhist-texts.net".equals(host)
                    || "dhammapanya.org".equals(host))) return;
            launchSource(link);
        }
        @JavascriptInterface public void openSource(String ref) {
            String path;
            switch (ref) {
                case "MN 61": path="MN/MN61"; break;
                case "SN 36.6": path="SN/SN36_6"; break;
                case "AN 6.55": path="AN/AN6_55"; break;
                default: return;
            }
            launchSource(Uri.parse("https://www.dhammatalks.org/suttas/"+path+".html"));
        }
        private void launchSource(Uri link) {
            Intent intent = new Intent(Intent.ACTION_VIEW, link);
            runOnUiThread(() -> { try { startActivity(intent); } catch (ActivityNotFoundException e) {
                Toast.makeText(ReaderActivity.this,"กรุณาเปิดด้วยเบราว์เซอร์ / Browser unavailable",Toast.LENGTH_SHORT).show(); }});
        }
    }
    @Override public void onBackPressed() {
        web.evaluateJavascript("window.sajjaBack ? sajjaBack() : false",
                handled -> { if (!"true".equals(handled)) finish(); });
    }
    @Override protected void onPause() {
        if (web != null) { web.evaluateJavascript("window.sajjaPause && sajjaPause()", null); web.onPause(); }
        if (ready) speech.stop();
        super.onPause();
    }
    @Override protected void onResume() { super.onResume(); if(web != null) web.onResume(); }
    @Override protected void onDestroy() {
        downloads.shutdownNow();
        ready=false;
        if (speech!=null) { speech.stop(); speech.shutdown(); }
        if (web!=null) { web.removeJavascriptInterface("SajjaDevice"); web.destroy(); web=null; }
        super.onDestroy();
    }
}
