package io.zt.fixture;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.database.Cursor;
import android.database.MatrixCursor;
import android.net.Uri;

public class NotesProvider extends ContentProvider {
    @Override public boolean onCreate() { return true; }

    @Override
    public Cursor query(Uri u, String[] proj, String sel, String[] args, String order) {
        MatrixCursor c = new MatrixCursor(new String[]{"_id", "note"});
        c.addRow(new Object[]{1, "planted note: the provider answers anyone"});
        return c;
    }

    @Override public String getType(Uri u) { return "vnd.android.cursor.dir/vnd.fixture.note"; }
    @Override public Uri insert(Uri u, ContentValues v) { return null; }
    @Override public int delete(Uri u, String s, String[] a) { return 0; }
    @Override public int update(Uri u, ContentValues v, String s, String[] a) { return 0; }
}
