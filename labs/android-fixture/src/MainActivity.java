package io.zt.fixture;

import android.app.Activity;
import android.content.SharedPreferences;
import android.os.Bundle;
import android.util.Log;

public class MainActivity extends Activity {
    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        SharedPreferences p = getSharedPreferences("session", MODE_PRIVATE);
        String token = p.getString("token", "none");
        Log.i("fixture", "session token " + token);
    }
}
