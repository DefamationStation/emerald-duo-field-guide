package org.emeraldduo.fieldguide;
import android.app.Activity;
import android.app.ActivityOptions;
import android.content.Intent;
import android.os.Bundle;
import android.widget.Toast;

/** Open the bottom display without changing or starting RetroArch. */
public final class Play extends Activity {
 protected void onCreate(Bundle b){
   super.onCreate(b);
   try {
     Intent guide=new Intent(this,Field.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
     startActivity(guide,ActivityOptions.makeBasic().setLaunchDisplayId(2).toBundle());
   } catch (Exception e) {
     Toast.makeText(this,"Could not open display 2. This build requires a Retroid Duo.",Toast.LENGTH_LONG).show();
   }
   finish();
 }
}
