package th.sajja.stories;

import org.json.JSONArray;
import org.json.JSONObject;
import org.json.JSONException;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.security.MessageDigest;
import java.util.HashSet;
import java.util.Iterator;
import java.util.Set;

/** All patch paths are fixed or addressed by digest. The WebView receives only story data. */
final class ContentPatches {
    static final String ORIGIN = "https://raw.githubusercontent.com/sunantongsan/wew-app/main/patches/v1/";
    private static final int LIMIT = 512 * 1024;
    private final File dir;
    private final String origin;
    private volatile JSONObject active;
    private String etag;

    ContentPatches(File dir, String origin) {
        this.dir = dir;
        this.origin = origin;
        active = new JSONObject();
        try {
            JSONObject saved = new JSONObject(readText(new File(dir, "active.json")));
            active = saved.getJSONObject("manifest");
            etag = saved.optString("etag", "");
        } catch (Exception unavailable) { /* The bundled library is always readable. */ }
    }

    int revision() { return active.optInt("revision", 0); }

    String episode(String key) {
        JSONObject episodes = active.optJSONObject("episodes");
        if (episodes == null) return "";
        String hash = episodes.optString(key, "");
        try {
            return validHash(hash) ? readText(new File(dir, hash)) : "";
        } catch (IOException unavailable) { return ""; }
    }

    byte[] image(String hash) throws IOException {
        if (!validHash(hash)) throw new IOException("Invalid image");
        File file = new File(dir, hash);
        if (file.length() > LIMIT) throw new IOException("Image too large");
        byte[] data = Files.readAllBytes(file.toPath());
        if (data.length < 12 || !new String(data, 0, 4, StandardCharsets.US_ASCII).equals("RIFF") ||
            !new String(data, 8, 4, StandardCharsets.US_ASCII).equals("WEBP")) throw new IOException("Invalid WebP");
        return data;
    }

    private static boolean validHash(String hash) {
        return hash != null && hash.matches("[0-9a-f]{64}");
    }

    private static String readText(File file) throws IOException {
        return new String(Files.readAllBytes(file.toPath()), StandardCharsets.UTF_8);
    }

    private HttpURLConnection open(String path) throws IOException {
        HttpURLConnection c = (HttpURLConnection) new URL(origin + path).openConnection();
        c.setInstanceFollowRedirects(false);
        c.setUseCaches(false);
        c.setConnectTimeout(5000);
        c.setReadTimeout(12000);
        return c;
    }

    private static byte[] bytes(HttpURLConnection c) throws IOException {
        if (c.getResponseCode() != 200) throw new IOException("HTTP " + c.getResponseCode());
        try (InputStream in = c.getInputStream(); ByteArrayOutputStream out = new ByteArrayOutputStream()) {
            byte[] buffer = new byte[8192];
            int n;
            while ((n = in.read(buffer)) != -1) {
                if (out.size() + n > LIMIT) throw new IOException("Patch too large");
                out.write(buffer, 0, n);
            }
            return out.toByteArray();
        }
    }

    private void atomicWrite(String name, byte[] value) throws IOException {
        File tmp = File.createTempFile("stage", ".tmp", dir);
        try {
            Files.write(tmp.toPath(), value);
            Files.move(tmp.toPath(), new File(dir, name).toPath(), StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING);
        } finally { Files.deleteIfExists(tmp.toPath()); }
    }

    private void cacheObject(String hash) throws Exception {
        if (!validHash(hash)) throw new IOException("Invalid digest");
        if (new File(dir, hash).isFile()) return;
        HttpURLConnection c = open("objects/" + hash);
        try {
            byte[] content = bytes(c);
            byte[] digest = MessageDigest.getInstance("SHA-256").digest(content);
            for (int i = 0; i < digest.length; i++)
                if ((digest[i] & 255) != Integer.parseInt(hash.substring(2*i, 2*i+2), 16))
                    throw new IOException("Incomplete or invalid patch");
            atomicWrite(hash, content);
        } finally { c.disconnect(); }
    }

    synchronized void refresh() throws Exception {
        if (!dir.isDirectory() && !dir.mkdirs()) throw new IOException("Storage unavailable");
        HttpURLConnection c = open("index.json");
        if (etag != null && !etag.isEmpty()) c.setRequestProperty("If-None-Match", etag);
        try {
            if (c.getResponseCode() == 304) return;
            JSONObject next = new JSONObject(new String(bytes(c), StandardCharsets.UTF_8));
            if (next.getInt("schema") != 1 || next.getInt("revision") <= revision()) return;
            JSONObject episodes = next.getJSONObject("episodes");
            JSONArray images = next.getJSONArray("images");
            if (episodes.length()+images.length() > 5000) throw new IOException("Too many files");
            Set<String> hashes = new HashSet<>();
            for (Iterator<String> keys = episodes.keys(); keys.hasNext();) {
                String key = keys.next();
                if (!key.matches("(?:ja-[0-9]{3}|dhp-a-[0-9]{2}-[0-9]{2}|mirror|arrow|lute)\\.(?:th|en)"))
                    throw new JSONException("Unknown episode key");
                hashes.add(episodes.getString(key));
            }
            for (int i=0; i<images.length(); i++) hashes.add(images.getString(i));
            for (String hash : hashes) cacheObject(hash);
            String tag = c.getHeaderField("ETag");
            JSONObject saved = new JSONObject().put("manifest", next).put("etag", tag == null ? "" : tag);
            atomicWrite("active.json", saved.toString().getBytes(StandardCharsets.UTF_8));
            active = next;
            etag = tag;
        } finally { c.disconnect(); }
    }
}
