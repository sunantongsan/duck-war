package th.sajja.stories;

import java.io.*;
import java.net.*;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.Properties;

/** Accesses only build-listed files. Published cache entries are content addressed. */
final class MediaStore {
    private final File directory;
    private final Properties catalog;
    private final String[] origins;
    private int preferred;

    MediaStore(File directory, Properties catalog, String... origins) {
        this.directory=directory;
        this.catalog=catalog;
        this.origins=origins.clone();
    }

    private File local(String path) {
        String value=catalog.getProperty(path);
        if (value==null) throw new IllegalArgumentException("Unknown media");
        return new File(directory,value.split(" ")[1]);
    }

    boolean cached(String path) {
        return catalog.containsKey(path) && local(path).isFile();
    }

    synchronized File get(String path) throws IOException {
        File target=local(path);
        if (target.isFile()) return target;
        if (!directory.isDirectory() && !directory.mkdirs()) throw new IOException("Storage unavailable");
        int size=Integer.parseInt(catalog.getProperty(path).split(" ")[0]);
        File partial=new File(directory,target.getName()+".part");
        IOException last=new IOException("Media unavailable");
        for(int n=0;n<origins.length;n++){
            int origin=(preferred+n)%origins.length;
            try {
                if (partial.length()!=size) fetch(new URL(origins[origin]+path),partial,size);
                if(!digest(partial).equals(target.getName())){
                    Files.deleteIfExists(partial.toPath());
                    throw new IOException("Incorrect media hash");
                }
                Files.move(partial.toPath(),target.toPath(),StandardCopyOption.ATOMIC_MOVE);
                preferred=origin;
                return target;
            }catch(IOException failed){ last=failed; }
        }
        throw last;
    }

    private static void fetch(URL url,File partial,int size)throws IOException{
        long offset=partial.length();
        if(offset>=size){Files.deleteIfExists(partial.toPath());offset=0;}
        HttpURLConnection con=(HttpURLConnection)url.openConnection();
        con.setConnectTimeout(4500);con.setReadTimeout(10000);con.setInstanceFollowRedirects(false);
        con.setRequestProperty("Accept-Encoding","identity");
        if(offset>0)con.setRequestProperty("Range","bytes="+offset+"-");
        try{
            int code=con.getResponseCode();
            boolean append=code==206;
            if(append){
                String expected="bytes "+offset+"-"+(size-1)+"/"+size;
                if(!expected.equals(con.getHeaderField("Content-Range")))throw new IOException("Invalid range");
            }else if(code==200){offset=0;}else throw new IOException("HTTP "+code);
            long length=con.getContentLengthLong();
            if(length>=0 && length!=size-offset)throw new IOException("Unexpected length");
            try(InputStream in=con.getInputStream();OutputStream out=new FileOutputStream(partial,append)){
                byte[] buf=new byte[16384];int n;long position=offset;
                while((n=in.read(buf))!=-1){
                    position+=n;
                    if(position>size)throw new IOException("Oversized media");
                    out.write(buf,0,n);
                }
                if(position!=size)throw new EOFException("Partial download");
            }
        }finally{con.disconnect();}
    }

    static String digest(File file)throws IOException{
        try{
            MessageDigest sha=MessageDigest.getInstance("SHA-256");
            try(InputStream in=new FileInputStream(file)){
                byte[] buf=new byte[16384];int n;
                while((n=in.read(buf))!=-1)sha.update(buf,0,n);
            }
            StringBuilder hex=new StringBuilder();
            for(byte b:sha.digest())hex.append(String.format(java.util.Locale.ROOT,"%02x",b&255));
            return hex.toString();
        }catch(NoSuchAlgorithmException impossible){throw new AssertionError(impossible);}
    }
}
