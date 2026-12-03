package th.sajja.stories;

import com.sun.net.httpserver.HttpServer;
import java.net.*;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.atomic.AtomicInteger;

/** Local integration check for interrupted, cached, mirrored and corrupt responses. */
public final class MediaStoreCheck {
    public static void main(String[] args)throws Exception{
        Path base=Files.createTempDirectory("sajja-media-check");
        byte[] bytes=new byte[9000];new Random(4).nextBytes(bytes);
        File input=base.resolve("input").toFile();Files.write(input.toPath(),bytes);
        Properties props=new Properties();String key="v1/story/0.webp";
        props.put(key,bytes.length+" "+MediaStore.digest(input));
        AtomicInteger calls=new AtomicInteger();
        HttpServer server=HttpServer.create(new InetSocketAddress("127.0.0.1",0),0);
        server.createContext("/good/",x->{
            int call=calls.incrementAndGet();
            String range=x.getRequestHeaders().getFirst("Range");
            int n=range==null?0:Integer.parseInt(range.substring(6,range.length()-1));
            if(n>0)x.getResponseHeaders().set("Content-Range","bytes "+n+"-"+(bytes.length-1)+"/"+bytes.length);
            x.sendResponseHeaders(n>0?206:200,bytes.length-n);
            try(OutputStream out=x.getResponseBody()){out.write(bytes,n,call==1?3500:bytes.length-n);}finally{x.close();}
        });
        server.createContext("/bad/",x->{x.sendResponseHeaders(200,bytes.length);try(OutputStream out=x.getResponseBody()){out.write(new byte[bytes.length]);}});
        server.start();String url="http://127.0.0.1:"+server.getAddress().getPort();
        try{
            File dir=base.resolve("cache").toFile();MediaStore store=new MediaStore(dir,props,url+"/good/");
            try{store.get(key);throw new AssertionError("Partial response accepted");}catch(IOException expected){}
            if(store.cached(key))throw new AssertionError("Partial cache published");
            File part=new File(dir,MediaStore.digest(input)+".part");
            if(part.length()!=3500)throw new AssertionError("Partial bytes not retained");
            if(!Arrays.equals(bytes,Files.readAllBytes(store.get(key).toPath())))throw new AssertionError();
            MediaStore mirror=new MediaStore(base.resolve("second").toFile(),props,url+"/bad/",url+"/good/");
            if(!Arrays.equals(bytes,Files.readAllBytes(mirror.get(key).toPath())))throw new AssertionError();
            try{store.get("../bad");throw new AssertionError("Unknown key accepted");}catch(IllegalArgumentException expected){}
            server.stop(0);
            MediaStore offline=new MediaStore(dir,props,url+"/dead/");
            if(!offline.cached(key)||!Arrays.equals(bytes,Files.readAllBytes(offline.get(key).toPath())))throw new AssertionError();
            if(calls.get()!=3)throw new AssertionError();
            System.out.println("PASS: resumed range, SHA-256, mirror, persistent offline cache, unknown key");
        }finally{server.stop(0);}
    }
}
