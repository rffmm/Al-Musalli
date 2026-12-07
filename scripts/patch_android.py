"""Customises the generated Capacitor Android project (run after `npx cap add android`)."""
import os, re, shutil, glob

A = "android/app/src/main"
# 1) permissions
mf = f"{A}/AndroidManifest.xml"
s = open(mf, encoding="utf-8").read()
perms = ["android.permission.POST_NOTIFICATIONS", "android.permission.ACCESS_COARSE_LOCATION",
         "android.permission.ACCESS_FINE_LOCATION", "android.permission.VIBRATE"]
add = "".join(f'    <uses-permission android:name="{p}" />\n' for p in perms if p not in s)
s = s.replace("<application", add + "    <application", 1) if "<application" in s else s
open(mf, "w", encoding="utf-8").write(s)

# 2) icons / splash resources
shutil.copytree("android-res", f"{A}/res", dirs_exist_ok=True)
for f in glob.glob(f"{A}/res/drawable*/splash.png"):
    os.remove(f)

# 3) dark theme colours
st = f"{A}/res/values/styles.xml"
if os.path.exists(st):
    x = open(st, encoding="utf-8").read()
    extra = ('        <item name="android:statusBarColor">#031412</item>\n'
             '        <item name="android:navigationBarColor">#031412</item>\n'
             '        <item name="android:windowBackground">#031412</item>\n')
    x = re.sub(r'(<style name="AppTheme\.NoActionBar"[^>]*>)', lambda m: m.group(1) + "\n" + extra, x)
    x = re.sub(r'(<style name="AppTheme\.NoActionBarLaunch"[^>]*>)',
               lambda m: m.group(1) + '\n        <item name="windowSplashScreenBackground">#041916</item>', x)
    open(st, "w", encoding="utf-8").write(x)

# 4) version
gr = "android/app/build.gradle"
g = open(gr, encoding="utf-8").read()
g = re.sub(r'versionName "[^"]*"', 'versionName "1.0.0"', g)
open(gr, "w", encoding="utf-8").write(g)
print("patched")
