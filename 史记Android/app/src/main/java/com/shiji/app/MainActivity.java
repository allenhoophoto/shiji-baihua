package com.shiji.app;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.graphics.Color;
import android.graphics.Insets;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.Window;
import android.view.WindowInsets;
import android.view.WindowManager;
import android.view.WindowInsetsController;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/**
 * 史记 · 白话史记 —— 单页 WebView 壳。
 * 全部内容在 assets/index.html 内联，完全离线运行。
 */
public class MainActivity extends Activity {

    private static final String INK = "#0E0C0A";
    private static final String PAPER = "#EAE2D2";

    private WebView web;
    private int insetTopDp = 0;
    private int insetBottomDp = 0;
    private boolean ready = false;

    @SuppressLint({"SetJavaScriptEnabled", "AddJavascriptInterface"})
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        Window w = getWindow();
        w.addFlags(WindowManager.LayoutParams.FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS);
        w.setStatusBarColor(Color.TRANSPARENT);
        w.setNavigationBarColor(Color.parseColor(INK));
        if (Build.VERSION.SDK_INT >= 29) {
            w.setStatusBarContrastEnforced(false);
            w.setNavigationBarContrastEnforced(false);
        }
        if (Build.VERSION.SDK_INT >= 30) {
            w.setDecorFitsSystemWindows(false);
        } else {
            w.getDecorView().setSystemUiVisibility(
                    View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN);
        }

        web = new WebView(this);
        web.setBackgroundColor(Color.parseColor(INK));
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowContentAccess(false);
        s.setSupportZoom(false);
        s.setBuiltInZoomControls(false);
        s.setTextZoom(100);          // 不跟随系统字号，保证版面稳定
        s.setCacheMode(WebSettings.LOAD_NO_CACHE);
        s.setMediaPlaybackRequiresUserGesture(true);

        web.addJavascriptInterface(new Bridge(this), "Android");
        web.setVerticalScrollBarEnabled(false);
        web.setHorizontalScrollBarEnabled(false);
        web.setScrollBarStyle(View.SCROLLBARS_INSIDE_OVERLAY);
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.setWebViewClient(new WebViewClient() {
            @Override
            public void onPageFinished(WebView view, String url) {
                ready = true;
                pushInsets();
            }
        });
        web.setWebChromeClient(new WebChromeClient());

