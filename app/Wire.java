package org.emeraldduo.fieldguide;
import java.io.*;

// Only integers supplied by the emulator cross into JS; no app-provided strings.
final class Wire {
 static final String IDLE="EmeraldLive.idle()";
 static final String PENDING="EmeraldLive.pending()";
 static final String FIELD_UNAVAILABLE="EmeraldLive.fieldUnavailable()";
 private final byte[] payload=new byte[160], prev=new byte[160];
 private long last=Long.MIN_VALUE;
 String read(DataInputStream in) throws IOException {
  long code=Long.reverseBytes(in.readLong());
  if(code==-2){
   in.readFully(payload);
   if(last==-2&&java.util.Arrays.equals(prev,payload))return null;
   System.arraycopy(payload,0,prev,0,160);last=code;
   StringBuilder b=new StringBuilder(672);b.append("EmeraldLive.fight([");
   for(int i=0;i<160;i++){if(i>0)b.append(',');b.append(255&payload[i]);}
   return b.append("])").toString();
  }
  if(code < -4)throw new IOException("Unknown frame");
  if(code==last)return null;
  last=code;
  if(code==-1)return IDLE;  // Older v3 core, ambiguous.
  if(code==-3)return PENDING;
  if(code==-4)return FIELD_UNAVAILABLE;
  return "EmeraldLive.map("+(code&65535)+","+((code>>>16)&255)+","+((code>>>24)&255)+","+(code>>>32)+")";
 }
}
