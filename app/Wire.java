package org.emeraldduo.fieldguide;
import java.io.*;

// Only integers supplied by the emulator cross into JS; no app-provided strings.
final class Wire {
 static final String IDLE="EmeraldLive.idle()";
 static final String PENDING="EmeraldLive.pending()";
 static final String FIELD_UNAVAILABLE="EmeraldLive.fieldUnavailable()";
 private final byte[] payload=new byte[164], prev=new byte[164];
 private final byte[] caught=new byte[49], prevCaught=new byte[49];
 private static final String HEX="0123456789abcdef";
 private long last=Long.MIN_VALUE;
 private boolean lastHadDex;
 String read(DataInputStream in) throws IOException {
  long code=Long.reverseBytes(in.readLong());
  if(code==-2||code==-6){
   int len=code==-6?164:160;
   in.readFully(payload,0,len);
   boolean same=last==code;
   for(int i=0;same&&i<len;i++)same=prev[i]==payload[i];
   if(same)return null;
   System.arraycopy(payload,0,prev,0,len);last=code;
   StringBuilder b=new StringBuilder(690);b.append("EmeraldLive.fight([");
   for(int i=0;i<len;i++){if(i>0)b.append(',');b.append(255&payload[i]);}
   return b.append("])").toString();
  }
  boolean hasDex=code==-5;
  if(hasDex){
   code=Long.reverseBytes(in.readLong());
   if(code<0)throw new IOException("Invalid dex map token");
   in.readFully(caught);
  }
  if(code < -4)throw new IOException("Unknown frame");
  if(code==last&&hasDex==lastHadDex&&(!hasDex||java.util.Arrays.equals(caught,prevCaught)))return null;
  last=code;lastHadDex=hasDex;
  if(hasDex)System.arraycopy(caught,0,prevCaught,0,caught.length);
  if(code==-1)return IDLE;  // Older v3 core, ambiguous.
  if(code==-3)return PENDING;
  if(code==-4)return FIELD_UNAVAILABLE;
  StringBuilder b=new StringBuilder(136).append("EmeraldLive.map(")
    .append(code&65535).append(',').append((code>>>16)&255).append(',')
    .append((code>>>24)&255).append(',').append(code>>>32);
  if(hasDex){
   b.append(",\"");
   for(byte v:caught)b.append(HEX.charAt((v&255)>>>4)).append(HEX.charAt(v&15));
   b.append('"');
  }
  return b.append(')').toString();
 }
}