        setContentView(web);
        applyInsetsListener();
        applyBarColors(true);         // 初始玄墨
        setStatusBarIcons(true);      // 初始为夜读：浅色图标
        web.loadUrl("file:///android_asset/index.html");
    }

    /** 把系统栏高度以 dp 形式交给 CSS，用 --sat / --sab 撑开安全区。 */
    private void applyInsetsListener() {
        final View decor = getWindow().getDecorView();
        decor.setOnApplyWindowInsetsListener((v, insets) -> {
            int top, bottom;
            if (Build.VERSION.SDK_INT >= 30) {
                Insets bars = insets.getInsets(
                        WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
                top = bars.top;
                bottom = bars.bottom;
            } else {
                top = insets.getSystemWindowInsetTop();
                bottom = insets.getSystemWindowInsetBottom();
            }
            float d = getResources().getDisplayMetrics().density;
            insetTopDp = Math.round(top / d);
            insetBottomDp = Math.round(bottom / d);
            pushInsets();
            if (Build.VERSION.SDK_INT < 30) return insets;
            return insets;
        });
        decor.requestApplyInsets();
    }

    private void pushInsets() {
        if (!ready || web == null) return;
        String js = "document.documentElement.style.setProperty('--sat','" + insetTopDp + "px');"
                + "document.documentElement.style.setProperty('--sab','" + insetBottomDp + "px');";
        web.evaluateJavascript(js, null);
    }

    /** 系统栏底色随主题：玄墨 / 宣纸，避免状态栏出现硬边黑条。 */
    private void applyBarColors(boolean night) {
        Window w = getWindow();
        int c = Color.parseColor(night ? INK : PAPER);
        w.setStatusBarColor(Color.TRANSPARENT);   // 让页面本身垫底，图标外观才好跟随
        w.setNavigationBarColor(c);
    }

    /** 阅读页真全屏开关。 */
    private void applyImmersive(boolean on) {
        if (Build.VERSION.SDK_INT >= 30) {
            WindowInsetsController c = getWindow().getInsetsController();
            if (c != null) {
                if (on) {
                    c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
                    c.hide(WindowInsets.Type.statusBars() | WindowInsets.Type.navigationBars());
                } else {
                    c.show(WindowInsets.Type.statusBars() | WindowInsets.Type.navigationBars());
                }
                getWindow().getDecorView().requestApplyInsets();
                return;
            }
        }
        View decor = getWindow().getDecorView();
        int f = decor.getSystemUiVisibility();
        if (on) {
            f |= View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                    | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_LAYOUT_STABLE;
        } else {
            f &= ~(View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                    | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
        }
        decor.setSystemUiVisibility(f);
    }

    /** 状态栏图标：夜读用浅色图标，日览用深色图标。 */
    private void setStatusBarIcons(boolean night) {
        View decor = getWindow().getDecorView();
        int flags = decor.getSystemUiVisibility();
        if (night) {
            flags &= ~View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;
        } else {
            flags |= View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;
        }
        if (Build.VERSION.SDK_INT >= 26) {
            if (night) {
                flags &= ~View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
            } else {
                flags |= View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
            }
        }
        decor.setSystemUiVisibility(flags);
        if (Build.VERSION.SDK_INT >= 30) {
            android.view.WindowInsetsController c = decor.getWindowInsetsController();
            if (c == null) c = getWindow().getInsetsController();
            if (c != null) {
                int mask = android.view.WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS;
                c.setSystemBarsAppearance(night ? 0 : mask, mask);
            }
        }
    }

    /** 长按选字：系统那排菜单抹掉，交由页面自己的划词气条来决定收不收。 */
    @Override
    public void onActionModeStarted(android.view.ActionMode mode) {
        super.onActionModeStarted(mode);
        try {
            mode.getMenu().clear();
            mode.invalidate();
        } catch (Exception ignored) { }
    }

    /** 返回键：先交给页面路由处理，页面不消费才退出。 */
    @Override
    public void onBackPressed() {
        if (web == null) {
            super.onBackPressed();
            return;
        }
        web.evaluateJavascript("(window.__back && window.__back()) ? 1 : 0", value -> {
            if (!"1".equals(value)) {
                finish();
            }
        });
    }

    @Override
    protected void onPause() {
        super.onPause();
        if (web != null) web.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (web != null) web.onResume();
    }

    @Override
    protected void onDestroy() {
        if (web != null) {
            web.setVisibility(View.GONE);
            web.destroy();
            web = null;
        }
        super.onDestroy();
    }

    /** 页面与原生之间的唯一通道。 */
    public static class Bridge {
        private final MainActivity act;

        Bridge(MainActivity act) {
            this.act = act;
        }

        /** 阅读页真全屏：连状态栏与导航栏一起藏起来，上滑可临时唤出。 */
        @JavascriptInterface
        public void setImmersive(final boolean on) {
            act.runOnUiThread(() -> act.applyImmersive(on));
        }

        @JavascriptInterface
        public void setNight(final boolean night) {
            act.runOnUiThread(() -> {
                act.applyBarColors(night);
                act.setStatusBarIcons(night);
            });
        }

        /** 备份写盘：进度 / 已读 / 书签 / 摘录，返回文件路径。 */
        @JavascriptInterface
        public String exportData(String json) {
            try {
                java.io.File f = new java.io.File(act.getFilesDir(), "shiji-backup.json");
                java.io.FileOutputStream out = new java.io.FileOutputStream(f);
                out.write(json.getBytes("UTF-8"));
                out.close();
                return f.getAbsolutePath();
            } catch (Exception e) {
                return "";
            }
        }

        /** 读回备份：没有文件则返回空串。 */
        @JavascriptInterface
        public String importData() {
            try {
                java.io.File f = new java.io.File(act.getFilesDir(), "shiji-backup.json");
                if (!f.exists()) return "";
                java.io.ByteArrayOutputStream bo = new java.io.ByteArrayOutputStream();
                java.io.FileInputStream in = new java.io.FileInputStream(f);
                byte[] buf = new byte[4096];
                int n;
                while ((n = in.read(buf)) > 0) bo.write(buf, 0, n);
                in.close();
                return new String(bo.toByteArray(), "UTF-8");
            } catch (Exception e) {
                return "";
            }
        }

        /** 复制到系统剪贴板。 */
        @JavascriptInterface
        public void copyText(final String text) {
            act.runOnUiThread(() -> {
                try {
                    android.content.ClipboardManager cm = (android.content.ClipboardManager)
                            act.getSystemService(android.content.Context.CLIPBOARD_SERVICE);
                    cm.setPrimaryClip(android.content.ClipData.newPlainText("史记", text));
                } catch (Exception ignored) {
                }
            });
        }
    }
}
