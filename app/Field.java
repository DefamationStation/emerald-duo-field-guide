package org.emeraldduo.fieldguide;
import android.app.*;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.net.*;
import android.view.*;
import android.webkit.*;
import java.io.*;
public class Field extends Activity {
 WebView web;
 volatile LocalServerSocket server;
 volatile LocalSocket peer;
 volatile boolean done;
 // A valid map can disappear while Emerald is still running. Only loss of
 // RetroArch's authenticated socket ends the guide session.
 private volatile boolean streaming;
 private static final long RECONNECT_GRACE_MS=1200;
 private final Handler ui=new Handler(Looper.getMainLooper());
 private final Runnable closeAfterDisconnect=new Runnable(){
  public void run(){if(!done&&!isFinishing()&&!streaming)finish();}
 };
 private final Runnable cancelClose=new Runnable(){
  public void run(){ui.removeCallbacks(closeAfterDisconnect);}
 };
 String latest=Wire.IDLE;boolean ready;
 protected void onCreate(Bundle b){
  super.onCreate(b);
  getWindow().addFlags(WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE);
  if(getWindowManager().getDefaultDisplay().getDisplayId()!=2){finish();return;}
  web=new WebView(this);web.setFocusable(false);web.setBackgroundColor(0xff0b1c20);
  web.getSettings().setJavaScriptEnabled(true);web.getSettings().setAllowFileAccess(false);web.getSettings().setAllowContentAccess(false);web.getSettings().setBlockNetworkLoads(true);
  web.setWebViewClient(new WebViewClient(){
   public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){return true;}
   public void onPageFinished(WebView w,String url){ready=true;send(latest);}
  });
  setContentView(web);web.loadUrl("file:///android_asset/index.html#device");
  new Thread(new Runnable(){public void run(){listen();}},"Field").start();
 }
 void send(String frame){
  latest=frame;
  if(ready&&!done)web.evaluateJavascript(frame,null);
 }
 void publish(final String frame){
  ui.post(new Runnable(){public void run(){send(frame);}});
 }
 void disconnected(){
  ui.post(new Runnable(){public void run(){
   if(done||isFinishing()||streaming)return;
   send(Wire.FIELD_UNAVAILABLE);
   ui.removeCallbacks(closeAfterDisconnect);
   ui.postDelayed(closeAfterDisconnect,RECONNECT_GRACE_MS);
  }});
 }
 void listen(){
  try{
   int uid=getPackageManager().getApplicationInfo("com.retroarch",0).uid;
   server=new LocalServerSocket("org.emeraldduo.fieldguide.v3");
   while(!done){
    boolean streamed=false;
    try(LocalSocket socket=server.accept()){
     if(socket.getPeerCredentials().getUid()!=uid)continue;
     peer=socket;DataInputStream in=new DataInputStream(socket.getInputStream());
     Wire wire=new Wire();
     while(!done){
      String frame=wire.read(in);
      if(frame==null)continue;
      if(!streamed){streamed=true;streaming=true;ui.post(cancelClose);}
      publish(frame);
     }
    }catch(IOException e){ /* disconnect */ }
    finally{peer=null;if(streamed){streaming=false;if(!done)disconnected();}}
   }
  }catch(Exception e){if(!done)android.util.Log.e("EmeraldField","Local guide unavailable",e);}
 }
 protected void onDestroy(){done=true;ui.removeCallbacksAndMessages(null);try{if(peer!=null)peer.close();if(server!=null)server.close();}catch(Exception ignored){} if(web!=null)web.destroy();super.onDestroy();}
}
