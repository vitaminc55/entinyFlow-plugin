#!/usr/bin/env python3
"""Shrink classpath-snapshot.jar to only the packages feed.dex compilation needs.

The full snapshot merges every compile classpath entry of the host app build
(~133MB). Most of it (Google Play services, maps, webrtc, unused UI packages,
android.jar stubs, ...) is never referenced by the plugin sources. This script
filters the jar down to ~98MB while keeping every package the Kotlin compiler
actually needs — verified by a full `pnpm dex` build.

Usage:  python slim-classpath-snapshot.py [in.jar] [out.jar]
Defaults: classpath-snapshot.jar -> classpath-snapshot-slim.jar
"""
import os
import sys
import zipfile

DROP_TOP = {'android', 'io', 'dalvik'}
DROP_ORG = {'webrtc', 'osmdroid', 'scilab', 'unifiedpush', 'chromium', 'xml', 'jni_zero'}
DROP_COM = {'caverock', 'stripe'}
# NOTE: desu/inugram must be kept — host app classes extend its theme helpers
# (e.g. PredictiveBackSheet is a supertype of BottomSheet).
DROP_ANDROIDX = {'credentials', 'mediarouter', 'datastore', 'constraintlayout',
                 'webkit', 'biometric'}
DROP_GMS = {'gms', 'firebase', 'mlkit', 'datatransport'}
# org.telegram.ui subpackages the plugin never touches (root classes,
# Components, ActionBar and Cells are kept — they carry the used API).
DROP_UI = {'Stories', 'Wallet', 'Stars', 'iv', 'Gifts', 'bots', 'web',
           'Business', 'Adapters', 'Dictation', 'QrShare', 'community',
           'VoiceLive', 'Charts', 'TON', 'Delegates', 'Storage', 'LNavigation',
           'recyclerview'}


def keep(name: str) -> bool:
    p = name.split('/')
    if len(p) < 2:
        return True
    top = p[0]
    if top in DROP_TOP:
        return False
    if top == 'org':
        if len(p) > 2 and p[1] in DROP_ORG:
            return False
        if len(p) > 3 and p[1] == 'telegram' and p[2] == 'ui' and p[3] in DROP_UI:
            return False
    if top == 'com':
        if len(p) > 2 and p[1] in DROP_COM:
            return False
        if (len(p) > 4 and p[1] == 'google' and p[2] == 'android'
                and p[3] in DROP_GMS):
            return False
    if top == 'androidx' and len(p) > 2 and p[1] in DROP_ANDROIDX:
        return False
    return True


def main() -> None:
    src_path = sys.argv[1] if len(sys.argv) > 1 else 'classpath-snapshot.jar'
    dst_path = sys.argv[2] if len(sys.argv) > 2 else 'classpath-snapshot-slim.jar'
    src = zipfile.ZipFile(src_path)
    out = zipfile.ZipFile(dst_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6)
    n = 0
    for item in src.infolist():
        if keep(item.filename):
            out.writestr(item, src.read(item.filename))
            n += 1
    out.close()
    print(f'{n} entries kept -> {dst_path} '
          f'({os.path.getsize(dst_path) / 1e6:.1f} MB)')


if __name__ == '__main__':
    main()
