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
import android.webkit.JavascriptInterface;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.Toast;
import java.util.Set;
import android.content.SharedPreferences;
import org.json.JSONArray;
import org.json.JSONObject;
import java.util.ArrayList;
import java.util.Collections;
import com.google.android.gms.ads.*;
import com.google.android.gms.ads.rewarded.*;
import com.google.android.ump.*;

public final class ReaderActivity extends Activity {
    private static ContentPatches patches;
    private static final java.util.concurrent.atomic.AtomicBoolean checkingPatches = new java.util.concurrent.atomic.AtomicBoolean();
    private WebView web;
    private TextToSpeech speech;
    private volatile boolean ready;
    private SharedPreferences prefs;
    private boolean adBusy;
    private ConsentInformation privacy;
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
        prefs=getSharedPreferences("sajja-listening",MODE_PRIVATE);
        privacy=UserMessagingPlatform.getConsentInformation(this);
        web.addJavascriptInterface(new Device(), "SajjaDevice");
        speech = new TextToSpeech(this, status -> runOnUiThread(() ->
                { ready = (status == TextToSpeech.SUCCESS); emit("sajjaVoicesChanged", ""); }));
        speech.setOnUtteranceProgressListener(new UtteranceProgressListener() {
            @Override public void onStart(String id) {}
            @Override public void onDone(String id) { voiceEvent(id, true); }
            @Override public void onError(String id) { voiceEvent(id, false); }
        });
        if (patches == null) patches = new ContentPatches(new java.io.File(getFilesDir(), "content-v1"), ContentPatches.ORIGIN);
        web.loadUrl(HOME);
        checkPatches();
    }
    private void voiceEvent(String id, boolean ok) {
        if (id == null || !id.matches("[0-9]{1,15}")) return;
        runOnUiThread(() -> { if (web != null) web.evaluateJavascript(
                "window.sajjaVoiceEvent && sajjaVoiceEvent(" + id + "," + ok + ")", null); });
    }
    private void emit(String fn,String args) {
        runOnUiThread(()->{if(web!=null && !isDestroyed())web.evaluateJavascript("window."+fn+" && window."+fn+"("+args+")",null);});
    }
    private static boolean validStory(String key) {
        return key!=null && key.matches("ja-[0-9]{3}|dhp-a-[0-9]{2}-[0-9]{2}|mirror|arrow|lute");
    }
    private boolean offline(Voice v,String lang){
        return v!=null && !v.isNetworkConnectionRequired() && lang.equals(v.getLocale().getLanguage()) &&
          (v.getFeatures()==null||!v.getFeatures().contains(TextToSpeech.Engine.KEY_FEATURE_NOT_INSTALLED));
    }
    private void adEvent(String key,String state){emit("sajjaReward",JSONObject.quote(key)+","+JSONObject.quote(state));}
    private void finishAd(String key,String state){adBusy=false;adEvent(key,state);}
    private void beginReward(String key){
        if(adBusy)return;
        if(prefs.getBoolean("unlock."+key,false)){adEvent(key,"earned");adEvent(key,"closed");return;}
        adBusy=true;
        if(BuildConfig.DEBUG){loadReward(key);return;} // Google demo inventory only in the debug variant.
        privacy.requestConsentInfoUpdate(this,new ConsentRequestParameters.Builder().build(),
            ()->UserMessagingPlatform.loadAndShowConsentFormIfRequired(this,e->{
                if(privacy.canRequestAds())loadReward(key);else finishAd(key,"unavailable");
            }),e->{if(privacy.canRequestAds())loadReward(key);else finishAd(key,"unavailable");});
    }
    private void loadReward(String key){
        if(isFinishing()||isDestroyed()){adBusy=false;return;}
        MobileAds.initialize(this,status->runOnUiThread(()->{
            if(isFinishing()||isDestroyed()){adBusy=false;return;}
            RewardedAd.load(this,BuildConfig.REWARD_UNIT,new AdRequest.Builder().build(),new RewardedAdLoadCallback(){
                @Override public void onAdFailedToLoad(LoadAdError error){finishAd(key,"unavailable");}
                @Override public void onAdLoaded(RewardedAd ad){
                    if(isFinishing()||isDestroyed()||!hasWindowFocus()){finishAd(key,"unavailable");return;}
                    ad.setFullScreenContentCallback(new FullScreenContentCallback(){
                        @Override public void onAdDismissedFullScreenContent(){finishAd(key,"closed");}
                        @Override public void onAdFailedToShowFullScreenContent(AdError error){finishAd(key,"unavailable");}
                    });
                    ad.show(ReaderActivity.this,reward->{
                        if(prefs.edit().putBoolean("unlock."+key,true).commit())adEvent(key,"earned");
                    });
                }
            });
        }));
    }
    private void checkPatches() {
        if (!checkingPatches.compareAndSet(false, true)) return;
        new Thread(() -> {
            boolean ok = true;
            try { patches.refresh(); } catch (Exception unavailable) { ok = false; }
            finally { checkingPatches.set(false); }
            emit("sajjaPatchStatus", patches.revision() + "," + ok);
        }, "sajja-content").start();
    }
    private final class Device {
        @JavascriptInterface public String contentPatch(String key, String lang) {
            if (!validStory(key) || !("th".equals(lang) || "en".equals(lang))) return "";
            return patches.episode(key + "." + lang);
        }
        @JavascriptInterface public String patchImage(String hash) {
            try { return android.util.Base64.encodeToString(patches.image(hash), android.util.Base64.NO_WRAP); }
            catch (java.io.IOException unavailable) { return ""; }
        }
        @JavascriptInterface public int patchRevision() { return patches.revision(); }
        @JavascriptInterface public void syncPatches() { checkPatches(); }

        @JavascriptInterface public String voices(String lang){
            JSONArray list=new JSONArray();
            if(!ready || speech==null)return list.toString();
            try {
                ArrayList<String> names=new ArrayList<>();
                for(Voice v:speech.getVoices()) if(offline(v,lang))names.add(v.getName());
                Collections.sort(names);
                for(String name:names)list.put(name);
            }catch(RuntimeException ignored){}
            return list.toString();
        }
        @JavascriptInterface public void chooseVoice(String lang,String name){
            if(("th".equals(lang)||"en".equals(lang))&&name!=null)
                prefs.edit().putString("voice."+lang,name).apply();
        }
        @JavascriptInterface public String chosenVoice(String lang){return prefs.getString("voice."+lang,"");}
        @JavascriptInterface public void voiceSettings(){
            runOnUiThread(()->{try{startActivity(new Intent("com.android.settings.TTS_SETTINGS"));}catch(ActivityNotFoundException e){
                startActivity(new Intent(android.provider.Settings.ACTION_SETTINGS));}});
        }
        @JavascriptInterface public boolean unlocked(String key){
            return validStory(key) && (key.equals("ja-322")||key.equals("ja-002")||key.equals("mirror")||prefs.getBoolean("unlock."+key,false));
        }
        @JavascriptInterface public void requestReward(String key){
            if(validStory(key))runOnUiThread(()->beginReward(key));
        }
        @JavascriptInterface public void privacySettings(){
            runOnUiThread(()->UserMessagingPlatform.showPrivacyOptionsForm(ReaderActivity.this,e->{}));
        }
        @JavascriptInterface public boolean needsPrivacyOptions(){
            return privacy.getPrivacyOptionsRequirementStatus()==ConsentInformation.PrivacyOptionsRequirementStatus.REQUIRED;
        }
        @JavascriptInterface public boolean speak(String lang, String text, double rate, int id) {
            if (!ready || speech == null || !("th".equals(lang) || "en".equals(lang))
                    || text == null || text.length() > 1800 || id < 0) return false;
            try {
                Voice best = null;
                Set<Voice> voices = speech.getVoices();
                if (voices == null) return false;
                String chosen=prefs.getString("voice."+lang,"");
                for (Voice v : voices) {
                    if (v.isNetworkConnectionRequired() || !lang.equals(v.getLocale().getLanguage())
                            || (v.getFeatures()!=null && v.getFeatures().contains(TextToSpeech.Engine.KEY_FEATURE_NOT_INSTALLED))) continue;
                    if(v.getName().equals(chosen)){best=v;break;}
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
                    || "dhammapanya.org".equals(host) || "commons.wikimedia.org".equals(host) || "creativecommons.org".equals(host) || "www.govinfo.gov".equals(host) || "www.nasa.gov".equals(host) || "science.nasa.gov".equals(host) || "suttacentral.net".equals(host) || "www.dhammatalks.org".equals(host))) return;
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
    @Override protected void onResume() { super.onResume(); if(web != null) { web.onResume(); emit("sajjaVoicesChanged",""); } }
    @Override protected void onDestroy() {

        ready=false;
        if (speech!=null) { speech.stop(); speech.shutdown(); }
        if (web!=null) { web.removeJavascriptInterface("SajjaDevice"); web.destroy(); web=null; }
        super.onDestroy();
    }
}
